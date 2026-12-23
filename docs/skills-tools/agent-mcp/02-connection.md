---
title: 连接与验证
---

# 连接与验证

## 前提条件

1. 已有 RDS AI 实例，并从控制台获取**实例网关根地址**（不带路径，形如 `https://<instance-gateway>`）与 **service key**。获取方式见 [ATK 凭证与身份](../toolkit/03-credentials.md)。
2. 实例具有 `rds-agent-mcp` 边缘函数；可按下方[验证步骤](#验证连通性)确认连通性。
3. 客户端支持 MCP Streamable HTTP；也可先用 curl 完成验证。

!!! warning "service key 是特权凭证"

    service key 可绕过 RLS 并执行治理写操作。只放在受信的桌面/服务器端客户端，不要放入浏览器、前端代码、公开仓库或委托给最终用户的 Agent。

## 端点与协议

端点为实例网关下的固定路径：

```text
POST https://<instance-gateway>/functions/v1/rds-agent-mcp
```

| 项 | 说明 |
|---|---|
| 传输 | MCP Streamable HTTP，单端点；不使用旧式 `/sse` + `/messages` 两端点传输 |
| 协议版本 | `2025-06-18` |
| 鉴权 | 请求头 `apikey` 携带 service key |
| 请求头 | `Content-Type: application/json`；`Accept: application/json, text/event-stream`（两者都需包含） |
| 响应 | JSON 或 SSE（`text/event-stream`，JSON 位于 `data:` 行） |
| 会话 | 无状态：不创建 `Mcp-Session-Id`，每请求重验身份；`GET`/`DELETE` 返回 405 |
| 能力 | 仅 `tools`；不提供 resources/prompts/sampling |

## 客户端配置

以下按客户端给出配置入口与示例。所有示例中：`<instance-gateway>` 替换为实例网关根地址，`<your-service-key>` 替换为控制台取得的 service key。凭证放在客户端的受保护配置中，**不要提交到仓库或共享文件**；支持环境变量引用的客户端可用引用代替明文。

### 千问办公

入口：**扩展 → 连接器**，右上角 **+ 添加 → 粘贴 JSON 配置**，导入后在「自定义」区域启用该服务。

```json
{
  "mcpServers": {
    "rds-agent-mcp": {
      "type": "streamable-http",
      "url": "https://<instance-gateway>/functions/v1/rds-agent-mcp",
      "headers": {
        "apikey": "<your-service-key>"
      }
    }
  }
}
```

### Qoder

Qoder 桌面端的 MCP 配置保存在 `~/.qoder/mcp.json`（`mcpServers` JSON）。在桌面端 MCP 设置中编辑，或直接合并以下条目：

```json
{
  "mcpServers": {
    "rds-agent-mcp": {
      "type": "http",
      "url": "https://<instance-gateway>/functions/v1/rds-agent-mcp",
      "headers": {
        "apikey": "<your-service-key>"
      }
    }
  }
}
```

### Codex

Codex 桌面端与 CLI 共用配置文件 `~/.codex/config.toml`（TOML 格式，在桌面端设置中编辑；[官方文档](https://developers.openai.com/codex/mcp)）：

```toml
[mcp_servers.rds_agent_mcp]
url = "https://<instance-gateway>/functions/v1/rds-agent-mcp"

[mcp_servers.rds_agent_mcp.http_headers]
apikey = "<your-service-key>"
```

!!! note

    Codex 的 MCP 配置为 **TOML，不是 JSON**（与其他客户端不同）。也可用 `env_http_headers` 把请求头值指向环境变量（如 `apikey = "RDS_AI_SERVICE_KEY"`），避免把密钥明文写入配置文件。

### Antigravity

入口：**MCP Servers → Add custom remote server**（可点 **+ Add extra header** 添加请求头）；或点 **Copy Config File Path** 打开 `~/.gemini/config/mcp_config.json` 直接编辑（[官方文档](https://antigravity.google/docs/mcp)）。

```json
{
  "mcpServers": {
    "rds-agent-mcp": {
      "serverUrl": "https://<instance-gateway>/functions/v1/rds-agent-mcp",
      "headers": {
        "apikey": "<your-service-key>"
      }
    }
  }
}
```

### VS Code

入口：命令面板（`⇧ ⌘ P`）→ **MCP: Open User Configuration**（或 **Chat: Open Customizations → MCP Servers**）。当前版本推荐便携格式（用户级 `~/.copilot/mcp-config.json` 或工作区根 `.mcp.json`，[配置参考](https://code.visualstudio.com/docs/agents/reference/mcp-configuration)）：

```json
{
  "mcpServers": {
    "rds-agent-mcp": {
      "type": "http",
      "url": "https://<instance-gateway>/functions/v1/rds-agent-mcp",
      "headers": {
        "apikey": "<your-service-key>"
      }
    }
  }
}
```

!!! note

    旧版 VS Code 使用 `.vscode/mcp.json`，顶层键为 `servers`（字段相同）。共享文件中不要写入明文凭证，可在请求头值中用 `${ENV_NAME}` 引用环境变量。

### Cherry Studio

入口：**设置 → MCP → MCP 服务器 → 添加**（或**从 JSON 导入**）；类型选**可流式传输的 HTTP**（`streamableHttp`），填写 URL 与请求头（[官方文档](https://docs.cherry-ai.com/advanced-basic/mcp)）。

```json
{
  "mcpServers": {
    "rds-agent-mcp": {
      "type": "streamableHttp",
      "url": "https://<instance-gateway>/functions/v1/rds-agent-mcp",
      "headers": {
        "apikey": "<your-service-key>"
      }
    }
  }
}
```

### 其他客户端

任何支持 MCP Streamable HTTP 的客户端均可接入：填入端点 URL，并在请求头中添加 `apikey: <your-service-key>`；`Accept` 需同时包含 `application/json` 与 `text/event-stream`。通用 JSON 示例（字段名以客户端文档为准，如 `type`/`transport`、`url`/`baseUrl`）：

```json
{
  "mcpServers": {
    "rds-agent-mcp": {
      "type": "streamable-http",
      "url": "https://<instance-gateway>/functions/v1/rds-agent-mcp",
      "headers": {
        "apikey": "<your-service-key>"
      }
    }
  }
}
```

## 验证连通性

以下步骤用 curl 完成 MCP 握手与第一次工具调用。

1. 初始化（initialize）：

    ```bash
    curl -sS -X POST "https://<instance-gateway>/functions/v1/rds-agent-mcp" \
      -H "Content-Type: application/json" \
      -H "Accept: application/json, text/event-stream" \
      -H "apikey: <your-service-key>" \
      -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl-check","version":"1.0"}}}'
    ```

    预期结果：返回包含 `protocolVersion`、`capabilities`、`serverInfo` 的 JSON-RPC result。若响应为 SSE，JSON 位于 `data:` 行。

2. 发送 initialized 通知（URL 与请求头同步骤 1，请求体如下；该通知无 JSON-RPC 响应）：

    ```json
    {"jsonrpc":"2.0","method":"notifications/initialized"}
    ```

3. 列出工具（URL 与请求头同步骤 1，请求体如下）：

    ```json
    {"jsonrpc":"2.0","id":2,"method":"tools/list"}
    ```

    预期结果：返回当前工具目录（名称、描述、`inputSchema`）。

4. 调用连通性测试工具（URL 与请求头同步骤 1，请求体如下）：

    ```json
    {"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"platform_hello","arguments":{}}}
    ```

    预期结果：`structuredContent` 为 `{"ok":true,"data":{"message":"hello"},"meta":{...}}`。

5. 确认身份（`platform_whoami`，URL 与请求头同步骤 1，请求体如下）：

    ```json
    {"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"platform_whoami","arguments":{}}}
    ```

    预期结果：`structuredContent` 形如

    ```json
    {"ok":true,"data":{"kind":"developer","instance_id":"<instance-id>","subject":"<subject>"},"meta":{"request_id":"...","catalog_version":"..."}}
    ```

    `kind` 为 `developer` 表示当前是 service key 开发者身份；`instance_id`/`subject` 为实例与主体标识，不返回密钥或原始 claims。

6. 确认目录（`platform_capabilities`，URL 与请求头同步骤 1，请求体如下）：

    ```json
    {"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"platform_capabilities","arguments":{}}}
    ```

    预期结果：`structuredContent` 形如（`tool_count` 为示例值）

    ```json
    {
      "ok": true,
      "data": {
        "catalog_version": "<catalog-version>",
        "tool_count": 79,
        "groups": [
          {"name": "platform", "tools": ["platform_capabilities", "platform_hello", "platform_whoami"]},
          {"name": "kg", "tools": ["kg_datasets_list", "..."]},
          {"name": "agent", "tools": ["agent_list", "..."]},
          {"name": "supabase", "tools": ["supabase_sql_execute", "..."]}
        ]
      },
      "meta": {"request_id": "...", "catalog_version": "..."}
    }
    ```

    `catalog_version` 为目录版本，`tool_count` 为当前工具数量，`groups` 列出四个分组及各组工具名；返回还包含目录状态与后端契约版本等信息。

## 常见连接问题

| 现象 | 原因与处理 |
|---|---|
| 401 | 凭据缺失或无效；检查 `apikey` 请求头与 service key 取值 |
| 404 | 端点路径错误，或实例未提供该服务；核对网关地址与固定路径 |
| 405 | 使用了 `GET`/`DELETE`；本服务只接受 `POST` |
| 响应是 SSE 而非纯 JSON | 正常现象；读取 `data:` 行中的 JSON |

## 下一步

- 了解工具与约束：[工具参考](03-tools.md)
- 理解结果与错误：[调用约定](04-conventions.md)
