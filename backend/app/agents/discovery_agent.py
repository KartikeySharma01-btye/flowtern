from sqlalchemy.orm import Session
from app.models.lead import Lead
from app.models.campaign import Campaign, CampaignStatus
from app.utils.agent_logger import log_agent_run
from app.core.config import settings


def run(db: Session, campaign: Campaign) -> list[Lead]:
    with log_agent_run(
        db, "discovery_agent", campaign.id,
        f"{campaign.niche} in {campaign.location}"
    ) as log:

        niche = campaign.niche.strip()
        location = campaign.location.strip()

        if settings.GOOGLE_PLACES_API_KEY:
            from app.integrations.google_places import search_businesses
            businesses = search_businesses(
                niche=niche,
                location=location,
                radius_meters=campaign.radius_km * 1000,
                max_results=campaign.target_lead_count,
            )
        else:
            print("[Discovery] Using OpenStreetMap (free)")
            from app.integrations.openstreetmap_client import search_businesses
            businesses = search_businesses(
                niche=niche,
                location=location,
                limit=campaign.target_lead_count,
            )

        print(f"[Discovery] Found {len(businesses)} businesses from API")

        leads = []
        for biz in businesses:
            print(f"[Discovery] Saving: {biz['name']}")
            lead = Lead(
                campaign_id=campaign.id,
                name=biz["name"],
                address=biz.get("address"),
                phone=biz.get("phone"),
                website=biz.get("website"),
                google_place_id=biz.get("google_place_id"),
                rating=biz.get("rating"),
                review_count=biz.get("review_count"),
                has_website=biz.get("has_website", False),
            )
            db.add(lead)
            leads.append(lead)

        db.commit()
        print(f"[Discovery] Committed {len(leads)} leads to DB")
        campaign.status = CampaignStatus.COMPLETED
        db.commit()

        log["output"] = f"Discovered {len(leads)} leads"
        return leads