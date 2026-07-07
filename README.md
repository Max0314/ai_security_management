# 企业 AI 输入侧合规治理平台

面向 Codex 与 neocoder 的 AI 输入侧合规治理平台基础架构。

## 当前版本

- 后端：FastAPI 模块化单体。
- 前端：React + Vite + Ant Design，页面风格参考 `ai_code_review_web`。
- 数据层：PostgreSQL + Redis，当前接口使用种子数据，后续接入真实数据库。
- 部署：Docker Compose + nginx 单域名入口。

## 本地开发

后端：

```powershell
python -m pip install -e "backend[dev]"
python -m uvicorn app.main:app --app-dir backend --reload
```

前端：

```powershell
cd frontend
pnpm install
pnpm dev
```

访问：

```text
http://localhost:5173
```

## Docker Compose

```powershell
docker compose up --build
```

统一入口：

```text
http://localhost:8080/
http://localhost:8080/api/health
http://localhost:8080/mcp/health
http://localhost:8080/oauth/dingtalk/callback
```

## 方案文档

- `docs/ai-compliance-platform-technical-plan.md`
- `docs/deployment.md`
- `docs/superpowers/plans/2026-07-06-ai-security-platform-bootstrap.md`
- `docs/superpowers/plans/2026-07-07-responsive-drilldown-and-search.md`
