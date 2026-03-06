from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from .. import models, schemas
from ..database import get_db
from datetime import datetime, timedelta
import logging

router = APIRouter(prefix="/api/licenses", tags=["许可证管理"])
logger = logging.getLogger(__name__)


@router.get("", response_model=List[schemas.LicenseResponse])
def get_licenses(
    software_id: Optional[int] = None,
    status: Optional[str] = None,
    license_type: Optional[str] = None,
    expiring_days: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(models.License).options(joinedload(models.License.software))
    if software_id:
        query = query.filter(models.License.software_id == software_id)
    if status:
        query = query.filter(models.License.status == status)
    if license_type:
        query = query.filter(models.License.license_type == license_type)
    if expiring_days is not None:
        deadline = datetime.utcnow() + timedelta(days=expiring_days)
        query = query.filter(models.License.expiry_date <= deadline, models.License.expiry_date >= datetime.utcnow())
    return query.offset(skip).limit(limit).all()


@router.get("/expiring")
def get_expiring_licenses(days: int = 30, db: Session = Depends(get_db)):
    deadline = datetime.utcnow() + timedelta(days=days)
    licenses = db.query(models.License).options(joinedload(models.License.software)).filter(
        models.License.expiry_date <= deadline,
        models.License.status != "revoked"
    ).all()
    result = []
    for lic in licenses:
        days_left = (lic.expiry_date - datetime.utcnow()).days if lic.expiry_date else None
        result.append({
            "id": lic.id,
            "software_name": lic.software.name if lic.software else "",
            "license_type": lic.license_type,
            "quantity": lic.quantity,
            "used_quantity": lic.used_quantity,
            "expiry_date": lic.expiry_date,
            "days_left": days_left,
            "status": lic.status,
        })
    return result


@router.get("/stats")
def get_license_stats(db: Session = Depends(get_db)):
    total = db.query(models.License).count()
    valid = db.query(models.License).filter(models.License.status == "valid").count()
    expired = db.query(models.License).filter(models.License.status == "expired").count()
    now = datetime.utcnow()
    expiring_30 = db.query(models.License).filter(
        models.License.expiry_date <= now + timedelta(days=30),
        models.License.expiry_date >= now
    ).count()
    return {"total": total, "valid": valid, "expired": expired, "expiring_30": expiring_30}


@router.get("/{license_id}", response_model=schemas.LicenseResponse)
def get_license(license_id: int, db: Session = Depends(get_db)):
    lic = db.query(models.License).options(joinedload(models.License.software)).filter(models.License.id == license_id).first()
    if not lic:
        raise HTTPException(status_code=404, detail="许可证不存在")
    return lic


@router.post("", response_model=schemas.LicenseResponse)
def create_license(license: schemas.LicenseCreate, db: Session = Depends(get_db)):
    sw = db.query(models.Software).filter(models.Software.id == license.software_id).first()
    if not sw:
        raise HTTPException(status_code=404, detail="关联软件不存在")
    db_license = models.License(**license.model_dump())
    db.add(db_license)
    db.commit()
    db.refresh(db_license)
    db.add(models.AuditLog(action="添加许可证", entity_type="License", entity_id=db_license.id,
                           details=f"为 {sw.name} 添加 {license.quantity} 个 {license.license_type}"))
    db.commit()
    return db_license


@router.put("/{license_id}", response_model=schemas.LicenseResponse)
def update_license(license_id: int, license: schemas.LicenseUpdate, db: Session = Depends(get_db)):
    db_lic = db.query(models.License).filter(models.License.id == license_id).first()
    if not db_lic:
        raise HTTPException(status_code=404, detail="许可证不存在")
    for k, v in license.model_dump(exclude_unset=True).items():
        setattr(db_lic, k, v)
    db.commit()
    db.refresh(db_lic)
    return db_lic


@router.delete("/{license_id}")
def delete_license(license_id: int, db: Session = Depends(get_db)):
    db_lic = db.query(models.License).filter(models.License.id == license_id).first()
    if not db_lic:
        raise HTTPException(status_code=404, detail="许可证不存在")
    db.delete(db_lic)
    db.commit()
    return {"message": "删除成功"}
