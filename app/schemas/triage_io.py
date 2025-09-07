from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field

class Patient(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    age: Optional[int] = Field(None, ge=0, le=120)
    city: Optional[str] = None
    occupation: Optional[str] = None

class Context(BaseModel):
    patient: Optional[Patient] = None
    chief_complaint: Optional[str] = None
    timeline: list = Field(default_factory=list)
    answers: Dict[str, Any] = Field(default_factory=dict)
    extracted_entities: Dict[str, Any] = Field(default_factory=dict)
    derived_features: Dict[str, Any] = Field(default_factory=dict)

class TriageRequest(BaseModel):
    session_id: Optional[str] = None
    step: Optional[str] = None
    input: Optional[str] = None
    context: Optional[Context] = Field(default_factory=Context)

class SHAPItem(BaseModel):
    feature: str
    value: float | int | str | None = None
    contrib: float

class TriageResult(BaseModel):
    predicted_ESI: int
    mapped_manchester: str
    possible_differentials: list[str]
    recommendation: str
    shap_top: list[SHAPItem]
    override_applied: bool

class GenerativeSummary(BaseModel):
    suggested_level: str
    initial_studies: list[str]
    risks: list[str]
    hce_text: str
    disclaimer: str

class IntermediateResponse(BaseModel):
    session_id: str
    next_question: str
    completed: bool = False
    state_snapshot: dict

class CompletedResponse(BaseModel):
    session_id: str
    completed: bool = True
    triage_result: TriageResult
    generative_summary: GenerativeSummary
