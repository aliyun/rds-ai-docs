---
title: 概览
---

# 概览

## 定位

Edge MCP 面向已有 HTTP API、希望让 MCP 客户端（Coding Agent、桌面助手等）直接调用这些 API 的实例管理员：

- 输入是一份 OpenAPI 3.0 或 3.1 文档。每个选中的接口（operation）生成一个 MCP 工具，工具参数来自文档中的参数与请求体定义。
- 工具集在生成时固定。部署后，客户端只能看到并调用生成时选中的工具；调整工具需要重新检查文档并生成。
- 工具只能访问检查时确定的目标地址范围，调用时不能改到其他地址。
- 生成的 MCP 服务部署为当前实例的一个边缘函数，函数名可自定义；不部署到其他实例。

## 工作流程

```text
OpenAPI 文档（HTTP API 数据源的「API 文档地址」/ 上传文件 / 直接粘贴）
  → 检查：解析文档，列出可生成的工具和需要修正的问题
  → 生成：从检查结果中选择工具，得到 MCP 服务源码包（可下载）
  → 部署：作为边缘函数部署到当前实例
  → MCP 客户端通过 OAuth 授权连接 https://<实例公网地址>/functions/v1/<函数名>
```

各步骤的接口与示例见[生成与部署](02-generate-and-deploy.md)。

## 文档来源与目标地址

| 文档来源 | 适用场景 | 工具调用的目标地址 |
|---|---|---|
| HTTP API 数据源 | API 已接入「数据源」，并在数据连接中填写了「API 文档地址」 | 限定为数据连接的「API 地址」及其路径之下；文档顶层的 `servers` 不生效 |
| 上传文件 | 本地有 JSON 或 YAML 文档文件 | 取自文档中的 `servers`，且必须属于检查时指定的允许源（`allowed_origins`） |
| 直接粘贴 | 在检查请求中直接提交文档文本 | 同上传文件 |

## 认证模型

Edge MCP 涉及两段独立的认证：

- **客户端 → Edge MCP**：生成的 MCP 服务只接受当前实例 Auth 签发的 OAuth 访问令牌（`Authorization: Bearer`）。实例 Auth 需要手动开启 OAuth 2.1 Server，MCP 服务不校验令牌受众（`aud`），见[开启 OAuth 2.1 Server](03-connection.md#开启-oauth-21-server)。MCP 服务不接受实例的 API 密钥（如 anon key）或 Knowledge Graph 访问密钥。凡是能通过实例 Auth 完成 OAuth 授权的用户，都能调用该服务中所有已选工具，包括写操作；工具选择是整个部署的限制，不按用户或客户端区分。
- **Edge MCP → 您的 API**：文档中没有声明认证（或允许匿名）的接口直接调用。声明了必需认证的接口，需要您在部署时提供出站认证 Hook（`user-auth.ts`），由它为每次调用返回凭据。默认 Hook 拒绝所有需要认证的调用（返回 `USER_AUTH_FAILED`）。

### 凭据对照

使用 Edge MCP 会涉及以下几种凭据，它们用途不同，不能互相替代：

| 凭据 | 用途 | 使用范围 |
|---|---|---|
| Knowledge Graph 访问密钥（请求头 `apikey`） | 实例管理员调用 Edge MCP 管理接口：检查、生成、部署、删除 | 只用于管理接口，不能用于连接 MCP 服务 |
| OAuth 访问令牌 | MCP 客户端连接已部署的 MCP 服务，由用户授权后客户端自行管理 | 只用于 MCP 端点，不会转发给您的 API |
| 出站 API 凭据 | MCP 服务调用您的 API，由您在 Hook 中提供（例如保存在边缘函数的 Secret 中） | 只注入声明了必需认证的接口 |
| 数据连接的 API Key | 以 HTTP API 数据源为文档来源时，平台读取同源的「API 文档地址」 | 只用于读取文档，**不会**自动用于工具调用 |

!!! warning "按用户控制对您 API 的访问"

    Hook 只在文档声明了必需认证、且没有匿名分支的接口上调用。需要按用户授权的接口，请在文档中声明必需认证，并由您的 API 根据 Hook 提供的凭据核验权限，或在 Hook 中根据调用者身份（`identity.user`）拒绝无权用户，两者也可以同时使用。

    未声明认证或允许匿名的接口不会调用 Hook，不能用 Hook 对它们做访问控制；这类工具对所有能完成授权的用户开放。不要把不应对所有授权用户开放的接口选为工具。

Hook 的写法见[配置出站认证 Hook](02-generate-and-deploy.md#步骤五按需配置出站认证-hook)，连接方式见[连接与验证](03-connection.md)。

## 与其他 MCP 的区别

| 维度 | Edge MCP（本章节） | RDS Agent MCP | Toolkit 本地 stdio MCP |
|---|---|---|---|
| 工具来源 | 由您的 OpenAPI 文档生成，调用您自己的 API | 平台维护的固定版本化工具集，访问平台能力 | Toolkit 精选工具集，访问平台能力 |
| 运行位置 | 实例中的边缘函数，函数名由您指定 | 实例边缘函数 `rds-agent-mcp` | 本机 `rds-atk mcp` 进程（stdio） |
| 生命周期 | 您生成、部署和下线 | 随平台版本发布 | 随 Toolkit 版本发布 |

三者的进程、配置与权限模型不同，凭据不混用：Edge MCP 的 OAuth 访问令牌不能用于另外两者，另外两者的凭据也不能连接 Edge MCP。另外两者的凭据要求见 [RDS Agent MCP](../agent-mcp/index.md) 与[本地 MCP](../toolkit/07-local-mcp.md)。

## 当前不提供的能力

- 控制台操作页面：当前只能通过 HTTP API 操作。
- Swagger 2.0、Postman 集合等非 OpenAPI 3.x 格式，以及引用外部文件的 `$ref`。
- 文件上传（multipart）、二进制请求体、非 JSON 响应与流式响应的接口。完整范围见 [OpenAPI 支持范围](04-limits-and-errors.md#openapi-支持范围)。
- 按用户或客户端区分可用工具：工具列表对所有授权用户相同。需要按调用者区分对您 API 的访问时，见上文[按用户控制对您 API 的访问](#凭据对照)。
- 托管第三方 API 凭据：凭据的存储、刷新和撤销由您在 Hook 中实现。
- 修改已部署函数的名称、通过本功能下线函数：下线请在 Agent Runtime 控制台中删除对应函数，见[删除与下线](02-generate-and-deploy.md#删除与下线)。
