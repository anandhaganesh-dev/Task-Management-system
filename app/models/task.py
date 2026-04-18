from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime
from enum import Enum


class TaskState(str, Enum):
    CREATED = "Created"
    ASSIGNED = "Assigned"
    IN_PROGRESS = "InProgress"
    COMPLETED = "Completed"
    APPROVED = "Approved"


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String, nullable=False)
    description = Column(String, nullable=True)

    manager_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)

    team_id = Column(Integer, ForeignKey("teams.id"), nullable=True)
    leader_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    state = Column(SQLEnum(TaskState), default=TaskState.CREATED)

    deadline = Column(DateTime, nullable=True)

    is_overdue = Column(Boolean, default=False)
    is_archived = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    manager = relationship("User", foreign_keys=[manager_id])
    creator = relationship("User", foreign_keys=[created_by])
    leader = relationship("User", foreign_keys=[leader_id])

    team = relationship("Team", back_populates="tasks")

    comments = relationship(
        "Comment", back_populates="task", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Task id={self.id} title={self.title} state={self.state}>"
