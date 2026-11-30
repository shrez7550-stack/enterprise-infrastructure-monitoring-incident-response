from fastapi import APIRouter
from app.schemas.schemas import AIAnalysisRequest, AIAnalysisResponse
from app.services.ai_analyzer import AIIncidentAnalyzer

router = APIRouter()

@router.post("/analyze", response_model=AIAnalysisResponse)
def analyze_incident_logs(req: AIAnalysisRequest):
    return AIIncidentAnalyzer.analyze(
        logs=req.error_logs,
        service_name=req.service_name,
        incident_id=req.incident_id
    )
