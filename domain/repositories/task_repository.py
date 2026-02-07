from typing import Optional, List
from datetime import datetime

from domain.models.task import Task


class TaskRepository:
    """任务仓库接口"""
    
    def create_task(self, task: Task) -> Task:
        """创建新任务"""
        raise NotImplementedError
    
    def get_task_by_id(self, task_id: str) -> Optional[Task]:
        """通过ID获取任务"""
        raise NotImplementedError
    
    def get_tasks_by_user_id(
        self, 
        user_id: int, 
        status: Optional[str] = None, 
        task_type: Optional[str] = None,
        skip: int = 0, 
        limit: int = 10
    ) -> List[Task]:
        """获取用户的任务列表"""
        raise NotImplementedError
    
    def count_tasks_by_user_id(
        self, 
        user_id: int, 
        status: Optional[str] = None, 
        task_type: Optional[str] = None
    ) -> int:
        """统计用户的任务数量"""
        raise NotImplementedError
    
    def update_task(self, task: Task) -> Task:
        """更新任务信息"""
        raise NotImplementedError
    
    def delete_task(self, task_id: str) -> None:
        """删除任务"""
        raise NotImplementedError
    
    def get_old_tasks(self, days: int = 7) -> List[Task]:
        """获取指定天数之前的任务"""
        raise NotImplementedError