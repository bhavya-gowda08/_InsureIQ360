import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.databricks_reader import (
    get_gold_claim_metrics,
    get_gold_claim_risk_summary,
    get_investigation_cases,
    get_claim_risk_details,
    get_claim_notifications,
    get_sla_reviews
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="InsureIQ360 API",
    description="Insurance Claims and Risk Analytics Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Welcome to InsureIQ360 API", "status": "Running"}


@app.get("/api/health")
def health():
    return {"status": "healthy"}


@app.get("/api/claim-metrics")
def claim_metrics():
    try:
        data = get_gold_claim_metrics()
        return {"total_records": len(data), "claim_metrics": data}
    except Exception:
        logger.exception("Claim metrics error")
        raise HTTPException(status_code=500, detail="Unable to fetch claim metrics")


@app.get("/api/risk-summary")
def risk_summary():
    try:
        data = get_gold_claim_risk_summary()
        return {"total_records": len(data), "risk_summary": data}
    except Exception:
        logger.exception("Risk summary error")
        raise HTTPException(status_code=500, detail="Unable to fetch risk summary")


@app.get("/api/investigation-cases")
def investigation_cases(priority: str = None, status: str = None):
    try:
        data = get_investigation_cases(priority, status)
        return {"total_records": len(data), "investigation_cases": data}
    except Exception:
        logger.exception("Investigation cases error")
        raise HTTPException(status_code=500, detail="Unable to fetch investigation cases")


@app.get("/api/claims/{claim_id}/risk")
def claim_risk(claim_id: int):
    try:
        data = get_claim_risk_details(claim_id)
        if data is None:
            raise HTTPException(status_code=404, detail="Claim not found")
        return data
    except HTTPException:
        raise
    except Exception:
        logger.exception("Claim risk error")
        raise HTTPException(status_code=500, detail="Unable to fetch claim risk")


@app.get("/api/notifications")
def notifications(status: str = None):
    try:
        data = get_claim_notifications(status)
        return {"total_records": len(data), "notifications": data}
    except Exception:
        logger.exception("Notifications error")
        raise HTTPException(status_code=500, detail="Unable to fetch notifications")


@app.get("/api/sla-reviews")
def sla_reviews():
    try:
        data = get_sla_reviews()
        return {"total_records": len(data), "sla_reviews": data}
    except Exception:
        logger.exception("SLA reviews error")
        raise HTTPException(status_code=500, detail="Unable to fetch SLA reviews")
