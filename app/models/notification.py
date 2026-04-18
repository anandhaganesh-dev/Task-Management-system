from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime
from enum import Enum


class NotificationType(str, Enum):
    TASK_ASSIGNED = "task_assigned"
    TASK_UPDATED = "task_updated"
    COMMENT_ADDED = "comment_added"


class Notification(Base):
    __tablename__ = "notifications"  # ✅ lowercase

    id = Column(Integer, primary_key=True, index=True)

    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    message = Column(String, nullable=False)

    is_read = Column(Boolean, default=False, index=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    # 🔥 RELATIONSHIP
    user = relationship("User", back_populates="notifications")

    # 🔥 DEBUG
    def __repr__(self):
        return f"<Notification id={self.id} user_id={self.user_id} read={self.is_read}>"
