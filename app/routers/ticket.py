from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.services.activity_service import log_activity, create_notification
from app.models.user import User, RoleEnum
from app.schemas.ticket import (
    TicketCreate,
    TicketUpdate,
    TicketResponse,
    TicketStatusUpdate,
    TicketAssign,
    TicketPriorityChange,
)
from app.services.ticket_service import change_ticket_status, assign_ticket, change_priority
from app.crud.ticket import create_ticket, get_ticket_by_id, get_tickets, update_ticket

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
def create_new_ticket(
    ticket: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([RoleEnum.USER])),
):
    new_ticket = create_ticket(db, ticket, reporter_id=current_user.id)
    log_activity(
        db, user_id=current_user.id, action="CREATE_TICKET",
        description=f"Membuat ticket {new_ticket.ticket_number}"
    )

    pm_users = db.query(User).filter(User.role == RoleEnum.PM_IT).all()
    for pm in pm_users:
        create_notification(
            db, user_id=pm.id,
            message=f"Ticket baru {new_ticket.ticket_number} telah dibuat oleh {current_user.name}"
        )

    return new_ticket


@router.get("", response_model=list[TicketResponse])
def read_tickets(
    skip: int = 0,
    limit: int = 10,
    search: str | None = None,
    status: str | None = None,
    priority: str | None = None,
    type: str | None = None,
    pic_id: int | None = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_tickets(
        db,
        current_user_id=current_user.id,
        current_user_role=current_user.role.value,
        skip=skip,
        limit=limit,
        search=search,
        status=status,
        priority=priority,
        type=type,
        pic_id=pic_id,
        sort_by=sort_by,
        sort_order=sort_order,
    )


@router.get("/{ticket_id}", response_model=TicketResponse)
def read_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = get_ticket_by_id(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket tidak ditemukan")

    if current_user.role.value == "USER" and ticket.reporter_id != current_user.id:
        raise HTTPException(status_code=403, detail="Kamu tidak punya akses ke ticket ini")
    if current_user.role.value == "STAFF_IT" and ticket.pic_id != current_user.id:
        raise HTTPException(status_code=403, detail="Kamu tidak punya akses ke ticket ini")

    return ticket


@router.patch("/{ticket_id}", response_model=TicketResponse)
def edit_ticket(
    ticket_id: int,
    ticket_update: TicketUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = get_ticket_by_id(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket tidak ditemukan")

    if current_user.role.value == "USER" and ticket.reporter_id != current_user.id:
        raise HTTPException(status_code=403, detail="Kamu hanya bisa mengedit ticket milik sendiri")

    if ticket.status.value == "DONE":
        raise HTTPException(status_code=400, detail="Ticket berstatus DONE tidak dapat diedit")

    return update_ticket(db, ticket, ticket_update)

@router.patch("/{ticket_id}/status", response_model=TicketResponse)
def update_ticket_status(
    ticket_id: int,
    status_update: TicketStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([RoleEnum.PM_IT, RoleEnum.STAFF_IT])),
):
    ticket = get_ticket_by_id(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket tidak ditemukan")

    updated_ticket = change_ticket_status(
        db, ticket, status_update.status, changed_by=current_user.id
    )

    log_activity(
        db, user_id=current_user.id, action="CHANGE_STATUS",
        description=f"Mengubah status {ticket.ticket_number} menjadi {status_update.status.value}"
    )
    create_notification(
        db, user_id=ticket.reporter_id,
        message=f"Status ticket {ticket.ticket_number} berubah menjadi {status_update.status.value}"
    )

    return updated_ticket

@router.patch("/{ticket_id}/assign", response_model=TicketResponse)
def assign_ticket_pic(
    ticket_id: int,
    assign_data: TicketAssign,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([RoleEnum.PM_IT])),
):
    ticket = get_ticket_by_id(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket tidak ditemukan")

    updated_ticket = assign_ticket(db, ticket, assign_data.pic_id, changed_by=current_user.id)

    log_activity(
        db, user_id=current_user.id, action="ASSIGN_TICKET",
        description=f"Meng-assign ticket {ticket.ticket_number} ke user {assign_data.pic_id}"
    )
    create_notification(
        db, user_id=assign_data.pic_id,
        message=f"Kamu ditugaskan menangani ticket {ticket.ticket_number}"
    )

    return updated_ticket


@router.patch("/{ticket_id}/priority", response_model=TicketResponse)
def update_ticket_priority(
    ticket_id: int,
    priority_data: TicketPriorityChange,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([RoleEnum.PM_IT])),
):
    ticket = get_ticket_by_id(db, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket tidak ditemukan")

    return change_priority(db, ticket, priority_data.priority, changed_by=current_user.id)