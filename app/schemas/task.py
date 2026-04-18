from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.task import TaskState


# 🔹 Create Task (initial)
class TaskCreate(BaseModel):
    title: str
    description: Optional[str]
    deadline: Optional[datetime]
    manager_id: int


# 🔹 Assign team later
class TaskAssign(BaseModel):
    team_id: int
    leader_id: int


# 🔹 Update state
class TaskStateUpdate(BaseModel):
    new_state: TaskState


# 🔹 Response
class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    manager_id: int
    created_by: int
    team_id: Optional[int]
    leader_id: Optional[int]
    state: TaskState
    deadline: Optional[datetime]
    is_overdue: bool
    is_archived: bool

    class Config:
        from_attributes = True
