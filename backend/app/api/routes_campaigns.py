from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db, SessionLocal
from app.core.deps import get_current_user
from app.models.campaign import Campaign
from app.models.user import User
from app.schemas.campaign import CampaignCreate, CampaignOut
import threading

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


def run_pipeline_in_thread(campaign_id: str):
    """Run pipeline in a thread with its own DB session."""
    db = SessionLocal()
    try:
        from app.agents.orchestrator import run_pipeline
        run_pipeline(campaign_id, db)
    except Exception as e:
        print(f"[Pipeline Error] {e}")
    finally:
        db.close()


@router.post("/", response_model=CampaignOut, status_code=201)
def create_campaign(
    payload: CampaignCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    campaign = Campaign(
        user_id=current_user.id,
        niche=payload.niche,
        location=payload.location,
        radius_km=payload.radius_km,
        target_lead_count=payload.target_lead_count,
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)

    # Run in background thread with its own DB session
    t = threading.Thread(target=run_pipeline_in_thread, args=(str(campaign.id),))
    t.daemon = True
    t.start()

    return CampaignOut(
        id=str(campaign.id), niche=campaign.niche, location=campaign.location,
        radius_km=campaign.radius_km, target_lead_count=campaign.target_lead_count,
        status=campaign.status, created_at=campaign.created_at,
    )


@router.get("/", response_model=list[CampaignOut])
def list_campaigns(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    campaigns = db.query(Campaign).filter(Campaign.user_id == current_user.id).all()
    return [CampaignOut(
        id=str(c.id), niche=c.niche, location=c.location,
        radius_km=c.radius_km, target_lead_count=c.target_lead_count,
        status=c.status, created_at=c.created_at,
    ) for c in campaigns]


@router.get("/{campaign_id}", response_model=CampaignOut)
def get_campaign(campaign_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id, Campaign.user_id == current_user.id
    ).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return CampaignOut(
        id=str(campaign.id), niche=campaign.niche, location=campaign.location,
        radius_km=campaign.radius_km, target_lead_count=campaign.target_lead_count,
        status=campaign.status, created_at=campaign.created_at,
    )