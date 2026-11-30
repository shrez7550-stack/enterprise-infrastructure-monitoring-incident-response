import uuid
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.models import Incident, Alert, Server, Service, SecurityEvent, AuditLog
from app.services.ai_analyzer import AIIncidentAnalyzer
from app.services.automated_recovery import AutomatedRecoveryEngine

class FailureSimulationEngine:
    @classmethod
    def trigger_scenario(cls, scenario: str, db: Session, auto_recover: bool = False) -> dict:
        incident_id = f"INC-2026-{uuid.uuid4().hex[:6].upper()}"

        if scenario == "app_crash":
            # Scenario 1: Application container crashes
            service = db.query(Service).filter(Service.name == "app-server-01").first()
            if service:
                service.status = "stopped"

            server = db.query(Server).filter(Server.hostname == "app-node-01").first()
            if server:
                server.status = "degraded"

            raw_logs = "2026-11-30 21:00:12 [ERROR] worker process 1409 terminated unexpectedly. Exit code 137 (OOMKilled). Connection refused on port 8001."
            analysis = AIIncidentAnalyzer.analyze(raw_logs, "app-server-01", incident_id)

            incident = Incident(
                id=incident_id,
                title="Application Container Crash - OOMKilled",
                category="application",
                severity="critical",
                status="diagnosing",
                affected_service="app-server-01",
                description="Container app-server-01 exited unexpectedly with code 137 due to memory limit breach.",
                root_cause=analysis.probable_root_cause,
                remediation_plan="\n".join(analysis.actionable_remediation),
                created_at=datetime.utcnow()
            )
            db.add(incident)

            alert = Alert(
                incident_id=incident_id,
                alert_rule="ContainerDownAlert",
                severity="critical",
                message="Service app-server-01 health check failed: connection refused on port 8001",
                metric_value=0.0,
                threshold=1.0
            )
            db.add(alert)
            db.commit()

            msg = "Triggered Scenario 1: Application Container Crash. Incident created and alert dispatched."
            recommended_action = "restart_container"

        elif scenario == "db_failure":
            # Scenario 2: Database becomes unavailable
            service = db.query(Service).filter(Service.name == "postgresql").first()
            if service:
                service.status = "stopped"

            server = db.query(Server).filter(Server.hostname == "db-primary-01").first()
            if server:
                server.status = "unreachable"

            raw_logs = "2026-11-30 21:00:15 [FATAL] could not connect to server: Connection refused. Is the server running on host '10.0.3.50' and accepting TCP/IP connections on port 5432?"
            analysis = AIIncidentAnalyzer.analyze(raw_logs, "postgresql", incident_id)

            incident = Incident(
                id=incident_id,
                title="PostgreSQL Cluster Connectivity Failure",
                category="database",
                severity="critical",
                status="diagnosing",
                affected_service="postgresql",
                description="Primary database node 10.0.3.50:5432 is rejecting incoming socket connections.",
                root_cause=analysis.probable_root_cause,
                remediation_plan="\n".join(analysis.actionable_remediation),
                created_at=datetime.utcnow()
            )
            db.add(incident)

            alert = Alert(
                incident_id=incident_id,
                alert_rule="DatabaseConnectionFailureAlert",
                severity="critical",
                message="PostgreSQL connection pool exhausted. TCP port 5432 unreachable.",
                metric_value=0.0,
                threshold=1.0
            )
            db.add(alert)
            db.commit()

            msg = "Triggered Scenario 2: Database Outage. Critical alert raised and recovery plan synthesized."
            recommended_action = "reconnect_database"

        elif scenario == "high_cpu":
            # Scenario 3: High CPU load spike
            server = db.query(Server).filter(Server.hostname == "app-node-02").first()
            if server:
                server.cpu_usage = 97.4
                server.status = "degraded"

            raw_logs = "2026-11-30 21:00:20 [WARN] CPU usage > 90% sustained for 3m. Load average 14.2 on 2-core node. Thread starvation observed in worker threadpool."
            analysis = AIIncidentAnalyzer.analyze(raw_logs, "app-node-02", incident_id)

            incident = Incident(
                id=incident_id,
                title="Severe CPU Saturation - app-node-02",
                category="infrastructure",
                severity="high",
                status="diagnosing",
                affected_service="app-node-02",
                description="CPU utilisation reached 97.4%, exceeding threshold of 85.0%. System responsiveness degraded.",
                root_cause=analysis.probable_root_cause,
                remediation_plan="\n".join(analysis.actionable_remediation),
                created_at=datetime.utcnow()
            )
            db.add(incident)

            alert = Alert(
                incident_id=incident_id,
                alert_rule="HighCPUThresholdBreached",
                severity="high",
                message="app-node-02 CPU utilization at 97.4% (Threshold: 85.0%)",
                metric_value=97.4,
                threshold=85.0
            )
            db.add(alert)
            db.commit()

            msg = "Triggered Scenario 3: CPU Load Spike (97.4%). Alert fired."
            recommended_action = "throttle_cpu_process"

        elif scenario == "network_cut":
            # Scenario 4: Simulated network disconnect
            raw_logs = "2026-11-30 21:00:25 [ERROR] ETIMEDOUT connect 10.0.2.15:8001. Host unreachable, 100% packet loss detected across edge-proxy bridge."
            analysis = AIIncidentAnalyzer.analyze(raw_logs, "edge-proxy-01", incident_id)

            incident = Incident(
                id=incident_id,
                title="Internal Network Partition - Subnet 10.0.2.0/24",
                category="network",
                severity="high",
                status="diagnosing",
                affected_service="edge-proxy-01",
                description="TCP handshake timeout between reverse proxy and backend application servers.",
                root_cause=analysis.probable_root_cause,
                remediation_plan="\n".join(analysis.actionable_remediation),
                created_at=datetime.utcnow()
            )
            db.add(incident)

            alert = Alert(
                incident_id=incident_id,
                alert_rule="NetworkPacketLossCritical",
                severity="high",
                message="Packet loss 100% between edge proxy and backend subnet",
                metric_value=100.0,
                threshold=5.0
            )
            db.add(alert)
            db.commit()

            msg = "Triggered Scenario 4: Network Disconnection. Diagnostics collected."
            recommended_action = "reset_network_interface"

        elif scenario == "brute_force_auth":
            # Scenario 5: Repeated failed authentication
            raw_logs = "2026-11-30 21:00:30 [SECURITY] 25 failed login attempts for user 'admin' within 60s from source IP 198.51.100.42. 401 Unauthorized."
            analysis = AIIncidentAnalyzer.analyze(raw_logs, "auth-service", incident_id)

            incident = Incident(
                id=incident_id,
                title="Brute Force Credential Attack Detected",
                category="security",
                severity="high",
                status="diagnosing",
                affected_service="auth-service",
                description="Repeated authentication failures detected from external IP 198.51.100.42 against /api/v1/auth/login.",
                root_cause=analysis.probable_root_cause,
                remediation_plan="\n".join(analysis.actionable_remediation),
                created_at=datetime.utcnow()
            )
            db.add(incident)

            sec_event = SecurityEvent(
                event_type="brute_force_auth",
                severity="critical",
                source_ip="198.51.100.42",
                target_service="auth-service",
                details="25 consecutive invalid password submissions from IP 198.51.100.42",
                blocked=True,
                timestamp=datetime.utcnow()
            )
            db.add(sec_event)

            alert = Alert(
                incident_id=incident_id,
                alert_rule="SecurityBruteForceAttempt",
                severity="high",
                message="Brute force auth attempt from 198.51.100.42 targeting admin account",
                metric_value=25.0,
                threshold=5.0
            )
            db.add(alert)
            db.commit()

            msg = "Triggered Scenario 5: Brute Force Authentication. Security event and alert logged."
            recommended_action = "block_ip_firewall"

        else:
            raise ValueError(f"Unknown scenario '{scenario}'.")

        # Record audit log
        audit = AuditLog(
            user="simulation-controller",
            action=f"TRIGGER_SIMULATION_{scenario.upper()}",
            target_resource=incident.affected_service,
            status="SUCCESS",
            ip_address="127.0.0.1",
            timestamp=datetime.utcnow()
        )
        db.add(audit)
        db.commit()

        recovery_result = None
        if auto_recover:
            recovery_result = AutomatedRecoveryEngine.execute_recovery(incident_id, recommended_action, db)

        return {
            "scenario": scenario,
            "triggered": True,
            "incident_id": incident_id,
            "message": msg,
            "recommended_action": recommended_action,
            "auto_recovered": auto_recover,
            "recovery_result": recovery_result,
            "details": {
                "category": incident.category,
                "severity": incident.severity,
                "affected_service": incident.affected_service
            }
        }
