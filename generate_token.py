import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入必要的模块
from config.settings import settings
from jose import jwt
from datetime import datetime, timedelta

def generate_jwt(user_id: str) -> str:
    """
    生成JWT访问令牌
    
    Args:
        user_id: 用户ID
    
    Returns:
        str: JWT令牌
    """
    to_encode = {"sub": user_id}
    expire = datetime.utcnow() + timedelta(minutes=settings.jwt_access_token_expire_minutes)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return encoded_jwt

if __name__ == "__main__":
    # 生成用户ID为1的令牌（与数据库中的用户ID匹配）
    token = generate_jwt("1")
    print(f"Generated JWT token: {token}")
    print(f"Token will expire in {settings.jwt_access_token_expire_minutes} minutes")
    print("\nYou can use this token in the Authorization header as:")
    print(f"Bearer {token}")