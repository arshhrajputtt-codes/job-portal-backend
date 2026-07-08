import logging

from app.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="send_verification_email", bind=True, max_retries=3)
def send_verification_email(self, to_email: str, token: str):
    """
    Sends the account verification email.
    Swap the body of this function for a real provider (SendGrid, SES, SMTP)
    in production — this stub logs instead of sending, so the pipeline
    runs end-to-end without needing real email credentials in dev/CI.
    """
    try:
        verification_link = f"https://your-frontend.example.com/verify?token={token}"
        logger.info(f"[email] Sending verification link to {to_email}: {verification_link}")
        return {"status": "sent", "to": to_email}
    except Exception as exc:
        raise self.retry(exc=exc, countdown=10)


@celery_app.task(name="process_resume_upload", bind=True, max_retries=3)
def process_resume_upload(self, user_id: int, resume_path: str):
    """
    Placeholder for post-upload processing — e.g. virus scanning,
    text extraction for search indexing, or thumbnail generation.
    """
    try:
        logger.info(f"[resume] Processing resume for user {user_id} at {resume_path}")
        return {"status": "processed", "user_id": user_id, "path": resume_path}
    except Exception as exc:
        raise self.retry(exc=exc, countdown=10)
