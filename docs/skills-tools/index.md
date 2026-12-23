---
title: Skills & Tools
---

# Skills & Tools

[RDS Agent Toolkit](toolkit/index.md) 提供本地命令行 `rds-atk`、面向 Coding Agent 的技能包，以及可选的本地 stdio MCP 适配器。

- 首次使用：先[安装 Toolkit](toolkit/02-installation.md)，再按[快速入门](toolkit/04-quick-start/index.md)完成第一个任务。
- 使用 Coding Agent：按任务选择[技能包](toolkit/05-skills.md)。
- 使用支持 stdio 的 MCP 客户端：参见[本地 MCP 配置](toolkit/07-local-mcp.md)。

[RDS Agent MCP](agent-mcp/index.md) 是平台维护的**远程 MCP 服务**（Beta），以实例边缘函数提供固定版本化工具集，当前仅支持通过 service key 使用。

- 连接远程 MCP：参见[连接与验证](agent-mcp/02-connection.md)；与本地 MCP 的区别见[概览](agent-mcp/01-overview.md)。

[Edge MCP](edge-mcp/index.md)（Beta）根据您自己 HTTP API 的 OpenAPI 文档生成 MCP 服务，并部署为当前实例的边缘函数；客户端通过实例 Auth 的 OAuth 授权连接，与上面两种 MCP 的凭据不混用。当前由实例管理员通过 HTTP API 操作。

- 把 API 文档生成并部署为 MCP 服务：参见[生成与部署](edge-mcp/02-generate-and-deploy.md)；与另外两种 MCP 的区别见[概览](edge-mcp/01-overview.md#与其他-mcp-的区别)。
