from fastapi import APIRouter, HTTPException

from app.services.feedback_service import generate_feedback
from app.models.session import get_session, SESSION_STORE

router = APIRouter()


@router.get("/{session_id}")
async def get_feedback(session_id: str):
    """Generate and return the final interview feedback report."""
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")

    if session["status"] != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Interview is not complete. Status: {session['status']}"
        )

    try:
        feedback = await generate_feedback(session_id)
        return feedback
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Feedback generation failed: {str(e)}")


@router.get("/session/{session_id}/debug")
async def get_session_debug(session_id: str):
    """Debug endpoint to inspect full session state."""
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
    return session
