from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from . import models, database, auth_utils
from .database import engine, get_db
import uvicorn
from pydantic import BaseModel
from typing import Optional
import re
import io
try:
    import pytesseract
    from PIL import Image
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
try:
    from pdf2image import convert_from_bytes
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Digital Twin Healthcare API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str

class UserResponse(BaseModel):
    email: str
    full_name: str
    class Config:
        orm_mode = True

@app.get("/health")
def health_check():
    return {"status": "online", "version": "1.0.0"}

# --- AUTH ENDPOINTS ---

@app.post("/api/auth/signup", response_model=UserResponse)
def signup(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = auth_utils.get_password_hash(user.password)
    new_user = models.User(
        email=user.email,
        hashed_password=hashed_password,
        full_name=user.full_name
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/api/auth/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not auth_utils.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = auth_utils.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

# --- PATIENT ENDPOINTS ---

@app.get("/api/patients/{patient_id}")
def get_patient(patient_id: str, db: Session = Depends(get_db)):
    patient = db.query(models.Patient).filter(models.Patient.patient_code == patient_id).first()
    if not patient:
        # Create demo data if PT-2847 is requested
        if patient_id == "PT-2847":
            new_patient = models.Patient(
                patient_code="PT-2847",
                name="Arjun Mehta",
                age=43,
                gender="Male",
                blood_type="O+",
                bmi=27.4
            )
            db.add(new_patient)
            db.commit()
            db.refresh(new_patient)
            return new_patient
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient

@app.post("/api/simulate")
def run_simulation(data: dict):
    sugar = data.get("sugar", 45)
    sleep = data.get("sleep", 6.5)
    exercise = data.get("exercise", 2)
    medication = data.get("medication", 70)
    
    cardio_risk = max(30, 61 - ((45 - sugar) * 0.15) - ((exercise - 2) * 2) - ((sleep - 6.5) * 2) - ((medication - 70) * 0.1))
    
    return {
        "predicted_risk": round(cardio_risk, 1),
        "impact": "Low" if cardio_risk < 40 else "Moderate" if cardio_risk < 60 else "High"
    }

def extract_values_from_text(text: str) -> dict:
    """Use regex to pull medical values from raw OCR text."""
    result = {}
    t = text.replace("\n", " ").replace("\r", " ")

    # Age
    m = re.search(r'\b(?:age|Age)[:\s]*([0-9]{1,3})\b', t)
    if m: result["age"] = int(m.group(1))

    # Gender
    if re.search(r'\b(female|woman|girl)\b', t, re.I): result["gender"] = "Female"
    elif re.search(r'\b(male|man|boy)\b', t, re.I): result["gender"] = "Male"

    # Height cm
    m = re.search(r'\b(?:height|ht)[:\s]*([0-9]{2,3}(?:\.[0-9])?)\s*cm', t, re.I)
    if m: result["height"] = float(m.group(1))

    # Weight kg
    m = re.search(r'\b(?:weight|wt)[:\s]*([0-9]{2,3}(?:\.[0-9])?)\s*kg', t, re.I)
    if m: result["weight"] = float(m.group(1))

    # Blood Pressure  e.g. 128/84  or  BP: 128/84
    m = re.search(r'\b(?:BP|blood\s*pressure)?[:\s]*([0-9]{2,3})\s*/\s*([0-9]{2,3})', t, re.I)
    if m: result["bp"] = f"{m.group(1)}/{m.group(2)}"

    # Heart Rate
    m = re.search(r'\b(?:heart\s*rate|HR|pulse)[:\s]*([0-9]{2,3})\s*(?:bpm)?', t, re.I)
    if m: result["hr"] = int(m.group(1))

    # Blood glucose / sugar
    m = re.search(r'\b(?:glucose|blood\s*sugar|fasting\s*(?:blood\s*)?sugar|FBS|RBS)[:\s]*([0-9]{2,3}(?:\.[0-9])?)\s*(?:mg/?dL)?', t, re.I)
    if m: result["sugar"] = float(m.group(1))

    # Hemoglobin
    m = re.search(r'\b(?:hemoglobin|haemoglobin|Hb|HGB)[:\s]*([0-9]{1,2}(?:\.[0-9])?)\s*(?:g/?dL)?', t, re.I)
    if m: result["hemoglobin"] = float(m.group(1))

    # Sleep (if present in report)
    m = re.search(r'\b(?:sleep|sleep\s*hours)[:\s]*([0-9]{1,2}(?:\.[0-9])?)\s*(?:hrs?|hours?)?', t, re.I)
    if m: result["sleep"] = float(m.group(1))

    # Cholesterol
    m = re.search(r'\b(?:total\s*cholesterol|cholesterol)[:\s]*([0-9]{2,3}(?:\.[0-9])?)\s*(?:mg/?dL)?', t, re.I)
    if m: result["cholesterol"] = float(m.group(1))

    # eGFR
    m = re.search(r'\b(?:eGFR|GFR)[:\s]*([0-9]{1,3}(?:\.[0-9])?)\s*', t, re.I)
    if m: result["egfr"] = float(m.group(1))

    return result


@app.post("/api/extract-report")
async def extract_report(file: UploadFile = File(...)):
    """Accept image or PDF, run Tesseract OCR, return extracted medical values."""
    if not OCR_AVAILABLE:
        raise HTTPException(status_code=503, detail="OCR not available. Install pytesseract and Pillow.")

    content = await file.read()
    raw_text = ""

    if file.content_type == "application/pdf" or file.filename.lower().endswith(".pdf"):
        if not PDF_AVAILABLE:
            raise HTTPException(status_code=503, detail="pdf2image not installed.")
        pages = convert_from_bytes(content, dpi=200)
        for page in pages:
            raw_text += pytesseract.image_to_string(page) + "\n"
    else:
        # Treat as image
        img = Image.open(io.BytesIO(content))
        raw_text = pytesseract.image_to_string(img)

    extracted = extract_values_from_text(raw_text)
    return {
        "raw_text": raw_text[:2000],   # return first 2000 chars for debug
        "extracted": extracted,
        "fields_found": list(extracted.keys())
    }


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
