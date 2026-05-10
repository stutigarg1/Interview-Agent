from fastapi import APIRouter
from app.api.v1.endpoints import resume, interview, analysis, feedback
from app.models.session import get_session, SESSION_STORE
from fastapi import HTTPException

api_router = APIRouter()

api_router.include_router(resume.router, prefix="/resume", tags=["resume"])
api_router.include_router(interview.router, prefix="/interview", tags=["interview"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["analysis"])
api_router.include_router(feedback.router, prefix="/feedback", tags=["feedback"])


@api_router.get("/session/{session_id}", tags=["session"])
async def get_session_state(session_id: str):
    """Get full session state for debugging."""
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
    return session
