# LLM 代理

通过 Kong AI Proxy 插件转发请求到上游 LLM 服务。支持 OpenAI 兼容协议和 Anthropic 协议。

基础路径：`/llm/v1/`。所有示例中的 `<BASE_URL>` 请替换为实例连接地址。

!!! note "网关行为"
    网关会自动将 Supabase apikey 转换为上游 LLM 的认证凭据。读写超时均为 600 秒，适用于长对话场景。

### 聊天补全（OpenAI 兼容）

`POST /llm/v1/chat/completions` · 认证：`apikey`

OpenAI 兼容的聊天补全接口。支持流式响应（stream: true）。可直接使用 OpenAI SDK 对接。

```bash
curl -X POST https://<BASE_URL>/llm/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "apikey: <ANON_KEY>" \
  -d '{
    "model": "qwen-plus",
    "messages": [{"role": "user", "content": "你好"}],
    "stream": false
  }'
```

### Responses 协议（仅支持 Qwen 系列模型）

`POST /llm/v1/responses` · 认证：`apikey`

Responses 协议接口，仅支持 Qwen 系列模型（如 qwen3.7-max）。通过 input 字段直接传入用户输入。

```bash
curl -i 'https://<BASE_URL>/llm/v1/responses' \
  -H 'Authorization: Bearer <SERVICE_ROLE_KEY>' \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "qwen3.7-max",
    "input": "你好，用一句话介绍一下你自己。"
  }'
```

### Anthropic Claude 兼容接口

`POST /llm/anthropic/v1/messages` · 认证：`apikey`

Anthropic Claude 兼容接口。网关自动注入 anthropic_version 和上游认证信息。

```bash
curl -X POST https://<BASE_URL>/llm/anthropic/v1/messages \
  -H "Content-Type: application/json" \
  -H "apikey: <ANON_KEY>" \
  -d '{
    "model": "claude-sonnet-4-20250514",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "Hello"}]
  }'
```
