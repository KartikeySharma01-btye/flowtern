"""
Full pipeline orchestrator — runs all agents in sequence for a campaign.
Call run_pipeline(campaign_id, db) to process all leads end-to-end.
"""
from sqlalchemy.orm import Session
from app.models.campaign import Campaign, CampaignStatus
from app.agents import discovery_agent, enrichment_agent, audit_agent, scoring_agent, outreach_agent


def run_pipeline(campaign_id: str, db: Session):
    """Run the full agent pipeline for a campaign."""
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise ValueError(f"Campaign {campaign_id} not found")

    print(f"[Orchestrator] Starting pipeline for: {campaign.niche} in {campaign.location}")

    # Stage 1: Discovery
    print("[Orchestrator] Running Discovery Agent...")
    leads = discovery_agent.run(db, campaign)
    print(f"[Orchestrator] Found {len(leads)} leads")

    for lead in leads:
        print(f"[Orchestrator] Processing: {lead.name}")

        # Stage 2: Enrichment
        enrichment_agent.run(db, lead)

        # Stage 3: Audit
        audit = audit_agent.run(db, lead) if lead.has_website else None

        # Stage 4: Scoring
        scoring_agent.run(db, lead, audit)

        # Stage 5: Outreach (only for High + Medium priority)
        if lead.score and lead.score >= 40:
            outreach_agent.run(db, lead, audit, campaign.niche)

    campaign.status = CampaignStatus.COMPLETED
    db.commit()
    print(f"[Orchestrator] Pipeline complete. {len(leads)} leads processed.")
    return leads
