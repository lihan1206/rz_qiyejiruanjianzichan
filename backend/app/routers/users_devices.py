from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from .. import models, schemas
from ..database import get_db
from passlib.context import CryptContext
import logging

router = APIRouter(tags=["用户与设备管理"])
logger = logging.getLogger(__name__)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ─── Users ───────────────────────────────────────────────────────────────────
@router.get("/api/users", response_model=List[schemas.UserResponse])
def get_users(
    department: Optional[str] = None,
    role: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(models.User)
    if department:
        query = query.filter(models.User.department == department)
    if role:
        query = query.filter(models.User.role == role)
    return query.offset(skip).limit(limit).all()


@router.get("/api/users/{user_id}", response_model=schemas.UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return user


@router.post("/api/users", response_model=schemas.UserResponse)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.username == user.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="用户名已存在")
    hashed = pwd_context.hash(user.password)
    data = user.model_dump(exclude={"password"})
    db_user = models.User(**data, hashed_password=hashed)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    db.add(models.AuditLog(action="创建用户", entity_type="User", entity_id=db_user.id,
                           details=f"创建用户：{db_user.username}"))
    db.commit()
    return db_user


@router.put("/api/users/{user_id}", response_model=schemas.UserResponse)
def update_user(user_id: int, user: schemas.UserUpdate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="用户不存在")
    for k, v in user.model_dump(exclude_unset=True).items():
        setattr(db_user, k, v)
    db.commit()
    db.refresh(db_user)
    return db_user


@router.delete("/api/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="用户不存在")
    db.delete(db_user)
    db.commit()
    return {"message": "删除成功"}


# ─── Devices ──────────────────────────────────────────────────────────────────
@router.get("/api/devices", response_model=List[schemas.DeviceResponse])
def get_devices(
    device_type: Optional[str] = None,
    status: Optional[str] = None,
    department: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(models.Device).options(joinedload(models.Device.owner))
    if device_type:
        query = query.filter(models.Device.device_type == device_type)
    if status:
        query = query.filter(models.Device.status == status)
    if department:
        query = query.filter(models.Device.department == department)
    return query.offset(skip).limit(limit).all()


@router.get("/api/devices/stats")
def get_device_stats(db: Session = Depends(get_db)):
    total = db.query(models.Device).count()
    online = db.query(models.Device).filter(models.Device.status == "online").count()
    offline = db.query(models.Device).filter(models.Device.status == "offline").count()
    inactive = db.query(models.Device).filter(models.Device.status == "inactive").count()
    by_type = {}
    types = db.query(models.Device.device_type).distinct().all()
    for (t,) in types:
        if t:
            count = db.query(models.Device).filter(models.Device.device_type == t).count()
            by_type[t] = count
    return {"total": total, "online": online, "offline": offline, "inactive": inactive, "by_type": by_type}


@router.get("/api/devices/{device_id}", response_model=schemas.DeviceResponse)
def get_device(device_id: int, db: Session = Depends(get_db)):
    device = db.query(models.Device).options(joinedload(models.Device.owner)).filter(models.Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")
    return device


@router.post("/api/devices", response_model=schemas.DeviceResponse)
def create_device(device: schemas.DeviceCreate, db: Session = Depends(get_db)):
    db_device = models.Device(**device.model_dump())
    db.add(db_device)
    db.commit()
    db.refresh(db_device)
    db.add(models.AuditLog(action="添加设备", entity_type="Device", entity_id=db_device.id,
                           details=f"添加设备：{db_device.name}"))
    db.commit()
    return db_device


@router.put("/api/devices/{device_id}", response_model=schemas.DeviceResponse)
def update_device(device_id: int, device: schemas.DeviceUpdate, db: Session = Depends(get_db)):
    db_device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if not db_device:
        raise HTTPException(status_code=404, detail="设备不存在")
    for k, v in device.model_dump(exclude_unset=True).items():
        setattr(db_device, k, v)
    db.commit()
    db.refresh(db_device)
    return db_device


@router.delete("/api/devices/{device_id}")
def delete_device(device_id: int, db: Session = Depends(get_db)):
    db_device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if not db_device:
        raise HTTPException(status_code=404, detail="设备不存在")
    db.delete(db_device)
    db.commit()
    return {"message": "删除成功"}
