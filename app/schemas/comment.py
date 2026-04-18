from pydantic import BaseModel, ConfigDict
from datetime import datetime


# 🔹 Create comment
class CommentCreate(BaseModel):
    message: str


# 🔹 Response
class CommentResponse(BaseModel):
    id: int
    task_id: int
    user_id: int
    message: str
    created_at: datetime  # ✅ added (important)

    model_config = ConfigDict(from_attributes=True)
