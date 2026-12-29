---
title: 概览
---

# 概览

## 定位

Edge MCP 面向已有 HTTP API、希望让 MCP 客户端（Coding Agent、桌面助手等）直接调用这些 API 的实例管理员：

- 输入是一份 API 描述文档，支持 OpenAPI 3.0/3.1（原生）、Swagger 2.0、Postman Collection（v2.x）、RAML 1.0、TypeSpec（`.tsp`）与 GraphQL SDL（`.graphql`/`.gql`，原生）；Swagger 2.0、Postman Collection、RAML 1.0 在检查前自动转换为 OpenAPI 3.x，TypeSpec 编译为 OpenAPI 3.0，GraphQL SDL 直接解析、不转换为 OpenAPI。每个选中的接口（operation）生成一个 MCP 工具，工具参数来自文档中的参数与请求体定义；GraphQL 的每个选中 Query/Mutation 根字段生成一个工具，见 [GraphQL 输入](#graphql-输入)。
- 工具集在生成时固定。部署后，客户端只能看到并调用生成时选中的工具；调整工具需要重新检查文档并生成。
- 工具只能访问检查时确定的目标地址范围，调用时不能改到其他地址。
- 生成的 MCP 服务部署为当前实例的一个边缘函数，函数名可自定义；不部署到其他实例。

## 工作流程

```text
API 描述文档（OpenAPI 3.x / Swagger 2.0 / Postman Collection / RAML 1.0 / TypeSpec / GraphQL SDL，上传文件 / 直接粘贴）
  → 检查：识别格式并按需转换为 OpenAPI 3.x（GraphQL SDL 直接解析），解析文档，列出可生成的工具和需要修正的问题
  → 生成：从检查结果中选择工具，得到 MCP 服务源码包（可下载）
  → 部署：作为边缘函数部署到当前实例
  → MCP 客户端连接 https://<实例公网地址>/functions/v1/<函数名>（按所选入站认证版本：OAuth 授权或免认证访问）
```

各步骤的接口与示例见[生成与部署](02-generate-and-deploy.md)。

## 文档格式

| 格式 | 处理方式 |
|---|---|
| OpenAPI 3.0 / 3.1 | 原生支持，直接解析 |
| Swagger 2.0 | 自动转换为 OpenAPI 3.x |
| Postman Collection（v2.x） | 自动转换为 OpenAPI 3.x |
| RAML 1.0 | 自动转换为 OpenAPI 3.x；文档必须自包含 |
| TypeSpec（`.tsp`） | 自动编译为 OpenAPI 3.0（`@typespec/compiler` + `@typespec/openapi3`）；文档必须自包含 |
| GraphQL SDL（`.graphql` / `.gql`） | 原生支持，直接解析，不转换为 OpenAPI；SDL 必须自包含，只含类型定义，不含可执行操作与片段 |

格式由检查接口（`POST /api/v1/edge-mcps/inspections`）的 `source_format` 参数指定，默认 `auto`（自动检测）；也可在控制台新建向导的「文档格式」中选择（自动检测 / OpenAPI 3.x / Swagger 2.0 / Postman Collection / RAML 1.0 / TypeSpec / GraphQL）。自动检测规则：文档以 `#%RAML` 开头判为 RAML；含 `swagger: "2.0"` 判为 Swagger 2.0；含 `info` 与 `item` 数组判为 Postman Collection；内容不是 JSON/YAML 且含 `import "@typespec/..."` 或 `@service` 装饰器判为 TypeSpec；其余按 OpenAPI 处理。GraphQL SDL 请显式指定 `source_format` 为 `graphql`。

!!! warning "转换后的文档受同一支持范围约束"

    转换发生在 OpenAPI 3.x 校验之前，转换产物同样须满足 [OpenAPI 支持范围](04-limits-and-errors.md#openapi-支持范围)的全部限制（标量参数、JSON/表单请求体、受支持的安全方案、绝对服务器地址、仅内部 `$ref` 等）。

    - RAML 文档必须自包含：`!include` 与 `uses` 外部引用会被拒绝（`EXTERNAL_INCLUDE_UNSUPPORTED`），平台不会解析远程资源。
    - TypeSpec 文档必须自包含：只允许 `@typespec/*` 标准库导入，其他导入会被拒绝（`TYPESPEC_IMPORT_UNSUPPORTED`）；须声明 `@service`、HTTP 操作（`using TypeSpec.Http` / `TypeSpec.Rest`）与 `@server("https://...")` 目标地址，否则无法产出 OpenAPI 服务（`TYPESPEC_NO_SERVICE`）。
    - Swagger 2.0 的外部 `$ref` 在转换时保留，随后被 OpenAPI 校验拒绝（`EXTERNAL_REF`）。

## 文档来源与目标地址

| 文档来源 | 适用场景 | 工具调用的目标地址 |
|---|---|---|
| 上传文件 | 本地有文档文件（`.json` / `.yaml` / `.yml` / `.raml` / `.tsp` / `.graphql` / `.gql`） | REST 取自（转换后）OpenAPI 文档中的 `servers`；GraphQL 取自检查时必填的 GraphQL 端点。均须属于检查时指定的允许源（`allowed_origins`） |
| 直接粘贴 | 在检查请求中直接提交文档文本 | 同上传文件 |

## GraphQL 输入

GraphQL SDL（`.graphql` / `.gql`，或直接粘贴文本）原生支持，不转换为 OpenAPI：

- **SDL 输入**：文档必须是自包含的 GraphQL SDL，只含类型定义（`type Query` / `type Mutation`、对象、枚举、输入类型等）；不含可执行操作与片段（fragment），也不支持 `!include` 式外部引用。
- **工具命名**：每个 Query / Mutation 根字段生成一个 MCP 工具，名为 `query_<字段名>` / `mutation_<字段名>`。Query 根字段默认选中；Mutation 是写操作，**默认不选中**，须在生成时显式选择。
- **端点必填**：检查时必须提供 GraphQL 端点——含路径的完整 HTTPS URL（如 `https://api.example.com/graphql`），其源必须属于 `allowed_origins`。生成的函数固定调用该端点，不能通过 `API_BASE_URL` 等配置改指向其他地址。
- **出站认证**：`none`（默认，匿名调用）或 `hook`（由 `user-auth.ts` Hook 为每次调用提供原始凭据值，运行时按 `outbound_credential` 声明的位置注入）。选择 `hook` 时须提供 `outbound_credential: { location: 'header' | 'query', name: '<名称>' }`：Bearer 令牌与 HTTP Basic 都用 `Authorization` 请求头（Hook 分别返回 `Bearer <令牌>`、`Basic base64(用户名:密码)`）；API key 用自定义请求头（如 `x-api-key`、`X-Shopify-Access-Token`）或查询参数（`location: 'query'`，如 `api_key`），Hook 返回 key 本身。入站认证版本与 REST 相同，仍在创建时二选一，见[入站认证版本](#入站认证版本)。
- **有界投影**：对象类型返回自动选择的有界字段集，投影深度 1–3（默认 2）；按路径局部判环，循环安全；union / interface 用 `__typename` 与内联片段（inline fragments）展开。可在字段选择器（field picker）中审阅、裁剪投影字段；审阅后的投影是按工具记录的 `TypeName.fieldName` 坐标白名单，每个坐标必须有效且被使用，否则检查失败（`INVALID_REVIEWED_PROJECTION`）。
- **列表策略（fail-closed）**：无界列表输出默认排除，诊断 `UNBOUNDED_LIST_OUTPUT`；须为该字段配置可信的 `listBounds` 条目（`TypeName.fieldName` → 最大条数），或为分页参数（`first` / `last` / `limit`）提供带 schema 默认值的有界分页，才能纳入。`paginationBounds` 可限制调用方分页参数上限；每个操作的投影成本预算默认 4096（`maxOperationCost`），超出返回 `GRAPHQL_COST_LIMIT`。

执行行为与完整限制见 [GraphQL 支持范围](04-limits-and-errors.md#graphql-支持范围)。

## 认证模型

Edge MCP 涉及两段独立的认证：

- **客户端 → Edge MCP（入站认证）**：创建时二选一，见下文[入站认证版本](#入站认证版本)。
- **Edge MCP → 您的 API（出站认证）**：文档中没有声明认证（或允许匿名）的接口直接调用。声明了必需认证的接口，需要您在部署时提供出站认证 Hook（`user-auth.ts`），由它为每次调用返回凭据。默认 Hook 拒绝所有需要认证的调用（返回 `USER_AUTH_FAILED`）。GraphQL 输入的出站认证在检查时选择 `none`（默认）或 `hook`（由 Hook 提供原始凭据值，按 `outbound_credential` 声明的请求头或查询参数注入），见 [GraphQL 输入](#graphql-输入)。

### 入站认证版本

入站认证版本在创建时选择：控制台新建向导的「入站认证版本」，或检查接口（`POST /api/v1/edge-mcps/inspections`）的 `inbound_auth` 字段。选择随检查结果固定，生成与部署沿用；更换版本需要重新检查并生成。

| 版本 | `inbound_auth` | 客户端连接方式 | 依赖 |
|---|---|---|---|
| 「OAuth 2.1 授权」（默认） | `oauth` | 客户端登录当前实例 Supabase Auth 的 OAuth 2.1 Server 并授权，用 OAuth 访问令牌连接（`Authorization: Bearer`）。客户端只配置 URL，不配置请求头，首次连接触发登录授权 | 需要实例已启用 supabase 模块；OAuth 2.1 Server 默认关闭，须在 Supabase 模块的 Auth 设置中手动开启 |
| 「免认证访问」 | `none` | 不做入站用户认证。客户端只配置 URL，直接调用，无需登录 | 不依赖 supabase 模块与 OAuth |

「OAuth 2.1 授权」版本下，MCP 服务不校验令牌受众（`aud`），见[开启 OAuth 2.1 Server](03-connection.md#开启-oauth-21-server)；MCP 服务不接受实例的 API 密钥（如 anon key）。凡是能通过实例 Auth 完成 OAuth 授权的用户，都能调用该服务中所有已选工具，包括写操作。

!!! danger "免认证访问没有用户身份"

    「免认证访问」版本下，任何能访问该端点的人都能调用全部已选工具，**包括写操作**，服务无法区分或拒绝个别调用者。选择该版本前，必须通过网关、IP 白名单等方式限制端点的可达范围，并为您的 API 提供最小权限的出站凭据，见[免认证访问](03-connection.md#免认证访问)。

两个版本下，工具选择都是整个部署的限制，不按用户或客户端区分。

### 凭据对照

使用 Edge MCP 会涉及以下几种凭据，它们用途不同，不能互相替代：

| 凭据 | 用途 | 使用范围 |
|---|---|---|
| 控制台登录会话（Cookie） | 在控制台（Skills & Tools → Edge MCP）操作 Edge MCP，或调用管理接口 `/api/v1/edge-mcps`：检查、生成、部署、删除 | 只用于管理操作，不能用于连接 MCP 服务 |
| OAuth 访问令牌 | 「OAuth 2.1 授权」版本下，MCP 客户端连接已部署的 MCP 服务，由用户授权后客户端自行管理 | 只用于 MCP 端点，不会转发给您的 API |
| 出站 API 凭据 | MCP 服务调用您的 API，由您在 Hook 中提供（例如保存在边缘函数的 Secret 中） | 只注入声明了必需认证的接口 |

「免认证访问」版本没有入站凭据，客户端只配置 URL。

!!! warning "按用户控制对您 API 的访问"

    Hook 只在文档声明了必需认证、且没有匿名分支的接口上调用。需要按用户授权的接口，请在文档中声明必需认证，并由您的 API 根据 Hook 提供的凭据核验权限，或在 Hook 中根据调用者身份（`identity.user`）拒绝无权用户，两者也可以同时使用。

    未声明认证或允许匿名的接口不会调用 Hook，不能用 Hook 对它们做访问控制；这类工具对所有能完成授权的用户开放（「免认证访问」版本下对所有能访问端点的人开放）。不要把不应对所有调用者开放的接口选为工具。

    「免认证访问」版本没有调用者身份（Hook 请求中的 `identity` 不存在），无法按用户控制访问；需要按用户授权的接口不要在该版本下选为工具。

Hook 的写法见[配置出站认证 Hook](02-generate-and-deploy.md#步骤五按需配置出站认证-hook)，连接方式见[连接与验证](03-connection.md)。

## 与其他 MCP 的区别

| 维度 | Edge MCP（本章节） | RDS Agent MCP | Toolkit 本地 stdio MCP |
|---|---|---|---|
| 工具来源 | 由您的 API 描述文档生成，调用您自己的 API | 平台维护的固定版本化工具集，访问平台能力 | Toolkit 精选工具集，访问平台能力 |
| 运行位置 | 实例中的边缘函数，函数名由您指定 | 实例边缘函数 `rds-agent-mcp` | 本机 `rds-atk mcp` 进程（stdio） |
| 生命周期 | 您生成、部署和下线 | 随平台版本发布 | 随 Toolkit 版本发布 |

三者的进程、配置与权限模型不同，凭据不混用：Edge MCP 的 OAuth 访问令牌不能用于另外两者，另外两者的凭据也不能连接 Edge MCP。另外两者的凭据要求见 [RDS Agent MCP](../agent-mcp/index.md) 与[本地 MCP](../toolkit/07-local-mcp.md)。

## 当前不提供的能力

- 引用外部文件或 URL 的 `$ref`、RAML 的 `!include` / `uses` 外部引用，以及 TypeSpec 的非 `@typespec/*` 导入（RAML 与 TypeSpec 文档必须自包含）。
- 文件上传（multipart）、二进制请求体、非 JSON 响应与流式响应的接口。完整范围见 [OpenAPI 支持范围](04-limits-and-errors.md#openapi-支持范围)。
- 按用户或客户端区分可用工具：工具列表对所有调用者相同（「免认证访问」版本下没有调用者身份）。需要按调用者区分对您 API 的访问时，见上文[按用户控制对您 API 的访问](#凭据对照)。
- 托管第三方 API 凭据：凭据的存储、刷新和撤销由您在 Hook 中实现。
- 修改已部署函数的名称、通过本功能下线函数：下线请在 Agent Runtime 控制台中删除对应函数，见[删除与下线](02-generate-and-deploy.md#删除与下线)。
