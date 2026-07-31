from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.ticket import Ticket, StatusEnum


def get_dashboard_summary(db: Session, current_user_id: int, current_user_role: str) -> dict:
    query = db.query(Ticket).filter(Ticket.is_deleted == False)

    if current_user_role == "USER":
        query = query.filter(Ticket.reporter_id == current_user_id)
    elif current_user_role == "STAFF_IT":
        query = query.filter(Ticket.pic_id == current_user_id)

    total_tickets = query.count()

    status_counts = (
        query.with_entities(Ticket.status, func.count(Ticket.id))
        .group_by(Ticket.status)
        .all()
    )
    status_dict = {status.value: count for status, count in status_counts}

    priority_counts = (
        query.with_entities(Ticket.priority, func.count(Ticket.id))
        .group_by(Ticket.priority)
        .all()
    )

    return {
        "total_tickets": total_tickets,
        "open_count": status_dict.get(StatusEnum.OPEN.value, 0),
        "assigned_count": status_dict.get(StatusEnum.ASSIGNED.value, 0),
        "in_progress_count": status_dict.get(StatusEnum.IN_PROGRESS.value, 0),
        "qa_count": status_dict.get(StatusEnum.QA.value, 0),
        "done_count": status_dict.get(StatusEnum.DONE.value, 0),
        "by_status": [
            {"status": status.value, "count": count} for status, count in status_counts
        ],
        "by_priority": [
            {"priority": priority.value, "count": count} for priority, count in priority_counts
        ],
    }