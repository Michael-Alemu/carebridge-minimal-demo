from __future__ import annotations

from typing import List, Literal

from pydantic import BaseModel, Field


RiskLevel = Literal["low", "medium", "high"]


class MedGemmaAssessment(BaseModel):
    risk_level: RiskLevel = Field(..., description="Overall risk level")
    summary: str = Field(..., description="Short clinical summary")
    recommendations: List[str] = Field(
        default_factory=list, description="Actionable next steps"
    )
    warnings: List[str] = Field(
        default_factory=list, description="Safety warnings or red flags"
    )
    follow_up_questions: List[str] = Field(
        default_factory=list, description="Questions to refine assessment"
    )


class IntakeCase(BaseModel):
    case_id: str
    age: int
    sex: str
    symptoms: List[str]
    duration: str
    history: str
    meds: str
    allergies: str
