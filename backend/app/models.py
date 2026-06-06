from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, DECIMAL, Boolean, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    real_name = Column(String(50))
    phone = Column(String(20))
    email = Column(String(100))
    avatar = Column(String(255))
    role = Column(Enum("admin", "worker", "customer"), default="customer")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)

class WorkerProfile(Base):
    __tablename__ = "worker_profiles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    id_card = Column(String(18))
    gender = Column(Enum("male", "female"), default="male")
    age = Column(Integer)
    experience = Column(Integer, default=0)
    skills = Column(Text)
    service_area = Column(String(100))
    rating = Column(DECIMAL(2, 1), default=5.0)
    review_count = Column(Integer, default=0)
    status = Column(Enum("pending", "approved", "rejected"), default="pending")
    created_at = Column(DateTime, default=datetime.now)

class ServiceCategory(Base):
    __tablename__ = "service_categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    description = Column(Text)
    icon = Column(String(50))
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)

class Service(Base):
    __tablename__ = "services"
    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, ForeignKey("service_categories.id"))
    name = Column(String(100), nullable=False)
    description = Column(Text)
    price = Column(DECIMAL(10, 2), nullable=False)
    unit = Column(String(20), default="次")
    duration = Column(Integer, default=60)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    category = relationship("ServiceCategory")

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    order_no = Column(String(50), unique=True, nullable=False)
    customer_id = Column(Integer, ForeignKey("users.id"))
    worker_id = Column(Integer, ForeignKey("users.id"))
    service_id = Column(Integer, ForeignKey("services.id"))
    address = Column(String(255), nullable=False)
    contact_name = Column(String(50))
    contact_phone = Column(String(20))
    service_date = Column(DateTime, nullable=False)
    remark = Column(Text)
    price = Column(DECIMAL(10, 2))
    total_amount = Column(DECIMAL(10, 2))
    status = Column(Enum("pending", "assigned", "accepted", "in_service", "completed", "cancelled"), default="pending")
    rating = Column(Integer)
    review = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

class WorkerSchedule(Base):
    __tablename__ = "worker_schedules"
    id = Column(Integer, primary_key=True, index=True)
    worker_id = Column(Integer, ForeignKey("users.id"))
    work_date = Column(DateTime, nullable=False)
    start_time = Column(String(10), nullable=False)
    end_time = Column(String(10), nullable=False)
    is_available = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
