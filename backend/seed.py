from datetime import date, timedelta
from database import Base, SessionLocal, engine
from models import Scholarship, ScholarshipDocument

Base.metadata.create_all(bind=engine)


def seed_scholarships():
    db = SessionLocal()
    try:
        if db.query(Scholarship).count() > 0:
            print("Scholarships already seeded—skipping.")
            return

        today = date.today()
        sample_data = [
            {
                "name": "National Merit Engineering Scholarship (Sample)",
                "provider": "Ministry of Education Portal (Sample)",
                "description": "Merit-cum-means support for undergraduate engineering students with strong academic performance.",
                "amount_display": "₹50,000 / year",
                "min_cgpa": 8.0,
                "max_family_income": 800000,
                "min_year": 1,
                "max_year": 4,
                "eligible_degree": "B.Tech",
                "eligible_category": None,
                "open_date": today - timedelta(days=15),
                "close_date": today + timedelta(days=5),
                "official_url": "https://scholarships.gov.in/",
                "last_verified_at": today,
                "is_sample": True,
                "docs": ["Academic Transcripts", "Income Certificate", "Bonafide Certificate", "Identity Proof"],
            },
            {
                "name": "Women in STEM Excellence Grant (Sample)",
                "provider": "TechFuture Foundation (Sample)",
                "description": "Encourages high-performing undergraduate students pursuing Computer Science and Engineering.",
                "amount_display": "₹75,000 one-time",
                "min_cgpa": 7.5,
                "max_family_income": None,
                "min_year": 2,
                "max_year": 4,
                "eligible_degree": "B.Tech",
                "eligible_category": None,
                "open_date": today - timedelta(days=10),
                "close_date": today + timedelta(days=12),
                "official_url": "https://scholarships.gov.in/",
                "last_verified_at": today,
                "is_sample": True,
                "docs": ["Academic Transcripts", "Bonafide Certificate", "Recommendation Letter", "Statement of Purpose"],
            },
            {
                "name": "State Post-Matric Financial Aid (Sample)",
                "provider": "State Higher Education Dept (Sample)",
                "description": "Need-based tuition assistance for undergraduate students from lower-income families.",
                "amount_display": "Full Tuition Waiver",
                "min_cgpa": 6.0,
                "max_family_income": 300000,
                "min_year": 1,
                "max_year": 4,
                "eligible_degree": None,
                "eligible_category": None,
                "open_date": today - timedelta(days=20),
                "close_date": today + timedelta(days=25),
                "official_url": "https://scholarships.gov.in/",
                "last_verified_at": today,
                "is_sample": True,
                "docs": ["Income Certificate", "Identity Proof", "Academic Transcripts", "Bank Passbook Copy"],
            },
            {
                "name": "First-Year Innovation Scholars Award (Sample)",
                "provider": "National Science Council (Sample)",
                "description": "Supports first- and second-year undergraduates building impactful technical projects.",
                "amount_display": "₹40,000 / year",
                "min_cgpa": 7.0,
                "max_family_income": 1000000,
                "min_year": 1,
                "max_year": 2,
                "eligible_degree": None,
                "eligible_category": None,
                "open_date": today - timedelta(days=5),
                "close_date": today + timedelta(days=40),
                "official_url": "https://scholarships.gov.in/",
                "last_verified_at": today,
                "is_sample": True,
                "docs": ["Academic Transcripts", "Bonafide Certificate", "Project Summary"],
            },
            {
                "name": "Final-Year Research Fellowship (Sample)",
                "provider": "University Grants Board (Sample)",
                "description": "Stipend for third- and fourth-year students conducting undergraduate research.",
                "amount_display": "₹60,000 + Lab Grant",
                "min_cgpa": 8.5,
                "max_family_income": None,
                "min_year": 3,
                "max_year": 4,
                "eligible_degree": "B.Tech",
                "eligible_category": None,
                "open_date": today - timedelta(days=3),
                "close_date": today + timedelta(days=18),
                "official_url": "https://scholarships.gov.in/",
                "last_verified_at": today,
                "is_sample": True,
                "docs": ["Academic Transcripts", "Recommendation Letter", "Research Proposal"],
            },
            {
                "name": "Community Empowerment Scholarship (Sample)",
                "provider": "Social Welfare Trust (Sample)",
                "description": "Supports reserved-category undergraduate students across all degrees.",
                "amount_display": "₹35,000 / year",
                "min_cgpa": 6.5,
                "max_family_income": 500000,
                "min_year": 1,
                "max_year": 4,
                "eligible_degree": None,
                "eligible_category": "SC/ST/OBC",
                "open_date": today - timedelta(days=12),
                "close_date": today + timedelta(days=9),
                "official_url": "https://scholarships.gov.in/",
                "last_verified_at": today,
                "is_sample": True,
                "docs": ["Category Certificate", "Income Certificate", "Academic Transcripts", "Identity Proof"],
            },
        ]

        for item in sample_data:
            doc_names = item.pop("docs")
            scholarship = Scholarship(**item)
            db.add(scholarship)
            db.flush()  # Gets scholarship.id before committing!

            for name in doc_names:
                db.add(ScholarshipDocument(scholarship_id=scholarship.id, document_name=name))

        db.commit()
        print(f"Seeded {len(sample_data)} sample scholarships with required documents!")
    finally:
        db.close()


if __name__ == "__main__":
    seed_scholarships()