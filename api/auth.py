from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel

from infrastructure.database.database import get_db
from infrastructure.database.sqlite.user_repository import SQLiteUserRepository
from application.services.auth_service import AuthService

# 创建路由器
router = APIRouter(prefix="/api/auth", tags=["auth"])


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    """
    获取AuthService实例的依赖注入函数
    
    Args:
        db: 数据库会话
        
    Returns:
        AuthService: AuthService实例
    """
    user_repository = SQLiteUserRepository(db)
    return AuthService(user_repository)

# 请求和响应模型
class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str


class RegisterResponse(BaseModel):
    message: str
    user_id: int


class VerifyEmailRequest(BaseModel):
    email: str
    code: str


class VerifyEmailResponse(BaseModel):
    message: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user_id: int


class ResendCodeRequest(BaseModel):
    email: str


class ResendCodeResponse(BaseModel):
    message: str


@router.post("/register", response_model=RegisterResponse)
def register(
    request: RegisterRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    注册新用户
    """
    try:
        user = auth_service.register_user(
            username=request.username,
            email=request.email,
            password=request.password
        )
        return RegisterResponse(message="Verification email sent", user_id=user.id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/verify-email", response_model=VerifyEmailResponse)
def verify_email(
    request: VerifyEmailRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    验证邮箱
    """
    try:
        auth_service.verify_email(email=request.email, code=request.code)
        return VerifyEmailResponse(message="Email verified successfully")
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=LoginResponse)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    用户登录
    """
    try:
        # 支持使用邮箱或用户名登录
        access_token = auth_service.login(login_identifier=form_data.username, password=form_data.password)
        
        # 获取用户ID
        from infrastructure.database.sqlite.user_repository import SQLiteUserRepository
        user_repository = SQLiteUserRepository(auth_service.user_repository.db)
        user = user_repository.get_user_by_email(form_data.username)
        if not user:
            user = user_repository.get_user_by_username(form_data.username)
        
        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            user_id=user.id
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.post("/resend-code", response_model=ResendCodeResponse)
def resend_code(
    request: ResendCodeRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    重新发送验证码
    """
    try:
        auth_service.resend_verification_code(email=request.email)
        return ResendCodeResponse(message="Verification code sent")
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )