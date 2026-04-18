from pydantic import BaseModel, ConfigDict


# 🔹 Create (add member to team)
class TeamMemberCreate(BaseModel):
    user_id: int


# 🔹 Response
class TeamMemberResponse(BaseModel):
    id: int
    user_id: int
    team_id: int  # ✅ REQUIRED (you must know which team)

    model_config = ConfigDict(from_attributes=True)
