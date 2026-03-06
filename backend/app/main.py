from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from . import models, database
from .database import engine
import logging
import time

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

# Create all tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="企业级软件资产管理系统 API",
    version="1.0.0",
    description="Enterprise Software Asset Management System - 许可证管理、合规监控、资产追踪"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

import os
static_dir = os.path.join(os.path.dirname(__file__), "static")
if not os.path.exists(static_dir):
    os.makedirs(static_dir)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

from .routers import assets, licenses, compliance, users_devices, contracts, audits, alerts, auth

app.include_router(auth.router)
app.include_router(assets.router)
app.include_router(licenses.router)
app.include_router(compliance.router)
app.include_router(users_devices.router)
app.include_router(contracts.router)
app.include_router(audits.router)
app.include_router(alerts.router)


@app.get("/")
def read_root():
    return {"message": "企业级软件资产管理系统 API 运行中", "version": "1.0.0"}


@app.on_event("startup")
def startup_event():
    logger.info("系统启动中，等待数据库就绪...")
    max_retries = 10
    for i in range(max_retries):
        try:
            db = database.SessionLocal()
            db.execute(database.engine.dialect.has_table.__func__ if False else models.User.__table__.select().limit(1))
            db.close()
            break
        except Exception as e:
            if i < max_retries - 1:
                logger.warning(f"数据库连接失败，5秒后重试 ({i+1}/{max_retries}): {e}")
                time.sleep(5)
            else:
                logger.error(f"数据库连接失败，放弃重试: {e}")

    try:
        db = database.SessionLocal()
        from .seed import seed_database
        seed_database(db)
        db.close()
    except Exception as e:
        logger.error(f"种子数据初始化失败: {e}")
