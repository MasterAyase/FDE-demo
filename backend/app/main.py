"""FastAPI 应用入口。

启动命令（在 backend 目录下）：
    python -m uvicorn app.main:app --reload --port 8000
或者直接：
    python run.py
接口文档（Swagger）：http://127.0.0.1:8000/docs
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import CORS_ORIGINS
from .database import Base, SessionLocal, engine, ensure_columns
from .routers import admin, auth, demands, orders, public
from .seed import seed_data


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时：建表 + 旧库补列 + 首次启动灌演示数据
    Base.metadata.create_all(bind=engine)
    ensure_columns()
    with SessionLocal() as db:
        seed_data(db)
    yield


app = FastAPI(
    title="开发者协同服务平台 API",
    description="门户展示 / 系统管理员 / 需求方 / 接单方 四类角色的接口服务",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(public.router)
app.include_router(demands.router)
app.include_router(orders.router)
app.include_router(admin.router)


@app.get("/api/health", tags=["health"])
def health():
    return {"status": "ok"}
