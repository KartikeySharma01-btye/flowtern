from datetime import datetime
from pydantic import BaseModel, Field
from app.models.campaign import CampaignStatus


class CampaignCreate(BaseModel):
    niche: str = Field(..., examples=["dental clinics"])
    location: str = Field(..., examples=["Noida, India"])
    radius_km: int = Field(default=20, ge=1, le=200)
    target_lead_count: int = Field(default=100, ge=1, le=2000)


class CampaignOut(BaseModel):
    id: str
    niche: str
    location: str
    radius_km: int
    target_lead_count: int
    status: CampaignStatus
    created_at: datetime
    model_config = {"from_attributes": True}
