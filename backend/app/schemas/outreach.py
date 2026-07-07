from datetime import datetime
from pydantic import BaseModel
from app.models.outreach_message import OutreachChannel, OutreachStatus


class OutreachOut(BaseModel):
    id: str
    lead_id: str
    channel: OutreachChannel
    subject: str | None = None
    draft_text: str
    status: OutreachStatus
    created_at: datetime
    model_config = {"from_attributes": True}


class OutreachApprove(BaseModel):
    status: OutreachStatus
