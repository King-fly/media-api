from typing import Optional, List
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from domain.models.task import Task
from domain.repositories.task_repository import TaskRepository


class SQLiteTaskRepository(TaskRepository):
    """任务仓库的SQLite实现"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_task(self, task: Task) -> Task:
        """创建新任务"""
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task
    
    def get_task_by_id(self, task_id: str) -> Optional[Task]:
        """通过ID获取任务"""
        return self.db.query(Task).filter(Task.id == task_id).first()
    
    def get_tasks_by_user_id(
        self, 
        user_id: int, 
        status: Optional[str] = None, 
        task_type: Optional[str] = None,
        skip: int = 0, 
        limit: int = 10
    ) -> List[Task]:
        """获取用户的任务列表"""
        query = self.db.query(Task).filter(Task.user_id == user_id)
        
        if status:
            query = query.filter(Task.status == status)
        
        if task_type:
            query = query.filter(Task.task_type == task_type)
        
        return query.order_by(Task.created_at.desc()).offset(skip).limit(limit).all()
    
    def count_tasks_by_user_id(
        self, 
        user_id: int, 
        status: Optional[str] = None, 
        task_type: Optional[str] = None
    ) -> int:
        """统计用户的任务数量"""
        query = self.db.query(Task).filter(Task.user_id == user_id)
        
        if status:
            query = query.filter(Task.status == status)
        
        if task_type:
            query = query.filter(Task.task_type == task_type)
        
        return query.count()
    
    def update_task(self, task: Task) -> Task:
        """更新任务信息"""
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task
    
    def delete_task(self, task_id: str) -> None:
        """删除任务"""
        task = self.get_task_by_id(task_id)
        if task:
            self.db.delete(task)
            self.db.commit()
    
    def get_old_tasks(self, days: int = 7) -> List[Task]:
        """获取指定天数之前的任务"""
        cutoff_date = datetime.now() - timedelta(days=days)
        return self.db.query(Task).filter(
            and_(
                Task.created_at < cutoff_date,
                Task.status == "COMPLETED"
            )
        ).all()