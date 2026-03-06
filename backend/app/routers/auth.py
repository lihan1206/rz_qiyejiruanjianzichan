from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta
from typing import Optional
from .. import models, schemas
from ..database import get_db
import logging

router = APIRouter(prefix="/api/auth", tags=["认证"])
logger = logging.getLogger(__name__)

SECRET_KEY = "enterprise-software-asset-management-secret-key-2024"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


@router.post("/login", response_model=schemas.Token)
def login(form_data: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not pwd_context.verify(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=400, detail="账号已停用")
    access_token = create_access_token({"sub": user.username, "role": user.role, "id": user.id})
    db.add(models.AuditLog(
        user_id=user.id,
        action="用户登录",
        entity_type="User",
        entity_id=user.id,
        details=f"用户 {user.username} 登录系统"
    ))
    db.commit()
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=schemas.UserResponse)
def get_me(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="身份验证失败",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = db.query(models.User).filter(models.User.username == username).first()
    if user is None:
        raise credentials_exception
    return user


@router.get("/dashboard-stats", response_model=schemas.DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    from datetime import timedelta
    now = datetime.utcnow()
    total_software = db.query(models.Software).count()
    total_licenses = db.query(models.License).count()
    total_devices = db.query(models.Device).count()
    total_users = db.query(models.User).count()
    expiring_soon = db.query(models.License).filter(
        models.License.expiry_date <= now + timedelta(days=30),
        models.License.expiry_date >= now
    ).count()
    total_compliance = db.query(models.ComplianceRecord).count()
    compliant_count = db.query(models.ComplianceRecord).filter(models.ComplianceRecord.status == "compliant").count()
    compliance_rate = round(compliant_count / total_compliance * 100, 1) if total_compliance > 0 else 0
    violation_count = db.query(models.ComplianceRecord).filter(models.ComplianceRecord.status == "violation").count()
    risk_count = db.query(models.ComplianceRecord).filter(models.ComplianceRecord.status == "risk").count()
    return schemas.DashboardStats(
        total_software=total_software,
        total_licenses=total_licenses,
        total_devices=total_devices,
        total_users=total_users,
        expiring_soon=expiring_soon,
        compliance_rate=compliance_rate,
        violation_count=violation_count,
        risk_count=risk_count,
    )
