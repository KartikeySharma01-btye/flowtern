from sqlalchemy.orm import Session
from app.models.lead import Lead, PipelineStage
from app.models.crm_activity import CRMActivity, ActivityType
from app.integrations.groq_client import call_groq
from app.utils.prompt_templates import reply_classify_prompt
from app.utils.agent_logger import log_agent_run


CLASSIFICATION_TO_STAGE = {
    "interested": PipelineStage.REPLIED,
    "meeting_requested": PipelineStage.MEETING_SCHEDULED,
    "follow_up_required": PipelineStage.REPLIED,
    "not_interested": PipelineStage.LOST,
    "spam": None,
}


def run(db: Session, lead: Lead, reply_text: str) -> str:
    """Classify a reply and update CRM stage."""
    with log_agent_run(
        db, "reply_agent", lead.campaign_id,
        f"Classifying reply for {lead.name}"
    ) as log:
        prompt = reply_classify_prompt(reply_text)
        classification, tokens = call_groq(prompt, max_tokens=20)
        classification = classification.strip().lower().split()[0]  # take first word only

        new_stage = CLASSIFICATION_TO_STAGE.get(classification)
        if new_stage:
            lead.pipeline_stage = new_stage
            db.commit()

        activity = CRMActivity(
            lead_id=lead.id,
            activity_type=ActivityType.REPLY_CLASSIFIED,
            notes=f"Classified as: {classification}. Reply: {reply_text[:200]}",
        )
        db.add(activity)
        db.commit()

        log["output"] = classification
        log["tokens"] = tokens
        return classification
