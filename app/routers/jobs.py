from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Job, User, UserRole
from app.schemas import JobCreate, JobOut
from app.deps import get_current_user, require_role
from app.cache import cache_get, cache_set, cache_invalidate

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("/", response_model=List[JobOut])
def list_jobs(db: Session = Depends(get_db)):
    cache_key = "jobs:all"
    cached = cache_get(cache_key)
    if cached is not None:
        return cached

    jobs = db.query(Job).order_by(Job.created_at.desc()).all()
    result = [JobOut.model_validate(j).model_dump(mode="json") for j in jobs]
    cache_set(cache_key, result, ttl_seconds=60)
    return jobs


@router.post("/", response_model=JobOut, status_code=201)
def create_job(
    payload: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.recruiter, UserRole.admin)),
):
    job = Job(**payload.model_dump(), recruiter_id=current_user.id)
    db.add(job)
    db.commit()
    db.refresh(job)
    cache_invalidate("jobs:all")
    return job


@router.get("/{job_id}", response_model=JobOut)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.delete("/{job_id}", status_code=204)
def delete_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.recruiter, UserRole.admin)),
):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.recruiter_id != current_user.id and current_user.role != UserRole.admin:
        raise HTTPException(status_code=403, detail="Not your job posting")

    db.delete(job)
    db.commit()
    cache_invalidate("jobs:all")
