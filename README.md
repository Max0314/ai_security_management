# AI 数据安全治理平台

面向 Codex、Copilot、ChatGPT、企业内部大模型及其他 AI 工具的数据出域前安全网关。核心检测完全由确定性规则、结构校验、文件解析和策略矩阵完成，不依赖外部模型判断，也不会先把待检内容发送给模型。

## 已实现

- 精简的双栏检测实验台：模拟用户输入、模型输出和文件上传。
- PostgreSQL 规则库：新增、编辑、启停、版本冲突检查、系统规则保护和命中计数。
- L1–L4 数据分级与 T1–T3 工具可信等级矩阵。
- 28 条系统基线规则：凭据、私钥、Bearer、个人信息、内网域名、源代码、硬件、供应链、制造、批量客户、人事薪酬、经营指标、知识产权、漏洞和高熵观察。
- 确定性检测器：正则、关键词词典、校验器、元数据和 Shannon 熵阈值。
- 文件检测：文本/代码、PDF、DOCX、XLSX、ZIP；大小、解压规模和正则执行均有限制。
- 处置：允许、提示、脱敏、脱敏并预警、阻断、阻断并预警。
- 二次复检：脱敏后再次执行敏感信息检测，残留风险时禁止直接发送。
- 隐私安全审计：数据库只保存 SHA-256 指纹、脱敏预览和命中元数据，不保存原始正文。
- Docker Compose：nginx、前端、FastAPI、PostgreSQL，包含健康检查、限流、数据库迁移和非 root 后端进程。

完整规则目录见 [docs/rule-catalog.md](docs/rule-catalog.md)。

## 一键运行

需要 Docker Desktop 或 Docker Engine + Compose。

```powershell
Copy-Item .env.example .env
# 首次启动前请修改 .env 中的 POSTGRES_PASSWORD
docker compose up --build -d
```

访问：

- 管理界面：http://localhost:8080/
- 健康检查：http://localhost:8080/api/health
- API 文档：http://localhost:8080/api/docs

停止服务但保留数据库：

```powershell
docker compose down
```

删除演示数据库：

```powershell
docker compose down --volumes
```

## 本地开发

后端：

```powershell
python -m pip install -e "backend[dev]"
python -m uvicorn app.main:app --app-dir backend --reload
```

前端：

```powershell
Set-Location frontend
pnpm install
pnpm dev
```

## 决策原则

1. 凭据、私钥、API Key、会话令牌：无条件阻断并预警，任何工具等级和特批都不能绕过。
2. 文件无法完整解析、加密、超限或 ZIP 存在异常：失败关闭，默认阻断。
3. 数据级别与目标工具矩阵给出基础动作；规则只能提高处置强度，不能降低绝对禁止项。
4. 模型输出侧不把敏感原文直接展示给用户，将输入侧阻断转换为展示前脱敏，并保留预警。
5. 规则检测与脱敏均在本服务内完成；只有通过策略的处理后内容才应进入外部模型连接器。

## 商用落地边界

本仓库已经覆盖规则检测、分级、处置、审计和容器化运行的核心闭环。正式接入生产前仍需结合企业现状完成：

- 在网关或身份平台接入 SSO、RBAC、管理员双人复核和 TLS 证书。
- 把组织、部门、工具白名单和审批系统连接到策略上下文。
- 将 `*_and_alert` 事件接入企业 SIEM、工单或即时通讯告警通道。
- 配置 PostgreSQL 备份、密钥托管、监控、日志采集和高可用。
- 对 OCR、图片、音视频、CAD/EDA 私有格式增加专用解析器；未知格式继续保持失败关闭。
- 使用企业自有样本做误报/漏报回归，不把示例阈值直接视为最终合规结论。

参考规范：[研发AI工具使用与数据安全管理规范_v1.2.docx](D:/Downloads/研发AI工具使用与数据安全管理规范_v1.2.docx)。实现对其矩阵进行了增强，并未逐字照搬。
