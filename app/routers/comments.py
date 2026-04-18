from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_, select

from app.database import getdb
from app.models import Comment, Task, TeamMember, Team
from app.schemas.comment import CommentCreate, CommentResponse
from app.auth.dependencies import get_current_user
from app.services.notification_service import create_notification

router = APIRouter()


@router.post("/tasks/{task_id}/comments", response_model=CommentResponse)
def add_comment(
    task_id: int,
    data: CommentCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(getdb),
):
    user_id = current_user.id
    role = current_user.role.value

    # 🔹 Get task
    task = db.query(Task).filter(Task.id == task_id).first()  # ✅ FIXED
    if not task:
        raise HTTPException(status_code=404, detail="Task Not Found")

    # 🔐 Permission check

    # Admin → allowed
    if role == "Admin":
        pass

    # Manager → must belong to team or manager of that task
    elif role == "Manager":
        subquery = select(TeamMember.team_id).where(
            TeamMember.user_id == user_id, TeamMember.team_id == task.team_id
        )

        team_member = (
            db.query(Team)
            .filter(or_(Team.manager_id == user_id, Team.id.in_(subquery)))
            .first()
        )

        if not team_member:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Not Your Team"
            )

    # Member → must be leader OR assigned
    else:
        member = (
            db.query(TeamMember)
            .filter(
                TeamMember.user_id == user_id,
                TeamMember.team_id == task.team_id,  # ✅ FIXED
            )
            .first()
        )

        if not member and task.leader_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Not Allowed To Comment"
            )

    # 🔹 Create comment
    new_comment = Comment(task_id=task_id, user_id=user_id, message=data.message)

    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)

    # Notifications (after commit)
    user_ids = [
        uid
        for (uid,) in db.query(TeamMember.user_id)
        .filter(TeamMember.team_id == task.team_id)
        .all()
        if uid != user_id
    ]

    create_notification(
        db, user_ids, message=f"New comment on task: {task.title}", task_id=task.id
    )

    return new_comment
