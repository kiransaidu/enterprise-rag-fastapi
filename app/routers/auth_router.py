from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user_model import User
from app.schemas.user_schema import UserCreate, UserResponse
from app.auth.hashing import hash_password

from fastapi import HTTPException
from app.schemas.user_schema import UserLogin
from app.auth.hashing import verify_password
from app.auth.jwt_handler import create_access_token

from app.auth.token import create_access_token
from app.auth.hashing import verify_password
from fastapi import HTTPException

from app.dependencies.auth_dependency import get_current_user

from fastapi import Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

router = APIRouter()

@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):

    hashed_pw = hash_password(user.password)

    new_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_pw
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user



@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.username == form_data.username
    ).first()

    if not user:
        return {"message": "Invalid username"}

    if not verify_password(
        form_data.password,
        user.hashed_password
    ):
        return {"message": "Invalid password"}

    access_token = create_access_token(
    data={"sub": user.email}

    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.get("/profile")
def profile(current_user: User = Depends(get_current_user)):

    return {
        "message": "Protected Route",
        "user": current_user.email
    }

@router.get("/")
def home():

    return {
        "message": "Welcome to Enterprise RAG Chatbot API"
    }