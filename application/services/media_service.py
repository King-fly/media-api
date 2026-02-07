import uuid
import time
import logging
from typing import Optional, Tuple

from domain.models.task import Task
from domain.repositories.task_repository import TaskRepository
from infrastructure.media.yt_downloader import yt_downloader

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MediaService:
    """媒体服务"""
    
    def __init__(self, task_repository: TaskRepository):
        self.task_repository = task_repository
    
    def create_video_task(self, user_id: int, url: str, quality: Optional[str] = None) -> Task:
        """
        创建视频下载任务
        
        Args:
            user_id: 用户ID
            url: 视频URL
            quality: 视频质量
        
        Returns:
            Task: 创建的任务
        """
        # 创建任务
        task = Task(
            id=str(uuid.uuid4()),
            user_id=user_id,
            url=url,
            task_type="video",
            quality=quality,
            status="PENDING"
        )
        
        # 保存任务
        return self.task_repository.create_task(task)
    
    def create_audio_task(self, user_id: int, url: str) -> Task:
        """
        创建音频提取任务
        
        Args:
            user_id: 用户ID
            url: 视频URL
        
        Returns:
            Task: 创建的任务
        """
        # 创建任务
        task = Task(
            id=str(uuid.uuid4()),
            user_id=user_id,
            url=url,
            task_type="audio",
            status="PENDING"
        )
        
        # 保存任务
        return self.task_repository.create_task(task)
    
    def create_thumbnail_task(self, user_id: int, url: str) -> Task:
        """
        创建缩略图下载任务
        
        Args:
            user_id: 用户ID
            url: 视频URL
        
        Returns:
            Task: 创建的任务
        """
        # 创建任务
        task = Task(
            id=str(uuid.uuid4()),
            user_id=user_id,
            url=url,
            task_type="thumbnail",
            status="PENDING"
        )
        
        # 保存任务
        return self.task_repository.create_task(task)
    
    def get_task_by_id(self, task_id: str) -> Optional[Task]:
        """
        通过ID获取任务
        
        Args:
            task_id: 任务ID
        
        Returns:
            Optional[Task]: 任务，如果不存在则返回None
        """
        return self.task_repository.get_task_by_id(task_id)
    
    def get_user_tasks(
        self, 
        user_id: int, 
        status: Optional[str] = None, 
        task_type: Optional[str] = None,
        page: int = 1, 
        limit: int = 10
    ) -> Tuple[list, int]:
        """
        获取用户的任务列表
        
        Args:
            user_id: 用户ID
            status: 任务状态过滤
            task_type: 任务类型过滤
            page: 页码
            limit: 每页数量
        
        Returns:
            Tuple[list, int]: (任务列表, 总数量)
        """
        # 计算偏移量
        skip = (page - 1) * limit
        
        # 获取任务列表
        tasks = self.task_repository.get_tasks_by_user_id(
            user_id=user_id,
            status=status,
            task_type=task_type,
            skip=skip,
            limit=limit
        )
        
        # 获取总数量
        total = self.task_repository.count_tasks_by_user_id(
            user_id=user_id,
            status=status,
            task_type=task_type
        )
        
        return tasks, total
    
    def process_video_task(self, task_id: str) -> None:
        """
        处理视频下载任务
        
        Args:
            task_id: 任务ID
        """
        logger.info(f"[MediaService] 开始处理视频下载任务: {task_id}")
        
        # 获取任务
        task = self.task_repository.get_task_by_id(task_id)
        if not task:
            logger.warning(f"[MediaService] 视频下载任务ID {task_id} 不存在")
            return
        
        logger.info(f"[MediaService] 任务信息: URL={task.url}, 当前状态={task.status}, 质量={task.quality}")
        
        try:
            # 更新任务状态为处理中
            logger.info(f"[MediaService] 设置任务状态为PROCESSING: {task_id}")
            task.status = "PROCESSING"
            updated_task = self.task_repository.update_task(task)
            logger.info(f"[MediaService] 任务状态已更新: {task_id}, 新状态={updated_task.status}")
            
            # 实际下载视频
            logger.info(f"[MediaService] 开始下载视频: {task.url}")
            from infrastructure.media.yt_downloader import yt_downloader
            file_path, filename = yt_downloader.download_video(task.url, task.quality)
            logger.info(f"[MediaService] 视频下载完成，文件路径: {file_path}")
            
            # 更新任务状态为完成
            logger.info(f"[MediaService] 设置任务状态为COMPLETED: {task_id}")
            updated_task.status = "COMPLETED"
            updated_task.file_path = file_path
            final_task = self.task_repository.update_task(updated_task)
            logger.info(f"[MediaService] 任务状态已更新: {task_id}, 最终状态={final_task.status}, 文件路径={final_task.file_path}")
            
            # 验证更新
            verify_task = self.task_repository.get_task_by_id(task_id)
            logger.info(f"[MediaService] 从数据库验证任务状态: {verify_task.status}")
            
        except Exception as e:
            # 更新任务状态为失败
            logger.error(f"[MediaService] 下载视频失败: {str(e)}")
            task.status = "FAILED"
            task.error_message = str(e)
            self.task_repository.update_task(task)
            
            logger.error(f"[MediaService] 视频下载任务 {task_id} 失败: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def process_audio_task(self, task_id: str) -> None:
        """
        处理音频提取任务
        
        Args:
            task_id: 任务ID
        """
        logger.info(f"[MediaService] 开始处理音频提取任务: {task_id}")
        
        # 获取任务
        task = self.task_repository.get_task_by_id(task_id)
        if not task:
            logger.warning(f"[MediaService] 音频提取任务ID {task_id} 不存在")
            return
        
        logger.info(f"[MediaService] 任务信息: URL={task.url}, 当前状态={task.status}")
        
        try:
            # 更新任务状态为处理中
            logger.info(f"[MediaService] 设置任务状态为PROCESSING: {task_id}")
            task.status = "PROCESSING"
            updated_task = self.task_repository.update_task(task)
            logger.info(f"[MediaService] 任务状态已更新: {task_id}, 新状态={updated_task.status}")
            
            # 实际提取音频
            logger.info(f"[MediaService] 开始提取音频: {task.url}")
            from infrastructure.media.yt_downloader import yt_downloader
            file_path, filename = yt_downloader.extract_audio(task.url)
            logger.info(f"[MediaService] 音频提取完成，文件路径: {file_path}")
            
            # 更新任务状态为完成
            logger.info(f"[MediaService] 设置任务状态为COMPLETED: {task_id}")
            updated_task.status = "COMPLETED"
            updated_task.file_path = file_path
            final_task = self.task_repository.update_task(updated_task)
            logger.info(f"[MediaService] 任务状态已更新: {task_id}, 最终状态={final_task.status}, 文件路径={final_task.file_path}")
            
            # 验证更新
            verify_task = self.task_repository.get_task_by_id(task_id)
            logger.info(f"[MediaService] 从数据库验证任务状态: {verify_task.status}")
            
        except Exception as e:
            # 更新任务状态为失败
            logger.error(f"[MediaService] 音频提取失败: {str(e)}")
            task.status = "FAILED"
            task.error_message = str(e)
            self.task_repository.update_task(task)
            
            logger.error(f"[MediaService] 音频提取任务 {task_id} 失败: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def process_thumbnail_task(self, task_id: str) -> None:
        """
        处理缩略图下载任务
        
        Args:
            task_id: 任务ID
        """
        logger.info(f"[MediaService] 开始处理缩略图下载任务: {task_id}")
        
        # 获取任务
        task = self.task_repository.get_task_by_id(task_id)
        if not task:
            logger.warning(f"[MediaService] 缩略图下载任务ID {task_id} 不存在")
            return
        
        logger.info(f"[MediaService] 任务信息: URL={task.url}, 当前状态={task.status}")
        
        try:
            # 更新任务状态为处理中
            logger.info(f"[MediaService] 设置任务状态为PROCESSING: {task_id}")
            task.status = "PROCESSING"
            updated_task = self.task_repository.update_task(task)
            logger.info(f"[MediaService] 任务状态已更新: {task_id}, 新状态={updated_task.status}")
            
            # 实际下载缩略图
            logger.info(f"[MediaService] 开始下载缩略图: {task.url}")
            from infrastructure.media.yt_downloader import yt_downloader
            file_path, filename = yt_downloader.download_thumbnail(task.url)
            logger.info(f"[MediaService] 缩略图下载完成，文件路径: {file_path}")
            
            # 更新任务状态为完成
            logger.info(f"[MediaService] 设置任务状态为COMPLETED: {task_id}")
            updated_task.status = "COMPLETED"
            updated_task.file_path = file_path
            final_task = self.task_repository.update_task(updated_task)
            logger.info(f"[MediaService] 任务状态已更新: {task_id}, 最终状态={final_task.status}, 文件路径={final_task.file_path}")
            
            # 验证更新
            verify_task = self.task_repository.get_task_by_id(task_id)
            logger.info(f"[MediaService] 从数据库验证任务状态: {verify_task.status}")
            
        except Exception as e:
            # 更新任务状态为失败
            logger.error(f"[MediaService] 缩略图下载失败: {str(e)}")
            task.status = "FAILED"
            task.error_message = str(e)
            self.task_repository.update_task(task)
            
            logger.error(f"[MediaService] 缩略图下载任务 {task_id} 失败: {str(e)}")
            import traceback
            traceback.print_exc()