# Digital

Digital contains two separate healthcare simulation prototypes. The main app at the repository root is a React/Vite dashboard backed by FastAPI. A second project, `MediTwin/MediTwin_NotInterested-master/`, has its own Next.js frontend, FastAPI backend, and [project README](MediTwin/MediTwin_NotInterested-master/README.md).

## Root HealthTwin app

The React app is in `frontend/` and is branded “HealthTwin” in its sidebar. It connects to the FastAPI app in `backend/main.py` through `frontend/src/services/api.js`.

The root app can register and list patient profiles, update vitals and calculate risk scores, compare vitals with synthetic reference cases, and run medication or lifestyle “what-if” simulations. It also includes report-image OCR, AI-generated summaries and chat, and a 3D body viewer. OCR uses Tesseract when available and returns demo text when it is not. Narrative and chat requests use the OpenRouter API through the OpenAI client.

This is a prototype, not a medical device or a source of diagnosis or treatment advice. The root API stores patient profiles in process memory, so profiles are lost when the backend restarts. Do not enter real patient data.

## Run the root app

Prerequisites: Python 3.10 or newer, Node.js 20.19+ or 22.12+, and npm. The frontend calls `http://localhost:8000/api` directly; run the backend on the same machine.

Start the backend in one terminal:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

Set `OPENROUTER_API_KEY` in the environment before starting the API. For example, in Bash:

```bash
export OPENROUTER_API_KEY="your-key"
uvicorn main:app --reload --port 8000
```

On PowerShell, set it with `$env:OPENROUTER_API_KEY="your-key"` before running Uvicorn. Keep the key private and out of version control. The API uses OpenRouter's OpenAI-compatible endpoint. Its health check is at [http://localhost:8000/health](http://localhost:8000/health), and interactive API documentation is at [http://localhost:8000/docs](http://localhost:8000/docs).

Start the frontend in a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open the local address printed by Vite, usually [http://localhost:5173](http://localhost:5173). The frontend has no configurable API URL; its API base is hard-coded to `http://localhost:8000/api` in `frontend/src/services/api.js`.

## Validate the root app

From `frontend/`, run the available project checks:

```bash
npm run build
npm run lint
```

There is no test script in the root frontend package and no root backend test suite. The separate MediTwin project has its own tests and instructions; they do not test the root app.

## Repository map

- `frontend/src/` — React screens, dashboard components, and API client.
- `backend/main.py` — FastAPI app used by the React dashboard.
- `backend/routes/` and `backend/services/` — patient, simulation, OCR/chat, scoring, and translation logic.
- `backend/app/main.py` — a separate FastAPI entry point. The existing `SETUP.md` describes this API with the standalone root `index.html`; it is not the backend used by the React app.
- `MediTwin/MediTwin_NotInterested-master/` — separate Next.js/FastAPI project; use its README for its own setup.
- `auth.html`, `create-twin.html`, `index.html`, and `landing.html` — standalone HTML pages, separate from the Vite app.
