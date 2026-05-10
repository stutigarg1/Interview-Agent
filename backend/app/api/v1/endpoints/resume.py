import os
import logging
import traceback
import aiofiles
from fastapi import APIRouter, UploadFile, File, HTTPException

from app.core.config import get_settings
from app.services.resume_service import process_resume
from app.schemas.resume import ResumeUploadResponse

router = APIRouter()
settings = get_settings()
logger = logging.getLogger(__name__)


@router.post("/upload", response_model=ResumeUploadResponse)
async def upload_resume(file: UploadFile = File(...)):
    """Upload a PDF resume and get inferred job roles."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    os.makedirs(settings.upload_dir, exist_ok=True)
    safe_name = os.path.basename(file.filename)
    file_path = os.path.join(settings.upload_dir, f"resume_{safe_name}")

    try:
        content = await file.read()
        async with aiofiles.open(file_path, "wb") as f:
            await f.write(content)

        logger.info("Processing resume: %s (%d bytes)", safe_name, len(content))
        session = await process_resume(file_path)
        logger.info("Resume processed, session_id=%s", session["session_id"])

        return ResumeUploadResponse(
            session_id=session["session_id"],
            candidate_summary=session["candidate_summary"],
            years_of_experience=session["years_of_experience"],
            key_skills=session["key_skills"],
            inferred_roles=session["inferred_roles"],
        )
    except ValueError as e:
        logger.error("Resume validation error: %s", e)
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error("Resume processing failed:\n%s", traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Resume processing failed: {str(e)}")
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)
