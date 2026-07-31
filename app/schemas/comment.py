from datetime import datetime
from pydantic import BaseModel


class CommentCreate(BaseModel):
    content: str


class CommentUpdate(BaseModel):
    content: str


class CommentResponse(BaseModel):
    id: int
    ticket_id: int
    author_id: int
    content: str
    is_deleted: bool
    created_at: datetime
    updated_at: datetime | None

    class Config:
        from_attributes = True