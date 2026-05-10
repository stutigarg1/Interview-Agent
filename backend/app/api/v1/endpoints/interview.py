from fastapi import APIRouter, HTTPException

from app.services.interview_service import start_interview, get_next_question, submit_answer
from app.schemas.interview import (
    StartInterviewRequest,
    QuestionResponse,
    SubmitAnswerRequest,
    SubmitAnswerResponse,
)
from app.models.session import get_session

router = APIRouter()


@router.post("/start", response_model=QuestionResponse)
async def start_interview_endpoint(request: StartInterviewRequest):
    """Start the interview with a selected role and receive the first question."""
    try:
        result = start_interview(request.session_id, request.role_id)
        return QuestionResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start interview: {str(e)}")


@router.get("/{session_id}/next-question", response_model=QuestionResponse)
async def next_question_endpoint(session_id: str):
    """Get the next adaptive question."""
    try:
        result = get_next_question(session_id)
        return QuestionResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get next question: {str(e)}")


@router.post("/{session_id}/submit-answer", response_model=SubmitAnswerResponse)
async def submit_answer_endpoint(session_id: str, request: SubmitAnswerRequest):
    """Submit an answer and get evaluation + next question (or completion flag)."""
    try:
        result = submit_answer(
            session_id=session_id,
            answer_text=request.answer_text,
            audio_result=request.audio_result,
            video_result=request.video_result,
        )
        return SubmitAnswerResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Answer submission failed: {str(e)}")
