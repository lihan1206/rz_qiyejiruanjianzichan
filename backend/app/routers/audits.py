from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from .. import models, schemas
from ..database import get_db
import logging

router = APIRouter(prefix="/api/audits", tags=["审计与报告"])
logger = logging.getLogger(__name__)


@router.get("", response_model=List[schemas.AuditLogResponse])
def get_audit_logs(
    entity_type: Optional[str] = None,
    action: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(models.AuditLog).options(joinedload(models.AuditLog.user))
    if entity_type:
        query = query.filter(models.AuditLog.entity_type == entity_type)
    if action:
        query = query.filter(models.AuditLog.action.contains(action))
    return query.order_by(models.AuditLog.timestamp.desc()).offset(skip).limit(limit).all()


@router.get("/report")
def generate_report(db: Session = Depends(get_db)):
    """生成综合合规报告数据"""
    from datetime import datetime, timedelta
    now = datetime.utcnow()

    software_count = db.query(models.Software).count()
    license_count = db.query(models.License).count()
    device_count = db.query(models.Device).count()
    user_count = db.query(models.User).count()

    compliance_total = db.query(models.ComplianceRecord).count()
    compliant_count = db.query(models.ComplianceRecord).filter(models.ComplianceRecord.status == "compliant").count()
    risk_count = db.query(models.ComplianceRecord).filter(models.ComplianceRecord.status == "risk").count()
    violation_count = db.query(models.ComplianceRecord).filter(models.ComplianceRecord.status == "violation").count()

    expiring_licenses = db.query(models.License).filter(
        models.License.expiry_date <= now + timedelta(days=30),
        models.License.expiry_date >= now
    ).count()

    recent_logs = db.query(models.AuditLog).options(joinedload(models.AuditLog.user)).order_by(
        models.AuditLog.timestamp.desc()).limit(10).all()

    return {
        "generated_at": now.isoformat(),
        "summary": {
            "software_count": software_count,
            "license_count": license_count,
            "device_count": device_count,
            "user_count": user_count,
        },
        "compliance": {
            "total": compliance_total,
            "compliant": compliant_count,
            "risk": risk_count,
            "violation": violation_count,
            "rate": round(compliant_count / compliance_total * 100, 1) if compliance_total > 0 else 0
        },
        "expiring_licenses": expiring_licenses,
        "recent_activities": [
            {
                "action": log.action,
                "entity_type": log.entity_type,
                "user": log.user.full_name if log.user else "系统",
                "timestamp": log.timestamp.isoformat()
            }
            for log in recent_logs
        ]
    }
