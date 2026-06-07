from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import List
from app.core.database import get_db
from app.dependencies import require_role
from app.models import User, WorkerProfile, ServiceCategory, Service, Order, WorkerSchedule
from app.schemas import CategoryBase, CategoryOut, ServiceBase, ServiceOut, StatsOut, WorkerRecommendOut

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
    service = db.query(Service).filter(Service.id == order.service_id).first()
    duration = service.duration if service else 60
    has_conflict, conflict_reason = check_worker_order_conflict(worker_id, order.service_date, duration, oid, db)
    if has_conflict:
        raise HTTPException(status_code=400, detail=conflict_reason)
    order.worker_id = worker_id
    order.status = "assigned"
    db.commit()
    return {"message": "Assigned"}

def check_worker_order_conflict(worker_id: int, service_date: datetime, duration_minutes: int, exclude_order_id: int, db: Session) -> tuple[bool, str]:
    service_day = service_date.date()
    service_start = service_date
    service_end = service_date + timedelta(minutes=duration_minutes)

    active_statuses = ["assigned", "accepted", "in_service"]
    active_orders = db.query(Order).filter(
        Order.worker_id == worker_id,
        Order.id != exclude_order_id,
        Order.status.in_(active_statuses)
    ).all()

    for o in active_orders:
        if o.service_date.date() != service_day:
            continue
        svc = db.query(Service).filter(Service.id == o.service_id).first()
        o_duration = svc.duration if svc else 60
        o_start = o.service_date
        o_end = o.service_date + timedelta(minutes=o_duration)
        if service_start < o_end and o_start < service_end:
            fmt = "%H:%M"
            conflict_info = f"订单{o.order_no}({o_start.strftime(fmt)}-{o_end.strftime(fmt)})"
            status_label = {"assigned": "已分配", "accepted": "已接受", "in_service": "服务中"}.get(o.status, o.status)
            return True, f"时间冲突：与{status_label}{conflict_info}重叠"

    return False, ""

def check_schedule_available(worker_id: int, service_date: datetime, duration_minutes: int, exclude_order_id: int, db: Session) -> tuple[bool, str, str]:
    service_day = service_date.date()
    service_start = service_date
    service_end = service_date + timedelta(minutes=duration_minutes)

    schedules = db.query(WorkerSchedule).filter(
        WorkerSchedule.worker_id == worker_id,
        func.date(WorkerSchedule.work_date) == service_day
    ).all()

    if not schedules:
        return False, "no_schedule", "该日期无排班记录"

    matched_slot = None
    for s in schedules:
        if not s.is_available:
            continue
        work_start = datetime.combine(service_day, datetime.strptime(s.start_time, "%H:%M").time())
        work_end = datetime.combine(service_day, datetime.strptime(s.end_time, "%H:%M").time())
        if service_start >= work_start and service_end <= work_end:
            matched_slot = f"{s.start_time}-{s.end_time}"
            break

    if not matched_slot:
        return False, "slot_unavailable", "该时间段无可用排班"

    has_conflict, conflict_reason = check_worker_order_conflict(worker_id, service_date, duration_minutes, exclude_order_id, db)
    if has_conflict:
        return False, "order_conflict", conflict_reason

    active_count = db.query(Order).filter(
        Order.worker_id == worker_id,
        Order.id != exclude_order_id,
        Order.status.in_(["assigned", "accepted", "in_service"]),
        func.date(Order.service_date) == service_day
    ).count()

    if active_count > 0:
        return True, "available", f"时间匹配：{matched_slot} 可服务（当日另有{active_count}单安排）"
    return True, "available", f"时间匹配：{matched_slot} 可服务（当日空闲）"

def check_skills_match(worker_skills: str, service_name: str, category_name: str) -> tuple[bool, str]:
    if not worker_skills:
        return False, "暂无技能记录"
    skills_lower = worker_skills.lower()
    service_lower = service_name.lower()
    category_lower = category_name.lower() if category_name else ""
    if service_lower in skills_lower or category_lower in skills_lower:
        return True, f"技能匹配：具备{service_name}相关技能"
    return False, f"技能不匹配：未记录{service_name}相关技能"

def check_area_match(worker_area: str, order_address: str) -> tuple[bool, float, str]:
    if not worker_area:
        return False, 0.0, "未设置服务区域"
    if not order_address:
        return True, 0.5, "订单地址不明确，默认部分匹配"
    worker_parts = [p.strip() for p in worker_area.replace(",", "，").split("，") if p.strip()]
    address = order_address
    match_count = 0
    matched_areas = []
    for part in worker_parts:
        if part and part in address:
            match_count += 1
            matched_areas.append(part)
    if match_count > 0:
        score = min(1.0, match_count / max(1, len(worker_parts)))
        return True, score, f"区域匹配：服务范围覆盖{'、'.join(matched_areas)}"
    return False, 0.0, "区域不匹配：不在服务范围内"

@router.get("/orders/{oid}/recommend-workers", response_model=List[WorkerRecommendOut])
def recommend_workers(oid: int, top_k: int = 3, db: Session = Depends(get_db), _=Depends(require_role("admin"))):
    order = db.query(Order).filter(Order.id == oid).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    service = db.query(Service).filter(Service.id == order.service_id).first()
    category = db.query(ServiceCategory).filter(ServiceCategory.id == service.category_id).first() if service else None
    duration = service.duration if service else 60

    approved_workers = db.query(User, WorkerProfile).join(
        WorkerProfile, User.id == WorkerProfile.user_id
    ).filter(
        User.role == "worker",
        User.is_active == True,
        WorkerProfile.status == "approved"
    ).all()

    available_results = []
    unavailable_results = []
    for user, profile in approved_workers:
        score = 0.0
        reasons = []

        schedule_ok, schedule_status, schedule_reason = check_schedule_available(user.id, order.service_date, duration, order.id, db)
        reasons.append(schedule_reason)

        if schedule_ok:
            score += 35
        elif schedule_status == "order_conflict":
            score += 0
        else:
            score += 0

        skill_ok, skill_reason = check_skills_match(profile.skills, service.name if service else "", category.name if category else "")
        if skill_ok:
            score += 30
            reasons.append(skill_reason)
        else:
            reasons.append(skill_reason)

        area_ok, area_score, area_reason = check_area_match(profile.service_area, order.address)
        if area_ok:
            score += 20 * area_score
            reasons.append(area_reason)
        else:
            reasons.append(area_reason)

        rating = float(profile.rating or 5.0)
        rating_score = (rating / 5.0) * 10
        score += rating_score
        reasons.append(f"评分：{rating}分")

        exp_score = min(5.0, profile.experience * 0.5 if profile.experience else 0)
        score += exp_score
        if profile.experience:
            reasons.append(f"经验：{profile.experience}年")

        base = {
            "worker_id": user.id,
            "real_name": user.real_name or user.username,
            "phone": user.phone or "",
            "skills": profile.skills,
            "service_area": profile.service_area,
            "experience": profile.experience or 0,
            "rating": profile.rating or 5.0,
            "review_count": profile.review_count or 0,
            "score": round(score, 2),
            "match_reasons": reasons,
            "available": schedule_ok,
            "schedule_status": schedule_status
        }

        if schedule_ok:
            available_results.append(base)
        elif schedule_status == "order_conflict":
            unavailable_results.append(base)

    available_results.sort(key=lambda x: x["score"], reverse=True)
    unavailable_results.sort(key=lambda x: x["score"], reverse=True)

    max_available = max(1, min(top_k, 3))
    result = available_results[:max_available]
    result.extend(unavailable_results[:3])
    return result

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
