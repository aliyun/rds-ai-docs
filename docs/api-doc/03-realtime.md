# 实时订阅 Realtime

基于 Phoenix Channels 的 WebSocket 实时订阅服务。

基础路径：`/realtime/v1/`。所有示例中的 `<BASE_URL>` 请替换为实例连接地址。

!!! note "协议说明"
    WebSocket 使用 Phoenix Channels 协议：连接后需定期发送 `heartbeat` 保活；`phx_join` 订阅频道，`phx_reply` 接收确认。私有频道需在 payload 中设置 `"private": true` 并提供 `access_token`，Realtime 服务会据此评估 RLS 策略，仅推送该用户有权查看的数据变更。表需先加入 `supabase_realtime` publication 并设置 `REPLICA IDENTITY FULL` 才能接收变更事件。

### WebSocket 实时订阅

`WS /realtime/v1/websocket?apikey={ANON_KEY}&vsn=1.0.0` · 认证：`apikey`

通过 WebSocket 建立实时订阅连接。使用 Phoenix Channels 协议（vsn=1.0.0）。支持数据库变更监听（INSERT/UPDATE/DELETE）、Presence（在线状态）和 Broadcast（广播消息）。

```text
# WebSocket 连接 URL 格式
wss://<BASE_URL>/realtime/v1/websocket?apikey=<ANON_KEY>&vsn=1.0.0

# 连接建立后发送心跳
{"topic": "phoenix", "event": "heartbeat", "payload": {}, "ref": "1"}

# 订阅公开频道的 Postgres Changes
{"topic": "realtime:public:messages", "event": "phx_join",
 "payload": {"config": {"postgres_changes": [
   {"event": "*", "schema": "public", "table": "messages"}
 ]}}, "ref": "2"}

# 订阅私有频道（需要 access_token 进行 RLS 校验）
{"topic": "realtime:public:private_table", "event": "phx_join",
 "payload": {"config": {"postgres_changes": [
   {"event": "*", "schema": "public", "table": "private_table"}
 ], "private": true}, "access_token": "<USER_JWT>"},
 "ref": "3", "join_ref": "3"}
```

### 服务端广播消息

`POST /realtime/v1/api/channels/{channel}/broadcast` · 认证：`ADMIN`

Realtime REST API，用于服务端向频道广播消息。需要 service_role key。

```bash
curl -X POST https://<BASE_URL>/realtime/v1/api/channels/my-channel/broadcast \
  -H "Content-Type: application/json" \
  -H "apikey: <SERVICE_ROLE_KEY>" \
  -H "Authorization: Bearer <SERVICE_ROLE_KEY>" \
  -d '{"event": "notification", "payload": {"text": "Hello!"}}'
```
