from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """应用配置类，从环境变量加载配置"""
    
    # 应用配置
    app_name: str = "Media API"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # 数据库配置
    database_url: str = "sqlite:///./media_api.db"
    
    # Redis配置（用于Celery）
    redis_url: str = "redis://localhost:6379/0"
    
    # JWT配置
    jwt_secret_key: str = "your-secret-key-here"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    
    # 邮件配置
    smtp_server: str = "smtp.example.com"
    smtp_port: int = 587
    smtp_username: str = "your-email@example.com"
    smtp_password: str = "your-email-password"
    email_from: str = "your-email@example.com"
    
    # 文件存储配置
    storage_path: str = "./storage"
    max_file_size: int = 5368709120  # 5GB in bytes
    
    # 速率限制配置
    rate_limit_per_minute: int = 60
    rate_limit_per_hour: int = 1000
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# 创建全局设置实例
settings = Settings()

# 确保存储目录存在
os.makedirs(settings.storage_path, exist_ok=True)