from typing import Optional
from sqlmodel import SQLModel, Field
from datetime import datetime

class SessionState(SQLModel, table=True):
    session_id: str = Field(primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    state_json_redacted: str

class AuditLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: str
    user_id: str = "anon"
    ts: datetime = Field(default_factory=datetime.utcnow)
    model_version: str
    pipeline_hash: str
    prompt_hash: str
    inputs_redacted: str
    output_summary: str
    disclaimer_ack: bool = True
