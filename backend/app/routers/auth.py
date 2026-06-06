from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_password, get_password_hash, create_access_token
from app.models import User, WorkerProfile
from app.schemas import UserCreate, UserOut, LoginForm, TokenOut

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register", response_model=TokenOut)
def register(data: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=400, detail="Username already exists")
    user = User(
        username=data.username,
        password=get_password_hash(data.password),
        real_name=data.real_name,
        phone=data.phone,
        email=data.email,
        role=data.role
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    if data.role == "worker":
        db.add(WorkerProfile(user_id=user.id))
        db.commit()
    token = create_access_token({"sub": str(user.id)})
    return {"token": token, "user": user}

@router.post("/login", response_model=TokenOut)
def login(data: LoginForm, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()
    if not user or not verify_password(data.password, user.password):
        raise HTTPException(status_code=400, detail="Invalid username or password")
    token = create_access_token({"sub": str(user.id)})
    return {"token": token, "user": user}
