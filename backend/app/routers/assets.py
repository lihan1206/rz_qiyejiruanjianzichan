from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import models, schemas
from ..database import get_db
import logging
import io
import csv

router = APIRouter(prefix="/api/software", tags=["企业级软件资产管理及许可合规系统"])
logger = logging.getLogger(__name__)


@router.get("", response_model=List[schemas.SoftwareResponse])
def get_softwares(
    name: Optional[str] = None,
    category: Optional[str] = None,
    vendor: Optional[str] = None,
    status: Optional[str] = None,
    lifecycle_status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(models.Software)
    if name:
        query = query.filter(models.Software.name.contains(name))
    if category:
        query = query.filter(models.Software.category == category)
    if vendor:
        query = query.filter(models.Software.vendor.contains(vendor))
    if status:
        query = query.filter(models.Software.status == status)
    if lifecycle_status:
        query = query.filter(models.Software.lifecycle_status == lifecycle_status)
    return query.offset(skip).limit(limit).all()


@router.get("/stats")
def get_software_stats(db: Session = Depends(get_db)):
    total = db.query(models.Software).count()
    active = db.query(models.Software).filter(models.Software.status == "active").count()
    inactive = db.query(models.Software).filter(models.Software.status == "inactive").count()
    by_category = {}
    cats = db.query(models.Software.category).distinct().all()
    for (cat,) in cats:
        if cat:
            count = db.query(models.Software).filter(models.Software.category == cat).count()
            by_category[cat] = count
    return {"total": total, "active": active, "inactive": inactive, "by_category": by_category}


@router.get("/{software_id}", response_model=schemas.SoftwareResponse)
def get_software(software_id: int, db: Session = Depends(get_db)):
    sw = db.query(models.Software).filter(models.Software.id == software_id).first()
    if not sw:
        raise HTTPException(status_code=404, detail="软件不存在")
    return sw


@router.post("", response_model=schemas.SoftwareResponse)
def create_software(software: schemas.SoftwareCreate, db: Session = Depends(get_db)):
    db_software = models.Software(**software.model_dump())
    db.add(db_software)
    db.commit()
    db.refresh(db_software)
    db.add(models.AuditLog(action="创建软件", entity_type="Software", entity_id=db_software.id,
                           details=f"创建软件：{db_software.name}"))
    db.commit()
    return db_software


@router.put("/{software_id}", response_model=schemas.SoftwareResponse)
def update_software(software_id: int, software: schemas.SoftwareUpdate, db: Session = Depends(get_db)):
    db_sw = db.query(models.Software).filter(models.Software.id == software_id).first()
    if not db_sw:
        raise HTTPException(status_code=404, detail="软件不存在")
    for k, v in software.model_dump(exclude_unset=True).items():
        setattr(db_sw, k, v)
    db.commit()
    db.refresh(db_sw)
    db.add(models.AuditLog(action="更新软件", entity_type="Software", entity_id=software_id,
                           details=f"更新软件：{db_sw.name}"))
    db.commit()
    return db_sw


@router.delete("/{software_id}")
def delete_software(software_id: int, db: Session = Depends(get_db)):
    db_sw = db.query(models.Software).filter(models.Software.id == software_id).first()
    if not db_sw:
        raise HTTPException(status_code=404, detail="软件不存在")
    name = db_sw.name
    db.delete(db_sw)
    db.commit()
    db.add(models.AuditLog(action="删除软件", entity_type="Software", entity_id=software_id,
                           details=f"删除软件：{name}"))
    db.commit()
    return {"message": "删除成功"}


@router.post("/import/csv")
async def import_software_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await file.read()
    text = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    count = 0
    for row in reader:
        sw = models.Software(
            name=row.get("name", ""),
            version=row.get("version", ""),
            vendor=row.get("vendor", ""),
            category=row.get("category", "其他"),
            description=row.get("description", ""),
            status=row.get("status", "active"),
            lifecycle_status=row.get("lifecycle_status", "deployed"),
        )
        db.add(sw)
        count += 1
    db.commit()
    return {"message": f"成功导入 {count} 条软件记录"}
