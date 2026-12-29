from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from auth import create_access_token, get_current_user, hash_password, verify_password
from database import Base, engine, get_db
from models import User
from datetime import datetime, timezone
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from auth import create_access_token, get_current_user, hash_password, verify_password
from database import Base, engine, get_db
from eligibility import evaluate_eligibility
from models import Application, ApplicationDocument, Scholarship, User
from seed import seed_scholarships

# Create all 5 SQL tables automatically if they don't exist yet
Base.metadata.create_all(bind=engine)
seed_scholarships()  # Seed sample scholarships if the table is empty
app = FastAPI(title="Scholarship & Deadline Tracker API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def serialize_user(user: User) -> dict:
    """Returns safe user fields — NEVER includes password_hash!"""
    return {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "full_name": user.full_name,
        "phone": user.phone,
        "college": user.college,
        "degree": user.degree,
        "year_of_study": user.year_of_study,
        "cgpa": user.cgpa,
        "family_income": user.family_income,
        "category": user.category,
    }


@app.get("/health")
def health():
    return {"status": "ok", "version": "1.0.0"}


class RegisterRequest(BaseModel):
    email: str
    password: str = Field(min_length=6)
    full_name: str = Field(min_length=2)


class LoginRequest(BaseModel):
    email: str
    password: str


class ProfileUpdateRequest(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    college: str | None = None
    degree: str | None = None
    year_of_study: int | None = Field(default=None, ge=1, le=6)
    cgpa: float | None = Field(default=None, ge=0.0, le=10.0)
    family_income: int | None = Field(default=None, ge=0)
    category: str | None = None


@app.post("/api/auth/register", status_code=201)
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    clean_email = request.email.strip().lower()
    existing = db.query(User).filter(User.email == clean_email).first()
    if existing:
        raise HTTPException(status_code=409, detail="An account with this email already exists.")

    # Blank 1: Hash request.password using hash_password(...) — NEVER store plain text!
    user = User(
        email=clean_email,
        password_hash= hash_password(request.password),
        full_name=request.full_name.strip(),
        role="student",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.role)
    return {"access_token": token, "user": serialize_user(user)}


@app.post("/api/auth/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    clean_email = request.email.strip().lower()
    user = db.query(User).filter(User.email == clean_email).first()

    # Blank 2: Reject with 401 if `not user` OR `not verify_password(request.password, user.password_hash)`
    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    token = create_access_token(user.id, user.role)
    return {"access_token": token, "user": serialize_user(user)}


@app.get("/api/profile")
def get_profile(current_user: User = Depends(get_current_user)):
    return serialize_user(current_user)


@app.put("/api/profile")
def update_profile(
    request: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    for field, value in request.model_dump(exclude_unset=True).items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return serialize_user(current_user)
ALLOWED_STATUSES = {
    "Interested",
    "Not Started",
    "In Progress",
    "Submitted",
    "Approved",
    "Rejected",
}


def serialize_scholarship(s: Scholarship, user: User, saved_ids: set[int]) -> dict:
    elig = evaluate_eligibility(user, s)
    return {
        "id": s.id,
        "name": s.name,
        "provider": s.provider,
        "description": s.description,
        "amount_display": s.amount_display,
        "min_cgpa": s.min_cgpa,
        "max_family_income": s.max_family_income,
        "min_year": s.min_year,
        "max_year": s.max_year,
        "eligible_degree": s.eligible_degree,
        "eligible_category": s.eligible_category,
        "open_date": s.open_date.isoformat() if s.open_date else None,
        "close_date": s.close_date.isoformat(),
        "official_url": s.official_url,
        "last_verified_at": s.last_verified_at.isoformat(),
        "is_sample": s.is_sample,
        "required_documents": [d.document_name for d in s.required_documents],
        "eligibility": elig,
        "is_saved": s.id in saved_ids,
    }


def serialize_application(app_obj: Application, user: User) -> dict:
    s = app_obj.scholarship
    elig = evaluate_eligibility(user, s)
    return {
        "id": app_obj.id,
        "scholarship_id": s.id,
        "scholarship_name": s.name,
        "provider": s.provider,
        "amount_display": s.amount_display,
        "close_date": s.close_date.isoformat(),
        "official_url": s.official_url,
        "days_remaining": elig["days_remaining"],
        "urgency": elig["urgency"],
        "status": app_obj.status,
        "notes": app_obj.notes,
        "updated_at": app_obj.updated_at.isoformat() if app_obj.updated_at else None,
        "documents": [
            {
                "id": d.id,
                "document_name": d.document_name,
                "is_prepared": d.is_prepared,
            }
            for d in app_obj.documents
        ],
    }


# --- Phase 5 & 6: Discovery, Search, Filter & Rule-Based Eligibility ---
@app.get("/api/scholarships")
def list_scholarships(
    search: str | None = Query(default=None),
    eligibility_status: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scholarships = db.query(Scholarship).order_by(Scholarship.close_date.asc()).all()
    saved_ids = {
        a.scholarship_id
        for a in db.query(Application).filter(Application.user_id == current_user.id).all()
    }

    results = []
    for s in scholarships:
        if search:
            q = search.strip().lower()
            haystack = f"{s.name} {s.provider} {s.description or ''}".lower()
            if q not in haystack:
                continue

        item = serialize_scholarship(s, current_user, saved_ids)

        if eligibility_status and item["eligibility"]["status"] != eligibility_status:
            continue

        results.append(item)

    return results


# --- Phase 7: Application Tracker & Document Checklist ---
class SaveApplicationRequest(BaseModel):
    scholarship_id: int


class UpdateApplicationRequest(BaseModel):
    status: str | None = None
    notes: str | None = None


class ToggleDocumentRequest(BaseModel):
    is_prepared: bool


@app.get("/api/applications")
def list_applications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    apps = (
        db.query(Application)
        .filter(Application.user_id == current_user.id)
        .order_by(Application.updated_at.desc())
        .all()
    )
    return [serialize_application(a, current_user) for a in apps]


@app.post("/api/applications", status_code=201)
def save_application(
    request: SaveApplicationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scholarship = db.query(Scholarship).filter(Scholarship.id == request.scholarship_id).first()
    if not scholarship:
        raise HTTPException(status_code=404, detail="Scholarship not found.")

    existing = (
        db.query(Application)
        .filter(
            Application.user_id == current_user.id,
            Application.scholarship_id == scholarship.id,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="You have already saved this scholarship.")

    new_app = Application(
        user_id=current_user.id,
        scholarship_id=scholarship.id,
        status="Interested",
        notes="",
    )
    db.add(new_app)
    db.flush()

    # Copy all required documents for this scholarship into the student's checklist
    for req_doc in scholarship.required_documents:
        db.add(
            ApplicationDocument(
                application_id=new_app.id,
                document_name=req_doc.document_name,
                is_prepared=False,
            )
        )

    db.commit()
    db.refresh(new_app)
    return serialize_application(new_app, current_user)


@app.put("/api/applications/{app_id}")
def update_application(
    app_id: int,
    request: UpdateApplicationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    app_obj = (
        db.query(Application)
        .filter(Application.id == app_id, Application.user_id == current_user.id)
        .first()
    )
    if not app_obj:
        raise HTTPException(status_code=404, detail="Application not found.")

    if request.status is not None:
        if request.status not in ALLOWED_STATUSES:
            raise HTTPException(status_code=400, detail="Invalid application status.")
        app_obj.status = request.status

    if request.notes is not None:
        app_obj.notes = request.notes

    app_obj.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(app_obj)
    return serialize_application(app_obj, current_user)


@app.delete("/api/applications/{app_id}")
def delete_application(
    app_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    app_obj = (
        db.query(Application)
        .filter(Application.id == app_id, Application.user_id == current_user.id)
        .first()
    )
    if not app_obj:
        raise HTTPException(status_code=404, detail="Application not found.")

    db.delete(app_obj)
    db.commit()
    return {"message": "Application removed."}


@app.patch("/api/applications/{app_id}/documents/{doc_id}")
def toggle_application_document(
    app_id: int,
    doc_id: int,
    request: ToggleDocumentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    app_obj = (
        db.query(Application)
        .filter(Application.id == app_id, Application.user_id == current_user.id)
        .first()
    )
    if not app_obj:
        raise HTTPException(status_code=404, detail="Application not found.")

    doc = (
        db.query(ApplicationDocument)
        .filter(ApplicationDocument.id == doc_id, ApplicationDocument.application_id == app_id)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Document item not found.")

    doc.is_prepared = request.is_prepared
    db.commit()
    return {"id": doc.id, "document_name": doc.document_name, "is_prepared": doc.is_prepared}


# --- Phase 8 & 9: Dashboard & Upcoming Deadlines Summary ---
@app.get("/api/dashboard")
def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scholarships = db.query(Scholarship).order_by(Scholarship.close_date.asc()).all()
    apps = db.query(Application).filter(Application.user_id == current_user.id).all()
    saved_ids = {a.scholarship_id for a in apps}

    all_evaluated = [serialize_scholarship(s, current_user, saved_ids) for s in scholarships]
    eligible = [s for s in all_evaluated if s["eligibility"]["status"] == "Eligible"]
    upcoming = [
        s for s in all_evaluated if 0 <= s["eligibility"]["days_remaining"] <= 14
    ]
    in_progress = [a for a in apps if a.status == "In Progress"]

    return {
        "eligible_count": len(eligible),
        "saved_count": len(apps),
        "in_progress_count": len(in_progress),
        "upcoming_deadlines": upcoming,
        "recently_verified": all_evaluated[:3],
    }