# 数据库管理 pg-meta

PostgreSQL 元数据管理和 SQL 查询服务。

基础路径：`/pg/`。所有示例中的 `<BASE_URL>` 请替换为实例连接地址。

!!! danger "访问限制"
    pg-meta 仅允许 service_role key（admin ACL 组）访问。使用 anon key 请求将被 Kong ACL 插件拒绝（403 Forbidden）。

### 列出所有表

`GET /pg/tables` · 认证：`ADMIN`

列出数据库中的所有表。返回表名、schema、大小等元数据。

```bash
curl https://<BASE_URL>/pg/tables \
  -H "apikey: <SERVICE_ROLE_KEY>"
```

### 列出所有列

`GET /pg/columns` · 认证：`ADMIN`

列出所有表的列信息。返回列名、数据类型、约束等元数据。

```bash
curl https://<BASE_URL>/pg/columns \
  -H "apikey: <SERVICE_ROLE_KEY>"
```

### 执行 SQL 查询

`POST /pg/query` · 认证：`ADMIN`

执行 SQL 查询。每次仅支持一条 SQL 语句。用于数据库管理和调试。

```bash
curl -X POST https://<BASE_URL>/pg/query \
  -H "Content-Type: application/json" \
  -H "apikey: <SERVICE_ROLE_KEY>" \
  -d '{"query": "SELECT schemaname, tablename FROM pg_tables WHERE schemaname = '\''public'\''"}'
```
