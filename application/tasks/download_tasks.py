import logging
from celery import shared_task
from sqlalchemy.orm import Session

# 导入模型以确保它们被正确加载
from domain.models.user import User
from domain.models.task import Task

from infrastructure.database.database import SessionLocal
from infrastructure.database.sqlite.task_repository import SQLiteTaskRepository
from application.services.media_service import MediaService

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@shared_task
def download_video_task(task_id: str):
    """视频下载任务"""
    logger.info(f"[Celery任务] 开始执行下载视频任务: {task_id}")
    db = SessionLocal()
    try:
        logger.info(f"[Celery任务] 创建任务仓库: {task_id}")
        task_repository = SQLiteTaskRepository(db)
        
        # 验证任务存在
        task = task_repository.get_task_by_id(task_id)
        if not task:
            logger.error(f"[Celery任务] 找不到任务: {task_id}")
            return
        logger.info(f"[Celery任务] 任务存在: {task_id}, 当前状态: {task.status}")
        
        logger.info(f"[Celery任务] 创建媒体服务: {task_id}")
        media_service = MediaService(task_repository)
        
        logger.info(f"[Celery任务] 调用process_video_task: {task_id}")
        media_service.process_video_task(task_id)
        
        # 再次获取任务状态
        updated_task = task_repository.get_task_by_id(task_id)
        logger.info(f"[Celery任务] 任务处理完成: {task_id}, 最终状态: {updated_task.status}")
        
    except Exception as e:
        logger.error(f"[Celery任务] 任务处理失败: {task_id}, 错误: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        logger.info(f"[Celery任务] 关闭数据库连接: {task_id}")
        db.close()


@shared_task
def extract_audio_task(task_id: str):
    """音频提取任务"""
    db = SessionLocal()
    try:
        task_repository = SQLiteTaskRepository(db)
        media_service = MediaService(task_repository)
        media_service.process_audio_task(task_id)
    finally:
        db.close()


@shared_task
def download_thumbnail_task(task_id: str):
    """
    缩略图下载任务
    """
    logger.info(f"[Celery任务] 开始执行缩略图下载任务: {task_id}")
    db = SessionLocal()
    try:
        logger.info(f"[Celery任务] 创建任务仓库: {task_id}")
        task_repository = SQLiteTaskRepository(db)
        
        # 验证任务存在
        task = task_repository.get_task_by_id(task_id)
        if not task:
            logger.error(f"[Celery任务] 找不到任务: {task_id}")
            return
        logger.info(f"[Celery任务] 任务存在: {task_id}, 当前状态: {task.status}")
        
        logger.info(f"[Celery任务] 创建媒体服务: {task_id}")
        media_service = MediaService(task_repository)
        
        logger.info(f"[Celery任务] 调用process_thumbnail_task: {task_id}")
        media_service.process_thumbnail_task(task_id)
        
        # 再次获取任务状态
        updated_task = task_repository.get_task_by_id(task_id)
        logger.info(f"[Celery任务] 任务处理完成: {task_id}, 最终状态: {updated_task.status}")
        
    except Exception as e:
        logger.error(f"[Celery任务] 任务处理失败: {task_id}, 错误: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        logger.info(f"[Celery任务] 关闭数据库连接: {task_id}")
        db.close()