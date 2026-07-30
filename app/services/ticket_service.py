from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.ticket import Ticket, StatusEnum
from app.models.ticket_history import TicketHistory

VALID_TRANSITIONS = {
    StatusEnum.OPEN: [StatusEnum.ASSIGNED],
    StatusEnum.ASSIGNED: [StatusEnum.IN_PROGRESS],
    StatusEnum.IN_PROGRESS: [StatusEnum.QA],
    StatusEnum.QA: [StatusEnum.DONE],
    StatusEnum.DONE: [],
}


def validate_status_transition(current_status: StatusEnum, new_status: StatusEnum) -> None:
    allowed_next = VALID_TRANSITIONS.get(current_status, [])
    if new_status not in allowed_next:
        raise HTTPException(
            status_code=400,
            detail=f"Transisi status tidak valid: {current_status.value} -> {new_status.value}",
        )


def record_history(
    db: Session,
    ticket_id: int,
    field_changed: str,
    old_value: str | None,
    new_value: str | None,
    changed_by: int,
) -> TicketHistory:
    history = TicketHistory(
        ticket_id=ticket_id,
        field_changed=field_changed,
        old_value=old_value,
        new_value=new_value,
        changed_by=changed_by,
    )
    db.add(history)
    db.commit()
    db.refresh(history)
    return history


def change_ticket_status(
    db: Session, ticket: Ticket, new_status: StatusEnum, changed_by: int
) -> Ticket:
    if ticket.status == StatusEnum.DONE:
        raise HTTPException(status_code=400, detail="Ticket berstatus DONE tidak dapat diubah lagi")

    validate_status_transition(ticket.status, new_status)

    old_status = ticket.status
    ticket.status = new_status
    db.commit()
    db.refresh(ticket)

    record_history(
        db,
        ticket_id=ticket.id,
        field_changed="status",
        old_value=old_status.value,
        new_value=new_status.value,
        changed_by=changed_by,
    )

    return ticket

def assign_ticket(db: Session, ticket: Ticket, pic_id: int, changed_by: int) -> Ticket:
    if ticket.status == StatusEnum.DONE:
        raise HTTPException(status_code=400, detail="Ticket berstatus DONE tidak dapat diubah lagi")

    old_pic_id = ticket.pic_id
    ticket.pic_id = pic_id

    if ticket.status == StatusEnum.OPEN:
        ticket.status = StatusEnum.ASSIGNED

    db.commit()
    db.refresh(ticket)

    record_history(
        db,
        ticket_id=ticket.id,
        field_changed="pic_id",
        old_value=str(old_pic_id) if old_pic_id else None,
        new_value=str(pic_id),
        changed_by=changed_by,
    )

    return ticket


def change_priority(
    db: Session, ticket: Ticket, new_priority, changed_by: int
) -> Ticket:
    if ticket.status == StatusEnum.DONE:
        raise HTTPException(status_code=400, detail="Ticket berstatus DONE tidak dapat diubah lagi")

    old_priority = ticket.priority
    ticket.priority = new_priority
    db.commit()
    db.refresh(ticket)

    record_history(
        db,
        ticket_id=ticket.id,
        field_changed="priority",
        old_value=old_priority.value,
        new_value=new_priority.value,
        changed_by=changed_by,
    )

    return ticket