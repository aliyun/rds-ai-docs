---
title: RDS Agent MCP
---

# RDS Agent MCP

RDS Agent MCP 是 RDS AI 平台维护的**远程 MCP 服务**（**Beta**），以实例边缘函数（`rds-agent-mcp`）形式提供，通过 MCP Streamable HTTP 协议暴露固定、版本化的工具集，覆盖平台基础、知识图谱（KG）、Agent 治理与 Supabase 开发者操作。

**当前仅支持通过 service key（开发者身份）使用**；Supabase Auth 用户 JWT / OAuth 用户轨尚未开放。

!!! warning "Beta 阶段（灰测中，未全量开放）"

    RDS Agent MCP 当前处于**灰测阶段，未全量开放**。工具目录与能力范围可能随平台版本调整，部分工具暂不可用（见[工具参考](03-tools.md)）。请以连接后 `tools/list` 的返回与平台发布说明为准，不要依赖未文档化的行为；用于生产业务前请评估能力边界与变更风险。

!!! note "与本地 MCP 的区别"

    ATK 可选的[本地 stdio MCP](../toolkit/07-local-mcp.md) 运行在用户本机；RDS Agent MCP 运行在实例侧，通过 HTTP 访问。两者的进程、配置与权限模型不同，不混用。

## 阅读路径

- 首次使用：[概览](01-overview.md) → [连接与验证](02-connection.md)。
- 查找工具与约束：[工具参考](03-tools.md)。
- 理解结果、分页与错误：[调用约定](04-conventions.md)。

## 章节导航

- [概览](01-overview.md)
- [连接与验证](02-connection.md)
- [工具参考](03-tools.md)
- [调用约定](04-conventions.md)

## 适用版本

本服务当前处于 **Beta** 阶段（灰测中，未全量开放）。工具目录版本化、随平台发布。可用工具及其参数以连接后 `tools/list` 与 `platform_capabilities` 的返回为准。
