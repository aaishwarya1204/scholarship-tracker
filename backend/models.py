from datetime import datetime, timezone
from sqlalchemy import (
    Boolean, Column, Date, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
)
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    role = Column(String(20), nullable=False, default="student")

    # Student profile fields (optional until the student fills them in!)
    full_name = Column(String(150), nullable=False)
    phone = Column(String(30), nullable=True)
    college = Column(String(200), nullable=True)
    degree = Column(String(100), nullable=True)
    year_of_study = Column(Integer, nullable=True)
    cgpa = Column(Float, nullable=True)
    family_income = Column(Integer, nullable=True)
    category = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    applications = relationship("Application", back_populates="user", cascade="all, delete-orphan")


class Scholarship(Base):
    __tablename__ = "scholarships"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    provider = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    amount_display = Column(String(120), nullable=False)

    # Rule-based eligibility criteria (None = no restriction for that criterion)
    min_cgpa = Column(Float, nullable=True)
    max_family_income = Column(Integer, nullable=True)
    min_year = Column(Integer, nullable=True)
    max_year = Column(Integer, nullable=True)
    eligible_degree = Column(String(100), nullable=True)
    eligible_category = Column(String(50), nullable=True)

    # Deadlines & traceability
    open_date = Column(Date, nullable=True)
    close_date = Column(Date, nullable=False)
    official_url = Column(Text, nullable=False)
    last_verified_at = Column(Date, nullable=False)
    is_sample = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    required_documents = relationship(
        "ScholarshipDocument", back_populates="scholarship", cascade="all, delete-orphan"
    )
    applications = relationship(
        "Application", back_populates="scholarship", cascade="all, delete-orphan"
    )


class ScholarshipDocument(Base):
    __tablename__ = "scholarship_documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    scholarship_id = Column(Integer, ForeignKey("scholarships.id", ondelete="CASCADE"), nullable=False)
    document_name = Column(String(150), nullable=False)
    is_mandatory = Column(Boolean, nullable=False, default=True)

    scholarship = relationship("Scholarship", back_populates="required_documents")


class Application(Base):
    __tablename__ = "applications"
    __table_args__ = (UniqueConstraint("user_id", "scholarship_id", name="uq_user_scholarship"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    scholarship_id = Column(Integer, ForeignKey("scholarships.id", ondelete="CASCADE"), nullable=False)
    status = Column(String(30), nullable=False, default="Interested")
    notes = Column(Text, nullable=False, default="")
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="applications")
    scholarship = relationship("Scholarship", back_populates="applications")
    documents = relationship(
        "ApplicationDocument", back_populates="application", cascade="all, delete-orphan"
    )


class ApplicationDocument(Base):
    __tablename__ = "application_documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    application_id = Column(Integer, ForeignKey("applications.id", ondelete="CASCADE"), nullable=False)
    document_name = Column(String(150), nullable=False)
    is_prepared = Column(Boolean, nullable=False, default=False)

    application = relationship("Application", back_populates="documents")