from sqlalchemy.orm import Session
from app.models.lead import Lead
from app.models.audit_report import AuditReport
from app.integrations.pagespeed import run_audit
from app.utils.agent_logger import log_agent_run


def run(db: Session, lead: Lead) -> AuditReport | None:
    """Run full website audit — scrapes HTML + PageSpeed."""
    if not lead.website:
        return None

    with log_agent_run(
        db, "audit_agent", lead.campaign_id,
        f"Auditing {lead.website}"
    ) as log:
        audit_data = run_audit(lead.website)

        # Build human-readable summary of issues
        issues = []
        if audit_data.get("speed_score") is not None and audit_data["speed_score"] < 70:
            issues.append(f"slow page speed ({audit_data['speed_score']}/100)")
        if audit_data.get("mobile_friendly") is False:
            issues.append("not mobile-friendly")
        if not audit_data.get("has_ssl"):
            issues.append("no SSL/HTTPS")
        if not audit_data.get("has_contact_form"):
            issues.append("no contact form")
        if not audit_data.get("has_booking_system"):
            issues.append("no online booking")
        if not audit_data.get("has_whatsapp_button"):
            issues.append("no WhatsApp integration")

        summary = (
            f"Issues found: {', '.join(issues)}."
            if issues else "Website looks well-configured."
        )

        report = AuditReport(
            lead_id=lead.id,
            speed_score=audit_data.get("speed_score"),
            mobile_friendly=audit_data.get("mobile_friendly"),
            has_ssl=audit_data.get("has_ssl"),
            has_contact_form=audit_data.get("has_contact_form"),
            has_booking_system=audit_data.get("has_booking_system"),
            has_whatsapp_button=audit_data.get("has_whatsapp_button"),
            broken_links_count=audit_data.get("broken_links_count", 0),
            summary=summary,
            raw_json=audit_data.get("raw", {}),
        )
        db.add(report)
        db.commit()
        db.refresh(report)

        log["output"] = (
            f"Speed: {report.speed_score}, SSL: {report.has_ssl}, "
            f"Form: {report.has_contact_form}, Booking: {report.has_booking_system}, "
            f"WA: {report.has_whatsapp_button}"
        )
        return report