from app.services.redaction import maybe_redact_for_storage

def test_redaction_removes_phi():
    state = {"patient":{"first_name":"Ana","last_name":"P.","age":54,"city":"Córdoba","occupation":"Docente"}}
    out = maybe_redact_for_storage(state)
    assert out["patient"]["first_name"] is None
    assert out["patient"]["city"] is None
