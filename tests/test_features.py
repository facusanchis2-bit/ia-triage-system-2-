from app.services.feature_builder import build_features

def test_feature_mapping():
    state = {
        "patient":{"age":70},
        "chief_complaint":"dolor en el pecho",
        "answers":{"dyspnea":"sí","sweating":"no","radiation_left_arm":"sí"}
    }
    feats = build_features(state)
    assert feats["age"] == 70
    assert feats["chest_pain"] == 1
    assert feats["dyspnea"] == 1
    assert feats["radiation_left_arm"] == 1
