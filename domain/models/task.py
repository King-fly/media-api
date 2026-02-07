from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from infrastructure.database.database import Base


class Task(Base):
    """任务模型"""
    __tablename__ = "tasks"

    id = Column(String(36), primary_key=True, index=True)  # UUID
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    url = Column(Text, nullable=False)
    task_type = Column(String(20), nullable=False)  # video/audio/thumbnail
    quality = Column(String(20), nullable=True)  # 视频质量 (仅视频任务)
    status = Column(String(20), default="PENDING")  # PENDING, PROCESSING, COMPLETED, FAILED
    file_path = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    # 关系
    user = relationship("User", back_populates="tasks")