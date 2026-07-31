from sqlalchemy.orm import Session

from app.models.activity_log import ActivityLog
from app.models.notification import Notification


def log_activity(db: Session, user_id: int, action: str, description: str | None = None):
    log = ActivityLog(user_id=user_id, action=action, description=description)
    db.add(log)
    db.commit()


def create_notification(db: Session, user_id: int, message: str):
    notif = Notification(user_id=user_id, message=message)
    db.add(notif)
    db.commit()