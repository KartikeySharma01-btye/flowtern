from sqlalchemy.orm import Session
from app.models.lead import Lead
from app.models.audit_report import AuditReport
from app.models.outreach_message import OutreachMessage, OutreachChannel
from app.integrations.groq_client import call_groq
from app.utils.prompt_templates import outreach_email_prompt, audit_summary_prompt
from app.utils.agent_logger import log_agent_run


def run(db: Session, lead: Lead, audit: AuditReport | None, niche: str) -> OutreachMessage:
    """Generate a personalized outreach email draft using Groq (Llama 3)."""
    with log_agent_run(
        db, "outreach_agent", lead.campaign_id,
        f"Generating outreach for {lead.name}"
    ) as log:
        # Build audit summary
        if audit:
            audit_data = {
                "speed_score": audit.speed_score,
                "mobile_friendly": audit.mobile_friendly,
                "has_ssl": audit.has_ssl,
                "has_contact_form": audit.has_contact_form,
                "has_booking_system": audit.has_booking_system,
            }
            summary_prompt = audit_summary_prompt(audit_data)
            audit_summary, _ = call_groq(summary_prompt, max_tokens=200)
        else:
            audit_summary = "No website found — this business has no online presence at all."

        # Generate outreach email
        email_prompt = outreach_email_prompt(
            business_name=lead.name,
            audit_summary=audit_summary,
            niche=niche,
            score=lead.score or 0,
        )
        email_draft, tokens = call_groq(email_prompt, max_tokens=400)

        # Parse subject and body
        subject = "Website improvement opportunity"
        body = email_draft
        if "Subject:" in email_draft:
            parts = email_draft.split("Body:", 1)
            if len(parts) == 2:
                subject = parts[0].replace("Subject:", "").strip()
                body = parts[1].strip()

        message = OutreachMessage(
            lead_id=lead.id,
            channel=OutreachChannel.EMAIL,
            subject=subject,
            draft_text=body,
        )
        db.add(message)
        db.commit()
        db.refresh(message)

        log["output"] = f"Draft created: {subject}"
        log["tokens"] = tokens
        log["cost"] = 0.0  # Groq free tier
        return message
