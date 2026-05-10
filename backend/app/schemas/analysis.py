from pydantic import BaseModel
from typing import Optional


class AudioAnalysisResponse(BaseModel):
    transcript: str
    confidence: float
    duration_seconds: Optional[float] = None
    word_count: int
    evaluation: dict


class VideoAnalysisResponse(BaseModel):
    frames_analyzed: int
    eye_contact_score: float
    facial_engagement_score: float
    posture_score: float
    overall_presence_score: float
    observations: list[str]
    improvements: list[str]
    video_feedback: str
