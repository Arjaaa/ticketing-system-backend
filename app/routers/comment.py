from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentUpdate, CommentResponse
from app.crud.comment import (
    create_comment,
    get_comment_by_id,
    get_comments_by_ticket,
    update_comment,
    soft_delete_comment,
)
from app.crud.ticket import get_ticket_by_id
from app.services.activity_service import log_activity

router = APIRouter(tags=["comments"])


@router.post("/tickets/{ticket_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def add_comment(
    ticket_id: int,
    comment: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = get_ticket_by_id(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket tidak ditemukan")

    return create_comment(db, ticket_id, comment, author_id=current_user.id)


@router.get("/tickets/{ticket_id}/comments", response_model=list[CommentResponse])
def list_comments(
    ticket_id: int,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = get_ticket_by_id(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket tidak ditemukan")

    return get_comments_by_ticket(db, ticket_id, skip=skip, limit=limit)


@router.patch("/comments/{comment_id}", response_model=CommentResponse)
def edit_comment(
    comment_id: int,
    comment_update: CommentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    comment = get_comment_by_id(db, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Komentar tidak ditemukan")

    if comment.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Kamu hanya bisa mengedit komentar sendiri")

    return update_comment(db, comment, comment_update.content)


@router.delete("/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    comment = get_comment_by_id(db, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Komentar tidak ditemukan")

    if comment.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Kamu hanya bisa menghapus komentar sendiri")

    soft_delete_comment(db, comment)
    log_activity(
        db, user_id=current_user.id, action="DELETE_COMMENT",
        description=f"Menghapus komentar id {comment_id}"
    )
    return None