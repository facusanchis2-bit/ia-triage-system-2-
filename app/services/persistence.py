import json
from typing import Dict, Any

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlmodel import SQLModel, select

from ..schemas.audit import SessionState, AuditLog
from ..config import get_settings

_engine: AsyncEngine | None = None

def get_engine() -> AsyncEngine:
    global _engine
    if _engine is None:
        cfg = get_settings()
        # Usamos SQLAlchemy async engine (compatible con sqlite+aiosqlite)
        _engine = create_async_engine(cfg.DB_URL, echo=False, future=True)
    return _engine  # type: ignore[return-value]

async def init_db() -> None:
    engine = get_engine()
    async with engine.begin() as conn:  # type: ignore[attr-defined]
        await conn.run_sync(SQLModel.metadata.create_all)  # type: ignore[arg-type]

async def upsert_session_state(state: Dict[str, Any]) -> None:
    engine = get_engine()
    async with AsyncSession(engine) as session:  # type: ignore[arg-type]
        ss = SessionState(session_id=state["session_id"], state_json_redacted=json.dumps(state, ensure_ascii=False))
        await session.merge(ss)
        await session.commit()

async def add_audit(log: Dict[str, Any]) -> None:
    engine = get_engine()
    async with AsyncSession(engine) as session:  # type: ignore[arg-type]
        al = AuditLog(**log)
        session.add(al)
        await session.commit()
