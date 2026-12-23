---
title: 限制与错误
---

# 限制与错误

## OpenAPI 支持范围

| 项 | 支持 | 不支持 |
|---|---|---|
| 文档版本 | OpenAPI 3.0.x、3.1.x | Swagger 2.0 及其他格式 |
| 文档格式 | JSON、YAML，UTF-8 编码 | YAML 别名（`*名称` 引用）、重复的键 |
| 引用 | 文档内部引用（`$ref: '#/...'`） | 引用外部文件或 URL；循环引用；`$ref` 旁带有 `description`、`summary` 以外的字段 |
| HTTP 方法 | GET、POST、PUT、PATCH、DELETE、HEAD、OPTIONS | TRACE |
| 参数 | path、query、header、cookie 参数；类型为字符串、数字、整数或布尔值，query 参数还可以是这些类型的数组；默认序列化方式 | 对象类型参数；用 `content` 定义的参数；非默认的 `style`；把 `Authorization`、`Cookie`、`Content-Type`、`Accept` 等保留请求头定义为参数；不同位置的参数同名 |
| 请求体 | `application/json`；`application/x-www-form-urlencoded`（对象，属性为标量或标量数组） | multipart、文件上传、`format: binary` 或 `byte` 字段、`encoding` 定义 |
| 安全方案 | apiKey（header、query、cookie）、HTTP bearer、HTTP basic、OAuth2 authorizationCode | 其他 OAuth2 流程、OpenID Connect 等。接口有多个安全分支时，至少一个分支受支持即可 |
| Schema 关键字 | — | `pattern`、`patternProperties` |
| 目标地址 | `servers` 中的绝对 http(s) 地址；有多个地址时用 `server_selection` 选择 | 没有默认值的服务器变量；上传或粘贴时，文档顶层 `servers` 为相对地址 |
| 响应 | JSON（`application/json` 或 `*+json`）；无内容响应（204、205，以及 HEAD、OPTIONS 请求），工具结果文本为 `(no content)` | 其他内容类型、流式响应 |
| operationId | 每个接口唯一；未填写时按方法和路径自动生成 | 重复的 operationId |

不需要生成工具的接口，在文档中为接口、路径或整个文档加上 `x-mcp: false` 即可排除；在文档级排除时，可在单个接口上用 `x-mcp: true` 重新纳入。

## 大小与时限

| 项 | 限制 |
|---|---|
| OpenAPI 文档 | UTF-8 文本，不超过 2 MiB，不含 NUL 字符 |
| 从「API 文档地址」读取文档 | 超时与响应大小上限沿用数据连接的「超时（秒）」与「响应上限（字节）」；不跟随重定向 |
| 上传内容、检查结果 | 有效期 24 小时，过期后返回 404 |
| 生成的 MCP 记录与源码包 | 长期保留，直到删除 |
| 单次检查或生成 | 30 秒，超时返回 `GENERATOR_TIMEOUT` |
| 部署 | 同步等待，最长 60 秒，超时返回 `DEPLOY_TIMEOUT` |
| 出站认证 Hook | 非空 UTF-8 文本，不超过 256 KiB |
| 边缘函数数量 | 受实例边缘函数上限约束，见[部署边缘函数](../../agent-runtime/01-sandboxes-and-edge-functions.md#部署边缘函数) |
| 单次工具调用 | 30 秒（含 Hook 执行与 API 请求），超时返回 `DEADLINE_EXCEEDED` |
| API 响应 | 不超过 1 MiB；不跟随重定向 |

## 接口错误码

Edge MCP 接口出错时返回 HTTP 状态码和统一的错误体，包含错误码 `code` 和英文说明 `message`：

```json
{"detail": {"code": "INSPECTION_STALE", "message": "Source or generator has changed; inspect the document again"}}
```

| 状态码 | 错误码 | 含义与处理 |
|---|---|---|
| 401 | `ACCESS_DENIED` | 缺少访问密钥或密钥无效 |
| 403 | `ADMIN_REQUIRED`、`ACCESS_DENIED` | 不是实例管理员身份；只用 `apikey` 请求头携带访问密钥，不附带用户登录令牌 |
| 404 | `NOT_FOUND` | 上传内容、检查结果或 MCP 不存在；上传内容和检查结果超过 24 小时也会返回此错误 |
| 409 | `INSPECTION_STALE` | 检查后生成器版本或数据源配置已变化；重新检查 |
| 409 | `FUNCTION_NAME_EXISTS` | 函数名已被其他 Edge MCP 或实例中的已有函数占用；换一个函数名 |
| 409 | `DEPLOY_IN_PROGRESS` | 该函数正在执行其他操作；稍后重试 |
| 409 | `FUNCTION_LIMIT_EXCEEDED` | 实例边缘函数数量已达上限；删除不用的函数后重试 |
| 409 | `DEPLOYMENT_ACTIVE` | 删除 MCP 记录时函数仍存在；先在 Agent Runtime 控制台删除该函数 |
| 413 | `DOCUMENT_TOO_LARGE` | 文档或请求体超过大小限制 |
| 413 | `HOOK_TOO_LARGE` | Hook 超过 256 KiB |
| 415 | `UNSUPPORTED_MEDIA_TYPE` | 上传时声明了不支持的 `Content-Type`（如 `multipart/form-data`）。建议使用 `application/json`、`application/yaml` 或 `text/yaml`；可接受的类型见[上传文件](02-generate-and-deploy.md#步骤一准备文档来源) |
| 422 | `INVALID_REQUEST` | 请求字段错误，例如缺少必填字段或包含未知字段 |
| 422 | `INVALID_DOCUMENT` | 文档不是 UTF-8 文本，或含 NUL 字符 |
| 422 | `INVALID_TARGET_POLICY` | 上传或粘贴时未提供 `allowed_origins`；以数据源为来源时传入了 `allowed_origins`；「API 地址」含查询参数或片段 |
| 422 | `SOURCE_DOC_REQUIRED` | 数据连接未填写「API 文档地址」 |
| 422 | `SOURCE_DOC_UNAVAILABLE` | 数据源不可用、不是 HTTP API 类型、连接未验证，或读取文档失败 |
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

检查结果的 `diagnostics` 列出文档中的问题。`pointer` 指出问题在文档中的位置（如 `/paths/~1orders/get`，`~1` 表示 `/`）。常见代码：

| 代码 | 含义与处理 |
|---|---|
| `UNSUPPORTED_VERSION` | 不是 OpenAPI 3.0 或 3.1 文档；转换为 OpenAPI 3.x |
| `INVALID_DOCUMENT` | 无法解析为 JSON 或 YAML，或缺少 `info`、`paths` |
| `INPUT_TOO_LARGE`、`DOCUMENT_COMPLEXITY` | 文档过大或嵌套过深 |
| `EXTERNAL_REF`、`INVALID_REF`、`RECURSIVE_SCHEMA`、`REF_SIBLINGS_UNSUPPORTED` | `$ref` 引用外部内容、目标不存在、循环引用，或带有不支持的同级字段 |
| `TARGET_POLICY_REQUIRED`、`INVALID_ORIGIN` | `allowed_origins` 缺失或格式错误；只写协议、主机和端口，不含路径 |
| `BASE_URL_REQUIRED`、`SERVER_SELECTION_REQUIRED`、`SERVER_VARIABLE_REQUIRED` | 无法确定目标地址：文档缺少 `servers`、有多个地址未选择，或服务器变量没有默认值 |
| `TARGET_NOT_ALLOWED`、`TARGET_PATH_NOT_ALLOWED`、`INVALID_TARGET` | 接口的目标地址不在允许的源内、不在「API 地址」的路径之下，或地址格式不合法（如含查询参数、用户名密码） |
| `UNSUPPORTED_SECURITY`、`INVALID_SECURITY`、`CREDENTIAL_PARAMETER_COLLISION` | 安全方案不受支持或定义有误，或凭据位置与参数冲突 |
| `UNSUPPORTED_PARAMETER`、`UNSUPPORTED_PARAMETER_ENCODING`、`INVALID_PATH_PARAMETER`、`PATH_PARAMETER_MISMATCH`、`PARAMETER_NAME_COLLISION` | 参数类型、序列化方式或定义不受支持；路径参数未声明为必填或与路径不一致；参数重名 |
| `UNSUPPORTED_BODY`、`FILE_BODY_UNSUPPORTED`、`UNSUPPORTED_BODY_ENCODING` | 请求体类型不受支持，或包含文件、二进制字段 |
| `UNSUPPORTED_SCHEMA_PATTERN` | Schema 中使用了 `pattern` 或 `patternProperties`；删除这些关键字 |
| `UNSUPPORTED_METHOD`、`UNSUPPORTED_PATH` | 使用了 TRACE 方法，或路径含不支持的字符 |
| `DUPLICATE_OPERATION_ID`、`TOOL_NAME_COLLISION` | operationId 重复，或转换后的工具名冲突 |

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

!!! warning "写操作失败后不要直接重试"

    写操作（方法不是 GET、HEAD、OPTIONS）失败时，错误代码后可能附加 `: OUTCOME_UNKNOWN_DO_NOT_RETRY`，例如 `UPSTREAM_HTTP_502: OUTCOME_UNKNOWN_DO_NOT_RETRY`。出现此标记时，请求已经发往您的 API，操作可能已经生效。

    **没有此标记不代表可以安全重试。** 写操作返回任何错误、结果不明时，都先通过您 API 的查询接口或业务系统确认操作是否已生效，再决定是否重试。

    `is_write` 和这一标记只针对按 HTTP 方法判断的写操作。用 GET 等方法实现、但有副作用的接口，失败时不会带此标记，同样需要先确认结果。

连接层面的 401、403、405 等问题见[常见连接问题](03-connection.md#常见连接问题)。
