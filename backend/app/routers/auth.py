from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user
from app.core.security import hash_password, verify_password, create_access_token
from app.database.connection import get_db
from app.models import User
from app.schemas.auth import RegisterInput, LoginInput
from app.schemas.common import success

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

def user_payload(user: User):
    return {"id": user.id, "name": user.name, "email": user.email}

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterInput, db: Session = Depends(get_db)):
    email = payload.email.lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    user = User(name=payload.name.strip(), email=email, password_hash=hash_password(payload.password))
    db.add(user); db.commit(); db.refresh(user)
    return success(user_payload(user), "Account created successfully")

@router.post("/login")
def login(payload: LoginInput, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return success({"access_token": create_access_token(user.id), "token_type": "bearer", "user": user_payload(user)}, "Login successful")

@router.post("/logout")
def logout(user: User = Depends(get_current_user)):
    # JWT access tokens are stateless. Client discards this short-lived token on logout.
    return success({"logged_out": True}, "Logged out. Remove the access token from this browser.")

@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return success(user_payload(user))
