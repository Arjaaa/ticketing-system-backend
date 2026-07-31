from datetime import datetime

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.models.ticket import Ticket
from app.schemas.ticket import TicketCreate, TicketUpdate
from app.models.user import User


def generate_ticket_number(db: Session) -> str:
    year = datetime.utcnow().year
    count = db.query(func.count(Ticket.id)).filter(
        Ticket.ticket_number.like(f"TCK-{year}-%")
    ).scalar()
    next_number = count + 1
    return f"TCK-{year}-{next_number:03d}"


def create_ticket(db: Session, ticket: TicketCreate, reporter_id: int) -> Ticket:
    ticket_number = generate_ticket_number(db)
    db_ticket = Ticket(
        ticket_number=ticket_number,
        type=ticket.type,
        title=ticket.title,
        description=ticket.description,
        priority=ticket.priority,
        module=ticket.module,
        reporter_id=reporter_id,
    )
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    return db_ticket


def get_ticket_by_id(db: Session, ticket_id: int) -> Ticket | None:
    return db.query(Ticket).filter(
        Ticket.id == ticket_id, Ticket.is_deleted == False
    ).first()


def get_tickets(
    db: Session,
    current_user_id: int,
    current_user_role: str,
    skip: int = 0,
    limit: int = 10,
    search: str | None = None,
    status: str | None = None,
    priority: str | None = None,
    type: str | None = None,
    pic_id: int | None = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
):
    query = db.query(Ticket).filter(Ticket.is_deleted == False)

    if current_user_role == "USER":
        query = query.filter(Ticket.reporter_id == current_user_id)
    elif current_user_role == "STAFF_IT":
        query = query.filter(Ticket.pic_id == current_user_id)

    if search:
        search_pattern = f"%{search}%"
        query = query.join(User, Ticket.reporter_id == User.id).filter(
            or_(
                Ticket.ticket_number.ilike(search_pattern),
                Ticket.title.ilike(search_pattern),
                User.name.ilike(search_pattern),
            )
        )

    if status:
        query = query.filter(Ticket.status == status)
    if priority:
        query = query.filter(Ticket.priority == priority)
    if type:
        query = query.filter(Ticket.type == type)
    if pic_id:
        query = query.filter(Ticket.pic_id == pic_id)

    sort_column_map = {
        "created_at": Ticket.created_at,
        "updated_at": Ticket.updated_at,
        "priority": Ticket.priority,
        "status": Ticket.status,
    }
    sort_column = sort_column_map.get(sort_by, Ticket.created_at)
    if sort_order == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    return query.offset(skip).limit(limit).all()


def update_ticket(db: Session, db_ticket: Ticket, ticket_update: TicketUpdate) -> Ticket:
    update_data = ticket_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_ticket, field, value)
    db.commit()
    db.refresh(db_ticket)
    return db_ticket