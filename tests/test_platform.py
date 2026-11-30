import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"

def test_infrastructure_inventory(client):
    response = client.get("/api/v1/infrastructure/servers")
    assert response.status_code == 200
    servers = response.json()
    assert len(servers) >= 5
    hostnames = [s["hostname"] for s in servers]
    assert "edge-proxy-01" in hostnames
    assert "app-node-01" in hostnames
    assert "db-primary-01" in hostnames

def test_network_diagnostics_dns_and_socket(client):
    # Test localhost diagnostics
    response = client.post("/api/v1/network/diagnostics", json={"target_host": "127.0.0.1", "target_port": 8000})
    assert response.status_code == 200
    diag = response.json()
    assert diag["dns_status"] == "resolved"
    assert "target_host" in diag

    # Test network topology retrieval
    topo_res = client.get("/api/v1/network/topology")
    assert topo_res.status_code == 200
    topo = topo_res.json()
    assert len(topo["nodes"]) >= 5
    assert len(topo["edges"]) >= 5

def test_scenario_1_app_crash_and_recovery(client):
    res = client.post("/api/v1/simulations/trigger?auto_recover=true", json={"scenario": "app_crash"})
    assert res.status_code == 200
    data = res.json()
    assert data["triggered"] is True
    assert data["auto_recovered"] is True
    assert data["recommended_action"] == "restart_container"

def test_scenario_2_db_failure_and_recovery(client):
    res = client.post("/api/v1/simulations/trigger?auto_recover=true", json={"scenario": "db_failure"})
    assert res.status_code == 200
    data = res.json()
    assert data["triggered"] is True
    assert data["recommended_action"] == "reconnect_database"

def test_scenario_3_high_cpu_saturation(client):
    res = client.post("/api/v1/simulations/trigger?auto_recover=true", json={"scenario": "high_cpu"})
    assert res.status_code == 200
    data = res.json()
    assert data["triggered"] is True
    assert data["recommended_action"] == "throttle_cpu_process"

def test_scenario_4_network_partition(client):
    res = client.post("/api/v1/simulations/trigger?auto_recover=true", json={"scenario": "network_cut"})
    assert res.status_code == 200
    data = res.json()
    assert data["triggered"] is True
    assert data["recommended_action"] == "reset_network_interface"

def test_scenario_5_brute_force_security_attack(client):
    res = client.post("/api/v1/simulations/trigger?auto_recover=true", json={"scenario": "brute_force_auth"})
    assert res.status_code == 200
    data = res.json()
    assert data["triggered"] is True
    assert data["recommended_action"] == "block_ip_firewall"

def test_ai_incident_assistant_analysis(client):
    error_logs = "2026-11-30 [FATAL] could not connect to server: Connection refused on port 5432"
    res = client.post("/api/v1/ai-assistant/analyze", json={
        "error_logs": error_logs,
        "service_name": "postgresql"
    })
    assert res.status_code == 200
    analysis = res.json()
    assert "database_failure" in analysis["detected_patterns"]
    assert analysis["confidence_score"] > 0.8
    assert len(analysis["actionable_remediation"]) >= 3

def test_operational_analytics(client):
    res = client.get("/api/v1/analytics/summary")
    assert res.status_code == 200
    analytics = res.json()
    assert "mttd_seconds" in analytics
    assert "mttr_seconds" in analytics
    assert "system_availability_pct" in analytics
    assert analytics["total_incidents"] > 0
