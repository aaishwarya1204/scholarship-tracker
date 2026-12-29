# Scholarship & Deadline Tracker

A full-stack web platform that helps students discover scholarships, check eligibility with a transparent rule-based engine, manage required document checklists, and track upcoming application deadlines.

## Key Features

- **Secure Student Auth & Profile:** Salted PBKDF2-SHA256 password hashing + JWT Bearer authentication, with input-validated student profiles (`CGPA`, `family_income`, `degree`, `year_of_study`, `category`).
- **Rule-Based Eligibility Engine:** Evaluates student profiles against scholarship criteria and classifies every opportunity as **Eligible**, **Not Eligible**, or **Needs More Information** (missing profile fields are never treated as ineligibility) with clear rule-by-rule explanations.
- **Scholarship Discovery & Filtering:** Search by name/provider, filter by eligibility status, view official portal links, last-verified dates, and clear **Sample Data** tags.
- **Application Tracker & Document Checklists:** Save scholarships, track statuses (`Interested → Not Started → In Progress → Submitted → Approved / Rejected`), add personal notes, and check off prepared documents.
- **Deadline Manager & Dashboard:** Live summary metrics, days-remaining countdowns, and highlighted 14-day urgent deadlines.
- **Normalized Relational Schema:** 5-table SQLAlchemy / PostgreSQL schema (`users`, `scholarships`, `scholarship_documents`, `applications`, `application_documents`) with foreign keys, cascade deletes, and unique constraints.
- **Automated Unit Tests:** Verified eligibility engine edge cases with `pytest`.

## Architecture

```text
React + Vite Frontend (Vercel)
        │  REST API (HTTP / JSON / Authorization: Bearer <JWT>)
        ▼
Python FastAPI Backend (Render)
   ├── auth.py             (Salted PBKDF2-SHA256 hashing & PyJWT)
   ├── eligibility.py      (Deterministic rule-based eligibility & deadline engine)
   ├── models.py           (Normalized 5-table SQLAlchemy ORM schema)
   ├── schema.sql          (PostgreSQL DDL reference schema)
   ├── seed.py             (Clearly marked sample scholarship records)
   └── test_eligibility.py (pytest unit test suite)
```

## Tech Stack

- **Frontend:** React, Vite, JavaScript, HTML, CSS (flat pastel doodle UI)
- **Backend:** Python, FastAPI, SQLAlchemy, PyJWT, Pydantic
- **Database:** PostgreSQL / SQLite
- **Testing & Deployment:** pytest, Render (Backend), Vercel (Frontend)

## Local Setup

### 1. Backend
```bash
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Create .env with JWT_SECRET and DATABASE_URL
python seed.py
pytest -v
uvicorn main:app --reload
```

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser (and `http://127.0.0.1:8000/docs` for Swagger API docs).
