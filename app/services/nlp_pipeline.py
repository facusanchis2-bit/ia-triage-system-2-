from __future__ import annotations
from typing import Dict, Any
import re
from rapidfuzz import fuzz
from ..schemas.nlp import NLPResult, Entity

SYMPTOMS = ["dolor torácico","disnea","sudoración","náuseas","vómitos","cefalea","fiebre","diarrea"]
DRUGS = ["ibuprofeno","paracetamol","aspirina","amoxicilina"]
CONDITIONS = ["infarto","reflujo","migraña","apendicitis"]

def normalize_text(s: str) -> str:
    s = s or ""
    return s.lower().strip()

def extract_duration_hours(text: str) -> int | None:
    m = re.search(r"(\d{1,3})\s*(hora|horas|h)\b", text, re.IGNORECASE)
    return int(m.group(1)) if m else None

def run_ner(chief: str, free_text: str = "") -> NLPResult:
    text = normalize_text(" ".join([chief or "", free_text or ""]).strip())
    entities = []
    for s in SYMPTOMS:
        if fuzz.partial_ratio(s, text) > 85:
            entities.append(Entity(label="symptom", text=s))
    for d in DRUGS:
        if fuzz.partial_ratio(d, text) > 90:
            entities.append(Entity(label="drug", text=d))
    for c in CONDITIONS:
        if fuzz.partial_ratio(c, text) > 90:
            entities.append(Entity(label="condition", text=c))
    dur = extract_duration_hours(text)
    normalized = {"duration_hours": dur} if dur is not None else {}
    return NLPResult(entities=entities, normalized=normalized)
