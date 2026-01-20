# AGENTS.md

This document provides comprehensive guidelines for agentic coding agents working in the skills_creator repository.

## 1. Project Structure and Environment Management

### 1.1 Python Version and Dependencies
- **Version**: Use Python 3.10+ (recommended 3.12) for better type hints (type statements) and asyncio performance
- **Package Management**: Use **uv** for dependency management with `pyproject.toml` and lock files for team consistency
- **Environment Isolation**: Always use virtual environments (venv/uv), never pollute the system Python environment

```bash
# Install dependencies
uv sync

# Run development server
uv run python run.py
```

### 1.2 Directory Structure Specification
Adopt modular design separating Core, API, and Skills:

```
skills_creator/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── api/                 # FastAPI routes (Endpoints)
│   │   ├── __init__.py
│   │   └── v1/
│   ├── core/                # Core configuration (Config, Logging)
│   │   ├── __init__.py
│   │   └── config.py
│   ├── agent/               # LangGraph agent logic (Nodes, Edges)
│   │   ├── __init__.py
│   │   ├── state.py
│   │   └── nodes.py
│   ├── skills/              # Skill manager (Skill Manager, Parsers)
│   │   ├── __init__.py
│   │   ├── generator.py
│   │   └── schemas.py
│   ├── sandbox/             # Sandbox interface (E2B Integration)
│   │   ├── __init__.py
│   │   └── executor.py
│   └── models/              # Pydantic models
│       ├── __init__.py
│       └── ...
├── tests/                  # Pytest test cases
├── .env.example            # Environment variable template (API Keys)
├── pyproject.toml          # Dependency definition
├── uv.lock                 # Dependency lock file
├── run.py                  # Development server startup script
└── AGENTS.md               # This file
```

## 2. Code Style and Formatting (Enhanced PEP 8)

Strictly follow PEP 8 with enforced automation.

### 2.1 Naming Conventions
- **Variables and Functions**: snake_case (lowercase, underscore separated). Example: `generate_skill_metadata()`
- **Classes**: CamelCase (PascalCase). Example: `SkillGenerator`
- **Constants**: UPPER_CASE. Example: `MAX_RETRY_LIMIT = 5`
- **Private Members**: Single underscore prefix `_variable` for internal use

### 2.2 Automated Toolchain
- **Formatter**: Force use of **Black** or **Ruff**. Line width limit: 88 or 79 characters
- **Import Sorting**: Use **isort** or **Ruff**. Import order: standard library → third-party → local modules
- **Pre-commit Hooks**: Configure pre-commit hooks to run Lint checks on git commit, preventing non-compliant code from entering the repo

## 3. Type Safety and Data Validation (AI Engineering Core)

Due to uncertainty in AI-generated content, strong type constraints are critical for skills_creator stability.

### 3.1 Mandatory Type Hinting
All function signatures must include type annotations.

```python
from typing import Optional

def get_skill_metadata(skill_id: str) -> Optional[dict]:
    return None
```

- **Recommended**: Use type hints for all functions
- **Avoid**: Using `Any` unless absolutely necessary. Prefer `TypedDict` or Pydantic models for complex structures

### 3.2 Pydantic Schema Definition
Agent (Agent) inputs and outputs must be structured via Pydantic, not raw dictionaries.

```python
from pydantic import BaseModel, Field

class SkillGenerationRequest(BaseModel):
    """Schema for skill generation requests."""
    skill_name: str = Field(..., description="Name of the skill")
    description: str = Field(..., description="Skill description")

class SkillResponse(BaseModel):
    """Schema for skill generation response."""
    skill_content: str
    metadata: dict
```

- **Specification**: Define Schema for each skill generation request to ensure LLM-generated JSON meets expectations

## 4. Agent Architecture Development Standards (LangGraph & ReAct)

For skills_creator core logic, follow these architecture patterns:

### 4.1 State Management
Use `TypedDict` to define Agent state (State), ensuring type safety during graph node transitions.

```python
from typing import TypedDict, List, Annotated
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    """Agent state for LangGraph."""
    messages: Annotated[List, add_messages]
    current_skill: dict
    error_log: List[str]
```

- **Required Fields**:
  - `messages`: Conversation history
  - `current_skill`: Current generated skill draft
  - `error_log`: Error log for self-correction

### 4.2 Error Recovery and Self-Correction
**Never** crash on LLM generation errors. Must implement "generate → validate → correct" loop:

- **Validation Layer**: Use Pydantic to validate generated SKILL.md format
- **Reflection Layer**: If validation fails, feed error back to LLM (as HumanMessage) requesting rewrite instead of throwing exceptions

```python
async def generate_skill_node(state: AgentState) -> AgentState:
    """Generate skill with self-correction loop."""
    max_retries = 3
    for attempt in range(max_retries):
        skill_draft = await llm_generate(state)
        try:
            validated_skill = SkillSchema.model_validate(skill_draft)
            state["current_skill"] = validated_skill.model_dump()
            return state
        except ValidationError as e:
            state["error_log"].append(f"Attempt {attempt + 1}: {str(e)}")
            if attempt == max_retries - 1:
                raise
    return state
```

### 4.3 Async First
Due to LLM API calls and sandbox execution (I/O intensive), all core paths must use async/await.

- **Specification**: Use `async def` for LangGraph nodes and FastAPI routes
- **Forbidden**: Blocking code in async functions (e.g., `time.sleep`, synchronous file I/O). Use `asyncio.sleep` and `aiofiles` instead

```python
import asyncio
from fastapi import APIRouter

router = APIRouter()

@router.post("/generate-skill")
async def generate_skill(request: SkillGenerationRequest):
    """Generate skill endpoint."""
    result = await skill_generator.generate(request)
    return result
```

## 5. Security and Sandbox Execution Standards

Since skills_creator may run AI-generated code to verify skills, security is the highest priority.

### 5.1 Code Execution Isolation
- **Absolutely Forbidden**: Using `eval()` or `exec()` to directly run AI-generated Python code on production servers
- **Mandatory Specification**: All code execution must be forwarded to E2B or Docker containers

```python
class SandboxExecutor:
    """Execute code in isolated sandbox."""
    async def execute(self, code: str) -> dict:
        """Execute code in E2B sandbox."""
        sandbox = await e2b.create_sandbox()
        try:
            result = await sandbox.run_command(f"python -c '{code}'")
            return result
        finally:
            await sandbox.kill()
```

### 5.2 Sensitive Information Protection
- **API Keys**: Never hardcode. Must load via environment variables (`os.getenv`), recommend using `.env` file with `python-dotenv`
- **Log Redaction**: When logging, must intercept and hide API keys or user sensitive data in Prompts

```python
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
```

## 6. Skill File Standards (SKILL.md)

Generated skills must comply with Anthropic Agent Skills standard.

### 6.1 File Generation Specification
- **Frontmatter**: Must include valid YAML header with `name` (lowercase letters and hyphens only) and `description`

```yaml
---
name: skill-generator
description: Generates new Agent skills based on user requirements
---

# Skill Generator

## Overview
This skill generates Agent skills...
```

- **Progressive Disclosure**: Generated SKILL.md should be concise, moving complex code or long text into `scripts/` or `references/` subdirectories, referenced in the main file

## 7. Testing and Observability

### 7.1 Unit Testing
- Use **pytest**
- Write Mock tests for SkillGenerator to avoid consuming real LLM tokens during testing

```python
import pytest
from unittest.mock import AsyncMock

@pytest.mark.asyncio
async def test_skill_generation():
    """Test skill generation with mocked LLM."""
    mock_llm = AsyncMock()
    mock_llm.return_value = {"skill_content": "test skill"}
    result = await generator.generate(mock_llm)
    assert result["skill_content"] == "test skill"
```

### 7.2 Observability (Tracing)
- Integrate **LangSmith** or **OpenTelemetry**
- **Specification**: Must trace every step of the Agent's thought process for debugging why LLM generated incorrect skill files

```python
from langsmith import traceable

@traceable
async def generate_skill_with_trace(state: AgentState) -> AgentState:
    """Generate skill with LangSmith tracing."""
    skill = await llm_generate(state)
    return skill
```

## 8. Build, Lint, Test Commands

### Development Server
```bash
uv run python run.py
```

### Adding Dependencies
```bash
# Production dependency
uv add package_name

# Development dependency (linting, testing)
uv add --dev package_name

# Remove dependency
uv remove package_name
```

### Linting & Formatting
```bash
# Format with Black
uv add --dev black
uv run black app/ .

# Lint with Ruff (recommended, faster)
uv add --dev ruff
uv run ruff check app/ .

# Type checking with mypy
uv add --dev mypy
uv run mypy app/

# Import sorting with isort
uv add --dev isort
uv run isort app/
```

### Testing
```bash
# Install pytest
uv add --dev pytest pytest-asyncio pytest-cov pytest-mock

# Run all tests
uv run pytest

# Run single test file
uv run pytest tests/test_skill_generator.py

# Run single test function
uv run pytest tests/test_skill_generator.py::test_generate_skill

# Run tests with coverage
uv run pytest --cov=app --cov-report=html

# Run tests with verbose output
uv run pytest -v
```

### Pre-commit Hooks
```bash
# Install pre-commit hooks
uv add --dev pre-commit
pre-commit install
```

## 9. Code Style Summary

### Project Structure
```
app/
├── __init__.py
├── main.py              # FastAPI entry point
├── core/                # Core config, logging
├── api/                 # API routes
├── agent/               # LangGraph logic
├── skills/              # Skill manager
├── sandbox/             # Sandbox execution
└── models/              # Pydantic models
```

### Imports
```python
# Standard library
from typing import Optional, List, TypedDict

# Third-party
from fastapi import APIRouter, HTTPException
from langgraph.graph import StateGraph
from pydantic import BaseModel

# Local
from app.core.config import settings
from app.agent.state import AgentState
```

### Formatting & Style
- **Indentation**: 4 spaces (no tabs)
- **Line length**: <= 88 characters (Black compatible)
- **Blank lines**: Two between top-level defs, one between methods
- **Quotes**: Double quotes for strings, single inside double
- **Type hints**: Mandatory for all functions
- **Docstrings**: Required for public APIs (concise: WHAT, not HOW)

## 10. Technology Stack

- **Python**: 3.10+ (recommended 3.12)
- **Web Framework**: FastAPI, Uvicorn
- **Data Validation**: Pydantic
- **Agent Framework**: LangGraph
- **Package Manager**: uv
- **Testing**: pytest, pytest-asyncio, pytest-mock
- **Linting**: Black, Ruff, mypy, isort
- **Sandbox**: E2B (recommended) or Docker
- **Observability**: LangSmith or OpenTelemetry

## 11. Critical Notes for Agents

- Use `uv` for all package management - never `pip` directly
- **Always** use async/await for I/O operations (LLM calls, sandbox execution)
- **Never** use `eval()` or `exec()` for AI-generated code - use E2B/Docker
- All agent states must be type-safe (use `TypedDict` or Pydantic)
- Implement self-correction loops for LLM generation errors
- Load all sensitive data (API keys) via environment variables
- Add type hints to all new code
- Write unit tests with mocked LLM calls
- Enable tracing for agent thought processes
- Follow existing patterns before creating new ones
- Help establish and maintain good patterns as the project grows
