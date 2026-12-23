# 实时消息（Realtime）

Realtime 通过 WebSocket 连接同步数据和状态。JavaScript 客户端 `supabase-js` 管理连接、重连和频道订阅，无需直接操作 WebSocket。先按 [RDS Supabase SDK 使用指南](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/use-rds-supabase-sdks) 初始化有相应访问权限的 `supabase` 客户端，然后按消息的来源选择模式。

| 模式 | 何时使用 |
|---|---|
| Postgres Changes | 数据已经写入数据库，希望应用在行新增、修改或删除后收到通知。 |
| Broadcast | 需要向同一频道的在线客户端发送低延迟消息，但不需要保存消息历史。 |
| Presence | 需要知道谁在线，或同步“离开”“正在输入”等当前状态。 |

## Postgres Changes：订阅数据库变更

该模式使用 PostgreSQL 的逻辑复制。目标表需要有主键，且必须在项目中为该表启用 Realtime。支持的变更事件包括 `INSERT`、`UPDATE` 和 `DELETE`。

例如，为 `public.messages` 启用 Realtime 后，在应用中订阅其 `INSERT` 事件。订阅就绪后，向该表插入可由当前用户读取的行，回调即可通过 `payload.new` 取得新增记录。

```javascript
const channel = supabase.channel('db-changes')
  .on('postgres_changes', {
    event: 'INSERT', schema: 'public', table: 'messages',
  }, payload => console.log('新消息：', payload.new))
  .subscribe();
```

## Broadcast：向频道广播消息

多个客户端使用相同的频道名和事件名。在接收端注册 `broadcast` 监听，在发送端订阅成功后调用 `send()`。消息不会持久化；离线客户端稍后加入也不会收到过去的广播。

1. 在接收端订阅频道和 `message` 事件：

    ```javascript
    const receiver = supabase.channel('chat-room')
      .on('broadcast', { event: 'message' }, ({ payload }) => console.log(payload.text))
      .subscribe();
    ```

2. 在另一个客户端加入同一频道，订阅成功后发送一条消息。`self: false` 表示不向发送端自己回送消息。

    ```javascript
    const sender = supabase.channel('chat-room', { config: { broadcast: { self: false } } });
    sender.subscribe(async status => {
      if (status === 'SUBSCRIBED') {
        await sender.send({ type: 'broadcast', event: 'message', payload: { text: 'Hello' } });
      }
    });
    ```

## Presence：同步用户在线状态

在客户端加入频道时提供 Presence 标识，在订阅成功后用 `track()` 登记状态。下例中的 `userId` 为当前用户的标识。收到 `sync` 事件后调用 `presenceState()`，即可读取频道当前的在线状态；客户端也可以监听加入或离开的差异事件。

```javascript
const channel = supabase.channel('room:lobby', { config: { presence: { key: userId } } });
channel.on('presence', { event: 'sync' }, () => {
  console.log(channel.presenceState());
}).subscribe(async status => {
  if (status === 'SUBSCRIBED') {
    await channel.track({ online_at: new Date().toISOString(), state: 'online' });
  }
});
```

完整示例见 [基于 RDS Supabase Realtime 构建安全的实时聊天应用](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/realtime-chat-with-rds-supabase-realtime)：以私聊和群聊为例，结合私有频道、行级安全（RLS）策略和 Postgres Changes 构建由数据库层控制访问的实时聊天应用，并演示 Broadcast 和 Presence 的配合使用。

相关参考：[Supabase Realtime 入门](https://supabase.com/docs/guides/realtime/getting_started?queryGroups=language&language=ts)。

来源：[阿里云帮助中心 · 实时消息（Realtime）](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/realtime)。
