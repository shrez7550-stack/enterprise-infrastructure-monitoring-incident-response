from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.schemas import NetworkDiagnosticRequest, NetworkDiagnosticResult
from app.services.network_diagnostics import NetworkDiagnosticsService
from app.models.models import NetworkMetric

router = APIRouter()

@router.post("/diagnostics", response_model=NetworkDiagnosticResult)
def run_network_diagnostic(req: NetworkDiagnosticRequest, db: Session = Depends(get_db)):
    result = NetworkDiagnosticsService.run_diagnostic(req.target_host, req.target_port)
    
    # Store diagnostic record
    metric = NetworkMetric(
        source_host="gateway-controller",
        target_host=req.target_host,
        target_port=req.target_port,
        latency_ms=result.latency_ms,
        packet_loss_pct=result.packet_loss_pct,
        dns_status=result.dns_status,
        tcp_status=result.tcp_status
    )
    db.add(metric)
    db.commit()
    
    return result

@router.get("/topology")
def get_topology():
    return NetworkDiagnosticsService.get_topology_map()

@router.get("/metrics")
def get_recent_network_metrics(db: Session = Depends(get_db)):
    return db.query(NetworkMetric).order_by(NetworkMetric.timestamp.desc()).limit(20).all()
