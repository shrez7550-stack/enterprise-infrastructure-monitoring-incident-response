from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.db.session import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(30), default="operator")  # admin, engineer, analyst, operator
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Server(Base):
    __tablename__ = "servers"
    id = Column(Integer, primary_key=True, index=True)
    hostname = Column(String(100), unique=True, index=True, nullable=False)
    ip_address = Column(String(45), nullable=False)
    role = Column(String(50), nullable=False)  # app-node, db-primary, edge-proxy, telemetry
    os_type = Column(String(50), default="Ubuntu 24.04 LTS")
    status = Column(String(20), default="healthy")  # healthy, degraded, unreachable, recovering
    cpu_usage = Column(Float, default=12.5)
    memory_usage = Column(Float, default=35.0)
    disk_usage = Column(Float, default=42.0)
    last_seen = Column(DateTime, default=datetime.utcnow)
    services = relationship("Service", back_populates="server", cascade="all, delete-orphan")

class Service(Base):
    __tablename__ = "services"
    id = Column(Integer, primary_key=True, index=True)
    server_id = Column(Integer, ForeignKey("servers.id"), nullable=False)
    name = Column(String(100), index=True, nullable=False)
    port = Column(Integer, nullable=False)
    protocol = Column(String(10), default="TCP")
    status = Column(String(20), default="running")  # running, stopped, degraded
    health_endpoint = Column(String(255), default="/health")
    uptime_seconds = Column(Integer, default=86400)
    last_check = Column(DateTime, default=datetime.utcnow)
    server = relationship("Server", back_populates="services")

class Incident(Base):
    __tablename__ = "incidents"
    id = Column(String(50), primary_key=True, index=True)  # INC-2026-001
    title = Column(String(200), nullable=False)
    category = Column(String(50), nullable=False)  # infrastructure, application, database, network, security
    severity = Column(String(20), nullable=False)  # critical, high, medium, low
    status = Column(String(20), default="detected")  # detected, diagnosing, remediating, verified, resolved
    affected_service = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    root_cause = Column(Text, nullable=True)
    remediation_plan = Column(Text, nullable=True)
    recovery_log = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    alerts = relationship("Alert", back_populates="incident")
    recoveries = relationship("RecoveryExecution", back_populates="incident")

class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(String(50), ForeignKey("incidents.id"), nullable=True)
    alert_rule = Column(String(100), nullable=False)
    severity = Column(String(20), nullable=False)
    message = Column(Text, nullable=False)
    metric_value = Column(Float, nullable=True)
    threshold = Column(Float, nullable=True)
    triggered_at = Column(DateTime, default=datetime.utcnow)
    is_acknowledged = Column(Boolean, default=False)
    incident = relationship("Incident", back_populates="alerts")

class SecurityEvent(Base):
    __tablename__ = "security_events"
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String(50), nullable=False)  # failed_login, brute_force, unauthorized_api, ufw_block
    severity = Column(String(20), default="medium")
    source_ip = Column(String(45), nullable=False)
    target_service = Column(String(100), nullable=False)
    details = Column(Text, nullable=False)
    blocked = Column(Boolean, default=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    user = Column(String(50), default="system")
    action = Column(String(100), nullable=False)
    target_resource = Column(String(100), nullable=False)
    status = Column(String(20), default="success")
    ip_address = Column(String(45), default="127.0.0.1")
    timestamp = Column(DateTime, default=datetime.utcnow)

class RecoveryExecution(Base):
    __tablename__ = "recovery_executions"
    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(String(50), ForeignKey("incidents.id"), nullable=False)
    scenario = Column(String(100), nullable=False)
    action_taken = Column(String(200), nullable=False)
    status = Column(String(20), default="success")  # success, failed, in_progress
    execution_output = Column(Text, nullable=False)
    executed_at = Column(DateTime, default=datetime.utcnow)
    incident = relationship("Incident", back_populates="recoveries")

class NetworkMetric(Base):
    __tablename__ = "network_metrics"
    id = Column(Integer, primary_key=True, index=True)
    source_host = Column(String(100), default="edge-proxy-01")
    target_host = Column(String(100), nullable=False)
    target_port = Column(Integer, nullable=False)
    latency_ms = Column(Float, default=1.2)
    packet_loss_pct = Column(Float, default=0.0)
    dns_status = Column(String(20), default="resolved")
    tcp_status = Column(String(20), default="connected")
    timestamp = Column(DateTime, default=datetime.utcnow)
