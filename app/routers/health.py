from fastapi import APIRouter
from ..config import get_settings

router = APIRouter()

@router.get("/health")
def health():
    cfg = get_settings()
    return {"status": "ok", "model_version": cfg.MODEL_VERSION}
