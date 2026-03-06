from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Text, Boolean, Enum
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    full_name = Column(String(100))
    email = Column(String(100))
    department = Column(String(100))
    hashed_password = Column(String(255))
    role = Column(String(50), default="user")  # admin, auditor, user
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    devices = relationship("Device", back_populates="owner")
    audit_logs = relationship("AuditLog", back_populates="user")


class Software(Base):
    __tablename__ = "softwares"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True)
    version = Column(String(50))
    vendor = Column(String(100))
    category = Column(String(50))  # 办公软件, 开发工具, 数据库, 安全软件, 其他
    description = Column(Text)
    status = Column(String(50), default="active")  # active, inactive, deprecated
    lifecycle_status = Column(String(50), default="deployed")  # procured, deployed, retired, discontinued
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    licenses = relationship("License", back_populates="software")
    contracts = relationship("Contract", back_populates="software")
    compliance_records = relationship("ComplianceRecord", back_populates="software")


class License(Base):
    __tablename__ = "licenses"
    id = Column(Integer, primary_key=True, index=True)
    software_id = Column(Integer, ForeignKey("softwares.id"))
    license_type = Column(String(50))  # 浮动许可, 单机许可, 浮动授权池
    quantity = Column(Integer)
    used_quantity = Column(Integer, default=0)
    expiry_date = Column(DateTime)
    auth_method = Column(String(100))  # 用户, 设备, IP, MAC地址
    license_key = Column(String(500))
    serial_number = Column(String(255))
    auth_file_url = Column(String(500))
    status = Column(String(50), default="valid")  # valid, expired, revoked
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    software = relationship("Software", back_populates="licenses")


class Device(Base):
    __tablename__ = "devices"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    device_type = Column(String(50))  # 服务器, PC, 笔记本, 虚拟机
    ip_address = Column(String(50))
    mac_address = Column(String(50))
    os_info = Column(String(100))
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    department = Column(String(100))
    status = Column(String(50), default="online")  # online, offline, inactive
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="devices")
    compliance_records = relationship("ComplianceRecord", back_populates="device")


class Contract(Base):
    __tablename__ = "contracts"
    id = Column(Integer, primary_key=True, index=True)
    contract_number = Column(String(100), unique=True)
    software_id = Column(Integer, ForeignKey("softwares.id"))
    vendor = Column(String(100))
    price = Column(Float)
    currency = Column(String(10), default="CNY")
    purchase_date = Column(DateTime)
    support_period_end = Column(DateTime)
    contact_person = Column(String(100))
    contact_phone = Column(String(50))
    attachment_url = Column(String(500))
    notes = Column(Text)
    status = Column(String(50), default="active")  # active, expired, terminated
    created_at = Column(DateTime, default=datetime.utcnow)

    software = relationship("Software", back_populates="contracts")


class ComplianceRecord(Base):
    __tablename__ = "compliance_records"
    id = Column(Integer, primary_key=True, index=True)
    software_id = Column(Integer, ForeignKey("softwares.id"), nullable=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    status = Column(String(50))  # compliant, risk, violation
    scan_type = Column(String(50), default="manual")  # manual, auto
    scan_time = Column(DateTime, default=datetime.utcnow)
    details = Column(Text)
    resolved = Column(Boolean, default=False)

    software = relationship("Software", back_populates="compliance_records")
    device = relationship("Device", back_populates="compliance_records")


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100))
    entity_type = Column(String(50))
    entity_id = Column(Integer)
    timestamp = Column(DateTime, default=datetime.utcnow)
    details = Column(Text)
    ip_address = Column(String(50))

    user = relationship("User", back_populates="audit_logs")


class WarningRule(Base):
    __tablename__ = "warning_rules"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    rule_type = Column(String(50))  # license_expiry, usage_rate, unauthorized_use
    condition_type = Column(String(50))  # gt, lt, eq
    threshold = Column(Float)
    notification_method = Column(String(50))  # email, sms, system
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200))
    content = Column(Text)
    notification_type = Column(String(50))  # warning, info, error
    is_read = Column(Boolean, default=False)
    target_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
