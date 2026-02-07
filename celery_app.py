from celery import Celery
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 先直接打印环境变量
try:
    import os
    logger.info(f"[CELERY_APP] 环境变量REDIS_URL: {os.getenv('REDIS_URL')}")
except Exception as e:
    logger.error(f"[CELERY_APP] 读取环境变量失败: {str(e)}")

# 导入设置
from config.settings import settings
logger.info(f"[CELERY_APP] 从settings获取的REDIS_URL: {settings.redis_url}")

# 创建Celery应用
celery_app = Celery(
    'media_api',
    broker=settings.redis_url,
    backend=settings.redis_url
)

# 确保Redis连接配置完整
celery_app.conf.update(
    broker_connection_retry_on_startup=True,
    broker_connection_max_retries=10
)

# 配置Celery
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)

# 导入任务
celery_app.autodiscover_tasks(['application.tasks'])