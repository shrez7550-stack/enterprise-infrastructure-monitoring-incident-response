import psutil
from typing import List
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST, Counter, Gauge
from app.db.session import get_db
from app.models.models import Alert
from app.schemas.schemas import AlertResponse

router = APIRouter()

# Prometheus instrumented metrics
HTTP_REQUESTS_TOTAL = Counter("http_requests_total", "Total HTTP Requests", ["method", "endpoint", "status"])
SYSTEM_CPU_GAUGE = Gauge("system_cpu_usage_percent", "System CPU Utilization Percent")
SYSTEM_MEM_GAUGE = Gauge("system_memory_usage_percent", "System Memory Utilization Percent")

@router.get("/metrics")
def prometheus_metrics():
    # Update current system metrics before scraping
    SYSTEM_CPU_GAUGE.set(psutil.cpu_percent())
    SYSTEM_MEM_GAUGE.set(psutil.virtual_memory().percent)
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

@router.get("/system-stats")
def get_system_stats():
    cpu = psutil.cpu_percent(interval=None)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    net = psutil.net_io_counters()

    return {
        "cpu_percent": cpu,
        "memory": {
            "percent": mem.percent,
            "used_gb": round(mem.used / (1024 ** 3), 2),
            "total_gb": round(mem.total / (1024 ** 3), 2)
        },
        "disk": {
            "percent": disk.percent,
            "used_gb": round(disk.used / (1024 ** 3), 2),
            "total_gb": round(disk.total / (1024 ** 3), 2)
        },
        "network": {
            "bytes_sent_mb": round(net.bytes_sent / (1024 ** 2), 2),
            "bytes_recv_mb": round(net.bytes_recv / (1024 ** 2), 2)
        }
    }

@router.get("/alerts", response_model=List[AlertResponse])
def get_alerts(db: Session = Depends(get_db)):
    return db.query(Alert).order_by(Alert.triggered_at.desc()).all()

@router.post("/alerts/{alert_id}/acknowledge")
def acknowledge_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if alert:
        alert.is_acknowledged = True
        db.commit()
        return {"status": "success", "message": f"Alert {alert_id} acknowledged"}
    return {"status": "error", "message": "Alert not found"}
