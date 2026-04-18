from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import getdb
from app.models import Notification
from app.auth.dependencies import get_current_user

router = APIRouter()


@router.get("/notifications")
def get_notifications(
    current_user=Depends(get_current_user),
    db: Session = Depends(getdb),
):
    return (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
        .all()
    )


@router.patch("/notifications/{notification_id}/read")
def mark_as_read(
    notification_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(getdb),
):
    notification = (
        db.query(Notification).filter(Notification.id == notification_id).first()
    )

    if not notification:
        raise HTTPException(status_code=404, detail="Notification Not Found")

    if notification.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not Allowed")

    notification.is_read = True

    db.commit()
    db.refresh(notification)

    return {"message": "Notification marked as read"}


@router.get("/notifications/unread-count")
def get_unread_count(
    current_user=Depends(get_current_user), db: Session = Depends(getdb)
):
    count = (
        db.query(func.count(Notification.id))
        .filter(Notification.user_id == current_user.id, Notification.is_read == False)
        .scalar()
    )

    return {"unread_count": count}


@router.put("/notifications/mark-all-read")
def mark_all_read(current_user=Depends(get_current_user), db: Session = Depends(getdb)):
    db.query(Notification).filter(
        Notification.user_id == current_user.id, Notification.is_read == False
    ).update({"is_read": True})

    db.commit()
    return {"message": "All notifications marked as read"}
