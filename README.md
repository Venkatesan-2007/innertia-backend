# Innertia Backend Setup Guide

## Prerequisites
- Python 3.10+
- PostgreSQL 13+ (with pgvector extension)
- Redis 6+
- OpenAI API key

## Installation & Setup

### 1. Create Virtual Environment
```bash
cd innertia-backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment
```bash
cp .env.example .env
# Edit .env with your actual database and API credentials
```

### 4. Start Docker Services (PostgreSQL + Redis)
```bash
docker-compose up -d
# Or for development with pgAdmin:
# pgAdmin will be available at http://localhost:5050
```

### 5. Run Migrations
```bash
python manage.py migrate
```

### 6. Create Superuser
```bash
python manage.py createsuperuser
```

### 7. Run Development Server
```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/`
Admin panel at `http://localhost:8000/admin/`

## API Documentation

### Authentication Endpoints
- `POST /api/auth/login/` - Login with email & password
- `GET /api/auth/me/` - Get current user
- `POST /api/auth/token/refresh/` - Refresh access token
- `POST /api/auth/logout/` - Logout

### Sessions
- `GET/POST /api/sessions/` - List/create sessions
- `POST /api/sessions/{id}/start/` - Start session (Faculty)
- `POST /api/sessions/{id}/end/` - End session (Faculty)
- `GET/POST /api/sessions/{id}/current-slide/` - Get/set current slide

### Attendance
- `POST /api/attendance/focus-event/` - Log focus event
- `POST /api/attendance/violation/` - Report violation
- `GET /api/attendance/session-report/` - Get session report (Faculty)
- `GET /api/attendance/my-report/` - Get own report (Student)

### Content (PPT/PDF)
- `GET/POST /api/content/` - List/upload content
- `POST /api/content/{id}/parse/` - Parse file
- `GET /api/content/{id}/slides/` - Get all slides
- `GET /api/content/{id}/slides/{number}/` - Get specific slide

### AI Doubt Clearing
- `POST /api/ai/question/ask/` - Submit question
- `GET /api/ai/question/get/` - Get question & answer
- `GET /api/ai/questions/session/` - Get session questions (Faculty)
- `POST /api/ai/feedback/` - Provide feedback

### Notes
- `GET/POST /api/notes/` - List/create notes
- `GET /api/notes/search/` - Search notes
- `POST /api/notes/bulk-sync/` - Sync notes from Electron
- `GET /api/notes/session-notes/` - Get session notes (Faculty)

### Analytics
- `GET /api/analytics/faculty/sessions/` - Faculty session analytics
- `GET /api/analytics/faculty/students/` - Faculty student analytics
- `GET /api/analytics/faculty/violations/` - Faculty violation stats
- `GET /api/analytics/admin/overview/` - Admin system overview
- `GET /api/analytics/admin/attendance-trends/` - Admin attendance trends

## Project Structure

```
innertia-backend/
├── config/                 # Django configuration
├── apps/
│   ├── accounts/          # User management & auth
│   ├── sessions/          # Session & attendance management
│   ├── attendance/        # Violation tracking
│   ├── content/           # PPT/PDF management
│   ├── ai/                # OpenAI integration
│   ├── notes/             # Student notes
│   ├── analytics/         # Dashboard analytics
│   └── embeddings/        # Vector operations
├── manage.py
├── requirements.txt
├── docker-compose.yml
└── .env.example
```

## Key Features Implemented

✅ JWT Authentication with role-based access
✅ Session management (create, start, end)
✅ Focus event logging & violation tracking
✅ PPT/PDF content upload & parsing
✅ AI doubt clearing with OpenAI
✅ Student notes with sync
✅ Analytics & reporting dashboards
✅ PostgreSQL with pgvector for semantic search
✅ Redis caching for performance
✅ Django admin interface

## Testing the API

Use Postman or curl:

```bash
# Login
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password"}'

# Get current user with token
curl -X GET http://localhost:8000/api/auth/me/ \
  -H "Authorization: Bearer <access_token>"
```

## Production Deployment

1. Set `DEBUG=False` in .env
2. Update `ALLOWED_HOSTS` with your domain
3. Use environment variables for sensitive data
4. Replace Django dev server with Gunicorn:
   ```bash
   gunicorn config.wsgi:application --bind 0.0.0.0:8000
   ```
5. Use Nginx as reverse proxy
6. Set up SSL/TLS certificates
7. Store static/media files in S3 or similar

## Troubleshooting

**Database connection error:**
- Ensure PostgreSQL is running: `docker-compose ps`
- Check database credentials in .env

**OpenAI API errors:**
- Verify OPENAI_API_KEY in .env
- Check OpenAI account has credits

**Redis connection error:**
- Ensure Redis is running: `docker-compose ps`
- Check REDIS_HOST and REDIS_PORT

## Support

For issues or questions, please refer to the plan file at `../greedy-kindling-kettle.md`
