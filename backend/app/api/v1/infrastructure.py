from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.models import Server, Service, AuditLog
from app.schemas.schemas import ServerResponse, ServiceResponse
from app.core.security import get_current_user, require_roles

router = APIRouter()

@router.get("/servers", response_model=List[ServerResponse])
def get_servers(db: Session = Depends(get_db)):
    return db.query(Server).all()

@router.get("/servers/{server_id}", response_model=ServerResponse)
def get_server(server_id: int, db: Session = Depends(get_db)):
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    return server

@router.get("/services", response_model=List[ServiceResponse])
def get_services(db: Session = Depends(get_db)):
    return db.query(Service).all()

@router.post("/servers/{server_id}/restart")
def restart_server(
    server_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_roles(["admin", "engineer"]))
):
    server = db.query(Server).filter(Server.id == server_id).first()
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    
    server.status = "healthy"
    server.cpu_usage = 15.0
    audit = AuditLog(
        user=current_user.username,
        action="SERVER_RESTART",
        target_resource=server.hostname,
        status="SUCCESS",
        ip_address="127.0.0.1"
    )
    db.add(audit)
    db.commit()
    return {"message": f"Server {server.hostname} restarted successfully", "status": "healthy"}
