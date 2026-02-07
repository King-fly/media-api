import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional

from config.settings import settings


class EmailService:
    """邮件服务"""
    
    def __init__(self):
        self.smtp_server = settings.smtp_server
        self.smtp_port = settings.smtp_port
        self.smtp_username = settings.smtp_username
        self.smtp_password = settings.smtp_password
        self.email_from = settings.email_from
    
    def send_verification_email(self, to_email: str, username: str, verification_code: str) -> bool:
        """
        发送验证邮件
        
        Args:
            to_email: 收件人邮箱
            username: 用户名
            verification_code: 验证码
        
        Returns:
            bool: 是否发送成功
        """
        subject = f"Verify your email for {settings.app_name}"
        
        body = f"""
        Hello {username},
        
        Thank you for registering with {settings.app_name}.
        
        Your verification code is: {verification_code}
        
        This code will expire in 24 hours.
        
        If you didn't create an account, please ignore this email.
        
        Best regards,
        {settings.app_name} Team
        """
        
        return self._send_email(to_email, subject, body)
    
    def _send_email(self, to_email: str, subject: str, body: str) -> bool:
        """
        发送邮件
        
        Args:
            to_email: 收件人邮箱
            subject: 邮件主题
            body: 邮件正文
        
        Returns:
            bool: 是否发送成功
        """
        try:
            # 创建邮件
            msg = MIMEMultipart()
            msg["From"] = self.email_from
            msg["To"] = to_email
            msg["Subject"] = subject
            
            # 添加邮件正文
            msg.attach(MIMEText(body, "plain"))
            
            # 连接SMTP服务器并发送邮件
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
            
            return True
        except Exception as e:
            print(f"Failed to send email: {str(e)}")
            return False


# 创建全局邮件服务实例
email_service = EmailService()