# Skill Seekers 学习指南

## 项目概述

**Skill Seekers** 是一个自动化工具，用于将文档网站、GitHub 仓库和 PDF 文件转换为 Claude AI 技能。它能够自动抓取、分析、增强和打包内容，生成可直接上传到 Claude 的技能包。

### 核心信息
- **当前版本**: v2.8.0-dev
- **Python 版本要求**: 3.10+
- **许可证**: MIT
- **官方网站**: https://skillseekersweb.com/
- **GitHub**: https://github.com/yusufkaraaslan/Skill_Seekers

## 项目架构分析

### 1. 目录结构

```
Skill_Seekers/
├── src/skill_seekers/           # 核心源代码
│   ├── cli/                     # 命令行工具
│   │   ├── main.py             # 统一CLI入口
│   │   ├── doc_scraper.py      # 文档抓取器
│   │   ├── github_scraper.py   # GitHub抓取器
│   │   ├── pdf_scraper.py      # PDF处理器
│   │   ├── unified_scraper.py  # 多源统一抓取
│   │   ├── enhance_skill_local.py # 本地AI增强
│   │   ├── package_skill.py    # 技能打包
│   │   └── adaptors/           # 多平台适配器
│   │       ├── claude.py       # Claude AI适配
│   │       ├── gemini.py       # Google Gemini适配
│   │       ├── openai.py       # OpenAI适配
│   │       └── markdown.py     # 通用Markdown
│   └── mcp/                    # MCP服务器（多AI代理集成）
├── api/                        # FastAPI后端服务
├── configs/                    # 预设配置文件
├── docs/                       # 项目文档
├── examples/                   # 示例代码
├── scripts/                    # 构建和部署脚本
├── tests/                      # 测试套件
└── output/                     # 输出目录（自动创建）
```

### 2. 技术栈

**核心依赖**:
- `requests` + `beautifulsoup4`: 网页抓取
- `httpx`: 异步HTTP客户端
- `PyGithub` + `GitPython`: GitHub集成
- `anthropic`: Claude AI集成
- `PyMuPDF` + `Pillow` + `pytesseract`: PDF处理
- `pydantic`: 数据验证
- `click`: 命令行界面

**可选依赖**:
- `mcp`: MCP服务器支持
- `google-generativeai`: Gemini支持
- `openai`: OpenAI支持

### 3. 核心组件

#### 3.1 统一CLI系统
- **入口**: `src/skill_seekers/cli/main.py`
- **设计模式**: Git风格的子命令系统
- **支持命令**: config, scrape, github, pdf, unified, enhance, package, upload等

#### 3.2 多源数据抓取
- **文档抓取**: 支持任意文档网站，智能检测llms.txt
- **GitHub抓取**: 深度代码分析，AST解析，冲突检测
- **PDF处理**: 文本提取，OCR，表格识别
- **统一抓取**: 多源合并，冲突检测和解决

#### 3.3 AI增强系统
- **本地增强**: 使用Claude Code Max，无需API密钥
- **API增强**: 使用Anthropic API
- **多模式**: AUTO/API/LOCAL/NONE四种模式

#### 3.4 多平台支持
- **Claude AI**: ZIP + YAML格式
- **Google Gemini**: tar.gz格式
- **OpenAI ChatGPT**: ZIP + Vector Store
- **通用Markdown**: ZIP格式

## Skill 创建流程详解

### 1. 基础工作流程

```mermaid
graph TD
    A[配置文件] --> B[数据抓取]
    B --> C[内容分析]
    C --> D[分类整理]
    D --> E[AI增强]
    E --> F[技能打包]
    F --> G[上传部署]
```

#### 步骤详解：

**步骤1: 配置准备**
```bash
# 使用预设配置
skill-seekers scrape --config configs/godot.json

# 或交互式创建
skill-seekers scrape --interactive

# 或快速模式
skill-seekers scrape --name react --url https://react.dev/
```

**步骤2: 数据抓取**
- 自动检测llms.txt文件（10倍速度提升）
- 智能内容提取和清理
- 支持异步抓取（2-3倍速度提升）
- 断点续传功能

**步骤3: 内容分析**
- 编程语言检测
- 代码模式提取
- 智能分类（API、教程、指南等）
- 冲突检测（文档vs代码）

**步骤4: AI增强**
```bash
# 本地增强（推荐，免费）
skill-seekers enhance output/godot/

# API增强
export ANTHROPIC_API_KEY=sk-ant-...
skill-seekers scrape --config configs/godot.json --enhance
```

**步骤5: 打包部署**
```bash
# 打包
skill-seekers package output/godot/

# 自动上传
skill-seekers upload output/godot.zip
```

### 2. 高级工作流程

#### 2.1 多源统一抓取
```bash
# 结合文档+GitHub+PDF
skill-seekers unified --config configs/react_unified.json
```

**配置示例**:
```json
{
  "name": "react",
  "description": "Complete React knowledge from docs + code",
  "merge_mode": "claude-enhanced",
  "sources": [
    {
      "type": "documentation",
      "base_url": "https://react.dev/",
      "max_pages": 200
    },
    {
      "type": "github",
      "repo": "facebook/react",
      "include_code": true
    }
  ]
}
```

#### 2.2 大型文档处理
```bash
# 估算页面数
skill-seekers estimate configs/godot.json

# 自动分割
python3 -m skill_seekers.cli.split_config configs/godot.json --strategy router

# 并行抓取
for config in configs/godot-*.json; do
  skill-seekers scrape --config $config &
done
```

#### 2.3 MCP集成（多AI代理）
```bash
# 一键配置5个AI代理
./setup_mcp.sh

# 支持的代理：
# - Claude Code (stdio)
# - VS Code + Cline (stdio)
# - Cursor (HTTP)
# - Windsurf (HTTP)
# - IntelliJ IDEA (HTTP)
```

## 配置文件详解

### 1. 基础配置结构

```json
{
  "name": "framework-name",
  "description": "When to use this skill",
  "base_url": "https://docs.framework.com/",
  "selectors": {
    "main_content": "article",
    "title": "h1",
    "code_blocks": "pre code"
  },
  "url_patterns": {
    "include": ["/docs", "/guide"],
    "exclude": ["/blog", "/about"]
  },
  "categories": {
    "getting_started": ["intro", "quickstart"],
    "api": ["api", "reference"],
    "guides": ["tutorial", "guide"]
  },
  "rate_limit": 0.5,
  "max_pages": 500
}
```

### 2. 统一配置（多源）

```json
{
  "name": "unified-skill",
  "description": "Complete knowledge base",
  "merge_mode": "rule-based",
  "sources": [
    {
      "type": "documentation",
      "base_url": "https://docs.example.com/",
      "extract_api": true,
      "max_pages": 200
    },
    {
      "type": "github",
      "repo": "owner/repo",
      "include_code": true,
      "code_analysis_depth": "surface"
    },
    {
      "type": "pdf",
      "file_path": "docs/manual.pdf",
      "extract_tables": true
    }
  ]
}
```

### 3. 配置参数说明

| 参数 | 类型 | 说明 |
|------|------|------|
| `name` | string | 技能名称 |
| `description` | string | 使用场景描述 |
| `base_url` | string | 文档基础URL |
| `selectors.main_content` | string | 主内容CSS选择器 |
| `url_patterns.include` | array | 包含的URL模式 |
| `url_patterns.exclude` | array | 排除的URL模式 |
| `categories` | object | 分类关键词映射 |
| `rate_limit` | number | 请求间隔（秒） |
| `max_pages` | number | 最大页面数 |

## 实践指南

### 1. 快速开始

```bash
# 1. 安装依赖
pip install skill-seekers

# 2. 使用预设配置
skill-seekers scrape --config configs/godot.json --enhance-local

# 3. 打包上传
skill-seekers package output/godot/
skill-seekers upload output/godot.zip
```

### 2. 自定义技能创建

```bash
# 1. 交互式创建
skill-seekers scrape --interactive

# 2. 或复制现有配置
cp configs/godot.json configs/myframework.json
# 编辑配置文件...

# 3. 测试小规模抓取
# 编辑max_pages为20进行测试

# 4. 正式抓取
skill-seekers scrape --config configs/myframework.json
```

### 3. 性能优化

```bash
# 异步模式（2-3倍速度）
skill-seekers scrape --config configs/react.json --async --workers 8

# 使用缓存数据
skill-seekers scrape --config configs/react.json --skip-scrape

# 估算页面数
skill-seekers estimate configs/react.json
```

### 4. 多平台部署

```bash
# Claude AI（默认）
skill-seekers package output/react/

# Google Gemini
pip install skill-seekers[gemini]
skill-seekers package output/react/ --target gemini

# OpenAI ChatGPT
pip install skill-seekers[openai]
skill-seekers package output/react/ --target openai

# 通用Markdown
skill-seekers package output/react/ --target markdown
```

## 最佳实践

### 1. 配置优化
- 先用小的`max_pages`测试选择器
- 使用`estimate`命令预估页面数
- 合理设置`rate_limit`避免被封
- 精确配置`url_patterns`提高效率

### 2. 性能优化
- 大型文档使用异步模式
- 利用缓存机制避免重复抓取
- 使用断点续传处理长时间任务
- 合理分割超大文档

### 3. 质量保证
- 必须使用AI增强提升质量
- 本地增强模式免费且效果好
- 多源统一抓取检测冲突
- 定期更新技能内容

### 4. 部署策略
- 根据目标平台选择格式
- 使用自动上传简化流程
- 配置多个AI代理提高效率
- 建立团队配置仓库

## 故障排除

### 1. 常见问题

**无法提取内容**
```bash
# 检查选择器
# 尝试: article, main, div[role="main"]
```

**数据存在但不使用**
```bash
# 强制重新抓取
rm -rf output/framework_data/
skill-seekers scrape --config configs/framework.json
```

**分类效果不好**
```bash
# 编辑配置文件的categories部分
# 添加更精确的关键词
```

### 2. 调试技巧

```bash
# 启用详细日志
skill-seekers scrape --config configs/react.json --verbose

# 干运行模式
skill-seekers scrape --config configs/react.json --dry-run

# 检查输出质量
cat output/react/SKILL.md
cat output/react/references/index.md
```

## 总结

Skill Seekers 是一个功能强大的自动化工具，具有以下特点：

**优势**:
- 🚀 全自动化流程，从抓取到部署
- 🎯 多源数据整合，冲突检测
- ⚡ 高性能异步抓取，支持大型文档
- 🤖 AI增强技术，显著提升质量
- 🔧 多平台支持，灵活部署
- 📱 MCP集成，支持5个AI代理

**适用场景**:
- 开发者创建框架技能
- 团队建立内部知识库
- 学习者构建学习资源
- 开源项目文档分析

**学习路径**:
1. 从预设配置开始熟悉流程
2. 学习自定义配置创建
3. 掌握多源统一抓取
4. 探索高级功能和优化
5. 集成到开发工作流中

通过本指南，您应该能够熟练使用 Skill Seekers 创建高质量的 Claude AI 技能。