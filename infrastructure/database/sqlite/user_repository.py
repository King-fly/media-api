from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_

from domain.models.user import User, VerificationCode
from domain.repositories.user_repository import UserRepository


class SQLiteUserRepository(UserRepository):
    """用户仓库的SQLite实现"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_user(self, username: str, email: str, password_hash: str) -> User:
        """创建新用户"""
        user = User(
            username=username,
            email=email,
            password_hash=password_hash
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """通过ID获取用户"""
        return self.db.query(User).filter(User.id == user_id).first()
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """通过邮箱获取用户"""
        return self.db.query(User).filter(User.email == email).first()
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """通过用户名获取用户"""
        return self.db.query(User).filter(User.username == username).first()
    
    def update_user(self, user: User) -> User:
        """更新用户信息"""
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def create_verification_code(self, user_id: int, code: str, expires_at: datetime) -> VerificationCode:
        """创建验证码"""
        # 删除用户之前的验证码
        self.db.query(VerificationCode).filter(VerificationCode.user_id == user_id).delete()
        
        verification_code = VerificationCode(
            user_id=user_id,
            code=code,
            expires_at=expires_at
        )
        self.db.add(verification_code)
        self.db.commit()
        self.db.refresh(verification_code)
        return verification_code
    
    def get_verification_code(self, user_id: int, code: str) -> Optional[VerificationCode]:
        """获取验证码"""
        return self.db.query(VerificationCode).filter(
            and_(
                VerificationCode.user_id == user_id,
                VerificationCode.code == code,
                VerificationCode.expires_at > datetime.now()
            )
        ).first()
    
    def delete_verification_code(self, verification_code: VerificationCode) -> None:
        """删除验证码"""
        self.db.delete(verification_code)
        self.db.commit()
    
    def get_expired_verification_codes(self) -> List[VerificationCode]:
        """获取过期的验证码"""
        return self.db.query(VerificationCode).filter(
            VerificationCode.expires_at < datetime.now()
        ).all()