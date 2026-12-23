---
title: Edge MCP
---

# Edge MCP

Edge MCP（**Beta**）根据您自己的 HTTP API 文档生成 MCP 服务：平台读取 OpenAPI 文档，按您选择的接口生成 MCP 服务源码包，并将其部署为当前 RDS AI 实例中的一个边缘函数。部署后，MCP 客户端通过该函数调用您的 API，每个所选接口对应一个 MCP 工具。

**当前通过 HTTP API 使用**，控制台没有对应页面；接口仅对实例管理员开放。

MCP 客户端通过当前实例 RDS Supabase Auth 签发的 OAuth 访问令牌连接。该功能需要您先在实例上手动开启 OAuth 2.1 Server，见[开启 OAuth 2.1 Server](03-connection.md#开启-oauth-21-server)。

!!! warning "Beta 阶段"

    Edge MCP 当前处于 **Beta** 阶段。接口参数、支持的 OpenAPI 范围与错误码可能随平台版本调整，请以接口实际返回为准，不要依赖未文档化的行为；用于生产业务前请评估能力边界与变更风险。

!!! note "与其他 MCP 的区别"

    Edge MCP 的工具来自您的 OpenAPI 文档，调用的是您自己的 API，客户端用实例 Auth 签发的 OAuth 访问令牌连接。平台维护的 [RDS Agent MCP](../agent-mcp/index.md) 提供访问平台能力的固定工具集；Toolkit 的[本地 stdio MCP](../toolkit/07-local-mcp.md) 运行在用户本机。三者的进程、配置与权限模型不同，凭据不混用；另外两者的凭据要求见各自章节，对比见[概览](01-overview.md#与其他-mcp-的区别)。

## 阅读路径

- 了解工作方式与边界：[概览](01-overview.md)。
- 从 API 文档到上线函数：[生成与部署](02-generate-and-deploy.md)。
- 让客户端接入并确认可用：[连接与验证](03-connection.md)。
- 查找支持范围、时限与错误码：[限制与错误](04-limits-and-errors.md)。

## 章节导航

- [概览](01-overview.md)
- [生成与部署](02-generate-and-deploy.md)
- [连接与验证](03-connection.md)
- [限制与错误](04-limits-and-errors.md)

## 适用版本

本功能当前处于 **Beta** 阶段。生成的工具集在生成时固定；接口字段与错误码以实际返回为准。
