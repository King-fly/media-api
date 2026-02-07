import os
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel

from domain.models.user import User
from domain.models.task import Task
from infrastructure.database.database import get_db
from infrastructure.database.sqlite.task_repository import SQLiteTaskRepository
from application.services.media_service import MediaService
from api.dependencies import get_current_active_user

# 创建路由器
router = APIRouter(prefix="/api/tasks", tags=["tasks"])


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
class TaskDetailResponse(BaseModel):
    task_id: str
    status: str
    url: str
    task_type: str
    quality: Optional[str] = None
    file_path: Optional[str] = None
    error_message: Optional[str] = None
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class TaskListResponse(BaseModel):
    task_id: str
    status: str
    url: str
    task_type: str
    quality: Optional[str] = None
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class TaskListPaginatedResponse(BaseModel):
    total: int
    page: int
    limit: int
    tasks: List[TaskListResponse]


@router.get("/{task_id}", response_model=TaskDetailResponse)
def get_task_status(
    task_id: str,
    current_user: User = Depends(get_current_active_user),
    media_service: MediaService = Depends(get_media_service)
):
    """
    获取任务状态
    """
    # 获取任务
    task = media_service.get_task_by_id(task_id)
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    # 检查任务是否属于当前用户
    if task.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # 转换为响应模型
    return TaskDetailResponse(
        task_id=task.id,
        status=task.status,
        url=task.url,
        task_type=task.task_type,
        quality=task.quality,
        file_path=task.file_path,
        error_message=task.error_message,
        created_at=task.created_at.isoformat(),
        updated_at=task.updated_at.isoformat()
    )


@router.get("", response_model=TaskListPaginatedResponse)
def get_user_tasks(
    status: Optional[str] = Query(None, description="Filter by task status"),
    type: Optional[str] = Query(None, description="Filter by task type"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    current_user: User = Depends(get_current_active_user),
    media_service: MediaService = Depends(get_media_service)
):
    """
    获取用户任务列表
    """
    # 获取任务列表
    tasks, total = media_service.get_user_tasks(
        user_id=current_user.id,
        status=status,
        task_type=type,
        page=page,
        limit=limit
    )
    
    # 转换为响应模型
    task_list = [
        TaskListResponse(
            task_id=task.id,
            status=task.status,
            url=task.url,
            task_type=task.task_type,
            quality=task.quality,
            created_at=task.created_at.isoformat(),
            updated_at=task.updated_at.isoformat()
        )
        for task in tasks
    ]
    
    return TaskListPaginatedResponse(
        total=total,
        page=page,
        limit=limit,
        tasks=task_list
    )


@router.get("/{task_id}/download")
def download_file(
    task_id: str,
    current_user: User = Depends(get_current_active_user),
    media_service: MediaService = Depends(get_media_service)
):
    """
    下载完成的文件
    """
    # 获取任务
    task = media_service.get_task_by_id(task_id)
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    # 检查任务是否属于当前用户
    if task.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # 检查任务状态
    if task.status != "COMPLETED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Task not completed"
        )
    
    # 检查文件是否存在
    if not task.file_path or not os.path.exists(task.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # 获取文件名
    filename = os.path.basename(task.file_path)
    
    # 根据任务类型设置MIME类型
    media_type = None
    if task.task_type == "video":
        media_type = "video/mp4"
    elif task.task_type == "audio":
        media_type = "audio/mpeg"
    elif task.task_type == "thumbnail":
        media_type = "image/jpeg"
    
    # 返回文件
    return FileResponse(
        path=task.file_path,
        filename=filename,
        media_type=media_type
    )