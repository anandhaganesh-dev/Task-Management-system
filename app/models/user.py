from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime
import enum


class UserRole(enum.Enum):
    Admin = "Admin"
    Manager = "Manager"
    Member = "Member"


class User(Base):
    __tablename__ = "users"

    ROLE_ENUM = Enum("Admin", "Manager", "Member", name="user_roles")

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    password = Column(String, nullable=False)

    role = Column(Enum(UserRole), nullable=False, index=True)

    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    teams = relationship("TeamMember", back_populates="user", cascade="all, delete")
    leading_tasks = relationship(
        "Task", back_populates="leader", foreign_keys="Task.leader_id"
    )

    managed_teams = relationship(
        "Team", back_populates="manager", foreign_keys="Team.manager_id"
    )

    led_teams = relationship(
        "Team", foreign_keys="Team.leader_id", back_populates="leader"
    )

    notifications = relationship(
        "Notification", back_populates="user", cascade="all, delete"
    )

    comments = relationship("Comment", back_populates="user", cascade="all, delete")

    # 🔥 DEBUG FRIENDLY
    def __repr__(self):
        return f"<User id={self.id} role={self.role}>"
