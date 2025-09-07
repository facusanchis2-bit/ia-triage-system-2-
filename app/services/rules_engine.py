from __future__ import annotations
from typing import Dict, Any

def hard_overrides(features: Dict[str, Any]) -> tuple[bool, int, str]:
    # ESI1 for chest pain + dyspnea + (proxy hypotension unavailable) -> use dyspnea & sweating as instability proxy
    if features.get("chest_pain",0)==1 and features.get("dyspnea",0)==1 and features.get("sweating",0)==1:
        return True, 1, "Chest pain + dyspnea + sweating (instability proxy)"
    return False, -1, ""

def validate_consistency(pred_esi: int) -> int:
    return max(1, min(5, int(pred_esi)))
