from sqlalchemy import Column, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


class TeamMember(Base):
    __tablename__ = "team_members"  # ✅ lowercase + consistent

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False, index=True)

    # 🔥 RELATIONSHIPS
    user = relationship("User", back_populates="teams")
    team = relationship("Team", back_populates="members")

    # 🔥 PREVENT DUPLICATES (VERY IMPORTANT)
    __table_args__ = (UniqueConstraint("user_id", "team_id", name="unique_user_team"),)

    # 🔥 DEBUG FRIENDLY
    def __repr__(self):
        return f"<TeamMember user_id={self.user_id} team_id={self.team_id}>"
