from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.schemas import SimulationRequest
from app.services.failure_simulation import FailureSimulationEngine

router = APIRouter()

@router.post("/trigger")
def trigger_simulation(
    req: SimulationRequest,
    auto_recover: bool = Query(False, description="Automatically trigger allowlisted recovery action"),
    db: Session = Depends(get_db)
):
    try:
        result = FailureSimulationEngine.trigger_scenario(req.scenario, db, auto_recover=auto_recover)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation error: {str(e)}")

@router.get("/scenarios")
def list_scenarios():
    return [
        {
            "id": "app_crash",
            "name": "Scenario 1: Application Container Crash",
            "target": "app-server-01",
            "description": "Simulates memory limit breach (OOMKilled) terminating worker process.",
            "expected_recovery": "restart_container"
        },
        {
            "id": "db_failure",
            "name": "Scenario 2: Database Connection Failure",
            "target": "postgresql (10.0.3.50:5432)",
            "description": "Simulates connection pool exhaustion and socket rejection.",
            "expected_recovery": "reconnect_database"
        },
        {
            "id": "high_cpu",
            "name": "Scenario 3: Severe CPU Saturation (>90%)",
            "target": "app-node-02",
            "description": "Introduces high compute loop driving CPU usage above 95%.",
            "expected_recovery": "throttle_cpu_process"
        },
        {
            "id": "network_cut",
            "name": "Scenario 4: Network Partition / Packet Loss",
            "target": "edge-proxy-01 bridge",
            "description": "Simulates 100% packet loss and connection timeouts across reverse proxy.",
            "expected_recovery": "reset_network_interface"
        },
        {
            "id": "brute_force_auth",
            "name": "Scenario 5: Repeated Failed Authentication",
            "target": "auth-service (/api/v1/auth/login)",
            "description": "Simulates credential stuffing attack from unauthorized IP 198.51.100.42.",
            "expected_recovery": "block_ip_firewall"
        }
    ]
