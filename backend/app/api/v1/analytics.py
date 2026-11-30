from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.schemas import OperationalAnalyticsResponse
from app.services.operational_analytics import OperationalAnalyticsService

router = APIRouter()

@router.get("/summary", response_model=OperationalAnalyticsResponse)
def get_operational_analytics(db: Session = Depends(get_db)):
    return OperationalAnalyticsService.get_metrics(db)
