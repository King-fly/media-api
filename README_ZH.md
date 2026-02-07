# 自媒体/内容创作 API

基于yt-dlp的自媒体/内容创作API，支持视频下载、音频提取和缩略图获取等功能。

## 功能特性

- 用户注册与认证
- 视频下载（支持指定画质）
- 音频提取（转换为MP3格式）
- 缩略图下载
- 异步任务处理
- RESTful API
- 自动API文档

## 技术栈

- Web框架: FastAPI
- 异步任务处理: Celery + Redis
- 数据库: SQLite
- 视频处理: yt-dlp
- 音频处理: FFmpeg
- 认证: JWT

## 安装与运行

1. 安装依赖
```bash
pip install -r requirements.txt
```

2. 配置环境变量
```bash
cp .env.example .env
# 编辑.env文件，设置您的配置
```

3. 启动Redis服务器

4. 启动Celery worker
```bash
celery -A celery_app worker --loglevel=info
```

5. 启动API服务器
```bash
uvicorn main:app --reload
```

6. 访问API文档
打开浏览器，访问 http://localhost:8000/docs

## API接口

### 认证接口
- 注册新用户
- 验证邮箱
- 用户登录
- 重新发送验证码

### 下载接口
- 下载视频
- 提取音频
- 下载缩略图

### 任务接口
- 获取任务状态
- 获取用户任务列表
- 下载完成的文件

## 项目结构

```
media_api/
├── api/                     # API路由和控制器
├── application/             # 应用层
│   ├── services/            # 业务服务
│   └── tasks/               # Celery任务
├── domain/                  # 领域层
│   ├── models/              # 领域模型
│   └── repositories/        # 领域仓库接口
├── infrastructure/          # 基础设施层
│   ├── database/            # 数据库相关
│   ├── email/               # 邮件服务
│   ├── media/               # 媒体处理
│   └── storage/             # 文件存储
├── config/                  # 配置
├── main.py                  # 应用入口
├── celery_app.py            # Celery应用
├── requirements.txt         # 依赖列表
└── .env.example             # 环境变量示例
```