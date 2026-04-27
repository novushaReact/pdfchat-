from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from ..models.schemas import UserCreate, User, Token
from ..core.security import get_password_hash, verify_password, create_access_token
from ..utils.db import db
import uuid

router = APIRouter()

@router.post("/register", response_model=User)
async def register(user_in: UserCreate):
    user = await db.get_user_by_email(user_in.email)
    if user:
        raise HTTPException(status_code=400, detail="User already exists")
    
    user_dict = {
        "id": str(uuid.uuid4()),
        "email": user_in.email,
        "full_name": user_in.full_name,
        "hashed_password": get_password_hash(user_in.password)
    }
    await db.create_user(user_dict)
    return user_dict

@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = await db.get_user_by_email(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(subject=user["id"])
    return {"access_token": access_token, "token_type": "bearer"}
