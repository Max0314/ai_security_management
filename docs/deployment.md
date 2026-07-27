# 部署方式

> 状态：可部署基线
>
> 更新时间：2026-07-27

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

当前 Compose 未包含 Redis 和异步 Worker；检测、规则管理和事件持久化均由
FastAPI 同步完成，nginx 限流在入口层执行。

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

### 3.1 挂载到现有域名的子路径

没有独立子域名时，可以把整套服务挂载到现有站点的路径，例如：

```text
https://intranet.example.com/ai-security/
https://intranet.example.com/ai-security/api/health
https://intranet.example.com/ai-security/api/docs
```

部署机 `.env` 增加：

```text
APP_ROOT_PATH=/ai-security
```

Compose 默认只把内部入口绑定到 `127.0.0.1:8080`，避免绕过服务器 nginx 直接访问。
然后将 [path-prefix.example.conf](../deploy/nginx/path-prefix.example.conf) 中的两个
`location` 配置放入服务器现有 `server` 块。示例中的 `proxy_pass` 末尾必须保留 `/`，
让服务器 nginx 在转发到本项目 `8080` 端口时移除 `/ai-security/` 前缀。

前端构建使用相对静态资源路径和相对 `api` 地址，因此不需要为每个部署路径重新修改
源码；FastAPI 的 `APP_ROOT_PATH` 用于生成 Swagger/OpenAPI 等需要绝对路径的地址。

## 4. 环境变量

复制仓库根目录 `.env.example` 为 `.env`，至少修改数据库密码：

```text
POSTGRES_DB=ai_security
POSTGRES_USER=ai_security
POSTGRES_PASSWORD=replace-with-a-strong-random-password
APP_PORT=8080
APP_ROOT_PATH=/ai-security
```

## 5. 生产增强

生产化前需要补齐：

- HTTPS/TLS 证书管理。
- 数据库定时备份和恢复演练。
- 如后续引入 Redis/Worker，补充持久化、队列重试和积压告警策略。
- 后端接口访问日志。
- nginx access/error 日志。
- 应用健康检查和告警。
- 密钥集中管理，禁止明文提交。
- 完整会话原文加密存储。
- 会话、风险事件、审计日志保留周期。
- 高风险原文查看审计。
- Docker 镜像版本固定和回滚策略。
- 管理端身份认证、权限控制或服务器 nginx 的统一认证。

## 6. 当前边界

当前仓库中的 Docker Compose 文件已经给出服务编排和 nginx 路由，但本机环境未必安装 Docker。若本机无 Docker，可使用本地开发方式验证前后端。

当前管理页面和规则管理 API 尚未实现登录鉴权。可先部署到受信内网并由服务器 nginx
接入统一认证或访问控制；不应把该路径未经保护直接暴露到公网。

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
