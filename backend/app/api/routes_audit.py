from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.lead import Lead
from app.models.audit_report import AuditReport
from app.models.user import User
from app.schemas.audit import AuditOut
from app.agents import audit_agent, scoring_agent

router = APIRouter(prefix="/audit", tags=["audit"])


@router.post("/lead/{lead_id}")
def trigger_audit(lead_id: str, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    def run_audit_and_score():
        audit = audit_agent.run(db, lead)
        scoring_agent.run(db, lead, audit)

    background_tasks.add_task(run_audit_and_score)
    return {"message": f"Audit started for {lead.name}"}


@router.get("/lead/{lead_id}", response_model=AuditOut)
def get_audit(lead_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    audit = db.query(AuditReport).filter(AuditReport.lead_id == lead_id).order_by(AuditReport.created_at.desc()).first()
    if not audit:
        raise HTTPException(status_code=404, detail="No audit found for this lead")
    return AuditOut(
        id=str(audit.id), lead_id=str(audit.lead_id),
        speed_score=audit.speed_score, mobile_friendly=audit.mobile_friendly,
        has_ssl=audit.has_ssl, has_contact_form=audit.has_contact_form,
        has_booking_system=audit.has_booking_system, has_whatsapp_button=audit.has_whatsapp_button,
        broken_links_count=audit.broken_links_count, summary=audit.summary,
        created_at=audit.created_at,
    )
