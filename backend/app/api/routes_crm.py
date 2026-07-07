from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.lead import Lead, PipelineStage
from app.models.crm_activity import CRMActivity, ActivityType
from app.models.user import User
from app.agents import reply_agent

router = APIRouter(prefix="/crm", tags=["crm"])


class StageUpdate(BaseModel):
    stage: PipelineStage


class ReplyInput(BaseModel):
    reply_text: str


class NoteInput(BaseModel):
    note: str


@router.patch("/lead/{lead_id}/stage")
def update_stage(
    lead_id: str,
    payload: StageUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    old_stage = lead.pipeline_stage
    lead.pipeline_stage = payload.stage
    activity = CRMActivity(
        lead_id=lead.id,
        activity_type=ActivityType.STAGE_CHANGE,
        notes=f"{old_stage} → {payload.stage}",
    )
    db.add(activity)
    db.commit()
    return {"lead_id": lead_id, "stage": payload.stage}


@router.post("/lead/{lead_id}/reply")
def process_reply(
    lead_id: str,
    payload: ReplyInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    classification = reply_agent.run(db, lead, payload.reply_text)
    return {"classification": classification, "new_stage": lead.pipeline_stage}


@router.post("/lead/{lead_id}/note")
def add_note(
    lead_id: str,
    payload: NoteInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    activity = CRMActivity(
        lead_id=lead.id,
        activity_type=ActivityType.NOTE,
        notes=payload.note,
    )
    db.add(activity)
    db.commit()
    return {"message": "Note added"}


@router.get("/lead/{lead_id}/history")
def get_history(
    lead_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    activities = (
        db.query(CRMActivity)
        .filter(CRMActivity.lead_id == lead_id)
        .order_by(CRMActivity.created_at.desc())
        .all()
    )
    return [
        {
            "id": str(a.id),
            "type": a.activity_type,
            "notes": a.notes,
            "created_at": a.created_at,
        }
        for a in activities
    ]
