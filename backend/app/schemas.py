from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# ─── Auth ───────────────────────────────────────────────
class Token(BaseModel):
    access_token: str
    token_type: str

class LoginRequest(BaseModel):
    username: str
    password: str


# ─── User ───────────────────────────────────────────────
class UserBase(BaseModel):
    username: str
    full_name: str
    email: str
    department: str
    role: str = "user"

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    department: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None

class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    model_config = {"from_attributes": True}


# ─── Software ───────────────────────────────────────────
class SoftwareBase(BaseModel):
    name: str
    version: str
    vendor: str
    category: str
    description: Optional[str] = None
    status: str = "active"
    lifecycle_status: str = "deployed"

class SoftwareCreate(SoftwareBase):
    pass

class SoftwareUpdate(BaseModel):
    name: Optional[str] = None
    version: Optional[str] = None
    vendor: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    lifecycle_status: Optional[str] = None

class SoftwareResponse(SoftwareBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    model_config = {"from_attributes": True}


# ─── License ────────────────────────────────────────────
class LicenseBase(BaseModel):
    software_id: int
    license_type: str
    quantity: int
    used_quantity: int = 0
    expiry_date: Optional[datetime] = None
    auth_method: Optional[str] = None
    license_key: Optional[str] = None
    serial_number: Optional[str] = None
    status: str = "valid"
    notes: Optional[str] = None

class LicenseCreate(LicenseBase):
    pass

class LicenseUpdate(BaseModel):
    license_type: Optional[str] = None
    quantity: Optional[int] = None
    used_quantity: Optional[int] = None
    expiry_date: Optional[datetime] = None
    auth_method: Optional[str] = None
    license_key: Optional[str] = None
    serial_number: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None

class LicenseResponse(LicenseBase):
    id: int
    created_at: datetime
    software: Optional[SoftwareResponse] = None
    model_config = {"from_attributes": True}


# ─── Device ─────────────────────────────────────────────
class DeviceBase(BaseModel):
    name: str
    device_type: str
    ip_address: Optional[str] = None
    mac_address: Optional[str] = None
    os_info: Optional[str] = None
    owner_id: Optional[int] = None
    department: Optional[str] = None
    status: str = "online"

class DeviceCreate(DeviceBase):
    pass

class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    device_type: Optional[str] = None
    ip_address: Optional[str] = None
    mac_address: Optional[str] = None
    os_info: Optional[str] = None
    owner_id: Optional[int] = None
    department: Optional[str] = None
    status: Optional[str] = None

class DeviceResponse(DeviceBase):
    id: int
    created_at: datetime
    owner: Optional[UserResponse] = None
    model_config = {"from_attributes": True}


# ─── Contract ─────────────────────────────────────────────
class ContractBase(BaseModel):
    contract_number: str
    software_id: int
    vendor: str
    price: float
    currency: str = "CNY"
    purchase_date: Optional[datetime] = None
    support_period_end: Optional[datetime] = None
    contact_person: Optional[str] = None
    contact_phone: Optional[str] = None
    notes: Optional[str] = None
    status: str = "active"

class ContractCreate(ContractBase):
    pass

class ContractUpdate(BaseModel):
    vendor: Optional[str] = None
    price: Optional[float] = None
    support_period_end: Optional[datetime] = None
    contact_person: Optional[str] = None
    contact_phone: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[str] = None

class ContractResponse(ContractBase):
    id: int
    created_at: datetime
    software: Optional[SoftwareResponse] = None
    model_config = {"from_attributes": True}


# ─── ComplianceRecord ─────────────────────────────────────
class ComplianceRecordBase(BaseModel):
    software_id: Optional[int] = None
    device_id: Optional[int] = None
    user_id: Optional[int] = None
    status: str
    scan_type: str = "manual"
    details: Optional[str] = None
    resolved: bool = False

class ComplianceRecordCreate(ComplianceRecordBase):
    pass

class ComplianceRecordResponse(ComplianceRecordBase):
    id: int
    scan_time: datetime
    software: Optional[SoftwareResponse] = None
    device: Optional[DeviceResponse] = None
    model_config = {"from_attributes": True}


# ─── AuditLog ─────────────────────────────────────────────
class AuditLogResponse(BaseModel):
    id: int
    user_id: Optional[int] = None
    action: str
    entity_type: str
    entity_id: Optional[int] = None
    timestamp: datetime
    details: Optional[str] = None
    ip_address: Optional[str] = None
    user: Optional[UserResponse] = None
    model_config = {"from_attributes": True}


# ─── WarningRule ─────────────────────────────────────────
class WarningRuleBase(BaseModel):
    name: str
    rule_type: str
    condition_type: str
    threshold: float
    notification_method: str
    is_active: bool = True

class WarningRuleCreate(WarningRuleBase):
    pass

class WarningRuleUpdate(BaseModel):
    name: Optional[str] = None
    rule_type: Optional[str] = None
    condition_type: Optional[str] = None
    threshold: Optional[float] = None
    notification_method: Optional[str] = None
    is_active: Optional[bool] = None

class WarningRuleResponse(WarningRuleBase):
    id: int
    created_at: datetime
    model_config = {"from_attributes": True}


# ─── Notification ─────────────────────────────────────────
class NotificationBase(BaseModel):
    title: str
    content: str
    notification_type: str = "info"
    target_user_id: Optional[int] = None

class NotificationCreate(NotificationBase):
    pass

class NotificationResponse(NotificationBase):
    id: int
    is_read: bool
    created_at: datetime
    model_config = {"from_attributes": True}


# ─── Dashboard Stats ─────────────────────────────────────
class DashboardStats(BaseModel):
    total_software: int
    total_licenses: int
    total_devices: int
    total_users: int
    expiring_soon: int
    compliance_rate: float
    violation_count: int
    risk_count: int
