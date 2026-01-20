#!/bin/bash

# Skill Seekers - Health Check Script

echo "🏥 Running Skill Seekers Health Check..."

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

ERRORS=0

# Check Docker
echo -e "${BLUE}Checking Docker...${NC}"
if docker ps > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Docker is running${NC}"
else
    echo -e "${RED}❌ Docker is not running${NC}"
    ERRORS=$((ERRORS + 1))
fi

# Check PostgreSQL container
echo -e "${BLUE}Checking PostgreSQL container...${NC}"
if docker ps | grep -q skills_creator_postgres; then
    echo -e "${GREEN}✅ PostgreSQL container is running${NC}"

    # Check if database is accessible
    if docker exec skills_creator_postgres pg_isready -U skillseeker > /dev/null 2>&1; then
        echo -e "${GREEN}✅ PostgreSQL is accepting connections${NC}"
    else
        echo -e "${RED}❌ PostgreSQL is not accepting connections${NC}"
        ERRORS=$((ERRORS + 1))
    fi
else
    echo -e "${RED}❌ PostgreSQL container is not running${NC}"
    ERRORS=$((ERRORS + 1))
fi

# Check backend
echo -e "${BLUE}Checking backend service...${NC}"
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Backend is responding${NC}"

    # Check API docs
    if curl -s http://localhost:8000/docs > /dev/null 2>&1; then
        echo -e "${GREEN}✅ API documentation is accessible${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  Backend is not responding (may not be started)${NC}"
fi

# Check frontend
echo -e "${BLUE}Checking frontend service...${NC}"
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Frontend is responding${NC}"
else
    echo -e "${YELLOW}⚠️  Frontend is not responding (may not be started)${NC}"
fi

# Check backend dependencies
echo -e "${BLUE}Checking backend dependencies...${NC}"
if [ -d "backend/.venv" ]; then
    echo -e "${GREEN}✅ Backend virtual environment exists${NC}"
else
    echo -e "${RED}❌ Backend virtual environment not found${NC}"
    ERRORS=$((ERRORS + 1))
fi

# Check frontend dependencies
echo -e "${BLUE}Checking frontend dependencies...${NC}"
if [ -d "frontend/node_modules" ]; then
    echo -e "${GREEN}✅ Frontend dependencies installed${NC}"
else
    echo -e "${RED}❌ Frontend dependencies not installed${NC}"
    ERRORS=$((ERRORS + 1))
fi

# Check environment file
echo -e "${BLUE}Checking configuration...${NC}"
if [ -f "backend/.env" ]; then
    echo -e "${GREEN}✅ Backend .env file exists${NC}"

    # Check if API key is set
    if grep -q "your_deepseek_api_key_here" backend/.env; then
        echo -e "${YELLOW}⚠️  DeepSeek API key not configured${NC}"
    else
        echo -e "${GREEN}✅ API key appears to be configured${NC}"
    fi
else
    echo -e "${RED}❌ Backend .env file not found${NC}"
    ERRORS=$((ERRORS + 1))
fi

# Summary
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
if [ $ERRORS -eq 0 ]; then
    echo -e "${GREEN}✨ All checks passed!${NC}"
    echo ""
    echo -e "${BLUE}Services:${NC}"
    echo -e "  Frontend:  http://localhost:3000"
    echo -e "  Backend:   http://localhost:8000"
    echo -e "  API Docs:  http://localhost:8000/docs"
    echo -e "  Database:  localhost:5433"
else
    echo -e "${RED}❌ Found $ERRORS error(s)${NC}"
    echo ""
    echo -e "${YELLOW}Suggestions:${NC}"
    echo -e "  1. Run ${BLUE}./setup.sh${NC} to install dependencies"
    echo -e "  2. Run ${BLUE}./start.sh${NC} to start services"
    echo -e "  3. Check ${BLUE}logs/backend.log${NC} and ${BLUE}logs/frontend.log${NC} for errors"
fi
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
