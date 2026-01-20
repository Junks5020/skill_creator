#!/bin/bash

# Skill Seekers - Quick Setup Script

echo "🔧 Setting up Skill Seekers..."

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Check prerequisites
echo -e "${BLUE}Checking prerequisites...${NC}"

# Check Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed. Please install Docker Desktop.${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Docker found${NC}"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed.${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Python found${NC}"

# Check Node.js
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js is not installed.${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Node.js found${NC}"

# Check uv
if ! command -v uv &> /dev/null; then
    echo -e "${YELLOW}⚠️  uv not found. Installing...${NC}"
    curl -LsSf https://astral.sh/uv/install.sh | sh
fi
echo -e "${GREEN}✅ uv found${NC}"

# Create logs directory
mkdir -p logs

# Setup backend
echo -e "${BLUE}📦 Setting up backend...${NC}"
cd backend

# Create .env if it doesn't exist
if [ ! -f .env ]; then
    echo -e "${YELLOW}Creating .env file...${NC}"
    cp .env.example .env
    echo -e "${YELLOW}⚠️  Please edit backend/.env and add your API keys${NC}"
fi

# Create virtual environment
if [ ! -d .venv ]; then
    echo -e "${BLUE}Creating Python virtual environment...${NC}"
    uv venv
fi

# Install dependencies
echo -e "${BLUE}Installing Python dependencies...${NC}"
source .venv/bin/activate
uv pip install -e .

cd ..

# Setup frontend
echo -e "${BLUE}📦 Setting up frontend...${NC}"
cd frontend

# Install dependencies
if [ ! -d node_modules ]; then
    echo -e "${BLUE}Installing Node.js dependencies...${NC}"
    npm install
fi

cd ..

# Setup database
echo -e "${BLUE}🗄️  Setting up database...${NC}"
docker-compose up -d

echo -e "${YELLOW}⏳ Waiting for PostgreSQL to start...${NC}"
sleep 5

# Wait for database to be ready
until docker exec skills_creator_postgres pg_isready -U skillseeker > /dev/null 2>&1; do
    echo -e "${YELLOW}   Still waiting...${NC}"
    sleep 2
done

echo -e "${GREEN}✅ PostgreSQL is ready${NC}"

# Run migrations
echo -e "${BLUE}🔄 Running database migrations...${NC}"
cd backend
source .venv/bin/activate
alembic upgrade head
cd ..

echo ""
echo -e "${GREEN}✨ Setup complete!${NC}"
echo ""
echo -e "${BLUE}Next steps:${NC}"
echo -e "1. Edit ${YELLOW}backend/.env${NC} and add your DeepSeek API key"
echo -e "2. Run ${YELLOW}./start.sh${NC} to start the application"
echo ""
echo -e "${BLUE}Documentation:${NC}"
echo -e "   README.md - Full documentation"
echo -e "   http://localhost:8000/docs - API documentation (after starting)"
echo ""
