from typing import Optional, List
from datetime import datetime

from domain.models.user import User, VerificationCode


class UserRepository:
    """用户仓库接口"""
    
    def create_user(self, username: str, email: str, password_hash: str) -> User:
        """创建新用户"""
        raise NotImplementedError
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """通过ID获取用户"""
        raise NotImplementedError
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """通过邮箱获取用户"""
        raise NotImplementedError
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """通过用户名获取用户"""
        raise NotImplementedError
    
    def update_user(self, user: User) -> User:
        """更新用户信息"""
        raise NotImplementedError
    
    def create_verification_code(self, user_id: int, code: str, expires_at: datetime) -> VerificationCode:
        """创建验证码"""
        raise NotImplementedError
    
    def get_verification_code(self, user_id: int, code: str) -> Optional[VerificationCode]:
        """获取验证码"""
        raise NotImplementedError
    
    def delete_verification_code(self, verification_code: VerificationCode) -> None:
        """删除验证码"""
        raise NotImplementedError
    
    def get_expired_verification_codes(self) -> List[VerificationCode]:
        """获取过期的验证码"""
        raise NotImplementedError