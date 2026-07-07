from datetime import datetime
from pydantic import BaseModel


class AuditOut(BaseModel):
    id: str
    lead_id: str
    speed_score: int | None = None
    mobile_friendly: bool | None = None
    has_ssl: bool | None = None
    has_contact_form: bool | None = None
    has_booking_system: bool | None = None
    has_whatsapp_button: bool | None = None
    broken_links_count: int | None = None
    summary: str | None = None
    created_at: datetime
    model_config = {"from_attributes": True}
