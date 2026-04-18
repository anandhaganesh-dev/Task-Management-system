from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime


class Team(Base):
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)

    manager_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    leader_id = Column(Integer, ForeignKey("users.id"), index=True)

    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    manager = relationship(
        "User", foreign_keys=[manager_id], back_populates="managed_teams"
    )

    leader = relationship("User", foreign_keys=[leader_id], back_populates="led_teams")

    members = relationship(
        "TeamMember", back_populates="team", cascade="all, delete-orphan"
    )

    tasks = relationship("Task", back_populates="team", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Team id={self.id} name={self.name}>"
