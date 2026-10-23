from typing import List
from pydantic import BaseModel, Field, field_validator


class BulletRewrite(BaseModel):
    original: str = Field(..., description="Raw bullet extracted from resume")
    rewritten: str = Field(..., description="Action-oriented revised bullet")
    reasoning: str = Field(..., description="Why this revision improves ATS matching")


class AnalysisResult(BaseModel):
    match_score: int = Field(..., ge=0, le=100, description="Match score between 0 and 100")
    matching_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    tailored_bullets: List[BulletRewrite] = Field(default_factory=list)
    recruiter_notes: List[str] = Field(default_factory=list)

    @field_validator("match_score")
    @classmethod
    def clamp_score(cls, v: int) -> int:
        return max(0, min(100, v))


class HealthResponse(BaseModel):
    status: str
    environment: str
    version: str
