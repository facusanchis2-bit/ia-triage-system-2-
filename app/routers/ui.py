from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from typing import Optional, Dict, Any
import httpx, uuid

templates = Jinja2Templates(directory="app/templates")
router = APIRouter()

@router.get("/", response_class=HTMLResponse)
async def root(_: Request):
    return RedirectResponse(url="/ui/patient")

@router.get("/ui/patient", response_class=HTMLResponse)
async def patient_form(request: Request):
    session_id = uuid.uuid4().hex[:12]
    return templates.TemplateResponse("patient.html", {"request": request, "session_id": session_id})

@router.post("/ui/patient/next", response_class=HTMLResponse)
async def patient_next(
    request: Request,
    session_id: str = Form(...),
    chief_complaint: str = Form(""),
    age: int = Form(0),
    step: Optional[str] = Form(None),
    answer: Optional[str] = Form(None),
):
    payload: Dict[str, Any] = {
        "session_id": session_id,
        "context": {"patient": {"age": age}, "chief_complaint": chief_complaint},
    }
    if step and answer is not None:
        payload["step"] = step
        payload["input"] = answer

    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000") as client:
        r = await client.post("/triage", json=payload, timeout=10.0)
        r.raise_for_status()
        data = r.json()

    if not data.get("completed"):
        return templates.TemplateResponse(
            "patient.html",
            {
                "request": request,
                "session_id": session_id,
                "chief_complaint": chief_complaint,
                "age": age,
                "next_question": data.get("next_question"),
                "progress": data.get("state_snapshot", {}).get("progress"),
            },
        )
    else:
        return RedirectResponse(url=f"/ui/panel?session_id={session_id}", status_code=303)

@router.get("/ui/panel", response_class=HTMLResponse)
async def doctor_panel(request: Request, session_id: str):
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000") as client:
        try:
            state_r = await client.get(f"/export/{session_id}?format=json", timeout=10.0)
            state = state_r.json()
        except Exception:
            state = {}
    return templates.TemplateResponse("panel.html", {"request": request, "session_id": session_id, "state": state})
