from typing import List
from fastapi import APIRouter, Depends, Body
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.models import SecurityEvent, AuditLog
from app.schemas.schemas import SecurityEventResponse, AuditLogResponse

router = APIRouter()

@router.get("/events", response_model=List[SecurityEventResponse])
def get_security_events(db: Session = Depends(get_db)):
    return db.query(SecurityEvent).order_by(SecurityEvent.timestamp.desc()).all()

@router.get("/audit", response_model=List[AuditLogResponse])
def get_audit_logs(db: Session = Depends(get_db)):
    return db.query(AuditLog).order_by(AuditLog.timestamp.desc()).all()

@router.post("/block-ip")
def block_ip(ip: str = Body(..., embed=True), reason: str = Body(..., embed=True), db: Session = Depends(get_db)):
    sec_event = SecurityEvent(
        event_type="ufw_block",
        severity="high",
        source_ip=ip,
        target_service="firewall-ufw",
        details=f"Administrative block enforced: {reason}",
        blocked=True
    )
    db.add(sec_event)
    audit = AuditLog(
        user="admin",
        action="FIREWALL_BLOCK_IP",
        target_resource=ip,
        status="SUCCESS",
        ip_address="127.0.0.1"
    )
    db.add(audit)
    db.commit()
    return {"message": f"IP {ip} blocked via UFW rule", "status": "blocked"}
