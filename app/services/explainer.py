from __future__ import annotations
from typing import Dict, Any, List

def shap_top_contribs(features: Dict[str, Any]) -> List[Dict[str, float]]:
    # Simple proxy explanation: higher-weighted features surfaced first
    weights = {
        "chest_pain_duration_hours": 0.17,
        "dyspnea": 0.14,
        "sweating": 0.12,
        "age": 0.08,
        "radiation_left_arm": 0.06,
        "nausea": 0.05,
    }
    ordered = sorted(weights.items(), key=lambda x: x[1], reverse=True)[:5]
    out = []
    for k, w in ordered:
        out.append({"feature": k, "value": float(features.get(k, 0)), "contrib": float(w)})
    return out
