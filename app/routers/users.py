from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List

from app.database import getdb
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse
from app.auth.hashing import verify_password
from app.auth.jwt_handler import create_token
from app.auth.dependencies import get_current_user
from app.services.auth_service import create_user

router = APIRouter()


# 🔹 Register
@router.post("/register", response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(getdb)):
    return create_user(db, user)


# 🔹 Login
@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(getdb)
):
    db_user = db.query(User).filter(User.email == form_data.username).first()

    if not db_user or not verify_password(form_data.password, db_user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Credentials"
        )

    access_token = create_token({"sub": str(db_user.id)})  # ✅ FIXED (IMPORTANT)

    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/users", response_model=List[UserResponse])
def get_users(current_user=Depends(get_current_user), db: Session = Depends(getdb)):
    return db.query(User).all()
