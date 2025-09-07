import time, hashlib, json
from typing import Callable
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from loguru import logger
from .config import get_settings

def hash_str(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:12]

class AuditMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        cfg = get_settings()
        start = time.time()
        request_id = hash_str(f"{start}-{request.url}-{request.headers.get('X-User-Id','anon')}")
        user_id = request.headers.get("X-User-Id", "anon")
        try:
            response = await call_next(request)
            latency_ms = int((time.time() - start) * 1000)
            logger.info(
                json.dumps({
                    "event": "api_call",
                    "request_id": request_id,
                    "user_id": user_id,
                    "path": str(request.url.path),
                    "status_code": response.status_code,
                    "latency_ms": latency_ms,
                    "model_version": cfg.MODEL_VERSION,
                })
            )
            response.headers["X-Request-Id"] = request_id
            return response
        except Exception as e:
            logger.exception(f"[{request_id}] Unhandled error")
            raise
