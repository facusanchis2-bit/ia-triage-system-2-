from __future__ import annotations
from typing import Dict, List
import csv, pathlib

BASE = pathlib.Path(__file__).resolve().parents[1] / "data" / "ontology"

def load_map(fname: str) -> Dict[str, str]:
    path = BASE / fname
    if not path.exists(): return {}
    out: Dict[str,str] = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            out[row.get("label","" ).lower()] = row.get("code","" )
    return out

SNOMED = load_map("snomed_sample.csv")
ICD10 = load_map("icd10_sample.csv")

def map_to_codes(labels: List[str]) -> Dict[str, Dict[str, str]]:
    return {
        l: {
            "snomed": SNOMED.get(l.lower(), "UNK"),
            "icd10": ICD10.get(l.lower(), "UNK"),
        } for l in labels
    }
