---
title: 概览
---

# 概览

## 定位

RDS Agent MCP 是平台维护的远程 MCP 服务，让支持 MCP 的客户端（Coding Agent、桌面助手等）以标准协议访问 RDS AI 实例的平台能力：

- 一个 MCP 端点绑定一个 RDS AI 实例，统一经实例网关访问平台服务；不提供多实例发现或切换。
- 工具集固定且版本化：工具定义随目录版本发布，不在运行时动态注册任意工具。
- MCP 只做协议适配与工具级准入；最终数据授权由后端（Supabase RLS、KG/Agent 权限体系）完成。

## 访问架构

```text
MCP 客户端（受信桌面 / 服务器端）
  → 实例网关 https://<instance-gateway>
  → rds-agent-mcp 边缘函数（/functions/v1/rds-agent-mcp）
  → 平台 API（Supabase / KG / Agent）
  → 后端数据授权（RLS / 权限体系）
```

service key 只在请求内处理，不进入用户执行代码、模型、日志、任务或归档。

## 身份模型

当前仅接受 service key：

- service key 是操作者特权身份，**不是用户 JWT**。通过 SQL 访问应用数据时绕过 RLS；KG/Agent 接口仍按服务身份执行后端授权。
- service key 放在 `apikey` 请求头；不要放入 `Authorization: Bearer`（用户轨尚未开放）。
- 工具参数不能覆盖身份头；任何工具都不接受 `service_key`、`access_token` 等凭据参数。
- 凭据获取与安全约定见[连接与验证](02-connection.md)和 [ATK 凭证与身份](../toolkit/03-credentials.md)。

## 能力范围

| 工具组 | 覆盖 |
|---|---|
| `platform` | 身份与目录自描述：`platform_whoami`、`platform_capabilities`、`platform_hello` |
| `kg` | 数据集元信息、结构化读取（schema/object/link/graph）、自动化建模会话与草稿、数据集与类型治理 |
| `agent` | Agent 注册发现与定义治理（草稿/冻结/归档/权限）、日常评测元数据管理 |
| `supabase` | Schema 检查、特权 SQL、Auth 用户管理 |

工具清单与关键约束见[工具参考](03-tools.md)。

## 与本地 MCP 的区别

| 维度 | RDS Agent MCP（本章节） | ATK 本地 MCP |
|---|---|---|
| 运行位置 | 实例侧边缘函数 | 本机 stdio 进程 |
| 访问方式 | HTTP（Streamable HTTP） | stdio |
| 凭据 | 请求头 `apikey` 携带 service key | 本地受保护环境配置 service key |
| 工具集 | 固定版本化目录 | 按 toolset 选择 |
| 维护方 | 随平台版本发布 | 随 ATK 版本发布 |

详见[本地 MCP](../toolkit/07-local-mcp.md)。

## 当前不提供的能力

以下能力不在当前工具目录中（目录版本化，以 `tools/list` 为准）：

- 阿里云实例管控、AK/SK 操作、多实例切换。
- 本机文件、shell、任意 HTTP 转发或通用 SQL-RPC。
- 读取密钥/JWT、明文密码输入。
- KG Object/Link 直接业务写（结构化业务写入经建模 apply 或后端流程）。
- KG 文档 RAG 入库与检索、数据源管理：使用 [ATK 文档 RAG](../toolkit/12-document-rag.md)。
- Agent 对话、任务执行与工作流编排：Agent 能力当前限于注册发现、定义治理与评测元数据。
- 评测运行的启动与重试：使用 [ATK 日常评测](../toolkit/14-evaluation.md)。
- Supabase 应用表行级 CRUD 与 Storage 文件操作：应用数据访问见[数据库 REST](../../api-doc/02-rest.md)。
- Realtime 常驻订阅、业务 Edge Function 管理。
