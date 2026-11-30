import re
from typing import Dict, Any, List
from app.schemas.schemas import AIAnalysisResponse

class AIIncidentAnalyzer:
    """
    Intelligent Incident Diagnosis Engine.
    Operates without requiring paid cloud API keys using deterministic NLP pattern matching,
    decision trees, and contextual heuristic evaluation.
    """

    SIGNATURES = [
        {
            "category": "database_failure",
            "regex": r"(could not connect to server|connection refused|FATAL: password authentication failed|deadlock detected|too many connections|5432)",
            "root_cause": "PostgreSQL connection exhaustion or network isolation on port 5432.",
            "severity": "critical",
            "actions": [
                "Verify PostgreSQL listener status using 'pg_isready -h localhost -p 5432'",
                "Inspect database connection pool saturation in application configuration",
                "Execute safe database reconnect workflow with backoff retry",
                "Check Docker container health status for postgres-primary"
            ]
        },
        {
            "category": "container_crash",
            "regex": r"(OOMKilled|exit code 137|SIGKILL|container terminated|CrashLoopBackOff|Segmentation fault)",
            "root_cause": "Container memory limit exceeded (OOMKilled) or abrupt SIGKILL by host kernel.",
            "severity": "critical",
            "actions": [
                "Inspect Docker daemon cgroup memory limits in docker-compose.yml",
                "Trigger automated container restart with safe health verification",
                "Analyze memory heap profiles for uncollected memory leaks",
                "Scale container memory allocation from 512MB to 1024MB"
            ]
        },
        {
            "category": "high_cpu_saturation",
            "regex": r"(CPU usage > 90%|load average exceeded|cpu throttling|process spinning|thread starvation)",
            "root_cause": "CPU thread starvation caused by unthrottled worker process or runaway loop.",
            "severity": "high",
            "actions": [
                "Identify rogue PID using top/psutil inspection",
                "Apply CPU nice priority throttling or restart runaway worker task",
                "Verify task queue worker concurrency limits",
                "Scale out additional application replica behind Nginx load balancer"
            ]
        },
        {
            "category": "network_partition",
            "regex": r"(ETIMEDOUT|ECONNREFUSED|host unreachable|DNS resolution failed|no route to host|packet loss)",
            "root_cause": "Docker network bridge segmentation or DNS resolver timeout on internal interface.",
            "severity": "high",
            "actions": [
                "Execute socket diagnostic probe to check port availability",
                "Verify Docker bridge network connectivity (docker network inspect)",
                "Flush local DNS cache and verify CoreDNS / 127.0.0.11 upstream resolver",
                "Check Linux UFW firewall rules for blocked internal subnets"
            ]
        },
        {
            "category": "security_brute_force",
            "regex": r"(failed login|authentication failure|invalid credentials|brute force|unauthorized access|401 Unauthorized)",
            "root_cause": "Credential stuffing or brute-force attack targeting authentication API.",
            "severity": "high",
            "actions": [
                "Identify offending source IP address from reverse proxy X-Forwarded-For logs",
                "Apply dynamic IP block via UFW firewall / iptables drop rule",
                "Trigger Fail2ban automated jail jail-fastapi-auth",
                "Enforce rate limiting on /api/v1/auth/login endpoint"
            ]
        }
    ]

    @classmethod
    def analyze(cls, logs: str, service_name: str, incident_id: str = None) -> AIAnalysisResponse:
        matched_patterns = []
        probable_cause = "General service anomaly detected during health telemetry check."
        severity = "medium"
        remediations = [
            "Inspect recent service stdout and stderr logs",
            "Verify environment configuration parameters",
            "Check upstream dependencies and dependent socket endpoints"
        ]
        confidence = 0.75

        for sig in cls.SIGNATURES:
            if re.search(sig["regex"], logs, re.IGNORECASE):
                matched_patterns.append(sig["category"])
                probable_cause = sig["root_cause"]
                severity = sig["severity"]
                remediations = sig["actions"]
                confidence = 0.94
                break

        if not matched_patterns:
            matched_patterns.append("unclassified_warning")

        post_summary = (
            f"Automated incident diagnosis completed for {service_name}. "
            f"Identified pattern '{matched_patterns[0]}' with {int(confidence*100)}% confidence. "
            f"Determined probable root cause: {probable_cause}. "
            f"Recommended {len(remediations)} remediation steps."
        )

        return AIAnalysisResponse(
            incident_id=incident_id,
            detected_patterns=matched_patterns,
            probable_root_cause=probable_cause,
            severity_classification=severity,
            confidence_score=confidence,
            actionable_remediation=remediations,
            post_incident_summary=post_summary,
            diagnosis_engine="heuristic-nlp-engine (Zero-Cost Offline Rule Classifier)"
        )
