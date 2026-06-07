from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from decimal import Decimal

class UserBase(BaseModel):
    username: str
    real_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    role: str = "customer"

class UserCreate(UserBase):
    password: str

class UserOut(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    class Config:
        from_attributes = True

class LoginForm(BaseModel):
    username: str
    password: str

class TokenOut(BaseModel):
    token: str
    user: UserOut

class WorkerProfileBase(BaseModel):
    id_card: Optional[str] = None
    gender: Optional[str] = "male"
    age: Optional[int] = None
    experience: Optional[int] = 0
    skills: Optional[str] = None
    service_area: Optional[str] = None

class WorkerProfileOut(WorkerProfileBase):
    id: int
    user_id: int
    rating: Decimal
    review_count: int
    status: str
    created_at: datetime
    class Config:
        from_attributes = True

class CategoryBase(BaseModel):
    name: str
    description: Optional[str] = None
    icon: Optional[str] = None
    sort_order: int = 0

class CategoryOut(CategoryBase):
    id: int
    is_active: bool
    class Config:
        from_attributes = True

class ServiceBase(BaseModel):
    category_id: int
    name: str
    description: Optional[str] = None
    price: Decimal
    unit: str = "次"
    duration: int = 60

class ServiceOut(ServiceBase):
    id: int
    is_active: bool
    category_name: Optional[str] = None
    created_at: datetime
    class Config:
        from_attributes = True

class OrderCreate(BaseModel):
    service_id: int
    address: str
    contact_name: Optional[str] = None
    contact_phone: Optional[str] = None
    service_date: datetime
    remark: Optional[str] = None

class OrderOut(BaseModel):
    id: int
    order_no: str
    customer_id: int
    worker_id: Optional[int] = None
    service_id: int
    service_name: Optional[str] = None
    worker_name: Optional[str] = None
    address: str
    contact_name: Optional[str] = None
    contact_phone: Optional[str] = None
    service_date: datetime
    remark: Optional[str] = None
    price: Optional[Decimal] = None
    total_amount: Optional[Decimal] = None
    status: str
    rating: Optional[int] = None
    review: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True

class ReviewInput(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    review: Optional[str] = None

class ScheduleBase(BaseModel):
    work_date: datetime
    start_time: str
    end_time: str
    is_available: bool = True

class ScheduleOut(ScheduleBase):
    id: int
    worker_id: int
    created_at: datetime
    class Config:
        from_attributes = True

class StatsOut(BaseModel):
    customer_count: int
    worker_count: int
    order_count: int
    today_orders: int
    pending_orders: int
    completed_orders: int

class WorkerRecommendOut(BaseModel):
    worker_id: int
    real_name: str
    phone: str
    skills: Optional[str] = None
    service_area: Optional[str] = None
    experience: int
    rating: Decimal
    review_count: int
    score: float
    match_reasons: List[str]
    available: bool = True
    schedule_status: str = "available"
