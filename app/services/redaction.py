import re, json
from typing import Any, Dict
from ..config import get_settings

NAME_RE = re.compile(r"\b([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)\s([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+)\b")
ADDR_RE = re.compile(r"\b(calle|av\.|avenida|ruta)\s+[\wáéíóúñ.\-]+\s*\d*\b", re.IGNORECASE)

REDACTION_TOKEN = "<REDACTED>"

def redact_phi(obj: Any) -> Any:
    s = json.dumps(obj, ensure_ascii=False, default=str)
    s = NAME_RE.sub(REDACTION_TOKEN, s)
    s = ADDR_RE.sub(REDACTION_TOKEN, s)
    return json.loads(s)

def maybe_redact_for_storage(state: Dict[str, Any]) -> Dict[str, Any]:
    cfg = get_settings()
    if cfg.ENABLE_PHI_PERSISTENCE:
        return state
    # remove direct identifiers
    state_copy = dict(state)
    if "patient" in state_copy:
        state_copy["patient"] = {k: None if k in ("first_name","last_name","city","occupation") else v
                                  for k, v in (state_copy["patient"] or {}).items()}
    return redact_phi(state_copy)
