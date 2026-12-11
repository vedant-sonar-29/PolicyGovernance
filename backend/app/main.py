import sys
import os
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from backend.app.core.config import settings
from backend.app.api.endpoints import router as api_router
from backend.app.db.database import engine, Base
from backend.app.db.models import ModelRegistry, AuditLog, DigitalTwinSnapshotRecord
from backend.app.governance.model_registry_service import model_registry_service

# Create DB tables
Base.metadata.create_all(bind=engine)

# Seed Model Registry with initial behaviour profiles if empty
model_registry_service.seed_model_registry()

app = FastAPI(
    title="AI Governance Digital Twin API",
    description="Digital Twin-Based Predictive Framework for Real-Time Policy Drift Detection and Governance of Evolving AI Models",
    version=settings.VERSION,
    openapi_url="/api/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enable CORS for local React development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API routes
app.include_router(api_router, prefix=settings.API_V1_STR)

# Serve Frontend static build if present
DIST_DIR = BASE_DIR / "frontend" / "dist"
if DIST_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(DIST_DIR / "assets")), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file_path = DIST_DIR / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(DIST_DIR / "index.html")
else:
    @app.get("/")
    def root():
        return {
            "system": "AI Governance Digital Twin Framework",
            "version": settings.VERSION,
            "docs": "/docs",
            "api_prefix": settings.API_V1_STR,
            "frontend": "Run 'npm run dev' inside the frontend/ directory for the React UI."
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="127.0.0.1", port=8000, reload=True)
