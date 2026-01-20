#!/bin/bash

# Skill Seekers - Development Startup Script

echo "🚀 Starting Skill Seekers Development Environment..."

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}❌ Docker is not running. Please start Docker first.${NC}"
    exit 1
fi

# Start PostgreSQL with Docker Compose
echo -e "${BLUE}📦 Starting PostgreSQL database...${NC}"
cd "$(dirname "$0")"
docker-compose up -d

# Wait for PostgreSQL to be ready
echo -e "${YELLOW}⏳ Waiting for PostgreSQL to be ready...${NC}"
sleep 5

# Check if database is ready
until docker exec skills_creator_postgres pg_isready -U skillseeker > /dev/null 2>&1; do
    echo -e "${YELLOW}   Still waiting for PostgreSQL...${NC}"
    sleep 2
done

echo -e "${GREEN}✅ PostgreSQL is ready!${NC}"

# Install backend dependencies if needed
if [ ! -d "backend/.venv" ]; then
    echo -e "${BLUE}📦 Installing backend dependencies...${NC}"
    cd backend
    uv venv
    source .venv/bin/activate
    uv pip install -e .
    cd ..
fi

# Install frontend dependencies if needed
if [ ! -d "frontend/node_modules" ]; then
    echo -e "${BLUE}📦 Installing frontend dependencies...${NC}"
    cd frontend
    npm install
    cd ..
fi

# Run database migrations
echo -e "${BLUE}🔄 Running database migrations...${NC}"
cd backend
source .venv/bin/activate
alembic upgrade head
cd ..

# Start backend server in background
echo -e "${BLUE}🔧 Starting backend server on http://localhost:8000...${NC}"
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
cd ..

# Wait for backend to start
sleep 3

# Start frontend server in background
echo -e "${BLUE}🎨 Starting frontend server on http://localhost:3000...${NC}"
cd frontend
npm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..

# Create logs directory if it doesn't exist
mkdir -p logs

# Save PIDs for cleanup
echo $BACKEND_PID > logs/backend.pid
echo $FRONTEND_PID > logs/frontend.pid

echo ""
echo -e "${GREEN}✨ Skill Seekers is now running!${NC}"
echo ""
echo -e "${BLUE}📊 Services:${NC}"
echo -e "   Backend:  http://localhost:8000"
echo -e "   Frontend: http://localhost:3000"
echo -e "   API Docs: http://localhost:8000/docs"
echo -e "   Database: localhost:5433"
echo ""
echo -e "${YELLOW}📝 Logs:${NC}"
echo -e "   Backend:  tail -f logs/backend.log"
echo -e "   Frontend: tail -f logs/frontend.log"
echo ""
echo -e "${YELLOW}🛑 To stop all services, run: ./stop.sh${NC}"
echo ""

# Keep script running and show logs
tail -f logs/backend.log logs/frontend.log
