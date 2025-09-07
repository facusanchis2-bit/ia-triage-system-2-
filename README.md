# Intelligent Triage Service (MVP)

**Stack:** FastAPI (Python 3.11+), SQLModel/SQLite, LightGBM/XGBoost (stubbed), SHAP (proxy), spaCy/scispaCy (placeholder), RapidFuzz.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -c "import spacy; print('OK')"  # optional check
```

## Run
```bash
bash scripts/run_dev.sh
# -> GET http://localhost:8000/health
```

## API

- `POST /triage`: flujo de entrevista adaptativa; retorna pregunta siguiente o resultado final.
- `GET /export/{session_id}?format=json|csv` exporta la sesión redaccionada.
- `GET /health` estado.
- (Futuro) `GET /model/info`

## Tests
```bash
pytest -q
```

## Notas
- El clasificador y SHAP están *stubbed* para MVP offline. Reemplace `ClassifierWrapper` con carga real de LightGBM/XGBoost y cálculos SHAP por instancia.
- Redacción de PHI deshabilita persistir identificadores cuando `ENABLE_PHI_PERSISTENCE=false`.
- Capa generativa está aislada e incluye filtros de dosis por regex.
- Ontologías SNOMED/ICD-10 de ejemplo en CSV.
```

