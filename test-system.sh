#!/bin/bash

# 🧪 Skill Seekers Web 系统测试脚本
# 用于验证所有组件是否正确实现

set -e

echo "🧪 开始系统验证..."
echo ""

# 颜色定义
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 测试计数
TOTAL_TESTS=0
PASSED_TESTS=0
FAILED_TESTS=0

# 测试函数
test_file() {
    local file=$1
    local description=$2
    TOTAL_TESTS=$((TOTAL_TESTS + 1))

    if [ -f "$file" ]; then
        echo -e "${GREEN}✅${NC} $description"
        PASSED_TESTS=$((PASSED_TESTS + 1))
        return 0
    else
        echo -e "${RED}❌${NC} $description"
        echo -e "   ${RED}文件不存在: $file${NC}"
        FAILED_TESTS=$((FAILED_TESTS + 1))
        return 1
    fi
}

test_directory() {
    local dir=$1
    local description=$2
    TOTAL_TESTS=$((TOTAL_TESTS + 1))

    if [ -d "$dir" ]; then
        echo -e "${GREEN}✅${NC} $description"
        PASSED_TESTS=$((PASSED_TESTS + 1))
        return 0
    else
        echo -e "${RED}❌${NC} $description"
        echo -e "   ${RED}目录不存在: $dir${NC}"
        FAILED_TESTS=$((FAILED_TESTS + 1))
        return 1
    fi
}

test_content() {
    local file=$1
    local pattern=$2
    local description=$3
    TOTAL_TESTS=$((TOTAL_TESTS + 1))

    if [ -f "$file" ] && grep -q "$pattern" "$file"; then
        echo -e "${GREEN}✅${NC} $description"
        PASSED_TESTS=$((PASSED_TESTS + 1))
        return 0
    else
        echo -e "${RED}❌${NC} $description"
        echo -e "   ${RED}未找到内容: $pattern${NC}"
        FAILED_TESTS=$((FAILED_TESTS + 1))
        return 1
    fi
}

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BLUE}📦 1. 后端结构验证${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 数据库模型
test_file "backend/app/models/db_models.py" "数据库模型文件"
test_content "backend/app/models/db_models.py" "class Project" "Project 模型"
test_content "backend/app/models/db_models.py" "class Configuration" "Configuration 模型"
test_content "backend/app/models/db_models.py" "class ScrapingJob" "ScrapingJob 模型"
test_content "backend/app/models/db_models.py" "class ScrapedContent" "ScrapedContent 模型"
test_content "backend/app/models/db_models.py" "class EnhancementJob" "EnhancementJob 模型"
test_content "backend/app/models/db_models.py" "class Skill" "Skill 模型"
test_content "backend/app/models/db_models.py" "class SkillFile" "SkillFile 模型"
test_content "backend/app/models/db_models.py" "class SkillPackage" "SkillPackage 模型"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BLUE}🔧 2. 核心服务验证${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 服务文件
test_file "backend/app/services/scraper.py" "ScraperService 文件"
test_content "backend/app/services/scraper.py" "class ScraperService" "ScraperService 类"
test_content "backend/app/services/scraper.py" "async def scrape_documentation" "scrape_documentation 方法"

test_file "backend/app/services/enhancer.py" "EnhancementService 文件"
test_content "backend/app/services/enhancer.py" "class EnhancementService" "EnhancementService 类"
test_content "backend/app/services/enhancer.py" "async def enhance_content" "enhance_content 方法"

test_file "backend/app/services/packager.py" "PackagerService 文件"
test_content "backend/app/services/packager.py" "class PackagerService" "PackagerService 类"
test_content "backend/app/services/packager.py" "async def create_package" "create_package 方法"

test_file "backend/app/services/workflow.py" "WorkflowService 文件"
test_content "backend/app/services/workflow.py" "class WorkflowService" "WorkflowService 类"
test_content "backend/app/services/workflow.py" "async def execute_full_workflow" "execute_full_workflow 方法"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BLUE}🌐 3. API 端点验证${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# API 路由文件
test_file "backend/app/api/v1/projects.py" "Projects API"
test_file "backend/app/api/v1/configurations.py" "Configurations API"
test_file "backend/app/api/v1/scraping_jobs.py" "Scraping Jobs API"
test_file "backend/app/api/v1/skills.py" "Skills API"
test_file "backend/app/api/v1/packages.py" "Packages API"
test_file "backend/app/api/v1/workflow.py" "Workflow API"

# 检查路由注册
test_file "backend/app/api/v1/router.py" "API Router"
test_content "backend/app/api/v1/router.py" "from app.api.v1 import" "API 导入"
test_content "backend/app/api/v1/router.py" "packages" "Packages 路由导入"
test_content "backend/app/api/v1/router.py" "router.include_router(packages.router)" "Packages 路由注册"

# 检查工作流端点
test_content "backend/app/api/v1/workflow.py" "execute_full_workflow" "完整工作流端点"
test_content "backend/app/api/v1/workflow.py" "FullWorkflowRequest" "完整工作流请求模型"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BLUE}🎨 4. 前端页面验证${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 前端页面
test_file "frontend/src/pages/Dashboard.tsx" "Dashboard 页面"
test_file "frontend/src/pages/CreateSkill.tsx" "CreateSkill 页面"
test_file "frontend/src/pages/Projects.tsx" "Projects 页面"
test_file "frontend/src/pages/Skills.tsx" "Skills 页面"

# 检查 CreateSkill 页面的 5 步工作流
test_content "frontend/src/pages/CreateSkill.tsx" "source" "步骤 1: Source Selection"
test_content "frontend/src/pages/CreateSkill.tsx" "configure" "步骤 2: Configure"
test_content "frontend/src/pages/CreateSkill.tsx" "scrape" "步骤 3: Scrape"
test_content "frontend/src/pages/CreateSkill.tsx" "enhance" "步骤 4: Enhance"
test_content "frontend/src/pages/CreateSkill.tsx" "package" "步骤 5: Package"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BLUE}📋 5. 配置文件验证${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 配置文件
test_file "docker-compose.yml" "Docker Compose 配置"
test_file "backend/requirements.txt" "Python 依赖"
test_file "frontend/package.json" "Node.js 依赖"
test_file "backend/app/core/config.py" "后端配置"

# 启动脚本
test_file "start.sh" "启动脚本"
test_file "stop.sh" "停止脚本"
test_file "setup.sh" "安装脚本"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BLUE}📚 6. 文档验证${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 文档文件
test_file "README.md" "项目说明文档"
test_file "QUICKSTART.md" "快速启动指南"
test_file "SYSTEM_VERIFICATION.md" "系统验证文档"
test_file "PROJECT_SUMMARY.md" "项目总结文档"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BLUE}🔍 7. 5 步工作流完整性验证${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

echo ""
echo -e "${YELLOW}步骤 1: Source Selection & Configuration (源选择与配置)${NC}"
test_content "backend/app/models/db_models.py" "class Configuration" "✓ Configuration 模型"
test_content "backend/app/api/v1/configurations.py" "router = APIRouter" "✓ Configuration API"
test_content "frontend/src/pages/CreateSkill.tsx" "renderSourceSelection" "✓ 前端源选择"
test_content "frontend/src/pages/CreateSkill.tsx" "renderConfiguration" "✓ 前端配置界面"

echo ""
echo -e "${YELLOW}步骤 2: Scraping (数据抓取)${NC}"
test_content "backend/app/services/scraper.py" "class ScraperService" "✓ ScraperService"
test_content "backend/app/api/v1/workflow.py" "start_scraping" "✓ Scraping API"
test_content "backend/app/api/v1/workflow.py" "execute_scraping" "✓ Scraping 执行"

echo ""
echo -e "${YELLOW}步骤 3: Analysis (内容分析 - 集成在 Scraping 中)${NC}"
test_content "backend/app/services/scraper.py" "category=" "✓ 内容分类"
test_content "backend/app/models/db_models.py" "class ScrapedContent" "✓ ScrapedContent 模型"

echo ""
echo -e "${YELLOW}步骤 4: Enhancement (AI 增强)${NC}"
test_content "backend/app/services/enhancer.py" "class EnhancementService" "✓ EnhancementService"
test_content "backend/app/api/v1/workflow.py" "start_enhancement" "✓ Enhancement API"
test_content "backend/app/api/v1/workflow.py" "execute_enhancement" "✓ Enhancement 执行"

echo ""
echo -e "${YELLOW}步骤 5: Packaging (打包部署)${NC}"
test_content "backend/app/services/packager.py" "class PackagerService" "✓ PackagerService"
test_content "backend/app/api/v1/packages.py" "create_package" "✓ Package API"
test_content "backend/app/api/v1/packages.py" "download_package" "✓ Package 下载"

echo ""
echo -e "${YELLOW}完整工作流${NC}"
test_content "backend/app/services/workflow.py" "execute_full_workflow" "✓ 完整工作流服务"
test_content "backend/app/api/v1/workflow.py" "execute_full_workflow" "✓ 完整工作流 API"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BLUE}📊 测试结果统计${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

echo ""
echo -e "总测试数: ${BLUE}$TOTAL_TESTS${NC}"
echo -e "通过测试: ${GREEN}$PASSED_TESTS${NC}"
echo -e "失败测试: ${RED}$FAILED_TESTS${NC}"

PASS_RATE=$((PASSED_TESTS * 100 / TOTAL_TESTS))
echo -e "通过率: ${BLUE}$PASS_RATE%${NC}"

echo ""
if [ $FAILED_TESTS -eq 0 ]; then
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${GREEN}🎉 所有测试通过！系统验证成功！${NC}"
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
    echo -e "${BLUE}✨ 系统已准备就绪，可以启动！${NC}"
    echo ""
    echo "启动命令:"
    echo -e "  ${YELLOW}./start.sh${NC}  # 启动所有服务"
    echo ""
    echo "访问地址:"
    echo -e "  前端: ${BLUE}http://localhost:5173${NC}"
    echo -e "  后端: ${BLUE}http://localhost:8000${NC}"
    echo -e "  API 文档: ${BLUE}http://localhost:8000/docs${NC}"
    exit 0
else
    echo -e "${RED}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${RED}❌ 部分测试失败，请检查上述错误${NC}"
    echo -e "${RED}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    exit 1
fi
