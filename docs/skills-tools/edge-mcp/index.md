---
title: Edge MCP
---

# Edge MCP

Edge MCP（**Beta**）根据您自己的 HTTP API 文档生成 MCP 服务：平台读取 API 描述文档（OpenAPI 3.0/3.1 原生支持，Swagger 2.0、Postman Collection、RAML 1.0 自动转换为 OpenAPI 3.x，TypeSpec（`.tsp`）自动编译为 OpenAPI 3.0，GraphQL SDL（`.graphql`/`.gql`）原生支持），按您选择的接口生成 MCP 服务源码包，并将其部署为当前 RDS AI 实例中的一个边缘函数。部署后，MCP 客户端通过该函数调用您的 API，每个所选接口对应一个 MCP 工具（GraphQL 为每个所选 Query/Mutation 根字段对应一个工具）。

**主要入口为控制台的 Skills & Tools → Edge MCP 页面**（列表、新建向导、详情与删除）。也可调用管理接口 `/api/v1/edge-mcps`，需要已登录的控制台会话。

创建 MCP 服务时选择**入站认证版本**（控制台新建向导的「入站认证版本」，或管理接口检查请求的 `inbound_auth` 字段），二选一：

- **「OAuth 2.1 授权」**（`inbound_auth="oauth"`，默认）：客户端登录当前实例 RDS Supabase Auth 的 OAuth 2.1 Server 并授权，用签发的 OAuth 访问令牌连接。需要实例已启用 supabase 模块；OAuth 2.1 Server 默认关闭，须手动开启，见[开启 OAuth 2.1 Server](03-connection.md#开启-oauth-21-server)。
- **「免认证访问」**（`inbound_auth="none"`）：不做入站用户认证，客户端只配置 URL 即可调用，无需登录，不依赖 supabase 模块。没有用户身份，任何能访问端点的人都能调用已选工具（含写操作），须自行限制可达性，见[免认证访问](03-connection.md#免认证访问)。

!!! warning "Beta 阶段"

    Edge MCP 当前处于 **Beta** 阶段。接口参数、支持的 OpenAPI 范围与错误码可能随平台版本调整，请以接口实际返回为准，不要依赖未文档化的行为；用于生产业务前请评估能力边界与变更风险。

!!! note "与其他 MCP 的区别"

    Edge MCP 的工具来自您的 API 描述文档，调用的是您自己的 API，客户端按所选入站认证版本以「OAuth 2.1 授权」或「免认证访问」连接。平台维护的 [RDS Agent MCP](../agent-mcp/index.md) 提供访问平台能力的固定工具集；Toolkit 的[本地 stdio MCP](../toolkit/07-local-mcp.md) 运行在用户本机。三者的进程、配置与权限模型不同，凭据不混用；另外两者的凭据要求见各自章节，对比见[概览](01-overview.md#与其他-mcp-的区别)。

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
