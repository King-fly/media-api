# API模块导出
from .auth import router as auth_router
from .download import router as download_router
from .tasks import router as tasks_router

# 导出所有路由器
__all__ = [
    "auth_router",
    "download_router",
    "tasks_router"
]