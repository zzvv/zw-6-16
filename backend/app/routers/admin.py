from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import List
from app.core.database import get_db
from app.dependencies import require_role
from app.models import User, WorkerProfile, ServiceCategory, Service, Order, WorkerSchedule
from app.schemas import CategoryBase, CategoryOut, ServiceBase, ServiceOut, StatsOut

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/stats", response_model=StatsOut)
def stats(db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    today = datetime.now().date()
    return {
        "customer_count": db.query(User).filter(User.role == "customer").count(),
        "worker_count": db.query(User).filter(User.role == "worker").count(),
        "order_count": db.query(Order).count(),
        "today_orders": db.query(Order).filter(func.date(Order.created_at) == today).count(),
        "pending_orders": db.query(Order).filter(Order.status == "pending").count(),
        "completed_orders": db.query(Order).filter(Order.status == "completed").count()
    }

@router.get("/users", response_model=List[dict])
def list_users(role: str = None, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    q = db.query(User)
    if role:
        q = q.filter(User.role == role)
    users = q.order_by(User.created_at.desc()).all()
    return [{"id": u.id, "username": u.username, "real_name": u.real_name, "phone": u.phone, "role": u.role, "is_active": u.is_active, "created_at": u.created_at} for u in users]

@router.get("/workers/pending", response_model=List[dict])
def pending_workers(db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    rows = db.query(User, WorkerProfile).join(WorkerProfile, User.id == WorkerProfile.user_id).filter(WorkerProfile.status == "pending").all()
    return [{"id": u.id, "username": u.username, "real_name": u.real_name, "phone": u.phone, "profile": p} for u, p in rows]

@router.post("/workers/{wid}/approve", response_model=dict)
def approve_worker(wid: int, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    p = db.query(WorkerProfile).filter(WorkerProfile.user_id == wid).first()
    if not p:
        raise HTTPException(status_code=404, detail="Worker not found")
    p.status = "approved"
    db.commit()
    return {"message": "Approved"}

@router.post("/workers/{wid}/reject", response_model=dict)
def reject_worker(wid: int, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    p = db.query(WorkerProfile).filter(WorkerProfile.user_id == wid).first()
    if not p:
        raise HTTPException(status_code=404, detail="Worker not found")
    p.status = "rejected"
    db.commit()
    return {"message": "Rejected"}

@router.get("/orders", response_model=List[dict])
def list_orders(status: str = None, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    q = db.query(Order)
    if status:
        q = q.filter(Order.status == status)
    orders = q.order_by(Order.created_at.desc()).all()
    return [{"id": o.id, "order_no": o.order_no, "status": o.status, "address": o.address, "service_date": o.service_date, "created_at": o.created_at, "customer_id": o.customer_id, "worker_id": o.worker_id} for o in orders]

@router.post("/orders/{oid}/assign", response_model=dict)
def assign_order(oid: int, worker_id: int, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    order = db.query(Order).filter(Order.id == oid).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    order.worker_id = worker_id
    order.status = "assigned"
    db.commit()
    return {"message": "Assigned"}

@router.post("/categories", response_model=CategoryOut)
def create_category(data: CategoryBase, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    c = ServiceCategory(name=data.name, description=data.description, icon=data.icon, sort_order=data.sort_order)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

@router.put("/categories/{cid}", response_model=CategoryOut)
def update_category(cid: int, data: CategoryBase, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    c = db.query(ServiceCategory).filter(ServiceCategory.id == cid).first()
    if not c:
        raise HTTPException(status_code=404, detail="Category not found")
    c.name = data.name
    c.description = data.description
    c.icon = data.icon
    c.sort_order = data.sort_order
    db.commit()
    db.refresh(c)
    return c

@router.post("/services", response_model=ServiceOut)
def create_service(data: ServiceBase, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    s = Service(category_id=data.category_id, name=data.name, description=data.description, price=data.price, unit=data.unit, duration=data.duration)
    db.add(s)
    db.commit()
    db.refresh(s)
    return s

@router.put("/services/{sid}", response_model=ServiceOut)
def update_service(sid: int, data: ServiceBase, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    s = db.query(Service).filter(Service.id == sid).first()
    if not s:
        raise HTTPException(status_code=404, detail="Service not found")
    s.category_id = data.category_id
    s.name = data.name
    s.description = data.description
    s.price = data.price
    s.unit = data.unit
    s.duration = data.duration
    db.commit()
    db.refresh(s)
    return s
