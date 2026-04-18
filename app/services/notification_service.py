from app.models import Notification


def create_notification(db, user_ids: list[int], message: str, task_id=None):
    notifications = [
        Notification(user_id=user_id, message=message, task_id=task_id)
        for user_id in user_ids
    ]

    db.add_all(notifications)
    db.commit()
