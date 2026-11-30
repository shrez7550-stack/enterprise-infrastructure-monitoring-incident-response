import os
import psutil
from fastapi import FastAPI, Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST, Counter

app_id = os.getenv("APP_ID", "app-server-01")
port = int(os.getenv("PORT", "8001"))

app = FastAPI(title=f"Microservice Node - {app_id}")
REQUEST_COUNT = Counter("app_requests_total", "Application Request Count", ["app_id"])

@app.get("/")
def read_root():
    REQUEST_COUNT.labels(app_id=app_id).inc()
    return {"node": app_id, "status": "running", "uptime": "optimal"}

@app.get("/health")
def health_check():
    return {"node": app_id, "status": "healthy", "healthy": True}

@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=port)
