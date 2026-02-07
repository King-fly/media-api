from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config.settings import settings
from infrastructure.database.database import engine, Base
from api import auth_router, download_router, tasks_router

# 创建数据库表
Base.metadata.create_all(bind=engine)

# 创建FastAPI应用
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="自媒体/内容创作API - 基于yt-dlp的视频下载和处理服务",
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该设置为特定的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth_router)
app.include_router(download_router)
app.include_router(tasks_router)


@app.get("/")
def root():
    """根路径"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "description": "自媒体/内容创作API - 基于yt-dlp的视频下载和处理服务",
        "docs": "/docs",
    }


@app.get("/health")
def health_check():
    """健康检查"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)