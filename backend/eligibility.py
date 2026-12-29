from datetime import date
from models import Scholarship, User


def evaluate_eligibility(user: User, scholarship: Scholarship) -> dict:
    """
    Deterministic rule-based eligibility engine.
    Returns:
      - status: 'Eligible' | 'Not Eligible' | 'Needs More Information'
      - passed_reasons, failed_reasons, missing_fields
      - days_remaining & urgency ('expired' | 'urgent' | 'soon' | 'open')
    """
    passed_reasons = []
    failed_reasons = []
    missing_fields = []

    # Rule 1: Minimum CGPA
    if scholarship.min_cgpa is not None:
        if user.cgpa is None:
            missing_fields.append(f"CGPA (requires >= {scholarship.min_cgpa})")
        elif user.cgpa < scholarship.min_cgpa:
            failed_reasons.append(f"Your CGPA ({user.cgpa}) is below the required {scholarship.min_cgpa}.")
        else:
            passed_reasons.append(f"CGPA ({user.cgpa}) meets minimum {scholarship.min_cgpa}.")

    # Rule 2: Maximum Family Income
    if scholarship.max_family_income is not None:
        if user.family_income is None:
            missing_fields.append(f"Family income (requires <= ₹{scholarship.max_family_income:,})")
        elif user.family_income > scholarship.max_family_income:
            failed_reasons.append(
                f"Family income (₹{user.family_income:,}) exceeds limit of ₹{scholarship.max_family_income:,}."
            )
        else:
            passed_reasons.append(f"Family income meets <= ₹{scholarship.max_family_income:,} limit.")

    # Rule 3: Year of Study range
    if scholarship.min_year is not None or scholarship.max_year is not None:
        if user.year_of_study is None:
            missing_fields.append("Current year of study")
        else:
            min_y = scholarship.min_year or 1
            max_y = scholarship.max_year or 6
            if min_y <= user.year_of_study <= max_y:
                passed_reasons.append(f"Year {user.year_of_study} is within allowed range (Year {min_y}-{max_y}).")
            else:
                failed_reasons.append(f"Requires Year {min_y}-{max_y} (you are in Year {user.year_of_study}).")

    # Rule 4: Eligible Degree
    if scholarship.eligible_degree:
        if not user.degree:
            missing_fields.append(f"Degree (requires {scholarship.eligible_degree})")
        elif scholarship.eligible_degree.lower() in user.degree.lower():
            passed_reasons.append(f"Degree ({user.degree}) matches {scholarship.eligible_degree}.")
        else:
            failed_reasons.append(f"Requires degree '{scholarship.eligible_degree}' (yours: '{user.degree}').")

    # Rule 5: Category
    if scholarship.eligible_category:
        if not user.category:
            missing_fields.append(f"Category (requires {scholarship.eligible_category})")
        elif user.category.lower() in scholarship.eligible_category.lower():
            passed_reasons.append(f"Category ({user.category}) matches.")
        else:
            failed_reasons.append(f"Restricted to {scholarship.eligible_category} (yours: {user.category}).")

    # Final status decision (NEVER treat missing data as Not Eligible!)
    # Blank 1: If failed_reasons is non-empty -> "Not Eligible"
    #          elif missing_fields is non-empty -> "Needs More Information"
    #          else -> "Eligible"
    if failed_reasons:
        status = "Not Eligible"
    elif missing_fields:
        status = "Needs More Information"
    else:
        status = "Eligible"

    # Deadline calculation
    days_remaining = (scholarship.close_date - date.today()).days
    if days_remaining < 0:
        urgency = "expired"
    elif days_remaining <= 7:
        urgency = "urgent"
    elif days_remaining <= 21:
        urgency = "soon"
    else:
        urgency = "open"

    return {
        "status": status,
        "passed_reasons": passed_reasons,
        "failed_reasons": failed_reasons,
        "missing_fields": missing_fields,
        "days_remaining": days_remaining,
        "urgency": urgency,
    }