from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime

class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    username: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None

class UserLogin(BaseModel):
    username: str
    password: str

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: str = "operator"

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str
    is_active: bool
    created_at: datetime
    class Config:
        from_attributes = True

class ServiceResponse(BaseModel):
    id: int
    name: str
    port: int
    protocol: str
    status: str
    health_endpoint: str
    uptime_seconds: int
    last_check: datetime
    class Config:
        from_attributes = True

class ServerResponse(BaseModel):
    id: int
    hostname: str
    ip_address: str
    role: str
    os_type: str
    status: str
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    last_seen: datetime
    services: List[ServiceResponse] = []
    class Config:
        from_attributes = True

class NetworkDiagnosticRequest(BaseModel):
    target_host: str
    target_port: int = 80
    protocol: str = "TCP"

class NetworkDiagnosticResult(BaseModel):
    target_host: str
    target_port: int
    ip_resolved: Optional[str]
    dns_status: str
    tcp_status: str
    latency_ms: float
    packet_loss_pct: float
    connection_time: datetime = datetime.utcnow()
    details: str

class IncidentCreate(BaseModel):
    title: str
    category: str
    severity: str
    affected_service: str
    description: str

class IncidentResponse(BaseModel):
    id: str
    title: str
    category: str
    severity: str
    status: str
    affected_service: str
    description: str
    root_cause: Optional[str] = None
    remediation_plan: Optional[str] = None
    recovery_log: Optional[str] = None
    created_at: datetime
    resolved_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class AlertResponse(BaseModel):
    id: int
    incident_id: Optional[str]
    alert_rule: str
    severity: str
    message: str
    metric_value: Optional[float]
    threshold: Optional[float]
    triggered_at: datetime
    is_acknowledged: bool
    class Config:
        from_attributes = True

class SecurityEventResponse(BaseModel):
    id: int
    event_type: str
    severity: str
    source_ip: str
    target_service: str
    details: str
    blocked: bool
    timestamp: datetime
    class Config:
        from_attributes = True

class AuditLogResponse(BaseModel):
    id: int
    user: str
    action: str
    target_resource: str
    status: str
    ip_address: str
    timestamp: datetime
    class Config:
        from_attributes = True

class AIAnalysisRequest(BaseModel):
    incident_id: Optional[str] = None
    error_logs: str
    service_name: str
    metrics_context: Optional[Dict[str, Any]] = None

class AIAnalysisResponse(BaseModel):
    incident_id: Optional[str]
    detected_patterns: List[str]
    probable_root_cause: str
    severity_classification: str
    confidence_score: float
    actionable_remediation: List[str]
    post_incident_summary: str
    diagnosis_engine: str  # "heuristic-nlp-engine"

class SimulationRequest(BaseModel):
    scenario: str  # app_crash, db_failure, high_cpu, network_cut, brute_force_auth

class SimulationResponse(BaseModel):
    scenario: str
    triggered: bool
    incident_id: str
    message: str
    details: Dict[str, Any]

class OperationalAnalyticsResponse(BaseModel):
    mttd_seconds: float
    mttr_seconds: float
    system_availability_pct: float
    total_incidents: int
    resolved_incidents: int
    active_incidents: int
    severity_distribution: Dict[str, int]
    recovery_success_rate_pct: float
