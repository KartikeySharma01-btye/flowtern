from datetime import datetime
from pydantic import BaseModel
from app.models.lead import LeadCategory, PipelineStage


class LeadOut(BaseModel):
    id: str
    campaign_id: str
    name: str
    address: str | None = None
    phone: str | None = None
    website: str | None = None
    has_website: bool
    rating: float | None = None
    review_count: int | None = None
    email: str | None = None
    score: int | None = None
    category: LeadCategory
    pipeline_stage: PipelineStage
    created_at: datetime
    model_config = {"from_attributes": True}
