# AGENTS.md

This file guides agentic coding assistants working in the repo root.
For backend-specific rules, also read `backend/AGENTS.md` (it overrides this file for that subtree).

## Scope
- Repo root covers three subprojects: `Skill_Seekers/`, `backend/`, `frontend/`.
- No Cursor rules found under `.cursor/rules/` or `.cursorrules`.
- No Copilot rules found under `.github/copilot-instructions.md`.

## Quick Layout
- `Skill_Seekers/`: Python package (src layout) with CLI, MCP server, and tests.
- `backend/`: FastAPI app (minimal), uses `uv` + `pyproject.toml`.
- `frontend/`: Next.js app (TypeScript, Tailwind) using npm scripts.

## Build / Run / Test Commands

### Skill_Seekers (Python package)
- Install editable (required for src layout imports):
  - `pip install -e .`
- Install dependencies with uv:
  - `uv sync`
- Build:
  - `uv build`
  - `python -m build`
- Run CLI:
  - `skill-seekers --help`

#### Lint / Format / Type Check
- Ruff (lint/imports): `ruff check .`
- Ruff format (if enabled): `ruff format .`
- MyPy: `mypy src tests`

#### Tests
- Full suite: `pytest tests/ -v`
- Coverage: `pytest tests/ --cov=src/skill_seekers --cov-report=term`
- Single file: `pytest tests/test_scraper_features.py -v`
- Single test: `pytest tests/test_scraper_features.py::test_detect_language -v`

### Backend (FastAPI)
- Install: `uv sync`
- Run dev server: `python run.py`
- Tests: no dedicated backend tests found (use Skill_Seekers tests for core logic).

### Frontend (Next.js)
- Install: `npm install` (or `pnpm install` if preferred)
- Dev server: `npm run dev`
- Build: `npm run build`
- Lint: `npm run lint`
- Tests: no test scripts in `frontend/package.json`.

## Code Style Guidelines

### Python (Skill_Seekers + backend)
- Python versions:
  - `Skill_Seekers/pyproject.toml`: `>=3.10`
  - `backend/pyproject.toml`: `>=3.14`
- Formatting:
  - Line length 100 (Ruff config in `Skill_Seekers/pyproject.toml`).
  - 4-space indentation.
  - Prefer double quotes for strings.
- Imports:
  - Order: standard library, third-party, local.
  - Ruff handles isort rules; avoid manual reordering unless needed.
- Naming:
  - Functions/variables: `snake_case`.
  - Classes: `PascalCase`.
  - Constants: `UPPER_SNAKE_CASE`.
- Types:
  - Add type hints to new functions and public APIs.
  - Prefer concrete types over `Any` when reasonable.
  - Use `pydantic` models for structured data and settings.
- Error handling:
  - Use explicit exceptions and log context; avoid bare `except`.
  - Prefer `logging.getLogger(__name__)` and structured messages.
- Async:
  - Use `async`/`await` for I/O and network calls.
  - Avoid blocking operations inside async functions.
- Docstrings:
  - Use triple-quoted docstrings with summary + Args/Returns sections.

### TypeScript / React (frontend)
- TypeScript strict mode enabled (`frontend/tsconfig.json`).
- ESLint uses Next.js core-web-vitals and TypeScript configs (`frontend/eslint.config.mjs`).
- Formatting:
  - 2-space indentation, semicolons, double quotes (match existing files).
- Naming:
  - Components: `PascalCase`.
  - Variables/functions: `camelCase`.
  - Types/interfaces: `PascalCase`.
- React patterns:
  - Use function components.
  - Client components use `"use client"` at top when needed.
- Styling:
  - Tailwind v4 utility classes in `className`.

## Imports and Module Boundaries
- `Skill_Seekers` uses a src layout; avoid relative imports that escape `src/`.
- For backend, prefer absolute imports from `app.*`.
- For frontend, use TS path alias `@/*` (see `frontend/tsconfig.json`).

## Testing Guidance
- Always install the package before running Skill_Seekers tests:
  - `pip install -e .`
- Use `pytest tests/ -v` as the baseline.
- Single-test pattern: `pytest path/to/test_file.py::test_name -v`.

## Linting Guidance
- Run `ruff check .` and `mypy src tests` for Python changes.
- Run `npm run lint` for frontend changes.

## Logging and Error Handling
- Prefer `logging` over `print` in Python except for CLI UX output.
- Include context in log messages (file path, command, URL) without leaking secrets.

## Dependencies
- Prefer existing dependencies; avoid adding new ones unless necessary.
- For Skill_Seekers optional features, use `pyproject.toml` optional groups.

## Environment Variables
- Common variables:
  - `ANTHROPIC_API_KEY`
  - `OPENAI_API_KEY`
  - `GOOGLE_API_KEY`
  - `GITHUB_TOKEN`

## Notes for Agents
- This repo is a monorepo; match conventions in each subproject.
- `backend/AGENTS.md` contains additional rules for backend files.
- If you modify Python code under `Skill_Seekers/`, follow Ruff and MyPy settings.
