---
title: 限制与错误
---

# 限制与错误

## OpenAPI 支持范围

支持 OpenAPI 3.0/3.1（原生）、Swagger 2.0、Postman Collection（v2.x）、RAML 1.0 与 TypeSpec（`.tsp`）五种 REST 输入格式，以及 GraphQL SDL（`.graphql`/`.gql`，原生）。REST 格式中后四者在 OpenAPI 3.x 校验之前自动转换为 OpenAPI 3.x（TypeSpec 由 `@typespec/compiler` + `@typespec/openapi3` 编译为 OpenAPI 3.0），转换产物同样须满足下表的全部限制。RAML 与 TypeSpec 文档必须自包含：RAML 的 `!include` 与 `uses` 外部引用会被拒绝（`EXTERNAL_INCLUDE_UNSUPPORTED`），TypeSpec 只允许 `@typespec/*` 标准库导入，其他导入会被拒绝（`TYPESPEC_IMPORT_UNSUPPORTED`）；Swagger 2.0 的外部 `$ref` 在转换时保留，随后被下表对应的校验拒绝（`EXTERNAL_REF`）。GraphQL SDL 不转换为 OpenAPI，直接解析，支持范围见下文 [GraphQL 支持范围](#graphql-支持范围)。

| 项 | 支持 | 不支持 |
|---|---|---|
| 文档版本 | OpenAPI 3.0.x、3.1.x（原生）；Swagger 2.0、Postman Collection（v2.x）、RAML 1.0（自动转换为 OpenAPI 3.x）；TypeSpec（自动编译为 OpenAPI 3.0）；GraphQL SDL（原生，见 [GraphQL 支持范围](#graphql-支持范围)） | 其他格式 |
| 文档格式 | JSON、YAML、RAML、TypeSpec、GraphQL SDL 文本，UTF-8 编码 | YAML 别名（`*名称` 引用）、重复的键 |
| 引用 | 文档内部引用（`$ref: '#/...'`） | 引用外部文件或 URL；循环引用；`$ref` 旁带有 `description`、`summary` 以外的字段 |
| HTTP 方法 | GET、POST、PUT、PATCH、DELETE、HEAD、OPTIONS | TRACE |
| 参数 | path、query、header、cookie 参数；类型为字符串、数字、整数或布尔值，query 参数还可以是这些类型的数组；默认序列化方式 | 对象类型参数；用 `content` 定义的参数；非默认的 `style`；把 `Authorization`、`Cookie`、`Content-Type`、`Accept` 等保留请求头定义为参数；不同位置的参数同名 |
| 请求体 | `application/json`；`application/x-www-form-urlencoded`（对象，属性为标量或标量数组） | multipart、文件上传、`format: binary` 或 `byte` 字段、`encoding` 定义 |
| 安全方案 | apiKey（header、query、cookie）、HTTP bearer、HTTP basic、OAuth2 authorizationCode | 其他 OAuth2 流程、OpenID Connect 等。接口有多个安全分支时，至少一个分支受支持即可 |
| Schema 关键字 | — | `pattern`、`patternProperties` |
| 目标地址 | `servers` 中的绝对 http(s) 地址；有多个地址时用 `server_selection` 选择 | 没有默认值的服务器变量；上传或粘贴时，文档顶层 `servers` 为相对地址 |
| 响应 | JSON（`application/json` 或 `*+json`）；无内容响应（204、205，以及 HEAD、OPTIONS 请求），工具结果文本为 `(no content)` | 其他内容类型、流式响应 |
| operationId | 每个接口唯一；未填写时按方法和路径自动生成 | 重复的 operationId |
| TypeSpec 输入 | 自包含：仅 `@typespec/*` 标准库导入；声明 `@service`、HTTP 操作（`TypeSpec.Http` / `TypeSpec.Rest`）与 `@server("https://...")` 目标地址 | 非 `@typespec/*` 导入（`TYPESPEC_IMPORT_UNSUPPORTED`）；未产出 OpenAPI 服务（`TYPESPEC_NO_SERVICE`）；编译错误（`TYPESPEC_COMPILE_FAILED`） |

不需要生成工具的接口，在文档中为接口、路径或整个文档加上 `x-mcp: false` 即可排除；在文档级排除时，可在单个接口上用 `x-mcp: true` 重新纳入。

## GraphQL 支持范围

GraphQL SDL（`.graphql` / `.gql`，或直接粘贴文本）原生支持，不转换为 OpenAPI。

| 项 | 支持 | 不支持 |
|---|---|---|
| SDL 内容 | 自包含的类型定义：`type Query` / `type Mutation`、对象、枚举、输入类型等；不超过 256 KiB（262144 字符），比通用文档 2 MiB 上限更严格 | 可执行操作与片段（`GRAPHQL_EXECUTABLE_DEFINITION`）；`!include` 式外部引用；超过 256 KiB、解析或校验失败（`INVALID_GRAPHQL_SCHEMA`）；过于复杂（`GRAPHQL_SCHEMA_COMPLEXITY`） |
| 端点 | 必填：含路径的完整 HTTPS URL（如 `https://api.example.com/graphql`），源须属于 `allowed_origins`；生成的函数固定调用该端点 | 缺失或格式不合法（`INVALID_GRAPHQL_ENDPOINT`）；源不在允许范围（`TARGET_NOT_ALLOWED`）；通过 `API_BASE_URL` 改指向 |
| 工具 | 每个 Query / Mutation 根字段一个工具，名为 `query_<字段名>` / `mutation_<字段名>`；Query 默认选中 | Mutation 默认不选中，须显式选择（写操作）；工具总数超过 256（`GRAPHQL_TOO_MANY_TOOLS`） |
| 出站认证 | `none`（默认，匿名调用）、`hook`（`user-auth.ts` Hook 提供原始凭据值，运行时按 `outbound_credential` 的 `location`（`header`/`query`）与 `name` 注入请求头或查询参数） | 其他值（`INVALID_OUTBOUND_AUTH`）；`hook` 缺少 `outbound_credential`，或名称/位置不合法（`INVALID_OUTBOUND_CREDENTIAL`） |
| 投影 | 对象返回自动选择的有界字段集；深度 1–3（默认 2），超出范围的整数深度会被夹取（clamp）到 1–3；按路径局部判环，循环安全；union / interface 用 `__typename` 与内联片段展开；字段选择器（field picker）审阅后的投影是按工具的 `TypeName.fieldName` 坐标白名单 | 深度不是整数（`INVALID_PROJECTION_DEPTH`）；坐标无效或未被使用（`INVALID_REVIEWED_PROJECTION`）；投影后没有可用字段（`GRAPHQL_NO_USEFUL_SELECTION`） |
| 列表 | fail-closed：无界列表须配置可信的 `listBounds` 条目（`TypeName.fieldName` → 最大条数），或为 `first` / `last` / `limit` 分页参数提供带 schema 默认值的有界分页；`paginationBounds` 可限制调用方分页参数上限 | 无界列表输出默认排除（`UNBOUNDED_LIST_OUTPUT`）；`listBounds` / `paginationBounds` 配置有误（`INVALID_LIST_BOUNDS` / `INVALID_PAGINATION_BOUNDS`） |

`hook` 的 `outbound_credential` 名称规则（不满足时检查返回 `INVALID_OUTBOUND_CREDENTIAL`）：

- `location` 只能是 `header` 或 `query`；`name` 须符合 HTTP token 语法。
- `location: 'header'` 时，`name` 不能是保留请求头，唯一例外是 `Authorization`（Bearer / Basic 认证使用该头）。
- `location: 'query'` 时，`name` 不能是 GraphQL-over-HTTP 协议字段名：`query`、`operationName`、`variables`、`extensions`。

执行行为：

- 工具调用固定向该端点发送 `POST`，请求体为 `{operationName, query, variables}`；按 GraphQL 响应 `{data, errors}` 语义处理：仅有 `data` 为成功，`data` 与 `errors` 并存为部分成功（结果同时给出数据与错误），仅有 `errors` 为失败。上游错误信息经脱敏后返回，不暴露原始细节。
- `hook` 模式下先校验端点（HTTPS、源与路径固定），再调用 Hook；Hook 拒绝、抛出异常或返回值不合法时不发出业务请求。凭据格式合法但内容错误时请求仍会发出，可能收到上游 401（`UPSTREAM_HTTP_401`）。
- Mutation（写操作）超时不会自动重试；结果不明时先确认操作是否已生效，再决定是否重试，见下文[工具调用错误](#工具调用错误)的写操作提示。
- 单次调用 30 秒、响应不超过 1 MiB 的限制同样适用（`DEADLINE_EXCEEDED` / `RESPONSE_TOO_LARGE`）。
- 每个操作的投影成本预算默认 4096（`maxOperationCost`），超出返回 `GRAPHQL_COST_LIMIT`。

源码包与生成器：GraphQL 与 REST 源码包均使用 manifest schema v5、运行时模板 v4；生成器依赖 `graphql@17.1.0`（仅构建期使用，不进入运行时）。编译产物只声明一个 apiKey 安全方案（header 或 query），运行时 GraphQL 边界只接受匿名或该单一 apiKey 方案。清单过大返回 `GRAPHQL_MANIFEST_TOO_LARGE`。

## 大小与时限

| 项 | 限制 |
|---|---|
| API 描述文档 | UTF-8 文本，不超过 2 MiB，不含 NUL 字符 |
| 上传内容、检查结果 | 有效期 24 小时，过期后返回 404 |
| 生成的 MCP 记录与源码包 | 长期保留，直到删除 |
| 单次检查或生成 | 30 秒，超时返回 `GENERATOR_TIMEOUT` |
| 部署 | 同步等待，最长 60 秒，超时返回 `DEPLOY_TIMEOUT` |
| 出站认证 Hook | 非空 UTF-8 文本，不超过 256 KiB |
| 边缘函数数量 | 受实例边缘函数上限约束，见[部署边缘函数](../../agent-runtime/01-sandboxes-and-edge-functions.md#部署边缘函数) |
| 单次工具调用 | 30 秒（含 Hook 执行与 API 请求），超时返回 `DEADLINE_EXCEEDED` |
| API 响应 | 不超过 1 MiB；不跟随重定向 |
| GraphQL 工具数量 | 不超过 256 个（`GRAPHQL_TOO_MANY_TOOLS`） |
| GraphQL SDL | UTF-8 文本，不超过 256 KiB（262144 字符），严于通用 2 MiB 上限；超出返回 `INVALID_GRAPHQL_SCHEMA` |
| GraphQL 投影深度 | 1–3，默认 2；超出范围的整数夹取到 1–3，非整数返回 `INVALID_PROJECTION_DEPTH` |
| GraphQL 投影成本预算 | 每操作默认 4096（`maxOperationCost`），超出返回 `GRAPHQL_COST_LIMIT` |
| GraphQL 清单 | 过大返回 `GRAPHQL_MANIFEST_TOO_LARGE` |

## 接口错误码

Edge MCP 接口出错时返回 HTTP 状态码和统一的错误体，包含错误码 `code` 和英文说明 `message`：

```json
{"detail": {"code": "INSPECTION_STALE", "message": "Source or generator has changed; inspect the document again"}}
```

| 状态码 | 错误码 | 含义与处理 |
|---|---|---|
| 401 | `ACCESS_DENIED` | 缺少控制台登录会话或会话已失效；重新登录控制台 |
| 404 | `NOT_FOUND` | 上传内容、检查结果或 MCP 不存在；上传内容和检查结果超过 24 小时也会返回此错误 |
| 409 | `INSPECTION_STALE` | 检查后生成器版本已变化；重新检查 |
| 409 | `FUNCTION_NAME_EXISTS` | 函数名已被其他 Edge MCP 或实例中的已有函数占用；换一个函数名 |
| 409 | `SUPABASE_DISABLED` | 生成或部署「OAuth 2.1 授权」（`inbound_auth` 为 `oauth`）版本时 supabase 模块未启用；启用 supabase 模块，或改用「免认证访问」重新检查并生成。「免认证访问」不受 supabase 模块启用状态影响 |
| 409 | `DEPLOY_IN_PROGRESS` | 该函数正在执行其他操作；稍后重试 |
| 409 | `FUNCTION_LIMIT_EXCEEDED` | 实例边缘函数数量已达上限；删除不用的函数后重试 |
| 409 | `DEPLOYMENT_ACTIVE` | 删除 MCP 记录时函数仍存在；先在 Agent Runtime 控制台删除该函数 |
| 413 | `DOCUMENT_TOO_LARGE` | 文档或请求体超过大小限制 |
| 413 | `HOOK_TOO_LARGE` | Hook 超过 256 KiB |
| 415 | `UNSUPPORTED_MEDIA_TYPE` | 上传时声明了不支持的 `Content-Type`（如 `multipart/form-data`）。建议使用 `application/json`、`application/yaml` 或 `text/yaml`；可接受的类型见[上传文件](02-generate-and-deploy.md#步骤一准备文档来源) |
| 422 | `INVALID_REQUEST` | 请求字段错误，例如缺少必填字段、包含未知字段，或 `inbound_auth` 不是 `none`/`oauth`、`source_format` 不是 `auto`/`openapi`/`swagger2`/`postman`/`raml`/`typespec`/`graphql` |
| 422 | `INVALID_DOCUMENT` | 文档不是 UTF-8 文本，或含 NUL 字符 |
| 422 | `INVALID_TARGET_POLICY` | 上传或粘贴时未提供 `allowed_origins` |
| 422 | `INSPECTION_FAILED` | 检查结果 `can_generate` 为 `false`；修正文档后重新检查 |
| 422 | `INVALID_SELECTION` | `allowed_tools` 为空、有重复，或包含检查结果中没有的工具 |
| 422 | `CONVERSION_FAILED` | 生成失败；重新检查后再生成 |
| 422 | `NAME_IMMUTABLE` | 已部署的 MCP 不能更换函数名 |
| 422 | `INVALID_NAME` | 函数名不符合边缘函数的命名规则 |
| 422 | `INVALID_HOOK` | Hook 为空白、不是 UTF-8 文本或含 NUL 字符 |
| 422 | `DEPLOY_REJECTED` | 部署内容未通过平台检查，例如自定义 Hook 代码有误；修正后重新部署 |
| 502 | `DEPLOY_FAILED` | 平台未确认函数就绪；在 Agent Runtime 控制台查看函数状态后重试 |
| 503 | `GENERATOR_UNAVAILABLE`、`INVALID_ARTIFACT` | 生成服务暂不可用或产物校验失败；稍后重试，持续出现时联系平台管理员 |
| 503 | `DEPLOY_NOT_CONFIGURED` | 实例的边缘函数部署配置不完整；联系平台管理员 |
| 503 | `DEPLOY_UNAVAILABLE` | 边缘函数管理服务不可用，例如实例未启用边缘函数；确认已[启用边缘函数](../../agent-runtime/01-sandboxes-and-edge-functions.md#启用沙箱和边缘函数)后重试 |
| 504 | `GENERATOR_TIMEOUT` | 检查或生成超过 30 秒；精简文档后重试 |
| 504 | `DEPLOY_TIMEOUT` | 部署超过 60 秒，结果未知；处理方法见[部署超时后的处理](02-generate-and-deploy.md#部署超时后的处理) |

## 检查诊断

检查结果的 `diagnostics` 列出文档中的问题（含格式转换失败）。`pointer` 指出问题在文档中的位置（如 `/paths/~1orders/get`，`~1` 表示 `/`）。常见代码：

| 代码 | 含义与处理 |
|---|---|
| `UNSUPPORTED_VERSION` | 文档（转换后）不是 OpenAPI 3.0 或 3.1；确认 `source_format` 与实际格式一致，或转换为 OpenAPI 3.x |
| `SOURCE_CONVERT_FAILED` | Swagger 2.0 / Postman Collection / RAML 转换为 OpenAPI 3.x 失败；修正源文档后重新检查 |
| `EXTERNAL_INCLUDE_UNSUPPORTED` | RAML 文档含 `!include` 或 `uses` 外部引用；RAML 必须自包含，请把被引用内容内联后重新检查 |
| `TYPESPEC_COMPILE_FAILED` | TypeSpec 编译错误；按诊断信息修正 `.tsp` 源码后重新检查 |
| `TYPESPEC_NO_SERVICE` | TypeSpec 未产出 OpenAPI 服务：缺少 `@service`、HTTP 操作或 `@server("https://...")` 目标地址；补齐声明后重新检查 |
| `TYPESPEC_IMPORT_UNSUPPORTED` | TypeSpec 文档含非 `@typespec/*` 导入；TypeSpec 必须自包含，请移除非标准库导入后重新检查 |
| `UNSUPPORTED_SOURCE_FORMAT` | 不支持的源格式；使用 OpenAPI 3.x / Swagger 2.0 / Postman Collection / RAML 1.0 / TypeSpec / GraphQL SDL 文档 |
| `INVALID_DOCUMENT` | 无法解析为 JSON 或 YAML，或缺少 `info`、`paths` |
| `INPUT_TOO_LARGE`、`DOCUMENT_COMPLEXITY` | 文档过大或嵌套过深 |
| `EXTERNAL_REF`、`INVALID_REF`、`RECURSIVE_SCHEMA`、`REF_SIBLINGS_UNSUPPORTED` | `$ref` 引用外部内容、目标不存在、循环引用，或带有不支持的同级字段 |
| `TARGET_POLICY_REQUIRED`、`INVALID_ORIGIN` | `allowed_origins` 缺失或格式错误；只写协议、主机和端口，不含路径 |
| `BASE_URL_REQUIRED`、`SERVER_SELECTION_REQUIRED`、`SERVER_VARIABLE_REQUIRED` | 无法确定目标地址：文档缺少 `servers`、有多个地址未选择，或服务器变量没有默认值 |
| `TARGET_NOT_ALLOWED`、`TARGET_PATH_NOT_ALLOWED`、`INVALID_TARGET` | 接口的目标地址不在允许的源内，或地址格式不合法（如含查询参数、用户名密码） |
| `UNSUPPORTED_SECURITY`、`INVALID_SECURITY`、`CREDENTIAL_PARAMETER_COLLISION` | 安全方案不受支持或定义有误，或凭据位置与参数冲突 |
| `UNSUPPORTED_PARAMETER`、`UNSUPPORTED_PARAMETER_ENCODING`、`INVALID_PATH_PARAMETER`、`PATH_PARAMETER_MISMATCH`、`PARAMETER_NAME_COLLISION` | 参数类型、序列化方式或定义不受支持；路径参数未声明为必填或与路径不一致；参数重名 |
| `UNSUPPORTED_BODY`、`FILE_BODY_UNSUPPORTED`、`UNSUPPORTED_BODY_ENCODING` | 请求体类型不受支持，或包含文件、二进制字段 |
| `UNSUPPORTED_SCHEMA_PATTERN` | Schema 中使用了 `pattern` 或 `patternProperties`；删除这些关键字 |
| `UNSUPPORTED_METHOD`、`UNSUPPORTED_PATH` | 使用了 TRACE 方法，或路径含不支持的字符 |
| `DUPLICATE_OPERATION_ID`、`TOOL_NAME_COLLISION` | operationId 重复，或转换后的工具名冲突 |
| `INVALID_GRAPHQL_SCHEMA`、`GRAPHQL_EXECUTABLE_DEFINITION`、`GRAPHQL_SCHEMA_COMPLEXITY` | GraphQL SDL 解析或校验失败、含可执行操作或片段，或过于复杂；SDL 须自包含且只含类型定义，修正后重新检查 |
| `INVALID_GRAPHQL_ENDPOINT` | GraphQL 端点缺失，或不是含路径的完整 HTTPS URL；补齐端点后重新检查（源不在 `allowed_origins` 内时为 `TARGET_NOT_ALLOWED`） |
| `INVALID_OUTBOUND_AUTH` | GraphQL 出站认证不是 `none`/`hook`；旧版 `bearer_hook` 已移除，不再被接受 |
| `INVALID_OUTBOUND_CREDENTIAL` | `hook` 缺少 `outbound_credential`，或 `location` 不是 `header`/`query`、名称不符合 HTTP token 语法、使用了保留请求头（`Authorization` 除外）或 GraphQL 协议字段名（`query`/`operationName`/`variables`/`extensions`）；修正后重新检查 |
| `INVALID_PROJECTION_DEPTH` | GraphQL 投影深度不是整数；超出 1–3 的整数深度会被夹取到边界，不报错 |
| `INVALID_REVIEWED_PROJECTION`、`GRAPHQL_NO_USEFUL_SELECTION` | 审阅后的投影坐标（`TypeName.fieldName`）无效或未被使用，或投影后没有可用字段；在字段选择器中修正后重新检查 |
| `UNBOUNDED_LIST_OUTPUT`、`INVALID_LIST_BOUNDS`、`INVALID_PAGINATION_BOUNDS` | 无界列表输出被排除（fail-closed），或 `listBounds` / `paginationBounds` 配置有误；配置可信的列表上限或带 schema 默认值的有界分页后重新检查 |
| `GRAPHQL_TOO_MANY_TOOLS`、`GRAPHQL_MANIFEST_TOO_LARGE` | GraphQL 工具超过 256 个，或清单过大；减少根字段或投影规模后重新检查 |

无法修正的接口可以用 `x-mcp: false` 排除，见 [OpenAPI 支持范围](#openapi-支持范围)。

## 工具调用错误

工具调用失败时，MCP 结果的 `isError` 为 `true`，文本内容为错误代码：

| 错误代码 | 含义与处理 |
|---|---|
| `USER_AUTH_FAILED` | 接口需要认证，但使用的是默认 Hook，或 Hook 拒绝、抛出异常；见[配置出站认证 Hook](02-generate-and-deploy.md#步骤五按需配置出站认证-hook) |
| `INVALID_AUTH_BRANCH`、`INVALID_AUTH_MATERIAL` | Hook 返回的分支下标无效，或凭据缺少方案、格式与方案类型不符、含控制字符 |
| `UPSTREAM_HTTP_<状态码>` | 您的 API 返回了非 2xx 状态码（含重定向） |
| `DEADLINE_EXCEEDED` | 调用超过 30 秒 |
| `RESPONSE_TOO_LARGE` | API 响应超过 1 MiB |
| `UNSUPPORTED_RESPONSE`、`INVALID_UPSTREAM_JSON` | API 响应不是 JSON，或 JSON 无效 |
| `INVALID_ARGUMENT`、`INVALID_PATH_PARAMETER`、`MISSING_PATH_PARAMETER` | 工具参数无效，例如路径参数为空或含 `/`、`%` 等字符 |
| `TARGET_NOT_ALLOWED`、`TARGET_PATH_NOT_ALLOWED`、`TARGET_PATH_CHANGED` | 构造出的地址超出允许范围，请求未发出 |
| `CANCELLED` | 调用被客户端取消 |
| `UPSTREAM_FAILURE` | 网络错误等其他原因导致请求失败 |
| `GRAPHQL_COST_LIMIT` | GraphQL 本次调用的投影成本超过预算（`maxOperationCost`，默认 4096）；减少分页数量或投影字段后重试 |

!!! warning "写操作失败后不要直接重试"

    写操作（方法不是 GET、HEAD、OPTIONS）失败时，错误代码后可能附加 `: OUTCOME_UNKNOWN_DO_NOT_RETRY`，例如 `UPSTREAM_HTTP_502: OUTCOME_UNKNOWN_DO_NOT_RETRY`。出现此标记时，请求已经发往您的 API，操作可能已经生效。

    **没有此标记不代表可以安全重试。** 写操作返回任何错误、结果不明时，都先通过您 API 的查询接口或业务系统确认操作是否已生效，再决定是否重试。

    `is_write` 和这一标记只针对按 HTTP 方法判断的写操作。用 GET 等方法实现、但有副作用的接口，失败时不会带此标记，同样需要先确认结果。

    GraphQL 的 Mutation 工具是写操作，超时不会自动重试；失败或结果不明时同样先确认操作是否已生效，再决定是否重试。

连接层面的 401、403、405 等问题见[常见连接问题](03-connection.md#常见连接问题)。
