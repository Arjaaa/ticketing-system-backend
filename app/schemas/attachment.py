from datetime import datetime
from pydantic import BaseModel


class AttachmentResponse(BaseModel):
    id: int
    ticket_id: int
    filename: str
    content_type: str | None
    uploaded_by: int
    timestamp: datetime

    class Config:
        from_attributes = True