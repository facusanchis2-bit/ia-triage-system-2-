from __future__ import annotations
from typing import Dict, Any

def build_features(state: Dict[str, Any]) -> Dict[str, float | int]:
    ans = state.get("answers", {})
    ext = state.get("extracted_entities", {})
    features: Dict[str, float | int] = {}
    features["age"] = int((state.get("patient", {}) or {}).get("age") or 0)
    # Cardiac
    features["chest_pain"] = 1 if "pecho" in (state.get("chief_complaint"," ").lower()) else 0
    features["radiation_left_arm"] = 1 if str(ans.get("radiation_left_arm","no")).lower().startswith("s") else 0
    features["dyspnea"] = 1 if str(ans.get("dyspnea","no")).lower().startswith("s") else 0
    features["sweating"] = 1 if str(ans.get("sweating","no")).lower().startswith("s") else 0
    features["nausea"] = 1 if str(ans.get("nausea","no")).lower().startswith("s") else 0
    features["chest_pain_duration_hours"] = int(ext.get("duration_hours") or ans.get("onset_hours") or 0)
    # Resource estimation proxy for ESI
    features["needs_resources"] = int(sum([features.get("dyspnea",0), features.get("sweating",0)]) > 0)
    return features
