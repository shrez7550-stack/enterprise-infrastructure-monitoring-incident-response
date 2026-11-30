#!/bin/bash
set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

echo "================================================================="
echo "  Enterprise Infrastructure Integration & Incident Response Platform"
echo "  Infrastructure Monitoring & Incident Response"
echo "================================================================="
echo ""

# Check mode argument
MODE="${1:-local}"

if [ "$MODE" = "docker" ]; then
    echo "🐳 Launching Full Containerized Stack with Docker Compose..."
    docker compose up --build -d
    echo ""
    echo "✅ Infrastructure Services Live:"
    echo "   - Edge Reverse Proxy:  http://localhost:80"
    echo "   - Management API:      http://localhost:8000"
    echo "   - API Documentation:   http://localhost:8000/docs"
    echo "   - Prometheus:          http://localhost:9090"
    echo "   - Grafana Dashboard:   http://localhost:3001 (admin / admin)"
    echo "   - Centralized Loki:    http://localhost:3100"
    echo "   - Cloud Dashboard:     https://frontend-phi-sand-16.vercel.app"
    echo ""
    echo "To stop: docker compose down"
    exit 0
fi

echo "🚀 Starting in Lightweight Local Mode..."
echo ""

# Activate virtualenv and start backend in background
source .venv/bin/activate
cd backend
echo "▶ Starting FastAPI Backend on http://localhost:8000..."
PYTHONPATH=. ../.venv/bin/uvicorn app.main:app --port 8000 --reload &
BACKEND_PID=$!
cd ..

# Start frontend
cd frontend
echo "▶ Starting Next.js Dashboard on http://localhost:3000..."
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "================================================================="
echo "✅ Platform is Live!"
echo "   - Local Web Dashboard:   http://localhost:3000"
echo "   - Public Vercel URL:     https://frontend-phi-sand-16.vercel.app"
echo "   - FastAPI Swagger Docs:  http://localhost:8000/docs"
echo "================================================================="
echo "Press Ctrl+C to stop all services."

# Trap exit signals to kill background processes cleanly
cleanup() {
    echo ""
    echo "🛑 Shutting down services..."
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    exit 0
}
trap cleanup SIGINT SIGTERM

wait
