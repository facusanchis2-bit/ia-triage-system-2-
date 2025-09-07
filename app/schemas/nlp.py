from pydantic import BaseModel
from typing import List, Dict, Any

class Entity(BaseModel):
    label: str
    text: str
    value: Any | None = None

class NLPResult(BaseModel):
    entities: List[Entity]
    normalized: Dict[str, Any]
