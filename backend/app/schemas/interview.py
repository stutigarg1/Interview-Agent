from pydantic import BaseModel
from typing import Optional


class StartInterviewRequest(BaseModel):
    session_id: str
    role_id: str


class QuestionResponse(BaseModel):
    session_id: str
    question_number: int
    total_questions: int
    question: str
    question_type: str
    domain: str
    difficulty: str
    is_last: bool


class SubmitAnswerRequest(BaseModel):
    session_id: str
    answer_text: Optional[str] = None
    audio_result: Optional[dict] = None
    video_result: Optional[dict] = None


class SubmitAnswerResponse(BaseModel):
    session_id: str
    question_number: int
    evaluation: dict
    is_complete: bool
    next_question: Optional[QuestionResponse] = None
