# 企业软件资产管理系统

Enterprise Software Asset Management System - 许可证管理、合规监控、全生命周期资产追踪

## 🛠 技术栈
- **Frontend**: Next.js 14 + Tailwind CSS + Ant Design 5 + Recharts
- **Backend**: FastAPI (Python) + SQLAlchemy + JWT 认证
- **Database**: MySQL 8.0

## 🚀 启动指南 (How to Run)
1. 确保 Docker Desktop 已启动。
2. 在根目录执行：`docker compose up --build`
3. 等待容器启动完成（约 3-5 分钟，含依赖下载）...

## 🔗 服务地址 (Services)
- **前端**: http://localhost:3000
- **后端 API**: http://localhost:8000
- **API 文档**: http://localhost:8000/docs
- **数据库**: localhost:3306 (user: root / password: root)

## 🧪 测试账号
| 账号 | 密码 | 角色 |
|------|------|------|
| admin | 123456 | 系统管理员 |
| auditor | 123456 | 审计员 |
| zhangwei | 123456 | 普通用户（研发部） |

## 📦 功能模块

| 模块 | 功能 |
|------|------|
| 软件资产管理 | 软件信息CRUD、分类管理、生命周期、CSV批量导入 |
| 许可证管理 | 浮动/单机/授权池许可、用量追踪、到期预警 |
| 许可合规监控 | 自动扫描、合规/风险/违规识别、一键解决 |
| 设备管理 | 服务器/PC/VM设备信息、在线状态、用户绑定 |
| 用户管理 | RBAC角色控制（管理员/审计员/用户）、部门管理 |
| 采购合同 | 合同录入、到期提醒、供应商信息 |
| 审计报告 | 操作日志、综合合规报告、数据统计 |
| 通知预警 | 预警规则配置、消息中心、已读管理 |
