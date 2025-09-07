from __future__ import annotations
from typing import Dict, Any, List
import json, numpy as np, os

ESI_TO_MANCHESTER = {1: "Rojo", 2: "Naranja", 3: "Amarillo", 4: "Verde", 5: "Azul"}

class ClassifierWrapper:
    def __init__(self, model_path: str, backend: str = "lightgbm") -> None:
        self.model_path = model_path
        self.backend = backend
        # In this stub, we won't load heavy models; we simulate probabilities
        self.labels = [1,2,3,4,5]

    def predict_proba(self, features: Dict[str, Any]) -> List[float]:
        # Heuristic: chest pain & dyspnea -> shift probability to ESI 2
        base = np.array([0.05,0.15,0.5,0.2,0.1], dtype=float)
        if features.get("chest_pain",0)==1 and features.get("dyspnea",0)==1:
            base = np.array([0.05,0.55,0.25,0.1,0.05])
        if features.get("sweating",0)==1:
            base = base + np.array([0.05,0.1, -0.05, -0.05, -0.05])
        base = np.clip(base, 0.01, None)
        base = base / base.sum()
        return base.tolist()

    def decide(self, features: Dict[str, Any]) -> Dict[str, Any]:
        probas = self.predict_proba(features)
        esi_idx = int(np.argmax(probas))
        esi = self.labels[esi_idx]
        return {
            "probas": probas,
            "esi": esi,
            "manchester": ESI_TO_MANCHESTER.get(esi, "UNK"),
        }
