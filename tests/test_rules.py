from app.services.rules_engine import hard_overrides

def test_escalates_to_esi1():
    feats = {"chest_pain":1, "dyspnea":1, "sweating":1}
    applied, esi, reason = hard_overrides(feats)
    assert applied and esi == 1 and reason
