# 部署方式

> 状态：讨论稿  
> 更新时间：2026-07-07

## 1. 部署目标

本项目采用“本地开发 + 内网试点 + 生产增强”三层部署口径。

当前第一版代码已经支持：

- 本地前后端分离开发。
- Docker Compose 编排。
- nginx 单域名入口。
- 前端、后端 API、MCP 入口、钉钉 OAuth 回调在同一域名下按路径区分。

## 2. 本地开发

适用场景：

- 前端页面调试。
- 后端接口开发。
- 本地验证规则检测、分页筛选、下钻交互。

后端：

```powershell
python -m pip install -e "backend[dev]"
python -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
```

前端：

```powershell
cd frontend
pnpm install
pnpm dev --host 127.0.0.1 --port 5173
```

访问地址：

```text
http://127.0.0.1:5173/          管理后台
http://127.0.0.1:8000/api/      后端 API
```

## 3. 内网试点部署

适用场景：

- 部门内试点。
- Codex/neocoder 接入联调。
- 钉钉 OAuth 回调验证。
- 管理员看板演示。

部署方式：

```powershell
docker compose up --build
```

服务组成：

| 服务 | 职责 |
| --- | --- |
| `nginx` | 唯一外部入口，按路径转发 |
| `frontend-admin` | 前端静态资源 |
| `backend-api` | FastAPI 后端服务 |
| `postgres` | 核心业务数据 |
| `redis` | 缓存、短期队列、限流 |
| `worker` | 后续加入，处理异步任务和预警 |

单域名路径规划：

| 路径 | 说明 |
| --- | --- |
| `/` | 管理后台前端 |
| `/api/` | 后端业务 API |
| `/mcp/` | Codex MCP HTTP 服务入口 |
| `/oauth/dingtalk/callback` | 钉钉 OAuth 回调 |
| `/health` | 健康检查 |

示例：

```text
https://ai-security.example.com/
https://ai-security.example.com/api/health
https://ai-security.example.com/mcp/health
https://ai-security.example.com/oauth/dingtalk/callback
```

## 4. 环境变量

建议后续补充 `.env.example`，至少包含：

```text
POSTGRES_DB=ai_security
POSTGRES_USER=ai_security
POSTGRES_PASSWORD=
DATABASE_URL=
REDIS_URL=

DINGTALK_CLIENT_ID=
DINGTALK_CLIENT_SECRET=
DINGTALK_REDIRECT_URI=https://ai-security.example.com/oauth/dingtalk/callback

JWT_SECRET=
SESSION_COOKIE_DOMAIN=ai-security.example.com
FRONTEND_API_BASE=/api
```

## 5. 生产增强

生产化前需要补齐：

- HTTPS/TLS 证书管理。
- 数据库定时备份和恢复演练。
- Redis 持久化策略。
- 后端接口访问日志。
- nginx access/error 日志。
- 应用健康检查和告警。
- 密钥集中管理，禁止明文提交。
- 完整会话原文加密存储。
- 会话、风险事件、审计日志保留周期。
- 高风险原文查看审计。
- Docker 镜像版本固定和回滚策略。

## 6. 当前边界

当前仓库中的 Docker Compose 文件已经给出服务编排和 nginx 路由，但本机环境未必安装 Docker。若本机无 Docker，可使用本地开发方式验证前后端。

后续在有 Docker 的内网机器上，需要执行：

```powershell
docker compose config
docker compose up --build
```

并验证：

```text
/health
/api/health
/mcp/health
/oauth/dingtalk/callback
```
