from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from .. import models, schemas
from ..database import get_db
from datetime import datetime, timedelta
import logging

router = APIRouter(prefix="/api/contracts", tags=["采购合同管理"])
logger = logging.getLogger(__name__)


@router.get("", response_model=List[schemas.ContractResponse])
def get_contracts(
    status: Optional[str] = None,
    software_id: Optional[int] = None,
    expiring_days: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(models.Contract).options(joinedload(models.Contract.software))
    if status:
        query = query.filter(models.Contract.status == status)
    if software_id:
        query = query.filter(models.Contract.software_id == software_id)
    if expiring_days is not None:
        deadline = datetime.utcnow() + timedelta(days=expiring_days)
        query = query.filter(models.Contract.support_period_end <= deadline)
    return query.order_by(models.Contract.support_period_end.asc()).offset(skip).limit(limit).all()


@router.get("/stats")
def get_contract_stats(db: Session = Depends(get_db)):
    total = db.query(models.Contract).count()
    active = db.query(models.Contract).filter(models.Contract.status == "active").count()
    expired = db.query(models.Contract).filter(models.Contract.status == "expired").count()
    now = datetime.utcnow()
    expiring_30 = db.query(models.Contract).filter(
        models.Contract.support_period_end <= now + timedelta(days=30),
        models.Contract.support_period_end >= now,
        models.Contract.status == "active"
    ).count()
    return {"total": total, "active": active, "expired": expired, "expiring_30": expiring_30}


@router.get("/{contract_id}", response_model=schemas.ContractResponse)
def get_contract(contract_id: int, db: Session = Depends(get_db)):
    contract = db.query(models.Contract).options(joinedload(models.Contract.software)).filter(models.Contract.id == contract_id).first()
    if not contract:
        raise HTTPException(status_code=404, detail="合同不存在")
    return contract


@router.post("", response_model=schemas.ContractResponse)
def create_contract(contract: schemas.ContractCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Contract).filter(models.Contract.contract_number == contract.contract_number).first()
    if existing:
        raise HTTPException(status_code=400, detail="合同编号已存在")
    db_contract = models.Contract(**contract.model_dump())
    db.add(db_contract)
    db.commit()
    db.refresh(db_contract)
    db.add(models.AuditLog(action="创建合同", entity_type="Contract", entity_id=db_contract.id,
                           details=f"创建合同：{db_contract.contract_number}"))
    db.commit()
    return db_contract


@router.put("/{contract_id}", response_model=schemas.ContractResponse)
def update_contract(contract_id: int, contract: schemas.ContractUpdate, db: Session = Depends(get_db)):
    db_contract = db.query(models.Contract).filter(models.Contract.id == contract_id).first()
    if not db_contract:
        raise HTTPException(status_code=404, detail="合同不存在")
    for k, v in contract.model_dump(exclude_unset=True).items():
        setattr(db_contract, k, v)
    db.commit()
    db.refresh(db_contract)
    return db_contract


@router.delete("/{contract_id}")
def delete_contract(contract_id: int, db: Session = Depends(get_db)):
    db_contract = db.query(models.Contract).filter(models.Contract.id == contract_id).first()
    if not db_contract:
        raise HTTPException(status_code=404, detail="合同不存在")
    db.delete(db_contract)
    db.commit()
    return {"message": "删除成功"}
