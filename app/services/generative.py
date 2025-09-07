from __future__ import annotations
from typing import Dict, Any
import json, re, hashlib
from ..config import get_settings
from ..utils.validators import contains_drug_dose

DISCLAIMER = "Recomendación asistida por IA; no reemplaza la evaluación profesional."

def hash_prompt(prompt: str) -> str:
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:12]

def build_prompt(session_state: Dict[str, Any], clf_output: Dict[str, Any]) -> str:
    cfg = get_settings()
    prompt_base = open(cfg.PROMPT_PATH, "r", encoding="utf-8").read()
    payload = json.dumps({"state": session_state, "classifier": clf_output}, ensure_ascii=False)
    return f"{prompt_base}\n\nUsuario: {payload}\nFormato: JSON estricto"

def call_llm(prompt: str) -> Dict[str, Any]:
    # Offline safe stub – in production call external LLM with httpx
    # Produce coherent, dose-free JSON
    out = {
        "suggested_level": "ESI 2 (coincidente con Orange Manchester)",
        "initial_studies": ["ECG", "Troponinas", "SatO2 continua", "Rx tórax si persiste dolor"],
        "risks": ["Posible isquemia miocárdica"],
        "hce_text": "Paciente con dolor torácico y disnea de horas de evolución. Se prioriza evaluación urgente.",
    }
    return out

def generate(session_state: Dict[str, Any], clf_output: Dict[str, Any]) -> Dict[str, Any]:
    prompt = build_prompt(session_state, clf_output)
    result = call_llm(prompt)

    # Guardrails: remove doses
    for k, v in list(result.items()):
        if isinstance(v, str) and contains_drug_dose(v):
            result[k] = re.sub(r"\b\d+(?:\.\d+)?\s?(?:mg|mcg|g|UI|ml)\b", "[dosis ocultada]", v, flags=re.IGNORECASE)
        if isinstance(v, list):
            result[k] = [re.sub(r"\b\d+(?:\.\d+)?\s?(?:mg|mcg|g|UI|ml)\b", "[dosis ocultada]", s, flags=re.IGNORECASE) for s in v]

    result["disclaimer"] = DISCLAIMER
    return result, hash_prompt(prompt)
