from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    r = client.get('/health')
    assert r.status_code == 200
    assert r.json()['status'] == 'ok'

def test_triage_flow():
    payload = {
        "context": {
            "patient": {"age": 54},
            "chief_complaint": "dolor en el pecho desde hace 2 horas",
        }
    }
    r = client.post('/triage', json=payload)
    assert r.status_code == 200
    data = r.json()
    assert data["completed"] is False
    assert "next_question" in data
