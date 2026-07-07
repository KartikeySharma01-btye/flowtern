from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.lead import Lead, LeadCategory
from app.models.campaign import Campaign
from app.models.user import User
from app.schemas.lead import LeadOut

router = APIRouter(prefix="/leads", tags=["leads"])


@router.get("/campaign/{campaign_id}", response_model=list[LeadOut])
def get_leads(
    campaign_id: str,
    category: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id, Campaign.user_id == current_user.id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    query = db.query(Lead).filter(Lead.campaign_id == campaign_id)
    if category:
        query = query.filter(Lead.category == category)

    leads = query.order_by(Lead.score.desc().nullslast()).all()
    return [LeadOut(
        id=str(l.id), campaign_id=str(l.campaign_id), name=l.name,
        address=l.address, phone=l.phone, website=l.website,
        has_website=l.has_website, rating=l.rating, review_count=l.review_count,
        email=l.email, score=l.score, category=l.category,
        pipeline_stage=l.pipeline_stage, created_at=l.created_at,
    ) for l in leads]
