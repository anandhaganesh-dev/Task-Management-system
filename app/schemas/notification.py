from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


# 🔹 Base
class NotificationBase(BaseModel):
    message: str


# 🔹 Create (optional use)
class NotificationCreate(NotificationBase):
    user_id: int
    task_id: Optional[int] = None  # if linked to task


# 🔹 Response
class NotificationResponse(NotificationBase):
    id: int
    user_id: int
    task_id: Optional[int] = None
    is_read: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
