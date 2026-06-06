from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.dependencies import get_current_user, require_role
from app.models import User, WorkerProfile, Order, WorkerSchedule
from app.schemas import WorkerProfileOut, OrderOut, ScheduleOut, ScheduleBase

router = APIRouter(prefix="/worker", tags=["Worker"])

@router.get("/profile", response_model=WorkerProfileOut)
def get_profile(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    profile = db.query(WorkerProfile).filter(WorkerProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile

@router.put("/profile", response_model=WorkerProfileOut)
def update_profile(data: dict, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    profile = db.query(WorkerProfile).filter(WorkerProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    for k, v in data.items():
        if hasattr(profile, k):
            setattr(profile, k, v)
    db.commit()
    db.refresh(profile)
    return profile

@router.get("/orders", response_model=List[OrderOut])
def worker_orders(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Order).filter(Order.worker_id == current_user.id).order_by(Order.created_at.desc()).all()

@router.post("/orders/{order_id}/accept", response_model=OrderOut)
def accept_order(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role("worker"))):
    order = db.query(Order).filter(Order.id == order_id, Order.worker_id == current_user.id, Order.status == "assigned").first()
    if not order:
        raise HTTPException(status_code=400, detail="Order not available")
    order.status = "accepted"
    db.commit()
    db.refresh(order)
    return order

@router.post("/orders/{order_id}/start", response_model=OrderOut)
def start_service(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role("worker"))):
    order = db.query(Order).filter(Order.id == order_id, Order.worker_id == current_user.id, Order.status == "accepted").first()
    if not order:
        raise HTTPException(status_code=400, detail="Order not available")
    order.status = "in_service"
    db.commit()
    db.refresh(order)
    return order

@router.post("/orders/{order_id}/complete", response_model=OrderOut)
def complete_service(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role("worker"))):
    order = db.query(Order).filter(Order.id == order_id, Order.worker_id == current_user.id, Order.status == "in_service").first()
    if not order:
        raise HTTPException(status_code=400, detail="Order not available")
    order.status = "completed"
    db.commit()
    db.refresh(order)
    return order

@router.get("/schedules", response_model=List[ScheduleOut])
def get_schedules(db: Session = Depends(get_db), current_user: User = Depends(require_role("worker"))):
    return db.query(WorkerSchedule).filter(WorkerSchedule.worker_id == current_user.id).order_by(WorkerSchedule.work_date).all()

@router.post("/schedules", response_model=ScheduleOut)
def add_schedule(data: ScheduleBase, db: Session = Depends(get_db), current_user: User = Depends(require_role("worker"))):
    s = WorkerSchedule(worker_id=current_user.id, work_date=data.work_date, start_time=data.start_time, end_time=data.end_time, is_available=data.is_available)
    db.add(s)
    db.commit()
    db.refresh(s)
    return s

@router.put("/schedules/{sid}", response_model=ScheduleOut)
def update_schedule(sid: int, data: ScheduleBase, db: Session = Depends(get_db), current_user: User = Depends(require_role("worker"))):
    s = db.query(WorkerSchedule).filter(WorkerSchedule.id == sid, WorkerSchedule.worker_id == current_user.id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Schedule not found")
    s.work_date = data.work_date
    s.start_time = data.start_time
    s.end_time = data.end_time
    s.is_available = data.is_available
    db.commit()
    db.refresh(s)
    return s
