from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from .database import Base
import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)

class Patient(Base):
    __tablename__ = "patients"
    id = Column(Integer, primary_key=True, index=True)
    patient_code = Column(String, unique=True, index=True)
    name = Column(String)
    age = Column(Integer)
    gender = Column(String)
    blood_type = Column(String)
    bmi = Column(Float)
    last_sync = Column(DateTime, default=datetime.datetime.utcnow)
    
    records = relationship("HealthRecord", back_populates="patient")
    vitals = relationship("Vital", back_populates="patient")

class HealthRecord(Base):
    __tablename__ = "health_records"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    record_type = Column(String)
    description = Column(String)
    date = Column(DateTime, default=datetime.datetime.utcnow)
    
    patient = relationship("Patient", back_populates="records")

class Vital(Base):
    __tablename__ = "vitals"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    heart_rate = Column(Integer)
    blood_pressure = Column(String)
    blood_sugar = Column(Integer)
    spo2 = Column(Integer)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    
    patient = relationship("Patient", back_populates="vitals")

class RiskScore(Base):
    __tablename__ = "risk_scores"
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"))
    disease_name = Column(String)
    score = Column(Float)
    confidence = Column(Float)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
