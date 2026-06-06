from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models import ServiceCategory, Service
from app.schemas import CategoryOut, ServiceOut

router = APIRouter(prefix="/services", tags=["Services"])

@router.get("/categories", response_model=List[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.query(ServiceCategory).filter(ServiceCategory.is_active == True).order_by(ServiceCategory.sort_order).all()

@router.get("/categories/{cat_id}/services", response_model=List[ServiceOut])
def list_services_by_category(cat_id: int, db: Session = Depends(get_db)):
    return db.query(Service).filter(Service.category_id == cat_id, Service.is_active == True).all()

@router.get("/search", response_model=List[ServiceOut])
def search_services(q: str = "", db: Session = Depends(get_db)):
    return db.query(Service).filter(Service.name.contains(q), Service.is_active == True).all()

@router.get("/{svc_id}", response_model=ServiceOut)
def get_service(svc_id: int, db: Session = Depends(get_db)):
    return db.query(Service).filter(Service.id == svc_id).first()
