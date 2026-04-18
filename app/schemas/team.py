from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


# 🔹 Base (shared fields)
class TeamBase(BaseModel):
    name: str
    description: Optional[str] = None


# 🔹 Create
class TeamCreate(TeamBase):
    manager_id: int


# 🔹 Response (full output)
class TeamResponse(TeamBase):
    id: int
    manager_id: int
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# 🔹 Optional: Detailed response (for future use)
class TeamDetailResponse(TeamResponse):
    member_count: int = 0
    task_count: int = 0
