from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.lead import Lead
from app.models.audit_report import AuditReport
from app.models.outreach_message import OutreachMessage, OutreachStatus
from app.models.campaign import Campaign
from app.models.user import User
from app.schemas.outreach import OutreachOut, OutreachApprove
from app.agents import outreach_agent

router = APIRouter(prefix="/outreach", tags=["outreach"])


@router.post("/generate/{lead_id}")
def generate_outreach(lead_id: str, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    audit = db.query(AuditReport).filter(AuditReport.lead_id == lead_id).first()
    campaign = db.query(Campaign).filter(Campaign.id == lead.campaign_id).first()

    background_tasks.add_task(outreach_agent.run, db, lead, audit, campaign.niche if campaign else "business")
    return {"message": f"Generating outreach for {lead.name}"}


@router.get("/campaign/{campaign_id}", response_model=list[OutreachOut])
def get_outreach_drafts(campaign_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    leads = db.query(Lead).filter(Lead.campaign_id == campaign_id).all()
    lead_ids = [l.id for l in leads]
    messages = db.query(OutreachMessage).filter(OutreachMessage.lead_id.in_(lead_ids)).all()
    return [OutreachOut(
        id=str(m.id), lead_id=str(m.lead_id), channel=m.channel,
        subject=m.subject, draft_text=m.draft_text, status=m.status, created_at=m.created_at,
    ) for m in messages]


@router.patch("/{message_id}/status", response_model=OutreachOut)
def update_status(message_id: str, payload: OutreachApprove, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    msg = db.query(OutreachMessage).filter(OutreachMessage.id == message_id).first()
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found")
    msg.status = payload.status
    db.commit()
    db.refresh(msg)
    return OutreachOut(
        id=str(msg.id), lead_id=str(msg.lead_id), channel=msg.channel,
        subject=msg.subject, draft_text=msg.draft_text, status=msg.status, created_at=msg.created_at,
    )
