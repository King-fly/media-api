import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

# 配置日志
logger = logging.getLogger(__name__)

# 导入Celery应用和任务
from celery_app import celery_app
logger.info(f"[API] Celery应用配置: broker={celery_app.conf.broker_url}, backend={celery_app.conf.result_backend}")

# 导入其他依赖
from domain.models.user import User
from infrastructure.database.database import get_db
from infrastructure.database.sqlite.task_repository import SQLiteTaskRepository
from application.services.media_service import MediaService
from api.dependencies import get_current_active_user

# 创建路由器
router = APIRouter(prefix="/api/download", tags=["download"])


def get_media_service(db: Session = Depends(get_db)) -> MediaService:
    """
    获取MediaService实例的依赖注入函数
    
    Args:
        db: 数据库会话
        
    Returns:
        MediaService: MediaService实例
    """
    task_repository = SQLiteTaskRepository(db)
    return MediaService(task_repository)

# 请求和响应模型
class DownloadVideoRequest(BaseModel):
    url: str
    quality: Optional[str] = None


class DownloadAudioRequest(BaseModel):
    url: str


class DownloadThumbnailRequest(BaseModel):
    url: str


class TaskResponse(BaseModel):
    task_id: str
    status: str
    task_type: str
    url: str
    quality: Optional[str] = None
    created_at: Optional[str] = None
    file_path: Optional[str] = None
    error_message: Optional[str] = None


def _send_celery_task(task_id: str, task_name: str) -> None:
    """
    发送任务到Celery队列的通用函数
    
    Args:
        task_id: 任务ID
        task_name: Celery任务名称
    """
    logger.info(f"[API] 发送{task_name}任务到Celery: {task_id}")
    try:
        # 使用send_task方法直接发送任务
        result = celery_app.send_task(f'application.tasks.download_tasks.{task_name}', args=[task_id])
        logger.info(f"[API] 直接发送任务成功，任务ID: {result.id}")
    except Exception as e:
        logger.error(f"[API] 直接发送任务失败: {str(e)}")
        import traceback
        traceback.print_exc()


@router.post("/video", response_model=TaskResponse)
def download_video(
    request: DownloadVideoRequest,
    current_user: User = Depends(get_current_active_user),
    media_service: MediaService = Depends(get_media_service)
):
    """
    下载视频
    """
    try:
        # 创建任务
        task = media_service.create_video_task(
            user_id=current_user.id,
            url=request.url,
            quality=request.quality
        )
        
        # 发送任务到Celery队列
        _send_celery_task(task.id, 'download_video_task')
        
        return TaskResponse(
            task_id=task.id,
            status=task.status,
            task_type=task.task_type,
            url=task.url,
            quality=task.quality,
            created_at=str(task.created_at),
            file_path=task.file_path,
            error_message=task.error_message
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/audio", response_model=TaskResponse)
def extract_audio(
    request: DownloadAudioRequest,
    current_user: User = Depends(get_current_active_user),
    media_service: MediaService = Depends(get_media_service)
):
    """
    提取音频
    """
    try:
        # 创建任务
        task = media_service.create_audio_task(
            user_id=current_user.id,
            url=request.url
        )
        
        # 发送任务到Celery队列
        _send_celery_task(task.id, 'extract_audio_task')
        
        return TaskResponse(
            task_id=task.id,
            status=task.status,
            task_type=task.task_type,
            url=task.url,
            quality=task.quality,
            created_at=str(task.created_at),
            file_path=task.file_path,
            error_message=task.error_message
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/thumbnail", response_model=TaskResponse)
def download_thumbnail(
    request: DownloadThumbnailRequest,
    current_user: User = Depends(get_current_active_user),
    media_service: MediaService = Depends(get_media_service)
):
    """
    下载缩略图
    """
    try:
        # 创建任务
        task = media_service.create_thumbnail_task(
            user_id=current_user.id,
            url=request.url
        )
        
        # 发送任务到Celery队列
        _send_celery_task(task.id, 'download_thumbnail_task')
        
        return TaskResponse(
            task_id=task.id,
            status=task.status,
            task_type=task.task_type,
            url=task.url,
            quality=task.quality,
            created_at=str(task.created_at),
            file_path=task.file_path,
            error_message=task.error_message
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )