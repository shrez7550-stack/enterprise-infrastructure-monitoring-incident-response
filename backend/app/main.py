from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.session import engine, Base, SessionLocal
from app.core.security import get_password_hash
from app.models.models import User, Server, Service, AuditLog
from app.api.v1 import (
    auth,
    infrastructure,
    network,
    monitoring,
    incidents,
    security,
    ai_assistant,
    analytics,
    simulations
)

def init_db_seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # 1. Seed Users if empty
        if not db.query(User).first():
            users = [
                User(username="admin", email="admin@enterprise-infra.local", hashed_password=get_password_hash("admin123"), role="admin"),
                User(username="engineer", email="engineer@enterprise-infra.local", hashed_password=get_password_hash("eng123"), role="engineer"),
                User(username="analyst", email="analyst@enterprise-infra.local", hashed_password=get_password_hash("sec123"), role="analyst"),
                User(username="operator", email="operator@enterprise-infra.local", hashed_password=get_password_hash("ops123"), role="operator"),
            ]
            db.add_all(users)
            db.commit()

        # 2. Seed Infrastructure Inventory
        if not db.query(Server).first():
            s1 = Server(hostname="edge-proxy-01", ip_address="10.0.1.10", role="edge-proxy", status="healthy", cpu_usage=8.4, memory_usage=22.1, disk_usage=34.0)
            s2 = Server(hostname="app-node-01", ip_address="10.0.2.15", role="app-node", status="healthy", cpu_usage=14.2, memory_usage=41.5, disk_usage=48.2)
            s3 = Server(hostname="app-node-02", ip_address="10.0.2.16", role="app-node", status="healthy", cpu_usage=16.8, memory_usage=39.0, disk_usage=45.1)
            s4 = Server(hostname="db-primary-01", ip_address="10.0.3.50", role="db-primary", status="healthy", cpu_usage=11.0, memory_usage=55.4, disk_usage=62.3)
            s5 = Server(hostname="telemetry-01", ip_address="10.0.4.100", role="telemetry", status="healthy", cpu_usage=19.5, memory_usage=48.2, disk_usage=51.0)
            db.add_all([s1, s2, s3, s4, s5])
            db.commit()

            # Seed Services
            services = [
                Service(server_id=s1.id, name="nginx-reverse-proxy", port=80, protocol="TCP", status="running", health_endpoint="/healthz"),
                Service(server_id=s2.id, name="app-server-01", port=8001, protocol="TCP", status="running", health_endpoint="/health"),
                Service(server_id=s3.id, name="app-server-02", port=8002, protocol="TCP", status="running", health_endpoint="/health"),
                Service(server_id=s4.id, name="postgresql", port=5432, protocol="TCP", status="running", health_endpoint="/pg_isready"),
                Service(server_id=s5.id, name="prometheus", port=9090, protocol="TCP", status="running", health_endpoint="/-/healthy"),
                Service(server_id=s5.id, name="grafana", port=3001, protocol="TCP", status="running", health_endpoint="/api/health"),
                Service(server_id=s5.id, name="loki", port=3100, protocol="TCP", status="running", health_endpoint="/ready"),
            ]
            db.add_all(services)

            # Record system startup audit
            audit = AuditLog(
                user="system",
                action="SYSTEM_INITIALIZATION",
                target_resource="infrastructure_platform",
                status="SUCCESS",
                ip_address="127.0.0.1"
            )
            db.add(audit)
            db.commit()

    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db_seed()
    yield

# Auto-initialize database tables and seed data immediately on load
init_db_seed()

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Enterprise Infrastructure Integration, Monitoring & Automated Incident Response System (JTP System Engineer Portfolio)",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "enterprise-infra-api",
        "environment": settings.ENVIRONMENT,
        "ai_engine": settings.AI_PROVIDER
    }

# Include routers
app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["Authentication & RBAC"])
app.include_router(infrastructure.router, prefix=f"{settings.API_V1_STR}/infrastructure", tags=["Infrastructure Inventory"])
app.include_router(network.router, prefix=f"{settings.API_V1_STR}/network", tags=["Network Diagnostics"])
app.include_router(monitoring.router, prefix=f"{settings.API_V1_STR}/monitoring", tags=["Monitoring & Telemetry"])
app.include_router(incidents.router, prefix=f"{settings.API_V1_STR}/incidents", tags=["Incident Management"])
app.include_router(security.router, prefix=f"{settings.API_V1_STR}/security", tags=["Cybersecurity & Auditing"])
app.include_router(ai_assistant.router, prefix=f"{settings.API_V1_STR}/ai-assistant", tags=["AI Incident Analysis"])
app.include_router(analytics.router, prefix=f"{settings.API_V1_STR}/analytics", tags=["Operational Analytics"])
app.include_router(simulations.router, prefix=f"{settings.API_V1_STR}/simulations", tags=["Failure Simulations"])
