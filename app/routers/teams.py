from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_, select

from app.database import getdb
from app.models import Team, TeamMember, User
from app.schemas.team import TeamCreate, TeamResponse
from app.schemas.team_member import TeamMemberCreate
from app.schemas.user import UserRole
from app.auth.dependencies import get_current_user

router = APIRouter()


# 🔹 Create Team
@router.post("/teams", response_model=TeamResponse)
def create_team(
    team: TeamCreate,
    current_user=Depends(get_current_user),  # ✅ DB object
    db: Session = Depends(getdb),
):
    if not team.name:
        raise HTTPException(status_code=400, detail="Team name required")

    existing = db.query(Team).filter(Team.name == team.name).first()

    if existing:
        raise HTTPException(status_code=400, detail="Team already exists")

    # Restrict access
    if current_user.role.value not in ["Admin", "Manager"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Not Allowed To Create Team"
        )

    # Check manager exists
    manager = db.query(User).filter(User.id == team.manager_id).first()
    if not manager:
        raise HTTPException(status_code=404, detail="Manager Not Found")

    # Check role is manager or admin
    if manager.role.value not in ["Manager", "Admin"]:
        raise HTTPException(status_code=400, detail="User Is Not A Manager Or Admin")

    # Check team name uniqueness
    existing_team = db.query(Team).filter(Team.name == team.name).first()
    if existing_team:
        raise HTTPException(status_code=400, detail="Team Already Exists")

    new_team = Team(
        name=team.name, description=team.description, manager_id=team.manager_id
    )

    db.add(new_team)
    db.commit()
    db.refresh(new_team)

    return new_team


# 🔹 Add Team Member
@router.post("/teams/{team_id}/members")
def add_team_member(
    team_id: int,
    member: TeamMemberCreate,
    current_user=Depends(get_current_user),  # ✅ DB object
    db: Session = Depends(getdb),
):
    role = current_user.role.value  # ✅ FIXED

    if role not in ["Admin", "Manager"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Not Allowed To Add Members"
        )

    # Check team exists
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team Not Found")

    # Check user exists
    user = db.query(User).filter(User.id == member.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User Not Found")

    # Check already member
    existing = (
        db.query(TeamMember)
        .filter(TeamMember.team_id == team_id, TeamMember.user_id == member.user_id)
        .first()
    )

    if existing:
        raise HTTPException(status_code=400, detail="User Already In Team")

    new_member = TeamMember(team_id=team_id, user_id=member.user_id)

    db.add(new_member)
    db.commit()
    db.refresh(new_member)

    return {"message": "User Added To Team"}


@router.get("/teams")
def get_teams(current_user=Depends(get_current_user), db: Session = Depends(getdb)):
    user = current_user
    query = db.query(Team)

    # Admin → all teams
    if user.role.value == "Admin":
        pass

    # Manager → teams they belong to and are Manager
    elif user.role.value == "Manager":
        subquery = select(TeamMember.team_id).where(TeamMember.user_id == user.id)

        query = query.filter(or_(Team.manager_id == user.id, Team.id.in_(subquery)))

    # Member → teams they belong to
    else:
        team_ids = [
            tm.team_id
            for tm in db.query(TeamMember).filter(TeamMember.user_id == user.id).all()
        ]
        query = query.filter(Team.id.in_(team_ids))

    return query.all()


@router.get("/teams/{team_id}/members")
def get_team_members(team_id: int, db: Session = Depends(getdb)):
    # ✅ Check if team exists
    team = db.query(Team).filter(Team.id == team_id).first()

    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    # ✅ Get all team members
    team_members = (
        db.query(TeamMember)
        .filter(TeamMember.team_id == team_id)
        .all()
    )

    # ✅ Extract user IDs
    user_ids = [tm.user_id for tm in team_members]

    if not user_ids:
        return []

    # ✅ Fetch user details
    users = db.query(User).filter(User.id.in_(user_ids)).all()

    # ✅ Return clean response
    return [
        {
            "id": user.id,
            "email": user.email,
            "role": user.role
        }
        for user in users
    ]

@router.put("/teams/{team_id}/leader")
def assign_team_leader(team_id: int, leader_id: int, db: Session = Depends(getdb)):
    # ✅ Check team exists
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    # ✅ Check leader is part of team
    member = db.query(TeamMember).filter(
        TeamMember.team_id == team_id,
        TeamMember.user_id == leader_id
    ).first()

    if not member:
        raise HTTPException(status_code=400, detail="Leader must be a team member")

    # ✅ Assign leader
    team.leader_id = leader_id

    db.commit()
    db.refresh(team)

    return {"message": "Leader assigned successfully"}