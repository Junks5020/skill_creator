# Skills Creator - Quick Start Guide

## 🚀 Quick Start (5 Minutes)

### 1. Start the Database
```bash
cd /Volumes/CCCOMA_X64F/workspace/skills_creator
docker-compose up -d
```

### 2. Initialize Database Schema
```bash
cd backend
/Users/liujinxu/.local/bin/uv run python -c "from app.core.database import init_db; import asyncio; asyncio.run(init_db())"
```

### 3. Start Backend Server
```bash
cd backend
/Users/liujinxu/.local/bin/uv run python run.py
```
Backend will be available at: http://localhost:8000

### 4. Start Frontend (New Terminal)
```bash
cd frontend
npm run dev
```
Frontend will be available at: http://localhost:3000

## 📋 What You Can Do Now

### Create Your First Skill

1. **Open Browser**: Navigate to http://localhost:3000
2. **Click "New Skill"**: Start the workflow wizard
3. **Create Project**: Enter project name and description
4. **Configure Source**:
   - Choose source type (Documentation, GitHub, PDF, or Unified)
   - Enter source URL/path
5. **Watch Scraping**: Real-time progress as content is extracted
6. **AI Enhancement**: Choose enhancement mode and watch AI process content
7. **Download Skill**: Your Claude AI skill is ready!

## 🎯 Example Workflows

### Example 1: FastAPI Documentation Skill
```
Project Name: FastAPI Docs
Source Type: Documentation
URL: https://fastapi.tiangolo.com
Enhancement: AUTO
```

### Example 2: GitHub Repository Skill
```
Project Name: React Hooks
Source Type: GitHub
Repo: facebook/react
Enhancement: API
```

### Example 3: PDF Manual Skill
```
Project Name: Python Guide
Source Type: PDF
Path: /path/to/python-guide.pdf
Enhancement: LOCAL
```

## 🔍 API Documentation

Visit http://localhost:8000/docs for interactive API documentation (Swagger UI)

## 📊 Database Access

```bash
# Connect to PostgreSQL
docker exec -it skills_creator_postgres psql -U skillseeker -d skills_creator

# View tables
\dt

# Query projects
SELECT * FROM projects;

# Exit
\q
```

## 🎨 UI Features

### Dashboard
- **Overview Tab**: See stats and recent activity
- **Projects Tab**: Browse all your projects
- **Jobs Tab**: Monitor scraping and enhancement jobs
- **Skills Tab**: View generated skills

### Design System
- Cyberpunk/tech aesthetic with neon accents
- Real-time progress indicators
- Streaming AI output
- Responsive mobile-first design

## 🛠️ Troubleshooting

### Backend Won't Start
```bash
# Check if port 8000 is in use
lsof -ti:8000 | xargs kill -9

# Restart backend
cd backend
/Users/liujinxu/.local/bin/uv run python run.py
```

### Frontend Won't Start
```bash
# Check if port 3000 is in use
lsof -ti:3000 | xargs kill -9

# Reinstall dependencies
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### Database Connection Error
```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# Restart database
docker-compose restart postgres

# Check logs
docker-compose logs postgres
```

### Reset Everything
```bash
# Stop all services
docker-compose down -v

# Start fresh
docker-compose up -d
cd backend
/Users/liujinxu/.local/bin/uv run python -c "from app.core.database import init_db; import asyncio; asyncio.run(init_db())"
```

## 📝 Environment Variables

### Backend (.env)
```bash
DATABASE_URL=postgresql+asyncpg://skillseeker:skillseeker123@localhost:5433/skills_creator
ANTHROPIC_API_KEY=your_api_key_here
```

### Frontend (.env.local)
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 🔗 Useful Links

- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Frontend: http://localhost:3000
- Database: localhost:5433

## 📚 Next Steps

1. ✅ Create your first skill
2. ✅ Explore the dashboard
3. ✅ Try different source types
4. ✅ Experiment with AI enhancement modes
5. ✅ Check the generated skill files

## 💡 Tips

- Use **AUTO** enhancement mode for best results
- **Documentation** source works best with well-structured docs
- **GitHub** source extracts README and code files
- **PDF** source requires local file access
- Progress is saved - you can close browser and come back

## 🎉 You're Ready!

The system is fully functional and ready to create AI skills. Start by clicking "New Skill" on the dashboard!

---

**Need Help?** Check IMPLEMENTATION.md for detailed documentation.
