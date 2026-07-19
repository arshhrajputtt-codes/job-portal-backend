# Job Portal Backend

A production-style REST API for a job portal, built with FastAPI. Supports
job seekers, recruiters, and admins with role-based access control, Google
OAuth login, background job processing, and Redis caching.

## Features

- **Auth**: JWT-based email/password auth + Google OAuth login
- **RBAC**: `job_seeker`, `recruiter`, `admin` roles with route-level enforcement
- **Email verification**: token-based, sent via a Celery background job
- **Resume upload**: validated file upload (PDF/DOC/DOCX, size-limited), processed async
- **Background jobs**: Celery + Redis for email sending and resume processing
- **Caching**: Redis-backed job listing cache, invalidated on writes
- **Docs**: auto-generated Swagger UI at `/docs` and ReDoc at `/redoc`
- **Tests**: pytest suite covering auth, RBAC, and job CRUD (in-memory SQLite, no external services needed)
- **CI**: GitHub Actions runs the test suite and builds the Docker image on every push
- **Containerized**: Docker + docker-compose (API, Postgres, Redis, Celery worker)

## Architecture

```
app/
  main.py          # FastAPI app, router registration
  config.py         # Settings (env-driven)
  database.py        # SQLAlchemy engine/session
  models.py          # User, Job, Application
  schemas.py          # Pydantic request/response models
  security.py          # Password hashing, JWT
  oauth.py               # Google OAuth client (authlib)
  deps.py                  # get_current_user, RBAC dependency
  cache.py                   # Redis cache helpers (fail-open)
  celery_app.py                # Celery configuration
  tasks.py                       # Background tasks (email, resume processing)
  routers/
    auth.py, jobs.py, applications.py, users.py
tests/
  conftest.py    # in-memory SQLite + mocked Celery/Redis fixtures
  test_auth.py
  test_jobs.py
```

## Local development

### Option A — Docker (recommended)

```bash
cp .env.example .env   # fill in GOOGLE_CLIENT_ID/SECRET if testing OAuth locally
docker compose up --build
```

- API: http://localhost:8000
- Swagger docs: http://localhost:8000/docs
- Postgres and Redis start automatically; the Celery worker runs as a separate service.

### Option B — Local Python

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # defaults to SQLite, no Postgres/Redis required to boot
uvicorn app.main:app --reload
```

Note: without Redis running, caching and Celery task dispatch will fail
gracefully in the case of caching, but `.delay()` calls to Celery tasks will
raise a connection error unless Redis is running locally or you set
`CELERY_TASK_ALWAYS_EAGER=True` for local testing without a worker.

## Running tests

```bash
pytest tests/ -v
```

Tests run against an in-memory SQLite database and mock out Celery/Redis, so
they run in CI without any external services.

## Setting up Google OAuth (for real, working login)

1. Go to the [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
2. Create an OAuth 2.0 Client ID (Web application)
3. Add `http://localhost:8000/auth/google/callback` as an authorized redirect URI
   (and your production callback URL once deployed)
4. Copy the Client ID and Secret into your `.env` file

## Deploying

### GitHub

```bash
git init
git add .
git commit -m "Initial commit: Job Portal Backend"
git branch -M main
git remote add origin https://github.com/<your-username>/job-portal-backend.git
git push -u origin main
```

### Render / Railway (recommended for a live demo link)

1. Create a new **Web Service** from your GitHub repo
2. Set the build to use the included `Dockerfile`
3. Add a managed Postgres and Redis instance (both platforms offer free/low-cost tiers)
4. Set environment variables from `.env.example` in the platform's dashboard
   (`DATABASE_URL` and `REDIS_URL` should point to the managed instances)
5. Update `GOOGLE_REDIRECT_URI` and the Google Console's authorized redirect
   URI to your live domain once deployed
6. Deploy — the platform will build the Dockerfile and expose port 8000

For the Celery worker, add a second service on the same platform running:
```bash
celery -A app.celery_app worker --loglevel=info
```
pointed at the same Redis instance as the API.

## API overview

| Method | Endpoint | Access |
|---|---|---|
| POST | `/auth/register` | Public |
| GET | `/auth/verify-email` | Public (token) |
| POST | `/auth/login` | Public |
| GET | `/auth/google/login` | Public |
| GET | `/auth/google/callback` | Public |
| GET | `/jobs/` | Public |
| POST | `/jobs/` | Recruiter, Admin |
| DELETE | `/jobs/{id}` | Recruiter (own), Admin |
| POST | `/applications/{job_id}/apply` | Job seeker |
| GET | `/applications/mine` | Job seeker |
| GET | `/applications/job/{job_id}` | Recruiter (own), Admin |
| GET | `/users/me` | Authenticated |
test edit for diffly
