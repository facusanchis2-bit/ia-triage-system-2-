from fastapi import APIRouter, HTTPException
from typing import Literal
import json, csv, io
from ..services.persistence import get_engine
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from ..schemas.audit import SessionState

router = APIRouter()

@router.get("/export/{session_id}")
async def export_session(session_id: str, format: Literal["json","csv"] = "json"):
    engine = get_engine()
    async with AsyncSession(engine) as session:  # type: ignore
        res = await session.exec(select(SessionState).where(SessionState.session_id==session_id))  # type: ignore
        ss = res.first()
        if not ss:
            raise HTTPException(status_code=404, detail="Session not found")
        state = json.loads(ss.state_json_redacted)
        if format == "json":
            return state
        else:
            # Flatten to CSV (simple 2-level flatten)
            flat = []
            for k, v in state.items():
                if isinstance(v, dict):
                    for k2, v2 in v.items():
                        flat.append({"key": f"{k}.{k2}", "value": json.dumps(v2, ensure_ascii=False)})
                else:
                    flat.append({"key": k, "value": json.dumps(v, ensure_ascii=False)})
            buf = io.StringIO()
            writer = csv.DictWriter(buf, fieldnames=["key","value"])
            writer.writeheader()
            writer.writerows(flat)
            return buf.getvalue()
