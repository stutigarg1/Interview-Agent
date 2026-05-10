from pydantic import BaseModel, field_validator


class InferredRole(BaseModel):
    role_id: str = ""
    title: str = ""
    confidence: float = 0.0
    reasoning: str = ""

    @field_validator('role_id', 'title', 'reasoning', mode='before')
    @classmethod
    def coerce_none_str(cls, v: object) -> str:
        return str(v) if v is not None else ""

    @field_validator('confidence', mode='before')
    @classmethod
    def coerce_none_float(cls, v: object) -> float:
        try:
            return float(v) if v is not None else 0.0
        except (TypeError, ValueError):
            return 0.0


class ResumeUploadResponse(BaseModel):
    session_id: str
    candidate_summary: str = ""
    years_of_experience: int = 0
    key_skills: list[str] = []
    inferred_roles: list[InferredRole] = []

    @field_validator('candidate_summary', mode='before')
    @classmethod
    def coerce_summary(cls, v: object) -> str:
        return str(v) if v is not None else ""

    @field_validator('key_skills', mode='before')
    @classmethod
    def coerce_skills(cls, v: object) -> list:
        if v is None:
            return []
        return [str(s) for s in v if s is not None]

    @field_validator('inferred_roles', mode='before')
    @classmethod
    def coerce_roles(cls, v: object) -> list:
        return v if isinstance(v, list) else []
