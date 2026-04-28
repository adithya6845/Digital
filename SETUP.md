# Digital Twin Healthcare Setup Guide

This project consists of a high-fidelity frontend dashboard and a FastAPI backend for patient simulation.

## Components

1.  **Frontend**: `index.html` (Standalone dashboard with AI simulator).
2.  **Backend**: `backend/app/main.py` (FastAPI server).

## How to Run

### 1. Run the Backend (Already Started)
The backend is currently running on `http://localhost:8000`. 
If you need to restart it manually:
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### 2. View the Dashboard
Simply open the `index.html` file in any modern web browser.
- The dashboard will automatically connect to the backend at `http://localhost:8000/health`.
- When connected, the badge in the top right will change to **SYSTEM ONLINE**.

### 3. API Documentation
You can view the interactive API docs at:
- `http://localhost:8000/docs`

## Features Implemented
- **Patient Twin Profile**: Virtual representation of patient data.
- **What-If Simulation**: Adjust lifestyle factors to see predicted health impacts.
- **ML Risk Engine**: Backend logic for cardiovascular and diabetes risk prediction.
- **Continuous Learning Loop**: Conceptual framework for model retraining.
