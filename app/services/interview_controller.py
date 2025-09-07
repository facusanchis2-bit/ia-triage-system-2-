from __future__ import annotations
from typing import Dict, Any, Tuple

CARDIAC_KW = ("pecho","torác","torac","precordial","angina")
ABDO_KW = ("abdomen","estómago","gastrico","epigastrio","hipogastrio")
HEAD_KW = ("cefalea","cabeza","migraña","ictus","ACV")

def route_branch(chief: str) -> str:
    lc = (chief or "").lower()
    if any(k in lc for k in CARDIAC_KW): return "cardiac"
    if any(k in lc for k in ABDO_KW): return "abdominal"
    if any(k in lc for k in HEAD_KW): return "neuro"
    return "general"

def next_question(state: Dict[str, Any]) -> Tuple[str, str]:
    branch = route_branch(state.get("chief_complaint",""))
    ans = state.get("answers", {})
    if branch == "cardiac":
        for key, q in [
            ("onset_hours", "¿Hace cuántas horas inició el dolor en el pecho?"),
            ("radiation_left_arm", "¿Irradia al brazo izquierdo? (sí/no)"),
            ("dyspnea", "¿Hay falta de aire (disnea)? (sí/no)"),
            ("sweating", "¿Sudoración? (sí/no)"),
            ("nausea", "¿Náuseas? (sí/no)")
        ]:
            if key not in ans: return key, q
    elif branch == "abdominal":
        for key, q in [
            ("quadrant", "¿En qué zona del abdomen duele (HD,HE,ME,MI,HI)?"),
            ("fever", "¿Fiebre? (sí/no)"),
            ("vomit", "¿Vómitos? (sí/no)"),
            ("diarrhea", "¿Diarrea? (sí/no)")
        ]:
            if key not in ans: return key, q
    elif branch == "neuro":
        for key, q in [
            ("sudden", "¿Inicio súbito como un trueno? (sí/no)"),
            ("neck_rigidity", "¿Rigidez de nuca? (sí/no)"),
            ("focal_deficit", "¿Déficit neurológico focal? (sí/no)")
        ]:
            if key not in ans: return key, q
    else:
        for key, q in [("pain_scale", "En una escala 0-10, ¿qué intensidad?" )]:
            if key not in ans: return key, q
    return "__complete__", "Gracias. Con eso ya podemos clasificar."
