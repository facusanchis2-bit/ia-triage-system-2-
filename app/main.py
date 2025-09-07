from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from .middleware_audit import AuditMiddleware
from .routers import triage, export, health, ui
from .services.persistence import init_db

app = FastAPI(title="Intelligent Triage Service", version="0.1.0")
app.add_middleware(AuditMiddleware)
app.include_router(health.router)
app.include_router(triage.router)
app.include_router(export.router)
app.include_router(ui.router)

@app.on_event("startup")
async def _startup():
    await init_db()

app.mount("/static", StaticFiles(directory="app/static"), name="static")
