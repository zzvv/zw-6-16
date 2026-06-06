from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List
from app.core.database import get_db
from app.dependencies import get_current_user, require_role
from app.models import Order, Service, User, WorkerProfile
from app.schemas import OrderCreate, OrderOut, ReviewInput
import random

router = APIRouter(prefix="/orders", tags=["Orders"])

def generate_order_no():
    return "HK" + datetime.now().strftime("%Y%m%d%H%M%S") + str(random.randint(100, 999))

@router.post("", response_model=OrderOut)
def create_order(data: OrderCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    svc = db.query(Service).filter(Service.id == data.service_id).first()
    if not svc:
        raise HTTPException(status_code=404, detail="Service not found")
    order = Order(
        order_no=generate_order_no(),
        customer_id=current_user.id,
        service_id=data.service_id,
        address=data.address,
        contact_name=data.contact_name or current_user.real_name,
        contact_phone=data.contact_phone or current_user.phone,
        service_date=data.service_date,
        remark=data.remark,
        price=svc.price,
        total_amount=svc.price,
        status="pending"
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order

@router.get("/my", response_model=List[OrderOut])
def my_orders(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(Order)
    if current_user.role == "customer":
        q = q.filter(Order.customer_id == current_user.id)
    elif current_user.role == "worker":
        q = q.filter(Order.worker_id == current_user.id)
    return q.order_by(Order.created_at.desc()).all()

@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@router.post("/{order_id}/review", response_model=OrderOut)
def review_order(order_id: int, data: ReviewInput, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    order = db.query(Order).filter(Order.id == order_id, Order.customer_id == current_user.id).first()
    if not order or order.status != "completed":
        raise HTTPException(status_code=400, detail="Can only review completed orders")
    order.rating = data.rating
    order.review = data.review
    db.commit()
    if order.worker_id:
        profile = db.query(WorkerProfile).filter(WorkerProfile.user_id == order.worker_id).first()
        if profile:
            all_ratings = [o.rating for o in db.query(Order).filter(Order.worker_id == order.worker_id, Order.rating != None).all()]
            profile.review_count = len(all_ratings)
            profile.rating = sum(all_ratings) / len(all_ratings) if all_ratings else 5.0
            db.commit()
    db.refresh(order)
    return order
