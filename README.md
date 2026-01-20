# Skill Seekers - AI Skill Creator

🚀 将文档、GitHub 仓库和 PDF 转换为 AI 技能包的完整 Web 系统

## 📋 功能特性

- **多源内容提取**：支持文档网站、GitHub 仓库和 PDF 文件
- **智能爬虫**：自动爬取和提取内容，支持自定义选择器和 URL 模式
- **AI 增强**：使用 DeepSeek-V3.2 模型进行内容分析和优化
- **实时进度**：通过 Server-Sent Events (SSE) 实时显示处理进度
- **技能打包**：自动生成可用的技能包文件
- **现代 UI**：基于 ui-ux-pro-max 设计原则的精美界面

## 🏗️ 系统架构

```
skills_creator/
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── api/            # API 路由
│   │   ├── models/         # 数据模型
│   │   ├── services/       # 业务逻辑
│   │   ├── agent/          # AI Agent
│   │   └── core/           # 核心配置
│   ├── alembic/            # 数据库迁移
│   └── pyproject.toml
├── frontend/               # React 前端
│   ├── src/
│   │   ├── pages/         # 页面组件
│   │   ├── App.tsx        # 主应用
│   │   └── main.tsx       # 入口文件
│   └── package.json
├── docker-compose.yml      # Docker 配置
├── start.sh               # 启动脚本
└── stop.sh                # 停止脚本
```

## 🛠️ 技术栈

### 后端
- **FastAPI** - 现代 Python Web 框架
- **SQLAlchemy** - ORM 数据库操作
- **PostgreSQL** - 关系型数据库
- **LangChain** - AI Agent 框架
- **DeepSeek-V3.2** - AI 模型
- **httpx** - 异步 HTTP 客户端
- **BeautifulSoup4** - HTML 解析

### 前端
- **React 18** - UI 框架
- **TypeScript** - 类型安全
- **Vite** - 构建工具
- **TailwindCSS** - 样式框架
- **React Router** - 路由管理
- **Lucide React** - 图标库

### 基础设施
- **Docker** - 容器化
- **PostgreSQL** - 数据库
- **Alembic** - 数据库迁移

## 📦 快速开始

### 前置要求

- Python 3.14+
- Node.js 18+
- Docker Desktop
- uv (Python 包管理器)

### 1. 克隆项目

```bash
cd /Volumes/CCCOMA_X64F/workspace/skills_creator
```

### 2. 配置环境变量

创建 `backend/.env` 文件：

```env
# Database
DATABASE_URL=postgresql+asyncpg://skillseeker:skillseeker123@localhost:5433/skills_creator

# AI Model
OPENAI_API_KEY=your_deepseek_api_key
OPENAI_API_BASE=https://api.deepseek.com/v1
MODEL_NAME=deepseek-chat

# Application
DEBUG=True
```

### 3. 启动系统

```bash
chmod +x start.sh stop.sh
./start.sh
```

这将自动：
- 启动 PostgreSQL 数据库
- 安装所有依赖
- 运行数据库迁移
- 启动后端服务器 (http://localhost:8000)
- 启动前端服务器 (http://localhost:3000)

### 4. 访问应用

- **前端界面**: http://localhost:3000
- **API 文档**: http://localhost:8000/docs
- **数据库**: localhost:5433

## 🎯 使用指南

### 创建技能包

1. **选择源类型**
   - 文档网站：输入 base URL 和配置
   - GitHub 仓库：输入 owner/repo
   - PDF 文件：上传或指定路径

2. **配置参数**
   - 设置爬取规则
   - 配置选择器
   - 设置速率限制

3. **执行工作流**
   - 自动爬取内容
   - AI 分析和增强
   - 生成技能包

4. **下载使用**
   - 查看生成的技能
   - 下载技能包文件
   - 集成到 AI 系统

### API 端点

#### 项目管理
- `GET /api/v1/projects` - 获取所有项目
- `POST /api/v1/projects` - 创建项目
- `GET /api/v1/projects/{id}` - 获取项目详情
- `DELETE /api/v1/projects/{id}` - 删除项目

#### 工作流
- `POST /api/v1/workflow/scrape/start` - 开始爬取
- `GET /api/v1/workflow/scrape/{id}/execute` - 执行爬取 (SSE)
- `POST /api/v1/workflow/enhance/start` - 开始增强
- `GET /api/v1/workflow/enhance/{id}/execute` - 执行增强 (SSE)
- `POST /api/v1/workflow/package` - 打包技能

#### 技能管理
- `GET /api/v1/skills` - 获取所有技能
- `GET /api/v1/skills/{id}` - 获取技能详情
- `GET /api/v1/workflow/package/{id}/download` - 下载技能包

## 🔧 开发指南

### 后端开发

```bash
cd backend
source .venv/bin/activate

# 运行开发服务器
uvicorn app.main:app --reload

# 创建数据库迁移
alembic revision --autogenerate -m "description"

# 应用迁移
alembic upgrade head
```

### 前端开发

```bash
cd frontend

# 安装依赖
npm install

# 运行开发服务器
npm run dev

# 构建生产版本
npm run build
```

### 数据库管理

```bash
# 连接到数据库
docker exec -it skills_creator_postgres psql -U skillseeker -d skills_creator

# 查看日志
docker logs skills_creator_postgres

# 重启数据库
docker-compose restart
```

## 📊 数据库结构

### 核心表

- **projects** - 项目信息
- **configurations** - 爬虫配置
- **scraping_jobs** - 爬取任务
- **scraped_contents** - 爬取内容
- **enhancement_jobs** - 增强任务
- **enhanced_contents** - 增强内容
- **skills** - 技能包
- **skill_packages** - 打包信息

## 🎨 UI/UX 设计原则

基于 **ui-ux-pro-max** 标准：

- ✨ **现代渐变** - 使用精美的渐变色彩
- 🌙 **深色主题** - 专业的深色界面
- 🎯 **清晰导航** - 直观的侧边栏导航
- 📊 **实时反馈** - SSE 实时进度显示
- 🎭 **流畅动画** - 平滑的过渡效果
- 📱 **响应式设计** - 适配各种屏幕尺寸

## 🔍 故障排除

### 数据库连接失败

```bash
# 检查 Docker 容器状态
docker ps

# 重启数据库
docker-compose restart

# 查看日志
docker logs skills_creator_postgres
```

### 端口冲突

如果端口被占用，修改配置：
- 后端：修改 `backend/app/main.py` 中的端口
- 前端：修改 `frontend/vite.config.ts` 中的端口
- 数据库：修改 `docker-compose.yml` 中的端口映射

### 依赖安装问题

```bash
# 后端
cd backend
rm -rf .venv
uv venv
source .venv/bin/activate
uv pip install -e .

# 前端
cd frontend
rm -rf node_modules package-lock.json
npm install
```

## 📝 日志查看

```bash
# 查看后端日志
tail -f logs/backend.log

# 查看前端日志
tail -f logs/frontend.log

# 查看数据库日志
docker logs -f skills_creator_postgres
```

## 🛑 停止服务

```bash
./stop.sh
```

这将停止所有服务并清理进程。

## 🚀 生产部署

### 使用 Docker

```bash
# 构建镜像
docker build -t skills-creator-backend ./backend
docker build -t skills-creator-frontend ./frontend

# 运行容器
docker-compose -f docker-compose.prod.yml up -d
```

### 环境变量

生产环境需要设置：
- `DEBUG=False`
- 安全的数据库密码
- 正确的 API 密钥
- CORS 配置

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📧 联系方式

如有问题，请联系开发团队。

---

**Skill Seekers** - 让 AI 技能创建变得简单 ✨
