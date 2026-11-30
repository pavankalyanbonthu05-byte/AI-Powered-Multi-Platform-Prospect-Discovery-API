import logging
from fastapi import FastAPI, HTTPException

from app.schemas import ProspectDiscoveryRequest, ProspectDiscoveryResponse
from app.services.prospect_service import ProspectService

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

app = FastAPI(
    title="AI-Powered Multi-Platform Prospect Discovery API",
    description="Discovers, validates, and consolidates public prospects across multiple platforms using natural-language queries.",
    version="1.0.0",
)

prospect_service = ProspectService()


@app.get("/")
async def root():
    return {
        "message": "AI-Powered Multi-Platform Prospect Discovery API is running.",
        "docs": "/docs",
        "endpoint": "POST /prospect-discovery",
        "health": "/health",
    }


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.post("/prospect-discovery", response_model=ProspectDiscoveryResponse)
async def discover_prospects(request: ProspectDiscoveryRequest):
    try:
        return await prospect_service.discover_prospects(request.query)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        logging.exception("Unexpected error during prospect discovery")
        raise HTTPException(status_code=500, detail=f"Prospect discovery failed: {exc}")
