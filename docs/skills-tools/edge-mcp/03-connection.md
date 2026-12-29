---
title: 连接与验证
---

# 连接与验证

本页以默认的「OAuth 2.1 授权」版本为例。「免认证访问」版本的连接方式见[免认证访问](#免认证访问)。

## 前提条件

以下前提条件针对「OAuth 2.1 授权」版本；「免认证访问」版本只需完成第 1 项。

1. 已按[生成与部署](02-generate-and-deploy.md)完成部署，并记下部署返回的 `public_url`。
2. 已在当前实例上开启 RDS Supabase Auth 的 OAuth 2.1 Server（supabase 模块的 Auth 设置中手动开启），见下文[开启 OAuth 2.1 Server](#开启-oauth-21-server)。
3. 使用 MCP 服务的用户在当前实例的 Auth 中有账号。
4. 客户端支持 MCP Streamable HTTP 与 MCP 的 OAuth 授权流程（通过受保护资源元数据发现授权服务器）。

### 开启 OAuth 2.1 Server

Edge MCP 使用当前实例的 RDS Supabase Auth 作为 OAuth 授权服务器：MCP 客户端从 Auth 取得 OAuth 访问令牌，再用该令牌连接 MCP 服务。RDS Supabase Auth 支持作为 OAuth 2.1 Server 签发令牌，但**该功能默认关闭，需要您在实例上手动开启**（Supabase 模块 → Auth 设置）。未开启时，「OAuth 2.1 授权」版本的客户端无法完成授权，也就无法连接 Edge MCP；「免认证访问」版本不受影响。

开启前请注意：

- 用户通过 GitHub、支付宝等第三方账号登录实例 Auth（见[认证（Authentication）](../../supabase/03-authentication.md)）是另一项能力。这类登录让 Auth 作为 OAuth 客户端接入第三方平台，不等于开启了 OAuth 2.1 Server。
- MCP 客户端需要在 Auth 中有对应的 OAuth 客户端，用户需要在授权时登录实例 Auth 并同意授权。请按您实例 OAuth 2.1 Server 的配置，为要接入的 MCP 客户端准备好客户端注册和授权同意流程。

开启后，Auth 签发的 OAuth 访问令牌满足 MCP 服务的校验要求：

| 校验项 | 要求 |
|---|---|
| 签名 | `ES256` 或 `RS256` 非对称签名，令牌头部包含公钥标识 `kid`；MCP 服务从 Auth 公开的公钥集（JWKS）取公钥校验。使用共享密钥签名（如 `HS256`）的令牌会被拒绝 |
| 签发方（`iss`） | `https://<实例公网地址>/auth/v1` |
| 有效期 | `exp` 未过期；包含 `nbf` 时已生效 |
| 调用者标识 | 包含用户 ID（`sub`）和 OAuth 客户端 ID（`client_id`），二者均不为空 |

用账号密码直接登录得到的普通会话令牌使用共享密钥签名，也不含 OAuth 客户端 ID，不能用于连接 Edge MCP，会被拒绝（返回 401 或 403）。

### 令牌受众（`aud`）

MCP 服务**不校验令牌的受众（`aud`）**。RDS Supabase Auth 签发的 OAuth 访问令牌的 `aud` 均为 `authenticated`，不区分令牌是为哪个 OAuth 客户端或应用签发的。因此：

- 只要令牌由当前实例 Auth 签发、满足上表的校验项，就能调用该 MCP 服务，包括为同一实例上其他 OAuth 应用签发的令牌。
- MCP 服务不能用 `aud` 限制只有某个客户端可以连接。令牌中的 `client_id` 会传给出站认证 Hook（`identity.clientId`），需要按客户端区分时，请在 Hook 或您的 API 中按 `client_id` 判断，见[配置出站认证 Hook](02-generate-and-deploy.md#步骤五按需配置出站认证-hook)。
- 请控制实例 Auth 中可登录的用户范围，以及可以获得授权的 OAuth 客户端。

## 端点与协议

| 项 | 说明 |
|---|---|
| 端点 | 部署返回的 `public_url`，形如 `https://<实例公网地址>/functions/v1/<函数名>` |
| 传输 | MCP Streamable HTTP，单端点，MCP 请求只接受 `POST`；除元数据地址的 `GET` 和跨域预检 `OPTIONS` 外，其他方法返回 405 |
| 请求头 | `Content-Type: application/json`；`Accept: application/json, text/event-stream`（两者都需包含） |
| 鉴权 | 「OAuth 2.1 授权」版本：请求头 `Authorization: Bearer <OAuth 访问令牌>`；不接受实例的 API 密钥（如 anon key）或 Knowledge Graph 访问密钥。「免认证访问」版本：不需要鉴权请求头 |
| 授权发现 | 「OAuth 2.1 授权」版本：未授权请求返回 401，响应头 `WWW-Authenticate` 中的 `resource_metadata` 指向 `<端点>/.well-known/oauth-protected-resource`；该地址返回授权服务器 `https://<实例公网地址>/auth/v1`。「免认证访问」版本没有授权挑战与该元数据地址 |
| 响应 | JSON 或 SSE（`text/event-stream`，JSON 位于 `data:` 行） |
| 能力 | 仅 `tools`；工具列表固定为生成时选中的工具 |

访问令牌须满足的条件见[开启 OAuth 2.1 Server](#开启-oauth-21-server)。

## 客户端配置

以下针对「OAuth 2.1 授权」版本；「免认证访问」版本的客户端配置见[免认证访问](#免认证访问)。

在客户端中添加一个远程 MCP 服务器：传输类型选 Streamable HTTP，URL 填 `public_url`，**不需要配置请求头**。首次连接时，按客户端提示登录实例 Auth 账号并同意授权，之后由客户端管理访问令牌。

通用 JSON 示例（字段名以客户端文档为准，如 `type`/`transport`、`url`/`serverUrl`）：

```json
{
  "mcpServers": {
    "order-mcp": {
      "type": "streamable-http",
      "url": "https://<实例公网地址>/functions/v1/order-mcp"
    }
  }
}
```

各客户端的配置入口可参考 RDS Agent MCP 的[客户端配置](../agent-mcp/02-connection.md#客户端配置)，但不要照搬其中的 `apikey` 请求头：「OAuth 2.1 授权」版本的 Edge MCP 使用 OAuth 授权，「免认证访问」版本无需任何授权。

!!! warning "已选工具对所有授权用户开放"

    能通过实例 Auth 完成授权的用户都能看到并调用全部已选工具，包括写操作。请控制实例 Auth 中可登录的用户范围。

    需要按用户区分对您 API 的访问时，相关接口必须在文档中声明必需认证，由您的 API 核验 Hook 提供的凭据，或由 Hook 根据调用者身份拒绝无权用户。未声明认证或允许匿名的接口不会调用 Hook，对所有授权用户开放；不应对所有授权用户开放的接口不要选为工具。详见[按用户控制对您 API 的访问](01-overview.md#凭据对照)。

## 免认证访问

入站认证版本为「免认证访问」（`inbound_auth="none"`）时，MCP 服务不做入站用户认证，不依赖 supabase 模块与 OAuth 2.1 Server：

- **客户端配置**：只填 URL（`public_url`），传输类型选 Streamable HTTP，**不需要配置请求头，无需登录或授权**。JSON 示例与上文[客户端配置](#客户端配置)相同。
- 端点不返回 401 授权挑战，也不提供 `/.well-known/oauth-protected-resource` 元数据地址；不带 `Authorization` 请求头即可直接发送 MCP 请求。
- 出站认证 Hook 的行为与「OAuth 2.1 授权」版本相同，但请求中没有调用者身份（`identity` 不存在），无法在 Hook 中按用户区分访问。

!!! danger "无用户身份，任何可达者都能调用"

    「免认证访问」没有入站用户认证：任何能访问该端点的人都能调用全部已选工具，**包括写操作**，服务无法区分或拒绝个别调用者。选择该版本时务必：

    - 通过网关、IP 白名单等方式限制端点的可达范围，只向受信客户端开放；
    - 为您的 API 提供最小权限的出站凭据，缩小端点被滥用时的影响；
    - 不选择不应向所有可达者开放的接口作为工具。

验证连通性可参考下文[验证连通性](#验证连通性)，但跳过 OAuth 相关步骤：不带 `Authorization` 请求头直接发送 `tools/list` 请求，正常返回即表示服务可用；客户端连接时无需授权。

## 验证连通性

以下步骤针对「OAuth 2.1 授权」版本；「免认证访问」版本跳过第 2、3 步（没有 401 挑战与元数据地址），第 4 步无需授权，其余相同。

以下步骤中，`<public_url>` 替换为部署返回的端点。

1. （可选）确认部署状态。该请求使用[生成与部署](02-generate-and-deploy.md#前提条件)中的管理接口变量 `BASE_URL` 与 `COOKIE`，需要已登录的控制台会话；不需要时可跳过此步：

    ```bash
    curl -s -b "$COOKIE" "$BASE_URL/edge-mcps/<MCP ID>"
    ```

    预期结果：`deployment.platform_status` 为 `READY`。

2. 发送一个未授权的 MCP 请求：

    ```bash
    curl -si -X POST "<public_url>" \
      -H "Content-Type: application/json" \
      -H "Accept: application/json, text/event-stream" \
      -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
    ```

    预期结果：返回 401，响应头包含 `WWW-Authenticate: Bearer resource_metadata="<public_url>/.well-known/oauth-protected-resource"`。看到 `resource_metadata` 说明请求已到达 MCP 服务；没有该响应头时，请求可能没有到达函数，刚部署时等待几秒后重试。

3. 读取受保护资源元数据：

    ```bash
    curl -s "<public_url>/.well-known/oauth-protected-resource"
    ```

    预期结果：

    ```json
    {"resource": "<public_url>", "authorization_servers": ["https://<实例公网地址>/auth/v1"], "bearer_methods_supported": ["header"]}
    ```

4. 在客户端中连接并完成授权，查看工具列表。

    预期结果：工具与生成时的 `allowed_tools` 一致。

5. 调用一个您确认没有副作用、且成功时返回 JSON 的工具。`is_write` 为 `false` 只表示 HTTP 方法是 GET、HEAD 或 OPTIONS，不能保证接口没有副作用，请以您 API 的实际行为为准。

    预期结果：

    - 成功且 API 返回 JSON 时，JSON 出现在结果的 `content` 文本中；响应为 JSON 对象时，同时出现在 `structuredContent` 中。
    - 成功但 API 没有返回内容时（如 `204`，或 HEAD、OPTIONS 请求），结果文本为 `(no content)`，没有 `structuredContent`。
    - 结果的 `isError` 为 `true` 时，文本为错误代码，对照[工具调用错误](04-limits-and-errors.md#工具调用错误)处理。

如果您已通过 OAuth 授权流程取得访问令牌，也可以用 curl 列出工具：

```bash
curl -s -X POST "<public_url>" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -H "Authorization: Bearer <OAuth 访问令牌>" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
```

## 常见连接问题

下表中的 401、403、503 `IDENTITY_UNAVAILABLE` 仅出现在「OAuth 2.1 授权」版本；「免认证访问」版本没有入站鉴权，不会出现这些错误。

| 现象 | 原因与处理 |
|---|---|
| 401，响应头含 `resource_metadata` | 未携带访问令牌，或令牌无效、过期、不是当前实例 Auth 签发、签名算法或公钥不符合[开启 OAuth 2.1 Server](#开启-oauth-21-server) 中的要求；在客户端中重新授权，仍失败时请实例管理员确认已开启 OAuth 2.1 Server |
| 401，响应头不含 `resource_metadata` | 请求未到达 MCP 服务：核对端点中的函数名；刚部署时稍后重试；请实例管理员查看 `platform_status` 是否为 `NOT_FOUND` |
| 403 `FORBIDDEN` | 令牌缺少用户 ID 或 OAuth 客户端 ID，例如使用了账号密码登录的会话令牌；改用 OAuth 授权流程取得的令牌 |
| 503 `IDENTITY_UNAVAILABLE` | MCP 服务暂时无法从实例 Auth 获取签名公钥；稍后重试 |
| 405 | 使用了 `GET`、`DELETE` 等方法；MCP 请求只接受 `POST` |
| 406 | `Accept` 未同时包含 `application/json` 与 `text/event-stream` |
| 工具列表缺少某个工具 | 工具集在生成时固定；重新检查并生成包含该工具的 MCP |
| 工具返回 `USER_AUTH_FAILED` | 该接口需要认证，但部署时未提供 Hook，或 Hook 拒绝了调用；见[配置出站认证 Hook](02-generate-and-deploy.md#步骤五按需配置出站认证-hook) |

## 下一步

- 支持范围、时限与错误码：[限制与错误](04-limits-and-errors.md)
- 更新 Hook、重新部署或下线：[生成与部署](02-generate-and-deploy.md#重新部署)
