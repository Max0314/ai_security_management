# AI Security Platform Bootstrap Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first runnable full-stack foundation for the enterprise AI input-side compliance governance platform.

**Architecture:** A modular FastAPI backend exposes dashboard, plugin, risk, rule, audit, and health APIs. A React/Vite frontend renders a security-operations admin shell inspired by `ai_code_review_web`. Docker Compose runs frontend, backend, PostgreSQL, Redis, and nginx behind one domain.

**Tech Stack:** Python FastAPI, pytest, React, Vite, TypeScript, Ant Design, ECharts, PostgreSQL, Redis, nginx, Docker Compose.

---

### Task 1: Repository Bootstrap

**Files:**
- Create: `.gitignore`
- Create: `README.md`
- Create: `backend/pyproject.toml`
- Create: `frontend/package.json`
- Create: `docker-compose.yml`
- Create: `deploy/nginx/default.conf`

- [x] Initialize local git and rename the default branch to `main`.
- [x] Add ignore rules for Python, Node, Docker, local env files, and generated build artifacts.
- [x] Add root README with local and Docker startup commands.

### Task 2: Backend Core

**Files:**
- Create: `backend/app/main.py`
- Create: `backend/app/api/routes.py`
- Create: `backend/app/core/config.py`
- Create: `backend/app/schemas/*.py`
- Create: `backend/app/services/*.py`
- Test: `backend/tests/test_detection_service.py`
- Test: `backend/tests/test_api.py`

- [x] Write failing tests for rule detection, secret detection, and dashboard API shape.
- [x] Implement minimal detection and mock repository services.
- [x] Expose `/api/health`, `/api/dashboard/summary`, `/api/plugins`, `/api/risk-events`, `/api/rules`, `/api/audit/conversations`.
- [x] Run pytest.

### Task 3: Frontend Shell

**Files:**
- Create: `frontend/src/main.tsx`
- Create: `frontend/src/App.tsx`
- Create: `frontend/src/layouts/AppShell.tsx`
- Create: `frontend/src/components/*.tsx`
- Create: `frontend/src/features/**/*.tsx`
- Create: `frontend/src/styles/index.css`

- [x] Build a management shell with top bar, sidebar, page shell, cards, filters, tables, and detail panels.
- [x] Implement pages for dashboard, plugin management, risk events, rules, conversation audit, and settings.
- [x] Wire API client with graceful fallback to local seed data.
- [x] Run TypeScript build.

### Task 4: Compose Runtime

**Files:**
- Create: `backend/Dockerfile`
- Create: `frontend/Dockerfile`
- Create: `deploy/nginx/default.conf`
- Create: `docker-compose.yml`

- [x] Configure single-domain paths: `/`, `/api/`, `/mcp/`, `/oauth/dingtalk/callback`.
- [x] Add health checks and internal service names.
- [x] Verify local build commands.

### Task 5: Verification

- [x] Run backend tests.
- [x] Run frontend build.
- [x] Run git status and confirm tracked bootstrap files.
- [ ] Commit initial implementation if verification passes.
