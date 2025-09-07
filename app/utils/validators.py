import re
DOSE_REGEX = re.compile(r"\b\d+(?:\.\d+)?\s?(?:mg|mcg|g|UI|ml)\b", re.IGNORECASE)

def contains_drug_dose(text: str) -> bool:
    return bool(DOSE_REGEX.search(text or ""))
