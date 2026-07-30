from datetime import datetime
from pydantic import BaseModel
from app.models.ticket import StatusEnum

from app.models.ticket import TicketTypeEnum, PriorityEnum, StatusEnum


class TicketCreate(BaseModel):
    type: TicketTypeEnum
    title: str
    description: str | None = None
    priority: PriorityEnum = PriorityEnum.MEDIUM
    module: str | None = None


class TicketUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    priority: PriorityEnum | None = None
    module: str | None = None


class TicketResponse(BaseModel):
    id: int
    ticket_number: str
    type: TicketTypeEnum
    title: str
    description: str | None
    priority: PriorityEnum
    status: StatusEnum
    module: str | None
    reporter_id: int
    pic_id: int | None
    is_deleted: bool
    created_at: datetime
    updated_at: datetime | None

    class Config:
        from_attributes = True

class TicketStatusUpdate(BaseModel):
    status: StatusEnum

class TicketAssign(BaseModel):
    pic_id: int


class TicketPriorityChange(BaseModel):
    priority: PriorityEnum