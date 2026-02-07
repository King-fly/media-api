# Media Content Creation API

A media/content creation API based on yt-dlp, supporting video downloading, audio extraction, and thumbnail retrieval.

## Features

- User registration and authentication
- Video downloading (with quality selection)
- Audio extraction (converts to MP3)
- Thumbnail downloading
- Asynchronous task processing
- RESTful API
- Automatic API documentation

## Technology Stack

- Web Framework: FastAPI
- Asynchronous Task Processing: Celery + Redis
- Database: SQLite
- Video Processing: yt-dlp
- Audio Processing: FFmpeg
- Authentication: JWT

## Installation and Running

1. Install dependencies
```bash
pip install -r requirements.txt
```

2. Configure environment variables
```bash
cp .env.example .env
# Edit the .env file to set your configuration
```

3. Start Redis server

4. Start Celery worker
```bash
celery -A celery_app worker --loglevel=info
```

5. Start API server
```bash
uvicorn main:app --reload
```

6. Access API documentation
Open your browser and visit http://localhost:8000/docs

## API Endpoints

### Authentication Endpoints
- Register new user
- Verify email
- User login
- Resend verification code

### Download Endpoints
- Download video
- Extract audio
- Download thumbnail

### Task Endpoints
- Get task status
- Get user task list
- Download completed file

## Project Structure

```
media_api/
├── api/                     # API routes and controllers
├── application/             # Application layer
│   ├── services/            # Business services
│   └── tasks/               # Celery tasks
├── domain/                  # Domain layer
│   ├── models/              # Domain models
│   └── repositories/        # Domain repository interfaces
├── infrastructure/          # Infrastructure layer
│   ├── database/            # Database related
│   ├── email/               # Email service
│   ├── media/               # Media processing
│   └── storage/             # File storage
├── config/                  # Configuration
├── main.py                  # Application entry
├── celery_app.py            # Celery application
├── requirements.txt         # Dependencies list
└── .env.example             # Environment variables example
```