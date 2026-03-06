from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import models, schemas
from ..database import get_db
import logging

router = APIRouter(tags=["通知与预警"])
logger = logging.getLogger(__name__)


# ─── Warning Rules ────────────────────────────────────────────────────────────
@router.get("/api/alerts/rules", response_model=List[schemas.WarningRuleResponse])
def get_rules(db: Session = Depends(get_db)):
    return db.query(models.WarningRule).all()


@router.post("/api/alerts/rules", response_model=schemas.WarningRuleResponse)
def create_rule(rule: schemas.WarningRuleCreate, db: Session = Depends(get_db)):
    db_rule = models.WarningRule(**rule.model_dump())
    db.add(db_rule)
    db.commit()
    db.refresh(db_rule)
    db.add(models.AuditLog(action="创建预警规则", entity_type="WarningRule", entity_id=db_rule.id,
                           details=f"创建规则：{db_rule.name}"))
    db.commit()
    return db_rule


@router.put("/api/alerts/rules/{rule_id}", response_model=schemas.WarningRuleResponse)
def update_rule(rule_id: int, rule: schemas.WarningRuleUpdate, db: Session = Depends(get_db)):
    db_rule = db.query(models.WarningRule).filter(models.WarningRule.id == rule_id).first()
    if not db_rule:
        raise HTTPException(status_code=404, detail="规则不存在")
    for k, v in rule.model_dump(exclude_unset=True).items():
        setattr(db_rule, k, v)
    db.commit()
    db.refresh(db_rule)
    return db_rule


@router.delete("/api/alerts/rules/{rule_id}")
def delete_rule(rule_id: int, db: Session = Depends(get_db)):
    db_rule = db.query(models.WarningRule).filter(models.WarningRule.id == rule_id).first()
    if not db_rule:
        raise HTTPException(status_code=404, detail="规则不存在")
    db.delete(db_rule)
    db.commit()
    return {"message": "删除成功"}


# ─── Notifications ────────────────────────────────────────────────────────────
@router.get("/api/notifications", response_model=List[schemas.NotificationResponse])
def get_notifications(
    is_read: Optional[bool] = None,
    notification_type: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    query = db.query(models.Notification)
    if is_read is not None:
        query = query.filter(models.Notification.is_read == is_read)
    if notification_type:
        query = query.filter(models.Notification.notification_type == notification_type)
    return query.order_by(models.Notification.created_at.desc()).offset(skip).limit(limit).all()


@router.post("/api/notifications", response_model=schemas.NotificationResponse)
def create_notification(notif: schemas.NotificationCreate, db: Session = Depends(get_db)):
    db_notif = models.Notification(**notif.model_dump())
    db.add(db_notif)
    db.commit()
    db.refresh(db_notif)
    return db_notif


@router.put("/api/notifications/{notif_id}/read")
def mark_read(notif_id: int, db: Session = Depends(get_db)):
    notif = db.query(models.Notification).filter(models.Notification.id == notif_id).first()
    if not notif:
        raise HTTPException(status_code=404, detail="通知不存在")
    notif.is_read = True
    db.commit()
    return {"message": "已标记为已读"}


@router.put("/api/notifications/mark-all-read")
def mark_all_read(db: Session = Depends(get_db)):
    db.query(models.Notification).update({"is_read": True})
    db.commit()
    return {"message": "全部已读"}


@router.get("/api/notifications/unread-count")
def get_unread_count(db: Session = Depends(get_db)):
    count = db.query(models.Notification).filter(models.Notification.is_read == False).count()
    return {"count": count}
