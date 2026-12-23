---
title: 生成与部署
---

# 生成与部署

本页介绍如何通过 HTTP API 把一份 OpenAPI 文档生成为 MCP 服务，并部署为当前实例的边缘函数。本页所有操作都需要实例管理员身份。

## 前提条件

1. 已取得 Knowledge Graph 的服务地址与访问密钥，见 [API 与 SDK](../../knowledge-graph/10-api-sdk.md#服务地址与认证)。Edge MCP 接口只接受实例管理员身份：请求头 `apikey` 携带访问密钥即可，不要同时附带用户登录令牌（`Authorization: Bearer`），否则可能按登录用户鉴权并返回 403 `ADMIN_REQUIRED`。
2. 实例已启用边缘函数，且边缘函数数量未达上限。启用方法与数量上限见[使用沙箱和边缘函数](../../agent-runtime/01-sandboxes-and-edge-functions.md#启用沙箱和边缘函数)。仅检查、生成和下载时不需要此条件。
3. 准备好 OpenAPI 3.0 或 3.1 文档（JSON 或 YAML，UTF-8 编码，不超过 2 MiB）。文档中的接口需在[支持范围](04-limits-and-errors.md#openapi-支持范围)内。
4. 以数据源作为文档来源时，还需要：
    - 数据源绑定的是 HTTP API 数据连接，连接中填写了「API 文档地址」，且连接状态为「已验证」（保存连接后，需要在「数据连接」列表中对该连接单击行尾的「测试连接」），见[新建数据连接](../../knowledge-graph/05-data-sources.md#新建数据连接)。不需要先在数据源中登记接口。
    - 数据源处于可用状态（未停用、未删除）。
5. 本地终端可以使用 `curl`；直接粘贴文档或部署自定义 Hook 时，示例还使用 `jq` 生成 JSON 请求体。

以下示例沿用 [API 与 SDK](../../knowledge-graph/10-api-sdk.md) 中的两个变量：

```bash
export BASE_URL="https://<您的服务域名>/rag/v1"
export API_KEY="<您的访问密钥>"
```

!!! danger "密钥安全"

    访问密钥具有实例管理员权限。只在受信的服务器或终端中使用，不要写入代码仓库、前端页面、日志或共享文档。

!!! note "查看 HTTP 状态码"

    本页示例中，需要核对 HTTP 状态码的请求使用 `-w '\nHTTP %{http_code}\n'`，在响应体之后单独打印一行状态码，例如 `HTTP 201`。出错时响应体为[统一的错误体](04-limits-and-errors.md#接口错误码)。

## 步骤一：准备文档来源

按文档所在位置选择一种方式。

**方式一：HTTP API 数据源。** 查询 HTTP API 数据源，记下目标数据源的 `id`：

```bash
curl -s "$BASE_URL/data-sources?connector_type=http_api" \
  -H "apikey: $API_KEY"
```

检查时，平台从数据连接的「API 文档地址」读取文档：

- 文档地址与「API 地址」同源（协议、主机和端口相同）时，平台携带数据连接中的 API Key 读取；不同源时匿名读取。
- 读取不跟随重定向，超时和响应大小上限沿用数据连接的「超时（秒）」和「响应上限（字节）」。
- 检查以当时读到的文档为准。之后文档地址的内容变化，不影响基于这次检查的生成；需要使用新内容时重新检查。

**方式二：上传文件。** 上传 JSON 或 YAML 文件，记下返回的 `id`（上传 ID）：

```bash
curl -s -w '\nHTTP %{http_code}\n' -X POST "$BASE_URL/edge-mcps/uploads" \
  -H "apikey: $API_KEY" \
  -H "Content-Type: application/yaml" \
  --data-binary @openapi.yaml
```

预期结果：最后一行为 `HTTP 201`，响应体为 `{"id": "<上传 ID>", "sha256": "...", "expires_at": "..."}`。

- `Content-Type` 建议使用 `application/json`、`application/yaml` 或 `text/yaml`；`text/plain`、`application/octet-stream` 或不声明类型也可以接受。声明为其他类型（如 `multipart/form-data`）时返回 `415`。无论声明哪种类型，文件内容都必须是 UTF-8 编码的 JSON 或 YAML 文本。
- 上传内容在 24 小时内有效，只能被检查请求引用，不能读回。

**方式三：直接粘贴。** 不需要预先操作，在下一步的检查请求中提交文档文本即可。

## 步骤二：检查文档

检查会解析文档，列出可生成的工具和发现的问题，并生成一份检查结果（有效期 24 小时）。

以数据源为来源：

```bash
curl -s -w '\nHTTP %{http_code}\n' -X POST "$BASE_URL/edge-mcps/inspections" \
  -H "apikey: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"source": {"kind": "data_source", "data_source_id": "<数据源 ID>"}}'
```

以上传文件为来源：

```bash
curl -s -w '\nHTTP %{http_code}\n' -X POST "$BASE_URL/edge-mcps/inspections" \
  -H "apikey: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"source": {"kind": "upload", "upload_id": "<上传 ID>"}, "allowed_origins": ["https://api.example.com"]}'
```

直接粘贴文档文本（示例用 `jq` 把文件内容转成 JSON 字符串）：

```bash
jq -n --rawfile doc openapi.yaml \
  '{source: {kind: "inline", content: $doc}, allowed_origins: ["https://api.example.com"]}' \
  | curl -s -w '\nHTTP %{http_code}\n' -X POST "$BASE_URL/edge-mcps/inspections" \
      -H "apikey: $API_KEY" \
      -H "Content-Type: application/json" \
      -d @-
```

| 参数 | 必填 | 说明 |
|------|------|------|
| `source` | 是 | 文档来源：`data_source`（`data_source_id`）、`upload`（`upload_id`）或 `inline`（`content`） |
| `allowed_origins` | 上传和粘贴时必填 | 工具允许访问的源列表，如 `https://api.example.com`，只写协议、主机和端口，不含路径。以数据源为来源时由「API 地址」决定，传入此参数返回 `422` |
| `server_selection` | 否 | 文档的 `servers` 有多个地址时选择其中一个，值为从 0 开始的下标：`root` 对应文档顶层，`paths` 按路径、`operations` 按 operationId 指定 |
| `server_name` | 否 | MCP 服务名，客户端连接时显示。默认取文档 `info.title` |

预期结果：最后一行为 `HTTP 201`，响应体形如：

```json
{
  "id": "<检查 ID>",
  "expires_at": "<过期时间>",
  "can_generate": true,
  "tools": [
    {
      "name": "listOrders",
      "operation_id": "listOrders",
      "method": "GET",
      "path": "/orders",
      "description": "查询订单列表",
      "target": {
        "origin": "https://api.example.com",
        "base_url": "https://api.example.com/v1",
        "path_template": "/v1/orders"
      },
      "requires_auth": true,
      "is_write": false
    }
  ],
  "diagnostics": [],
  "excluded_operations": []
}
```

| 字段 | 说明 |
|------|------|
| `can_generate` | 为 `true` 时可以生成。没有可用工具，或 `diagnostics` 中有任一错误时为 `false` |
| `tools[].name` | MCP 工具名，生成时用它选择工具。由 operationId 转换而来：字母、数字、`_`、`-` 以外的字符替换为 `_`，过长时缩短 |
| `tools[].target` | 工具实际调用的地址 |
| `tools[].requires_auth` | 接口声明了认证且不允许匿名调用。这类工具需要[出站认证 Hook](#步骤五按需配置出站认证-hook) 才能调用成功 |
| `tools[].is_write` | 仅按 HTTP 方法判断：方法不是 GET、HEAD 或 OPTIONS 时为 `true`。为 `false` 不代表该接口没有副作用，请以您 API 的实际行为为准 |
| `diagnostics` | 发现的问题，含 `code`、`pointer`（文档中的位置）和 `operation_id`。常见代码见[检查诊断](04-limits-and-errors.md#检查诊断) |
| `excluded_operations` | 被文档中的 `x-mcp: false` 排除的接口 |

`can_generate` 为 `false` 时，按 `diagnostics` 修改文档后重新检查。某些接口不需要生成工具、又无法改到支持范围内时，在文档中为该接口（或其路径）加上 `x-mcp: false`，它会出现在 `excluded_operations` 中，不再阻止生成。

需要回看检查结果时，调用 `GET $BASE_URL/edge-mcps/inspections/<检查 ID>`。超过 24 小时返回 `404`，需要重新检查。

## 步骤三：生成 MCP 服务

从检查结果中选择要开放的工具，生成 MCP 服务源码包：

```bash
curl -s -w '\nHTTP %{http_code}\n' -X POST "$BASE_URL/edge-mcps" \
  -H "apikey: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"inspection_id": "<检查 ID>", "name": "订单 API", "allowed_tools": ["listOrders"]}'
```

| 参数 | 必填 | 说明 |
|------|------|------|
| `inspection_id` | 是 | 检查 ID，`can_generate` 须为 `true` |
| `name` | 是 | 便于识别的名称，只用于平台内的记录，不是函数名，也不改变 MCP 服务名 |
| `allowed_tools` | 是 | 工具名列表，取自检查结果的 `tools[].name`，非空且不重复 |

预期结果：最后一行为 `HTTP 201`，响应体形如：

```json
{"id": "<MCP ID>", "name": "订单 API", "bundle_sha256": "<源码包摘要>", "auth_hook_required_for": ["listOrders"]}
```

`auth_hook_required_for` 列出已选工具中需要出站认证 Hook 的工具，决定下一步走哪条部署路径：

| `auth_hook_required_for` | 部署路径 |
|---|---|
| 非空（如本例的 `["listOrders"]`） | 先完成[步骤五](#步骤五按需配置出站认证-hook)准备 Secret 和 Hook，再在[步骤六](#步骤六部署到边缘函数)中带上 Hook 部署。不带 Hook 也能部署成功，但列表中的工具会返回 `USER_AUTH_FAILED` |
| 空（`[]`） | 跳过步骤五，直接在[步骤六](#步骤六部署到边缘函数)中部署 |

!!! tip "选择工具"

    只选择客户端确实需要的工具。所有能通过 OAuth 授权的用户都能看到并调用已选工具。选择写操作，以及任何未声明认证或允许匿名调用的接口之前，请确认这些用户都可以执行该操作：这类接口不会调用 Hook，不能通过 Hook 拒绝个别用户，见[按用户控制对您 API 的访问](01-overview.md#凭据对照)。

如果检查后平台的生成器版本已更新，或（以数据源为来源时）数据源、数据连接变为不可用，或数据连接的「API 地址」被修改，生成会返回 `409 INSPECTION_STALE`，需要重新检查。

生成的 MCP 记录长期保留，直到您删除。查看已生成的记录：

```bash
curl -s "$BASE_URL/edge-mcps?limit=50&offset=0" \
  -H "apikey: $API_KEY"
```

## 步骤四（可选）：下载源码包

下载生成的源码包，用于审阅、存档或在本地编写 Hook：

```bash
curl -s "$BASE_URL/edge-mcps/<MCP ID>/artifact" \
  -H "apikey: $API_KEY" \
  -o edge-mcp.zip
```

编写 Hook 时需要关注的文件：

| 文件 | 说明 |
|------|------|
| `user-auth.ts` | 出站认证 Hook 的默认实现（拒绝所有需要认证的调用），可作为编写自定义 Hook 的起点 |
| `runtime.ts` | 导出 Hook 使用的类型 `AuthRequest`、`AuthDecision` |
| `manifest.json` | 已选工具的清单，包括每个工具的安全要求与安全方案名，编写 Hook 时据此确定 `branch` 和 `credentials` 的键 |

源码包不含部署到当前实例所需的 OAuth 配置，请使用[步骤六](#步骤六部署到边缘函数)的部署接口部署，不要直接把源码包上传到 Agent Runtime 控制台。

## 步骤五（按需）：配置出站认证 Hook

<span id="配置出站认证-hook"></span>

生成结果的 `auth_hook_required_for` 非空时，需要提供出站认证 Hook，为这些工具调用您的 API 提供凭据。为空时跳过本步骤。

Hook 是一个 TypeScript 模块，导出 `resolveAuth` 函数。每次调用需要认证的工具时，MCP 服务先构造并校验目标地址，再调用 `resolveAuth`，把返回的凭据按文档中安全方案声明的位置（请求头、查询参数或 Cookie）注入请求。

`resolveAuth` 收到的请求信息：

| 字段 | 说明 |
|------|------|
| `identity` | 已通过 OAuth 校验的调用者：`user`（用户 ID）、`clientId`（OAuth 客户端 ID），以及令牌中有 `tenant` 时的 `tenant`。不含访问令牌本身 |
| `tool`、`operationId`、`method`、`url` | 工具名、operationId、HTTP 方法与已校验的完整目标地址 |
| `securityRequirements`、`securitySchemes` | 文档中该接口的安全要求（数组的每一项是一个可选分支）与安全方案 |
| `signal` | 取消信号。单次工具调用超时或被取消时触发 |

返回值为 `{ branch, credentials }`：`branch` 是选用的 `securityRequirements` 分支下标；`credentials` 为该分支中的**每个**安全方案提供凭据，键为方案名。凭据格式：

| 文档中的安全方案 | 凭据格式 |
|---|---|
| `apiKey`（header、query、cookie） | `{ type: 'apiKey', value: '<值>' }` |
| HTTP `bearer`、OAuth2 `authorizationCode` | `{ type: 'bearer', value: '<令牌>' }` |
| HTTP `basic` | `{ type: 'basic', username: '<用户名>', password: '<密码>' }` |

以下示例假设文档中接口声明 `security: [{ OrderApiKey: [] }]`：

1. 在 Agent Runtime 控制台的「Secrets」中新建一个 Secret，保存调用您 API 所需的凭据，见[管理 Secret](../../agent-runtime/01-sandboxes-and-edge-functions.md#管理secret)。Secret 名称自定，下文用 `<ORDER_API_KEY_SECRET>` 表示。
2. 在本地新建 `user-auth.ts`：

    ```typescript
    import type { AuthDecision, AuthRequest } from './runtime.ts';

    export function resolveAuth(_request: AuthRequest): Promise<AuthDecision> {
      // <ORDER_API_KEY_SECRET> 替换为您在 Secret 中保存凭据时使用的名称
      const apiKey = Deno.env.get('<ORDER_API_KEY_SECRET>');
      if (!apiKey) return Promise.reject(new Error('credential not configured'));
      return Promise.resolve({
        branch: 0,
        credentials: { OrderApiKey: { type: 'apiKey', value: apiKey } },
      });
    }
    ```

3. 在[步骤六](#步骤六部署到边缘函数)中把该文件作为 `user_auth_ts` 传入部署接口。

需要按用户区分访问时，可以在 Hook 中根据 `request.identity.user` 选择该用户的凭据，或对无权用户直接拒绝（返回被拒绝的 Promise）。这只对会调用 Hook 的接口（`auth_hook_required_for` 中的工具）有效，见[按用户控制对您 API 的访问](01-overview.md#凭据对照)。

Hook 的约束与行为：

- Hook 须为非空 UTF-8 文本，不超过 256 KiB。Hook 代码的正确性和其中使用的凭据由您负责。
- Hook 拒绝、抛出异常或返回的分支、凭据不完整时，工具调用失败且不会向您的 API 发出请求。
- 文档中未声明认证或允许匿名调用的接口不会调用 Hook。
- 部署接口和查询接口不返回 Hook 原文，只通过 `custom_hook` 表示是否使用了自定义 Hook。请自行保存 Hook 源码，以便重新部署时再次传入。

!!! warning "不要在 Hook 中写入明文凭据"

    凭据放在 Secret 等受保护的位置，由 Hook 在运行时读取；不要把密钥直接写进 Hook 源码、代码仓库或日志。修改 Secret 后需要[重新部署](#重新部署)才能读取新值。

## 步骤六：部署到边缘函数

<span id="步骤五部署到边缘函数"></span>

按步骤三确定的路径选择一种部署方式。

**需要出站认证（`auth_hook_required_for` 非空）：** 带上步骤五准备的 Hook 部署：

```bash
jq -n --rawfile hook user-auth.ts '{name: "order-mcp", user_auth_ts: $hook}' \
  | curl -s -w '\nHTTP %{http_code}\n' --max-time 90 -X POST "$BASE_URL/edge-mcps/<MCP ID>/deployment" \
      -H "apikey: $API_KEY" \
      -H "Content-Type: application/json" \
      -d @-
```

**不需要出站认证（`auth_hook_required_for` 为空）：** 使用默认 Hook 部署：

```bash
curl -s -w '\nHTTP %{http_code}\n' --max-time 90 -X POST "$BASE_URL/edge-mcps/<MCP ID>/deployment" \
  -H "apikey: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "order-mcp"}'
```

| 参数 | 必填 | 说明 |
|------|------|------|
| `name` | 否 | 边缘函数名。只在首次部署时生效；不填时默认为 `mcp-` 加 MCP ID 的前 8 位十六进制字符 |
| `user_auth_ts` | 否 | 出站认证 Hook 的 TypeScript 源码，见[步骤五](#步骤五按需配置出站认证-hook)。不填时使用默认 Hook |

函数名与名称检查：

- 函数名的格式由边缘函数平台校验，不符合时返回 `422 INVALID_NAME`。默认名 `mcp-xxxxxxxx` 的形式（小写字母、数字和连字符）可作参考。
- 首次部署前，平台检查该名称是否已被其他 Edge MCP 使用，或实例中是否已有同名边缘函数。存在同名时返回 `409 FUNCTION_NAME_EXISTS`，不会覆盖已有函数。可以先在 Agent Runtime 控制台的「Functions」列表中确认名称未被占用。
- 函数名部署后不能修改。对已部署的 MCP 传入不同的 `name` 返回 `422 NAME_IMMUTABLE`。

部署请求同步等待平台完成，最长 60 秒；请把调用方超时设置在 60 秒以上（示例中为 `--max-time 90`）。

预期结果：最后一行为 `HTTP 200`，响应体形如：

```json
{
  "slug": "order-mcp",
  "public_url": "https://<实例公网地址>/functions/v1/order-mcp",
  "source_bundle_sha256": "<源码包摘要>",
  "assembled_sha256": "<部署内容摘要>",
  "custom_hook": true,
  "deployed_at": "<部署时间>",
  "deployed_by": "<部署者>"
}
```

`slug` 为函数名，`public_url` 为 MCP 端点，`custom_hook` 表示是否使用了自定义 Hook（使用默认 Hook 部署时为 `false`）。部署返回成功表示平台已确认函数就绪（`READY`），但函数地址可能需要几秒才能访问。接下来按[连接与验证](03-connection.md)接入客户端。

<span id="部署超时后的处理"></span>

!!! warning "部署超时后的处理"

    返回 `504 DEPLOY_TIMEOUT`，或调用方、网关先超时时，部署结果未知：平台侧的部署可能仍在进行，也可能已经完成，不会因超时而取消。此时：

    1. 不要立即重试或换名重试。先用[查看部署状态](#查看部署状态)的接口查询该 MCP。超时的首次部署不会写入部署记录，`deployment` 为 `null` 只表示平台没有记录这次部署，**不能**证明函数未部署或已下线。
    2. 在 Agent Runtime 控制台的「Functions」中查找该函数名，确认函数是否存在及其状态。
    3. 确认该函数是本次请求创建的，再决定下一步。函数名可能被其他部署或其他人使用，无法确认归属时不要删除。
    4. 确认属于本次请求、且需要重新部署时，先在控制台删除该函数，再以同一名称重新部署；直接重新部署会返回 `409 FUNCTION_NAME_EXISTS`。
    5. 如果改用其他函数名部署，请继续跟踪原函数名：在控制台确认原请求的函数确实没有创建，或已经删除，避免留下仍在运行、不受 Edge MCP 记录管理的函数。

## 查看部署状态

以下为实例管理员的可选检查：

```bash
curl -s "$BASE_URL/edge-mcps/<MCP ID>" \
  -H "apikey: $API_KEY"
```

返回 MCP 的记录信息（名称、来源、已选工具 `allowed_tools`、摘要、创建者和创建时间）。通过本接口部署成功后，`deployment` 字段包含部署信息，其中 `platform_status` 为平台的实时状态：

| `platform_status` | 含义 |
|---|---|
| `READY` 等平台状态值 | 函数存在，值为平台返回的状态 |
| `NOT_FOUND` | 平台中已没有该函数，例如已在控制台删除 |
| `UNKNOWN` | 暂时无法查询平台状态，稍后重试 |

尚未成功部署时 `deployment` 为 `null`。部署超时后的情况见上文[部署超时后的处理](#部署超时后的处理)。

## 重新部署

对同一个 MCP 再次调用部署接口，会用相同的函数名覆盖原函数，可用于修改 Hook 或让修改后的 Secret 生效。

!!! warning "重新部署不会沿用上次的 Hook"

    重新部署时如果不传 `user_auth_ts`，函数会恢复为默认 Hook，需要认证的工具将返回 `USER_AUTH_FAILED`。使用自定义 Hook 时，每次部署都要传入。

重新部署只能更新 Hook，不能更换工具。需要增减工具或更新 API 文档时，重新检查并生成一个新的 MCP，以新的函数名部署；确认新函数可用后，再下线旧函数。在 Agent Runtime 控制台中修改该函数的代码会在下次部署时被覆盖；部署时已关闭该函数的 JWT 验证（「VERIFY JWT」开关），由 MCP 服务自行校验 OAuth 令牌，不要在控制台更改该设置。

## 删除与下线

本功能不会删除边缘函数。下线一个已部署的 MCP：

1. 在 Agent Runtime 控制台的「Functions」中删除该函数，见[管理边缘函数](../../agent-runtime/01-sandboxes-and-edge-functions.md#管理边缘函数)；也可以使用 [`rds-atk edge delete`](../toolkit/09-edge-functions.md)。
2. 删除 MCP 记录：

    ```bash
    curl -s -w 'HTTP %{http_code}\n' -X DELETE "$BASE_URL/edge-mcps/<MCP ID>" \
      -H "apikey: $API_KEY"
    ```

    预期结果：只输出 `HTTP 204`，没有响应体。函数仍存在时输出错误体和 `HTTP 409`（错误码 `DEPLOYMENT_ACTIVE`），请先完成第 1 步；无法确认函数状态时输出 `HTTP 503`，稍后重试。

没有部署记录的 MCP 可以直接删除记录。部署超时后没有记录、但函数可能已创建的情况，先按[部署超时后的处理](#部署超时后的处理)确认并清理函数。删除记录后，源码包无法再下载。
