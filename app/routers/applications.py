import os
import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Application, Job, User, UserRole
from app.schemas import ApplicationOut
from app.deps import get_current_user, require_role
from app.config import settings
from app.tasks import process_resume_upload

router = APIRouter(prefix="/applications", tags=["applications"])

ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx"}


def _save_resume(file: UploadFile, user_id: int) -> str:
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}")

    os.makedirs(settings.upload_dir, exist_ok=True)
    filename = f"{user_id}_{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(settings.upload_dir, filename)

    contents = file.file.read()
    max_bytes = settings.max_resume_size_mb * 1024 * 1024
    if len(contents) > max_bytes:
        raise HTTPException(status_code=400, detail=f"File exceeds {settings.max_resume_size_mb}MB limit")

    with open(filepath, "wb") as f:
        f.write(contents)
    return filepath


@router.post("/{job_id}/apply", response_model=ApplicationOut, status_code=201)
def apply_to_job(
    job_id: int,
    resume: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.job_seeker)),
):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    existing = db.query(Application).filter(
        Application.job_id == job_id, Application.applicant_id == current_user.id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Already applied to this job")

    resume_path = _save_resume(resume, current_user.id)

    application = Application(job_id=job_id, applicant_id=current_user.id, resume_path=resume_path)
    db.add(application)
    db.commit()
    db.refresh(application)

    process_resume_upload.delay(current_user.id, resume_path)

    return application


@router.get("/mine", response_model=List[ApplicationOut])
def my_applications(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.job_seeker)),
):
    return db.query(Application).filter(Application.applicant_id == current_user.id).all()


@router.get("/job/{job_id}", response_model=List[ApplicationOut])
def applications_for_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.recruiter, UserRole.admin)),
):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.recruiter_id != current_user.id and current_user.role != UserRole.admin:
        raise HTTPException(status_code=403, detail="Not your job posting")

    return db.query(Application).filter(Application.job_id == job_id).all()
