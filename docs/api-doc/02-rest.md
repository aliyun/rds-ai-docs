# 数据库 REST

PostgREST 自动将 PostgreSQL 表映射为 RESTful API。每个表对应一组 CRUD 端点，支持丰富的查询过滤、排序、分页和嵌套资源查询。

基础路径：`/rest/v1/`。所有示例中的 `<BASE_URL>` 请替换为实例连接地址。

!!! warning "注意"
    常用过滤运算符：`eq`（等于）、`neq`（不等于）、`gt`/`gte`（大于/大于等于）、`lt`/`lte`（小于/小于等于）、`in`（包含）、`like`（模糊匹配）、`is`（NULL 判断）。

### 查询表数据

`GET /rest/v1/{table}` · 认证：`apikey`

查询表数据。支持 select、order、limit、offset 和各种过滤运算符。

```bash
# 查询所有用户
curl https://<BASE_URL>/rest/v1/users \
  -H "apikey: <ANON_KEY>" \
  -H "Authorization: Bearer <USER_JWT>"

# 带过滤条件查询
curl "https://<BASE_URL>/rest/v1/posts?author_id=eq.1&select=title,created_at&order=created_at.desc&limit=10" \
  -H "apikey: <ANON_KEY>" \
  -H "Authorization: Bearer <USER_JWT>"
```

### 插入数据

`POST /rest/v1/{table}` · 认证：`apikey`

插入数据。请求体为 JSON 对象或数组。使用 Prefer: return=representation 头可返回插入的行。

```bash
curl -X POST https://<BASE_URL>/rest/v1/messages \
  -H "Content-Type: application/json" \
  -H "apikey: <ANON_KEY>" \
  -H "Authorization: Bearer <USER_JWT>" \
  -H "Prefer: return=representation" \
  -d '{"conversation_id": 1, "sender_id": "uuid", "content": "Hello!"}'
```

### 更新数据

`PATCH /rest/v1/{table}?{filter}` · 认证：`apikey`

更新数据。通过 URL 查询参数指定过滤条件定位要更新的行。

```bash
curl -X PATCH "https://<BASE_URL>/rest/v1/users?id=eq.uuid-here" \
  -H "Content-Type: application/json" \
  -H "apikey: <ANON_KEY>" \
  -H "Authorization: Bearer <USER_JWT>" \
  -d '{"display_name": "新名字"}'
```

### 删除数据

`DELETE /rest/v1/{table}?{filter}` · 认证：`apikey`

删除数据。通过 URL 查询参数指定过滤条件定位要删除的行。

```bash
curl -X DELETE "https://<BASE_URL>/rest/v1/messages?id=eq.123" \
  -H "apikey: <ANON_KEY>" \
  -H "Authorization: Bearer <USER_JWT>"
```
