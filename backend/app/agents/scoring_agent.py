from sqlalchemy.orm import Session
from app.models.lead import Lead
from app.models.audit_report import AuditReport
from app.utils.scoring_rules import calculate_score
from app.utils.agent_logger import log_agent_run


def run(db: Session, lead: Lead, audit: AuditReport | None) -> Lead:
    """Score a lead based on audit results and business data."""
    with log_agent_run(
        db, "scoring_agent", lead.campaign_id,
        f"Scoring {lead.name}"
    ) as log:
        score, category = calculate_score(lead, audit)
        lead.score = score
        lead.category = category
        db.commit()

        log["output"] = f"Score: {score}, Category: {category}"
        return lead
