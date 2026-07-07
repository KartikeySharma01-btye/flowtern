from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine, Base
import app.models  # ensures all models are registered with Base

from app.api.routes_auth import router as auth_router
from app.api.routes_campaigns import router as campaigns_router
from app.api.routes_leads import router as leads_router
from app.api.routes_audit import router as audit_router
from app.api.routes_outreach import router as outreach_router
from app.api.routes_crm import router as crm_router
from app.api.routes_monitoring import router as monitoring_router

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Flowtern AI Agency OS",
    description="AI-powered lead generation and client acquisition platform",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(campaigns_router)
app.include_router(leads_router)
app.include_router(audit_router)
app.include_router(outreach_router)
app.include_router(crm_router)
app.include_router(monitoring_router)


@app.get("/")
def root():
    return {"message": "Flowtern AI Agency OS", "status": "running", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
