from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_, select, and_
from app.database import getdb
from app.models import TeamMember, Task, User
from app.schemas.task import TaskCreate, TaskResponse, TaskAssign
from app.auth.dependencies import get_current_user
from app.services.notification_service import create_notification
from app.utils.transition_rules import can_transition

router = APIRouter()


@router.post("/tasks", response_model=TaskResponse)
def create_task(
    task_data: TaskCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(getdb),
):
    if current_user.role.value not in ["Admin", "Manager"]:
        raise HTTPException(status_code=403, detail="Not allowed")

    existing_task = db.query(Task).filter(Task.title == task_data.title).first()

    if existing_task:
        raise HTTPException(403, "Task already exists")

    if current_user.role.value == "Manager":
        if task_data.manager_id != current_user.id:
            raise HTTPException(
                status_code=403, detail="Managers can only assign tasks to themselves"
            )

    manager = db.query(User).filter(User.id == task_data.manager_id).first()

    if not manager:
        raise HTTPException(status_code=404, detail="Manager not found")

    if manager.role.value != "Manager":
        raise HTTPException(status_code=400, detail="Assigned user is not a Manager")

    new_task = Task(
        title=task_data.title,
        description=task_data.description,
        deadline=task_data.deadline,
        manager_id=task_data.manager_id,
        created_by=current_user.id,
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


@router.put("/tasks/{task_id}/assign")
def assign_task(
    task_id: int,
    data: TaskAssign,
    db: Session = Depends(getdb),
    current_user=Depends(get_current_user),
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(404, "Task not found")

    if current_user.role.value not in ["Admin", "Manager"]:
        raise HTTPException(403, "Not allowed")

    # Validate leader belongs to team
    member = (
        db.query(TeamMember)
        .filter(
            TeamMember.user_id == data.leader_id, TeamMember.team_id == data.team_id
        )
        .first()
    )

    if not member:
        raise HTTPException(400, "Leader not in team")

    task.team_id = data.team_id
    task.leader_id = data.leader_id
    task.state = "Assigned"

    team_members = (
        db.query(TeamMember.user_id).filter(TeamMember.team_id == task.team_id).all()
    )

    user_ids = [tm.user_id for tm in team_members]

    create_notification(
        db, user_ids, message=f"New task assigned: {task.title}", task_id=task.id
    )

    db.commit()
    return {"message": "Task assigned"}


@router.get("/tasks")
def get_tasks(current_user=Depends(get_current_user), db: Session = Depends(getdb)):

    user = current_user
    query = db.query(Task)

    # Admin → all
    if user.role.value == "Admin":
        return query.all()

    # Manager → manage + belong
    elif user.role.value == "Manager":
        subquery = select(TeamMember.team_id).where(TeamMember.user_id == user.id)

        return query.filter(
            or_(
                Task.manager_id == user.id,
                Task.leader_id == user.id,
                Task.team_id.in_(subquery),
            )
        ).all()

    # Member → assigned OR leader
    else:
        subquery = select(TeamMember.team_id).where(TeamMember.user_id == user.id)

        return query.filter(
            and_(
                Task.team_id != None,
                or_(Task.leader_id == user.id, Task.id.in_(subquery)),
            )
        ).all()


@router.put("/tasks/{task_id}/state")
def update_task_state(
    task_id: int,
    new_state: str,
    current_user=Depends(get_current_user),
    db: Session = Depends(getdb),
):

    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(404, "Task not found")

    # 🔥 MAIN CHECK
    if not can_transition(current_user, task, new_state):
        raise HTTPException(403, "Invalid or unauthorized transition")

    # ✅ Update
    task.state = new_state
    db.commit()

    return {"message": "State updated"}


@router.put("/tasks/{task_id}")
def update_task(
    task_id: int,
    task_data: TaskCreate,
    db: Session = Depends(getdb),
    current_user=Depends(get_current_user),
):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(404, "Task not found")

    if current_user.role.value not in ["Admin", "Manager"]:
        raise HTTPException(403, "Not allowed")

    task.title = task_data.title
    task.description = task_data.description
    task.deadline = task_data.deadline
    task.manager_id = task_data.manager_id

    db.commit()
    return {"message": "Task updated"}
