from app.models.audit_report import AuditReport
from app.models.lead import Lead, LeadCategory


def calculate_score(lead: Lead, audit: AuditReport | None) -> tuple[int, LeadCategory]:
    score = 0

    # No website = instant high value (you can build them one)
    if not lead.has_website or not lead.website:
        score = 85
    else:
        if audit:
            # Speed (max 25 pts)
            if audit.speed_score is not None:
                if audit.speed_score < 50:
                    score += 25
                elif audit.speed_score < 70:
                    score += 15
                else:
                    score += 5

            # Missing features = opportunity (max 35 pts)
            if not audit.has_contact_form:
                score += 10
            if not audit.has_booking_system:
                score += 10
            if not audit.mobile_friendly:
                score += 10
            if not audit.has_ssl:
                score += 5

        # Reviews = active business (max 20 pts)
        if lead.review_count:
            if lead.review_count > 100:
                score += 20
            elif lead.review_count > 20:
                score += 12
            else:
                score += 5

        # Rating (max 20 pts) — good rating means real business
        if lead.rating:
            if lead.rating >= 4.0:
                score += 20
            elif lead.rating >= 3.0:
                score += 10

    score = min(score, 100)

    if score >= 70:
        category = LeadCategory.HIGH
    elif score >= 40:
        category = LeadCategory.MEDIUM
    else:
        category = LeadCategory.LOW

    return score, category
