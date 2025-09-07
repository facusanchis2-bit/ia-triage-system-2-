from __future__ import annotations
from fastapi import APIRouter, Depends
from typing import Dict, Any
import uuid, json
from ..schemas.triage_io import TriageRequest, IntermediateResponse, CompletedResponse, TriageResult, SHAPItem, GenerativeSummary
from ..services import interview_controller as ic
from ..services import nlp_pipeline as nlp
from ..services.feature_builder import build_features
from ..services.classifier import ClassifierWrapper
from ..services.rules_engine import hard_overrides, validate_consistency
from ..services.explainer import shap_top_contribs
from ..services.generative import generate
from ..services.persistence import upsert_session_state, add_audit
from ..services.redaction import maybe_redact_for_storage
from ..config import get_settings
from ..utils.hashers import hash_any

router = APIRouter()

clf = ClassifierWrapper(model_path="app/data/models/model_lgbm.bin", backend="lightgbm")

@router.post("/triage", response_model=IntermediateResponse | CompletedResponse)
async def triage(req: TriageRequest):
    # Initialize session
    session_id = req.session_id or uuid.uuid4().hex[:12]
    state: Dict[str, Any] = {
        "session_id": session_id,
        "patient": (req.context.patient.model_dump() if req.context.patient else {}),
        "chief_complaint": req.context.chief_complaint or "",
        "timeline": req.context.timeline or [],
        "answers": req.context.answers or {},
        "extracted_entities": req.context.extracted_entities or {},
        "derived_features": req.context.derived_features or {},
        "disclaimer_ack": True,
    }

    # Update answers with the incoming step/input (if any)
    if req.step and req.input is not None:
        state["answers"][req.step] = req.input

    # Extract NER and normalize
    ner_res = nlp.run_ner(state.get("chief_complaint",""), json.dumps(req.input or ""))
    # Merge normalized
    state["extracted_entities"].update({e.label: state.get("extracted_entities", {}).get(e.label, []) + [e.text] for e in ner_res.entities})
    state["derived_features"].update(ner_res.normalized)

    # Interview flow
    next_key, next_q = ic.next_question(state)
    if next_key != "__complete__":
        snapshot = {"progress": next_key, "redacted": True}
        # Persist partial state (redacted)
        await upsert_session_state(maybe_redact_for_storage(state))
        return IntermediateResponse(session_id=session_id, next_question=next_q, completed=False, state_snapshot=snapshot)

    # Build features and classify
    feats = build_features(state)
    state["derived_features"].update(feats)
    override, forced_esi, reason = hard_overrides(feats)
    clf_out = clf.decide(feats)
    pred_esi = forced_esi if override else clf_out["esi"]
    pred_esi = validate_consistency(pred_esi)
    mapped = clf_out["manchester"]
    shap_top = shap_top_contribs(feats)

    # Generative layer
    gen_out, prompt_hash = generate(state, {"esi": pred_esi, "manchester": mapped, "probas": clf_out["probas"]})

    # Final result
    triage_result = TriageResult(
        predicted_ESI=pred_esi,
        mapped_manchester=mapped,
        possible_differentials=["SCA","Reflujo","Costocondritis"],
        recommendation="Derivar a emergencias. ECG en <10 min.",
        shap_top=[SHAPItem(**x) for x in shap_top],
        override_applied=override,
    )
    completed = CompletedResponse(
        session_id=session_id,
        completed=True,
        triage_result=triage_result,
        generative_summary=GenerativeSummary(**gen_out)
    )

    # Persist auditable state
    await upsert_session_state(maybe_redact_for_storage(state))
    await add_audit({
        "session_id": session_id,
        "user_id": "anon",
        "model_version": get_settings().MODEL_VERSION,
        "pipeline_hash": hash_any({"features": list(feats.keys())}),
        "prompt_hash": prompt_hash,
        "inputs_redacted": json.dumps(maybe_redact_for_storage(state), ensure_ascii=False),
        "output_summary": json.dumps(triage_result.model_dump(), ensure_ascii=False),
        "disclaimer_ack": True,
    })

    return completed
