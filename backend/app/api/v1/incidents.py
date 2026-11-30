from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.models import Incident
from app.schemas.schemas import IncidentResponse
from app.services.automated_recovery import AutomatedRecoveryEngine
from app.core.security import get_current_user

router = APIRouter()

@router.get("", response_model=List[IncidentResponse])
def get_incidents(
    status: Optional[str] = None,
    category: Optional[str] = None,
    severity: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Incident)
    if status:
        query = query.filter(Incident.status == status)
    if category:
        query = query.filter(Incident.category == category)
    if severity:
        query = query.filter(Incident.severity == severity)
    return query.order_by(Incident.created_at.desc()).all()

@router.get("/{incident_id}", response_model=IncidentResponse)
def get_incident(incident_id: str, db: Session = Depends(get_db)):
    inc = db.query(Incident).filter(Incident.id == incident_id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    return inc

@router.post("/{incident_id}/recover")
def execute_incident_recovery(
    incident_id: str,
    action: str = Body(..., embed=True),
    db: Session = Depends(get_db)
):
    try:
        result = AutomatedRecoveryEngine.execute_recovery(incident_id, action, db, user="operator-ui")
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
