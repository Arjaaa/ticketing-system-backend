from sqlalchemy.orm import Session

from app.models.comment import Comment
from app.schemas.comment import CommentCreate


def create_comment(db: Session, ticket_id: int, comment: CommentCreate, author_id: int) -> Comment:
    db_comment = Comment(
        ticket_id=ticket_id,
        author_id=author_id,
        content=comment.content,
    )
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment


def get_comment_by_id(db: Session, comment_id: int) -> Comment | None:
    return db.query(Comment).filter(
        Comment.id == comment_id, Comment.is_deleted == False
    ).first()


def get_comments_by_ticket(db: Session, ticket_id: int, skip: int = 0, limit: int = 20):
    return db.query(Comment).filter(
        Comment.ticket_id == ticket_id, Comment.is_deleted == False
    ).offset(skip).limit(limit).all()


def update_comment(db: Session, db_comment: Comment, new_content: str) -> Comment:
    db_comment.content = new_content
    db.commit()
    db.refresh(db_comment)
    return db_comment


def soft_delete_comment(db: Session, db_comment: Comment) -> Comment:
    db_comment.is_deleted = True
    db.commit()
    db.refresh(db_comment)
    return db_comment