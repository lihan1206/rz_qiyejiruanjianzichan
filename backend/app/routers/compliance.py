from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from .. import models, schemas
from ..database import get_db
from datetime import datetime
import logging

router = APIRouter(prefix="/api/compliance", tags=["许可合规监控"])
logger = logging.getLogger(__name__)


@router.get("", response_model=List[schemas.ComplianceRecordResponse])
def get_compliance_records(
    status: Optional[str] = None,
    software_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(models.ComplianceRecord).options(
        joinedload(models.ComplianceRecord.software),
        joinedload(models.ComplianceRecord.device)
    )
    if status:
        query = query.filter(models.ComplianceRecord.status == status)
    if software_id:
        query = query.filter(models.ComplianceRecord.software_id == software_id)
    return query.order_by(models.ComplianceRecord.scan_time.desc()).offset(skip).limit(limit).all()


@router.get("/stats")
def get_compliance_stats(db: Session = Depends(get_db)):
    total = db.query(models.ComplianceRecord).count()
    compliant = db.query(models.ComplianceRecord).filter(models.ComplianceRecord.status == "compliant").count()
    risk = db.query(models.ComplianceRecord).filter(models.ComplianceRecord.status == "risk").count()
    violation = db.query(models.ComplianceRecord).filter(models.ComplianceRecord.status == "violation").count()
    compliance_rate = (compliant / total * 100) if total > 0 else 0
    return {
        "total": total,
        "compliant": compliant,
        "risk": risk,
        "violation": violation,
        "compliance_rate": round(compliance_rate, 1)
    }


@router.post("/scan")
def run_compliance_scan(db: Session = Depends(get_db)):
    """模拟自动合规扫描"""
    from datetime import timedelta
    now = datetime.utcnow()
    scan_results = []

    licenses = db.query(models.License).options(joinedload(models.License.software)).all()
    for lic in licenses:
        if not lic.software:
            continue
        usage_rate = (lic.used_quantity / lic.quantity * 100) if lic.quantity > 0 else 0
        days_left = (lic.expiry_date - now).days if lic.expiry_date else 999

        if days_left < 0 or lic.used_quantity > lic.quantity:
            status = "violation"
            details = f"许可违规：{'已过期' if days_left < 0 else '超额使用'}"
        elif usage_rate > 90 or days_left < 30:
            status = "risk"
            details = f"许可风险：使用率{usage_rate:.0f}%，剩余{days_left}天"
        else:
            status = "compliant"
            details = f"许可合规：使用率{usage_rate:.0f}%，剩余{days_left}天"

        record = models.ComplianceRecord(
            software_id=lic.software_id,
            status=status,
            scan_type="auto",
            details=details
        )
        db.add(record)
        scan_results.append({"software": lic.software.name, "status": status})

    db.commit()
    db.add(models.AuditLog(action="执行合规扫描", entity_type="Compliance", details=f"自动扫描完成，共检查 {len(licenses)} 条许可"))
    db.commit()
    return {"message": f"扫描完成，共检查 {len(licenses)} 条许可", "results": scan_results}


@router.post("", response_model=schemas.ComplianceRecordResponse)
def create_compliance_record(record: schemas.ComplianceRecordCreate, db: Session = Depends(get_db)):
    db_record = models.ComplianceRecord(**record.model_dump())
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record


@router.put("/{record_id}/resolve")
def resolve_compliance_issue(record_id: int, db: Session = Depends(get_db)):
    record = db.query(models.ComplianceRecord).filter(models.ComplianceRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    record.resolved = True
    db.commit()
    return {"message": "已标记为已解决"}
