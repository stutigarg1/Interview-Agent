import os
import aiofiles
from fastapi import APIRouter, UploadFile, File, Form, HTTPException

from app.core.config import get_settings
from app.services.audio_service import transcribe_and_score
from app.services.video_service import analyze_video
from app.schemas.analysis import AudioAnalysisResponse, VideoAnalysisResponse
from app.models.session import get_session

router = APIRouter()
settings = get_settings()


@router.post("/audio", response_model=AudioAnalysisResponse)
async def analyze_audio(
    file: UploadFile = File(...),
    session_id: str = Form(...),
):
    """Transcribe audio with Whisper and score with Gemini."""
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")

    current_index = session["current_question_index"]
    if current_index >= len(session["question_history"]):
        raise HTTPException(status_code=400, detail="No active question for this session")

    current_q = session["question_history"][current_index]

    os.makedirs(settings.upload_dir, exist_ok=True)
    file_path = os.path.join(settings.upload_dir, f"audio_{session_id}.webm")

    try:
        async with aiofiles.open(file_path, "wb") as f:
            content = await file.read()
            await f.write(content)

        result = await transcribe_and_score(
            audio_file_path=file_path,
            question=current_q["question"],
            role_title=session["selected_role_title"],
            ideal_answer_points=current_q["ideal_answer_points"],
        )

        return AudioAnalysisResponse(
            transcript=result["transcript"],
            confidence=result["confidence"],
            duration_seconds=result.get("duration_seconds"),
            word_count=result["word_count"],
            evaluation=result["evaluation"],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Audio analysis failed: {str(e)}")
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


@router.post("/video", response_model=VideoAnalysisResponse)
async def analyze_video_endpoint(
    file: UploadFile = File(...),
    session_id: str = Form(...),
):
    """Extract frames from video and score non-verbal communication."""
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")

    os.makedirs(settings.upload_dir, exist_ok=True)
    file_path = os.path.join(settings.upload_dir, f"video_{session_id}.webm")

    try:
        async with aiofiles.open(file_path, "wb") as f:
            content = await file.read()
            await f.write(content)

        result = await analyze_video(file_path)

        return VideoAnalysisResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Video analysis failed: {str(e)}")
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)
