from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime


class Comment(Base):
    __tablename__ = "comments"  # ✅ lowercase

    id = Column(Integer, primary_key=True, index=True)

    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    message = Column(String, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    # 🔥 RELATIONSHIPS
    task = relationship("Task", back_populates="comments")
    user = relationship("User", back_populates="comments")

    # 🔥 DEBUG
    def __repr__(self):
        return f"<Comment id={self.id} task_id={self.task_id} user_id={self.user_id}>"
