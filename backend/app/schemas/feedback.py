from pydantic import BaseModel
from typing import Optional


class DimensionScores(BaseModel):
    technical_knowledge: float
    problem_solving: float
    communication: float
    depth_of_knowledge: float
    professional_presence: float


class QuestionBreakdown(BaseModel):
    question_number: int
    question: str
    score: float
    key_observation: str


class FeedbackResponse(BaseModel):
    session_id: str
    overall_score: float
    hire_recommendation: str
    hire_reasoning: str
    dimension_scores: DimensionScores
    strengths: list[str]
    improvement_areas: list[str]
    next_steps: list[str]
    question_breakdown: list[QuestionBreakdown]
    executive_summary: str
