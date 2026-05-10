from typing import TypedDict, Optional
import uuid


class QuestionRecord(TypedDict):
    question_number: int
    question: str
    question_type: str
    domain: str
    difficulty: str
    ideal_answer_points: list[str]
    answer_text: Optional[str]
    transcript: Optional[str]
    audio_result: Optional[dict]
    video_result: Optional[dict]
    evaluation: Optional[dict]
    overall_score: Optional[float]


class InterviewSession(TypedDict):
    session_id: str
    resume_text: str
    candidate_summary: str
    key_skills: list[str]
    years_of_experience: int
    inferred_roles: list[dict]
    selected_role_id: str
    selected_role_title: str
    role_domains: list[str]
    question_history: list[QuestionRecord]
    current_question_index: int
    status: str  # "role_selection" | "in_progress" | "completed"
    feedback: Optional[dict]


# Global in-memory session store (no DB needed for hackathon)
SESSION_STORE: dict[str, InterviewSession] = {}


def create_session(
    resume_text: str,
    candidate_summary: str,
    key_skills: list[str],
    years_of_experience: int,
    inferred_roles: list[dict],
) -> InterviewSession:
    session_id = str(uuid.uuid4())
    session: InterviewSession = {
        "session_id": session_id,
        "resume_text": resume_text,
        "candidate_summary": candidate_summary,
        "key_skills": key_skills,
        "years_of_experience": years_of_experience,
        "inferred_roles": inferred_roles,
        "selected_role_id": "",
        "selected_role_title": "",
        "role_domains": [],
        "question_history": [],
        "current_question_index": 0,
        "status": "role_selection",
        "feedback": None,
    }
    SESSION_STORE[session_id] = session
    return session


def get_session(session_id: str) -> Optional[InterviewSession]:
    return SESSION_STORE.get(session_id)
