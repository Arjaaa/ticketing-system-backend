from datetime import datetime
from pydantic import BaseModel


class ActivityLogResponse(BaseModel):
    id: int
    user_id: int
    action: str
    description: str | None
    timestamp: datetime

    class Config:
        from_attributes = True


class NotificationResponse(BaseModel):
    id: int
    user_id: int
    message: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True