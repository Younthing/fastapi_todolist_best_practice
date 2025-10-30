from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.apis.v1.api import api_router
from app.core.config import settings
from app.db.database import engine, Base

# 创建数据库表
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.PROJECT_NAME)

# 配置CORS中间件，允许所有域名访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有域名
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有HTTP方法
    allow_headers=["*"],  # 允许所有请求头
)

# 包含API路由
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def read_root():
    return {"Hello": "World"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}