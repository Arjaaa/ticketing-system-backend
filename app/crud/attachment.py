from sqlalchemy.orm import Session

from app.models.attachment import Attachment


def create_attachment(
    db: Session,
    ticket_id: int,
    filename: str,
    filepath: str,
    content_type: str | None,
    uploaded_by: int,
) -> Attachment:
    db_attachment = Attachment(
        ticket_id=ticket_id,
        filename=filename,
        filepath=filepath,
        content_type=content_type,
        uploaded_by=uploaded_by,
    )
    db.add(db_attachment)
    db.commit()
    db.refresh(db_attachment)
    return db_attachment


def get_attachment_by_id(db: Session, attachment_id: int) -> Attachment | None:
    return db.query(Attachment).filter(Attachment.id == attachment_id).first()


def get_attachments_by_ticket(db: Session, ticket_id: int, skip: int = 0, limit: int = 20):
    return db.query(Attachment).filter(Attachment.ticket_id == ticket_id).offset(skip).limit(limit).all()