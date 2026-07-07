# Responsive Drilldown And Search Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Upgrade the AI security management frontend to support multi-resolution layouts, department drilldown, and practical search/filter/pagination interactions for rules and conversation audit.

**Architecture:** Keep the current React/Vite/Ant Design frontend and FastAPI backend. Add responsive layout primitives, paginated API response contracts, filter state management, department drilldown state, and table/detail interactions. Follow `bi_center` patterns for responsive grids, narrow-browser behavior, filter panels, scrollable tables, and department drilldown breadcrumbs.

**Tech Stack:** React, Vite, TypeScript, Ant Design, ECharts, FastAPI, pytest.

---

### Task 1: Responsive Layout System

**Files:**
- Modify: `frontend/src/styles/index.css`
- Modify: `frontend/src/layouts/AppShell.tsx`
- Modify: `frontend/src/components/PageHeader.tsx`

- [ ] Add documented breakpoints for phone, DingTalk narrow browser, laptop, desktop, and large desktop.
- [ ] Make the sidebar collapsible on laptop and hidden behind a menu action on mobile/narrow DingTalk browser.
- [ ] Add reusable CSS classes for responsive grids: 1 column on phone, 2 columns on narrow browser, 3 columns on laptop, 4 columns on desktop.
- [ ] Add a table scroll shell with a visible hint on narrow screens.
- [ ] Verify no primary text overlaps or clips at 390px, 760px, 1024px, 1366px, 1440px, and 1920px widths.

### Task 2: Department Drilldown

**Files:**
- Modify: `frontend/src/features/dashboard/DashboardPage.tsx`
- Create: `frontend/src/components/DrilldownBreadcrumb.tsx`
- Modify: `frontend/src/lib/seedData.ts`
- Modify: `backend/app/schemas/dashboard.py`
- Modify: `backend/app/services/mock_data.py`
- Modify: `backend/app/api/routes.py`
- Test: `backend/tests/test_api.py`

- [ ] Add organization/department/employee fields to dashboard seed and backend summary data.
- [ ] Add department tree API contract.
- [ ] Implement drilldown state: root -> department -> employee.
- [ ] Make chart bars and ranking rows clickable drilldown entries.
- [ ] Add breadcrumb, return one level, and reset actions.
- [ ] Ensure drilldown state affects dashboard cards, risk list, and audit filter defaults.

### Task 3: Rules Pagination And Filters

**Files:**
- Modify: `frontend/src/features/rules/RulesPage.tsx`
- Create: `frontend/src/components/FilterPanel.tsx`
- Modify: `frontend/src/lib/api.ts`
- Modify: `backend/app/api/routes.py`
- Modify: `backend/app/schemas/records.py`
- Test: `backend/tests/test_api.py`

- [ ] Add a collapsible filter panel.
- [ ] Keep keyword input, risk level, enabled status, rule type, and scope filters.
- [ ] Add explicit search and reset buttons.
- [ ] Support Enter key to search.
- [ ] Implement fuzzy search over rule code, name, category, and description.
- [ ] Implement server-style pagination response: `items`, `total`, `page`, `pageSize`.
- [ ] Add page size options: 20, 50, 100.
- [ ] Preserve table loading, empty state, and row detail behavior.

### Task 4: Conversation Audit Pagination And Filters

**Files:**
- Modify: `frontend/src/features/audit/AuditPage.tsx`
- Reuse: `frontend/src/components/FilterPanel.tsx`
- Modify: `frontend/src/lib/api.ts`
- Modify: `backend/app/api/routes.py`
- Modify: `backend/app/schemas/records.py`
- Test: `backend/tests/test_api.py`

- [ ] Add a collapsible filter panel.
- [ ] Keep keyword, time range, department, employee, AI tool, risk level, action, and contains-original filters.
- [ ] Add explicit search and reset buttons.
- [ ] Support Enter key to search.
- [ ] Implement fuzzy search over employee, conversation ID, request ID, summary, and matched rule.
- [ ] Implement server-style pagination response.
- [ ] Use drawer or detail page for long conversation content; table cells must not expand the page width.
- [ ] On phone and DingTalk narrow browser, keep the search action visible while advanced filters are collapsed.

### Task 5: Deployment Documentation

**Files:**
- Modify: `README.md`
- Modify: `docs/ai-compliance-platform-technical-plan.md`
- Create or modify: `docs/deployment.md`

- [ ] Document local development deployment.
- [ ] Document Docker Compose + nginx single-domain deployment.
- [ ] Document path routing for `/`, `/api/`, `/mcp/`, `/oauth/dingtalk/callback`, and `/health`.
- [ ] Document environment variables for PostgreSQL, Redis, DingTalk OAuth, JWT/session secret, and frontend API base.
- [ ] Document production hardening: TLS, backup, logs, monitoring, secret management, and data retention.

### Task 6: Verification

- [ ] Run backend tests.
- [ ] Run frontend build.
- [ ] Verify current in-app browser page at `http://127.0.0.1:5173/`.
- [ ] Capture/check desktop, laptop, DingTalk narrow browser, and phone viewport behavior.
- [ ] Confirm rules and audit pages support search button, fuzzy search, filters, collapse, pagination, and row detail.
