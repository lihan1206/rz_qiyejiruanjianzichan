from sqlalchemy.orm import Session
from . import models
from passlib.context import CryptContext
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def seed_database(db: Session):
    if db.query(models.User).count() > 0:
        logger.info("数据库已有数据，跳过初始化。")
        return

    logger.info("开始初始化种子数据...")

    # ─── Users ───────────────────────────────────────────────
    # Using a simple common password "123456" for all test accounts
    common_password = pwd_context.hash("123456")
    users_data = [
        {"username": "admin", "full_name": "系统管理员", "email": "admin@company.com", "department": "IT部", "role": "admin"},
        {"username": "auditor", "full_name": "李审计", "email": "auditor@company.com", "department": "审计部", "role": "auditor"},
        {"username": "zhangwei", "full_name": "张伟", "email": "zhangwei@company.com", "department": "研发部", "role": "user"},
        {"username": "wangfang", "full_name": "王芳", "email": "wangfang@company.com", "department": "财务部", "role": "user"},
        {"username": "liuyang", "full_name": "刘洋", "email": "liuyang@company.com", "department": "销售部", "role": "user"},
        {"username": "chenling", "full_name": "陈玲", "email": "chenling@company.com", "department": "人事部", "role": "user"},
        {"username": "zhaoming", "full_name": "赵明", "email": "zhaoming@company.com", "department": "运维部", "role": "user"},
        {"username": "sunhui", "full_name": "孙慧", "email": "sunhui@company.com", "department": "产品部", "role": "user"},
    ]
    users = []
    for u in users_data:
        user = models.User(
            username=u["username"],
            full_name=u["full_name"],
            email=u["email"],
            department=u["department"],
            role=u["role"],
            hashed_password=common_password,
        )
        db.add(user)
        users.append(user)
    db.commit()
    for u in users:
        db.refresh(u)

    # ─── Software ─────────────────────────────────────────────────
    softwares_data = [
        {"name": "Microsoft Office 365", "version": "2023", "vendor": "微软", "category": "办公软件", "description": "企业办公套件，含Word、Excel、PowerPoint等", "status": "active", "lifecycle_status": "deployed"},
        {"name": "AutoCAD 2024", "version": "2024", "vendor": "Autodesk", "category": "设计软件", "description": "专业工程制图与设计软件", "status": "active", "lifecycle_status": "deployed"},
        {"name": "Oracle Database 19c", "version": "19c", "vendor": "Oracle", "category": "数据库", "description": "企业级关系型数据库管理系统", "status": "active", "lifecycle_status": "deployed"},
        {"name": "IntelliJ IDEA Ultimate", "version": "2024.1", "vendor": "JetBrains", "category": "开发工具", "description": "Java及多语言集成开发环境", "status": "active", "lifecycle_status": "deployed"},
        {"name": "Adobe Creative Cloud", "version": "2024", "vendor": "Adobe", "category": "设计软件", "description": "创意设计软件订阅套件", "status": "active", "lifecycle_status": "deployed"},
        {"name": "Symantec Endpoint Protection", "version": "14.3", "vendor": "Broadcom", "category": "安全软件", "description": "企业级终端安全防护软件", "status": "active", "lifecycle_status": "deployed"},
        {"name": "SAP ERP", "version": "S/4HANA 2023", "vendor": "SAP", "category": "企业管理", "description": "企业资源规划管理系统", "status": "active", "lifecycle_status": "deployed"},
        {"name": "Tableau Desktop", "version": "2024.1", "vendor": "Salesforce", "category": "数据分析", "description": "商业智能与数据可视化工具", "status": "active", "lifecycle_status": "deployed"},
        {"name": "GitLab Enterprise", "version": "16.9", "vendor": "GitLab", "category": "开发工具", "description": "代码托管与DevOps平台", "status": "active", "lifecycle_status": "deployed"},
        {"name": "Slack Business+", "version": "4.38", "vendor": "Salesforce", "category": "协作工具", "description": "企业即时通讯与协作平台", "status": "active", "lifecycle_status": "deployed"},
        {"name": "Windows Server 2022", "version": "2022", "vendor": "微软", "category": "操作系统", "description": "企业服务器操作系统", "status": "active", "lifecycle_status": "deployed"},
        {"name": "VMware vSphere", "version": "8.0", "vendor": "VMware", "category": "虚拟化", "description": "企业级服务器虚拟化平台", "status": "active", "lifecycle_status": "deployed"},
        {"name": "Jira Software", "version": "Cloud", "vendor": "Atlassian", "category": "项目管理", "description": "敏捷项目管理与缺陷跟踪", "status": "active", "lifecycle_status": "deployed"},
        {"name": "Cisco AnyConnect", "version": "5.0", "vendor": "Cisco", "category": "网络安全", "description": "企业VPN远程接入客户端", "status": "active", "lifecycle_status": "deployed"},
        {"name": "Matlab R2024", "version": "R2024a", "vendor": "MathWorks", "category": "开发工具", "description": "数值计算与科学编程环境", "status": "active", "lifecycle_status": "deployed"},
        {"name": "Visio Professional", "version": "2021", "vendor": "微软", "category": "办公软件", "description": "业务流程图与网络拓扑绘制工具", "status": "active", "lifecycle_status": "deployed"},
        {"name": "Sophos Intercept X", "version": "2024", "vendor": "Sophos", "category": "安全软件", "description": "次世代端点防护与响应平台", "status": "active", "lifecycle_status": "deployed"},
        {"name": "SQL Server 2022", "version": "2022", "vendor": "微软", "category": "数据库", "description": "关系型数据库管理系统", "status": "active", "lifecycle_status": "deployed"},
        {"name": "Adobe Acrobat Pro", "version": "2024", "vendor": "Adobe", "category": "办公软件", "description": "PDF创建、编辑与管理工具", "status": "inactive", "lifecycle_status": "retired"},
        {"name": "Lotus Notes", "version": "9.0", "vendor": "IBM", "category": "协作工具", "description": "电子邮件与协作平台（已停用）", "status": "inactive", "lifecycle_status": "discontinued"},
        {"name": "Kingsoft WPS Office", "version": "2023", "vendor": "金山办公", "category": "办公软件", "description": "国产办公软件套件", "status": "active", "lifecycle_status": "deployed"},
        {"name": "XMind Pro", "version": "2024", "vendor": "XMind", "category": "办公软件", "description": "思维导图与视觉呈现工具", "status": "active", "lifecycle_status": "deployed"},
        {"name": "Postman Enterprise", "version": "10.0", "vendor": "Postman", "category": "开发工具", "description": "API开发与测试平台", "status": "active", "lifecycle_status": "deployed"},
        {"name": "Navicat Premium", "version": "16.2", "vendor": "PremiumSoft", "category": "数据库", "description": "多连数据库管理工具", "status": "active", "lifecycle_status": "deployed"},
        {"name": "Sangfor SSL VPN", "version": "7.6", "vendor": "深信服", "category": "网络安全", "description": "国产SSL VPN接入系统", "status": "active", "lifecycle_status": "deployed"},
    ]
    softwares = []
    for s in softwares_data:
        sw = models.Software(**s)
        db.add(sw)
        softwares.append(sw)
    db.commit()
    for s in softwares:
        db.refresh(s)

    # ─── Licenses ─────────────────────────────────────────────────
    now = datetime.utcnow()
    doc_img = "/static/license_sample.png"
    
    licenses_data = [
        {"software_id": softwares[0].id, "license_type": "浮动许可", "quantity": 200, "used_quantity": 178, "expiry_date": now + timedelta(days=45), "auth_method": "用户", "license_key": "OFFICE-2023-ENT-XXXXX-XXXXX", "serial_number": "SN-MS-2023-001", "status": "valid", "auth_file_url": doc_img},
        {"software_id": softwares[1].id, "license_type": "单机许可", "quantity": 20, "used_quantity": 18, "expiry_date": now + timedelta(days=210), "auth_method": "设备", "license_key": "ACAD-2024-SN-XXXXX-XXXXX", "serial_number": "SN-AD-2024-002", "status": "valid", "auth_file_url": doc_img},
        {"software_id": softwares[2].id, "license_type": "浮动授权池", "quantity": 50, "used_quantity": 48, "expiry_date": now + timedelta(days=25), "auth_method": "IP", "license_key": "ORA-19C-ENT-XXXXX-XXXXX", "serial_number": "SN-OR-19C-003", "status": "valid"},
        {"software_id": softwares[3].id, "license_type": "浮动许可", "quantity": 80, "used_quantity": 72, "expiry_date": now + timedelta(days=365), "auth_method": "用户", "license_key": "IDEA-ULT-2024-XXXXX-XXXXX", "serial_number": "SN-JB-2024-004", "status": "valid"},
        {"software_id": softwares[4].id, "license_type": "浮动许可", "quantity": 30, "used_quantity": 28, "expiry_date": now + timedelta(days=18), "auth_method": "用户", "license_key": "ADOBE-CC-ENT-XXXXX-XXXXX", "serial_number": "SN-AB-2024-005", "status": "valid", "auth_file_url": doc_img},
        {"software_id": softwares[20].id, "license_type": "浮动许可", "quantity": 500, "used_quantity": 450, "expiry_date": now + timedelta(days=120), "auth_method": "用户", "license_key": "WPS-PRO-2023-XXXXX", "serial_number": "SN-KS-2023-099", "status": "valid"},
        {"software_id": softwares[24].id, "license_type": "浮动授权池", "quantity": 100, "used_quantity": 98, "expiry_date": now + timedelta(days=10), "auth_method": "IP", "license_key": "SF-VPN-76-XXXXX", "serial_number": "SN-SF-2024-V1", "status": "valid"},
        {"software_id": softwares[13].id, "license_type": "单机许可", "quantity": 200, "used_quantity": 198, "expiry_date": now + timedelta(days=150), "auth_method": "设备", "license_key": "CISCO-VPN-5-XXXXX-XXXXX", "serial_number": "SN-CS-50-014", "status": "valid"},
        {"software_id": softwares[15].id, "license_type": "单机许可", "quantity": 15, "used_quantity": 12, "expiry_date": now - timedelta(days=10), "auth_method": "设备", "license_key": "VISIO-PRO-2021-XXXXX", "serial_number": "SN-MS-VS-015", "status": "expired"},
    ]
    for lic in licenses_data:
        db.add(models.License(**lic))
    db.commit()

    # ─── Devices ──────────────────────────────────────────────────
    devices_data = [
        {"name": "APP-SERVER-01", "device_type": "服务器", "ip_address": "192.168.1.10", "mac_address": "AA:BB:CC:DD:EE:01", "os_info": "Windows Server 2022", "owner_id": users[6].id, "department": "运维部", "status": "online"},
        {"name": "DB-SERVER-01", "device_type": "服务器", "ip_address": "192.168.1.11", "mac_address": "AA:BB:CC:DD:EE:02", "os_info": "CentOS 8", "owner_id": users[6].id, "department": "运维部", "status": "online"},
        {"name": "DEV-PC-ZHANGWEI", "device_type": "PC", "ip_address": "192.168.2.101", "mac_address": "AA:BB:CC:DD:EE:03", "os_info": "Windows 11 Pro", "owner_id": users[2].id, "department": "研发部", "status": "online"},
        {"name": "DEV-LAPTOP-LIUYANG", "device_type": "笔记本", "ip_address": "192.168.2.105", "mac_address": "AA:BB:CC:DD:EE:04", "os_info": "macOS Sonoma", "owner_id": users[4].id, "department": "销售部", "status": "online"},
        {"name": "FIN-PC-WANGFANG", "device_type": "PC", "ip_address": "192.168.3.201", "mac_address": "AA:BB:CC:DD:EE:05", "os_info": "Windows 11 Pro", "owner_id": users[3].id, "department": "财务部", "status": "online"},
        {"name": "VM-TEST-001", "device_type": "虚拟机", "ip_address": "192.168.4.50", "mac_address": "AA:BB:CC:DD:EE:06", "os_info": "Ubuntu 22.04", "owner_id": users[6].id, "department": "运维部", "status": "online"},
        {"name": "PROD-SERVER-AI", "device_type": "服务器", "ip_address": "10.0.0.51", "mac_address": "CC:DD:EE:FF:00:11", "os_info": "RHEL 9.2", "owner_id": users[6].id, "department": "运维部", "status": "online"},
    ]
    for dev in devices_data:
        db.add(models.Device(**dev))
    db.commit()

    # ─── Contracts ────────────────────────────────────────────────
    contracts_data = [
        {"contract_number": "CNT-2024-001", "software_id": softwares[0].id, "vendor": "微软中国", "price": 450000.0, "purchase_date": now - timedelta(days=300), "support_period_end": now + timedelta(days=65), "contact_person": "王经理", "contact_phone": "010-88888888", "status": "active", "attachment_url": doc_img},
        {"contract_number": "CNT-2024-002", "software_id": softwares[1].id, "vendor": "Autodesk代理商", "price": 180000.0, "purchase_date": now - timedelta(days=200), "support_period_end": now + timedelta(days=210), "contact_person": "李总监", "contact_phone": "021-99999999", "status": "active"},
        {"contract_number": "CNT-2023-003", "software_id": softwares[2].id, "vendor": "Oracle中国", "price": 850000.0, "purchase_date": now - timedelta(days=340), "support_period_end": now + timedelta(days=25), "contact_person": "张顾问", "contact_phone": "010-77777777", "status": "active"},
        {"contract_number": "CNT-KH-2024-11", "software_id": softwares[20].id, "vendor": "金山办公合作伙伴", "price": 50000.0, "purchase_date": now - timedelta(days=60), "support_period_end": now + timedelta(days=305), "contact_person": "赵晓明", "contact_phone": "13800138000", "status": "active"},
        {"contract_number": "CNT-SF-2024-01", "software_id": softwares[24].id, "vendor": "深信服科技", "price": 120000.0, "purchase_date": now - timedelta(days=15), "support_period_end": now + timedelta(days=350), "contact_person": "刘经理", "contact_phone": "0755-22223333", "status": "active", "attachment_url": doc_img},
    ]
    for ct in contracts_data:
        db.add(models.Contract(**ct))
    db.commit()

    # ─── Compliance Records ───────────────────────────────────────
    now_ts = datetime.utcnow()
    compliance_data = [
        {"software_id": softwares[0].id, "status": "compliant", "scan_type": "auto", "details": "Office 365 许可使用正常，使用率89%（178/200）", "scan_time": now_ts},
        {"software_id": softwares[2].id, "status": "risk", "scan_type": "auto", "details": "Oracle 数据库许可使用率96%（48/50），接近上限", "scan_time": now_ts},
        {"software_id": softwares[24].id, "status": "risk", "scan_type": "auto", "details": "深信服 VPN 许可接近上限，当前使用 98/100", "scan_time": now_ts},
        {"software_id": softwares[13].id, "status": "violation", "scan_type": "manual", "details": "Cisco VPN 发现 198 个安装点，超出授权池限制", "scan_time": now_ts},
        {"software_id": softwares[15].id, "status": "violation", "scan_type": "manual", "details": "Visio 许可已过期（-10天），仍有 12 台设备活跃", "scan_time": now_ts},
    ]
    for cr in compliance_data:
        db.add(models.ComplianceRecord(**cr))
    db.commit()

    # ─── Audit Logs ───────────────────────────────────────────────
    audit_data = [
        {"user_id": users[0].id, "action": "系统登录", "entity_type": "Auth", "entity_id": users[0].id, "details": "管理员登录系统", "ip_address": "192.168.1.5"},
        {"user_id": users[6].id, "action": "添加设备", "entity_type": "Device", "entity_id": 7, "details": "新增生产服务器 PROD-SERVER-AI", "ip_address": "10.0.0.51"},
        {"user_id": users[0].id, "action": "录入合同", "entity_type": "Contract", "entity_id": 5, "details": "录入深信服 VPN 采购合同 CNT-SF-2024-01", "ip_address": "192.168.1.5"},
    ]
    for al in audit_data:
        db.add(models.AuditLog(**al))
    db.commit()

    # ─── Warning Rules ────────────────────────────────────────────
    rules_data = [
        {"name": "许可证到期30天预警", "rule_type": "license_expiry", "condition_type": "lt", "threshold": 30, "notification_method": "email", "is_active": True},
        {"name": "许可使用率95%告警", "rule_type": "usage_rate", "condition_type": "gt", "threshold": 95.0, "notification_method": "email", "is_active": True},
    ]
    for r in rules_data:
        db.add(models.WarningRule(**r))
    db.commit()

    # ─── Notifications ────────────────────────────────────────────
    notifications_data = [
        {"title": "🚨 深信服 VPN 许可即将用尽", "content": "深信服 SSL VPN 许可使用率已达 98%，仅剩 2 个空余额度，请尽快处理。", "notification_type": "error", "is_read": False},
        {"title": "⚠️ Oracle Database 许可使用率过高", "content": "Oracle Database 19c 许可使用率已达 96%，面临合规风险。", "notification_type": "warning", "is_read": False},
        {"title": "✅ 季度合规扫描已完成", "content": "2024年第一季度系统全量合规扫描已完成，报表已生成。", "notification_type": "info", "is_read": False},
    ]
    for n in notifications_data:
        db.add(models.Notification(**n))
    db.commit()

    logger.info("✅ 种子数据初始化完成！")
