from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware

from app.database import Base, engine
from app.config import settings
from app.routers import auth, jobs, applications, users

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    description="Production-style job portal backend — JWT + Google OAuth, RBAC, "
                "Celery background jobs, Redis caching, resume uploads.",
    version="1.0.0",
)

# Required for authlib's OAuth state handling
app.add_middleware(SessionMiddleware, secret_key=settings.secret_key)

app.include_router(auth.router)
app.include_router(jobs.router)
app.include_router(applications.router)
app.include_router(users.router)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok", "environment": settings.environment}
