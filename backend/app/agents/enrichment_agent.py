from sqlalchemy.orm import Session
from app.models.lead import Lead
from app.integrations.email_finder import find_email_from_website
from app.utils.agent_logger import log_agent_run


def run(db: Session, lead: Lead) -> Lead:
    """Find email address for a lead from their website."""
    with log_agent_run(
        db, "enrichment_agent", lead.campaign_id,
        f"Enriching {lead.name}"
    ) as log:
        if lead.website and not lead.email:
            email = find_email_from_website(lead.website)
            if email:
                lead.email = email
                db.commit()

        log["output"] = f"Email: {lead.email or 'not found'}"
        return lead
