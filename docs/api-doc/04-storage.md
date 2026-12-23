# 对象存储 Storage

文件上传、下载和存储桶管理服务。

基础路径：`/storage/v1/`。所有示例中的 `<BASE_URL>` 请替换为实例连接地址。

!!! warning "认证方式"
    Storage 使用自管理的 JWT 认证（不经过 Kong key-auth 插件），需要在 Authorization 头中提供用户的 Supabase JWT。

!!! note "上传方式"
    文件上传支持两种方式：`multipart/form-data`（表单上传）和原始二进制（`Content-Type` 设为文件实际类型，`--data-binary` 传文件内容）。公开桶文件可通过 `/object/public/` 路径免认证访问。

### 创建存储桶

`POST /storage/v1/bucket` · 认证：`Bearer`

创建存储桶。可设置公开/私有、文件大小限制和允许的 MIME 类型。

```bash
curl -X POST https://<BASE_URL>/storage/v1/bucket \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <USER_JWT>" \
  -d '{"id": "avatars", "name": "avatars", "public": true}'
```

### 列出所有存储桶

`GET /storage/v1/bucket` · 认证：`Bearer`

列出所有存储桶。返回桶的 ID、名称、公开状态等元信息。

```bash
curl https://<BASE_URL>/storage/v1/bucket \
  -H "Authorization: Bearer <USER_JWT>"
```

### 上传文件

`POST /storage/v1/object/{bucket}/{path}` · 认证：`Bearer`

上传文件到指定存储桶。使用 multipart/form-data 格式。

```bash
curl -X POST https://<BASE_URL>/storage/v1/object/avatars/profile.png \
  -H "Authorization: Bearer <USER_JWT>" \
  -H "Content-Type: image/png" \
  --data-binary @avatar.png
```

### 获取公开文件

`GET /storage/v1/object/public/{bucket}/{path}` · 认证：`OPEN`

获取公开存储桶中的文件，无需认证。

```bash
curl https://<BASE_URL>/storage/v1/object/public/avatars/profile.png
```

### 获取私有文件

`GET /storage/v1/object/authenticated/{bucket}/{path}` · 认证：`Bearer`

获取私有存储桶中的文件，需要认证。

```bash
curl https://<BASE_URL>/storage/v1/object/authenticated/docs/report.pdf \
  -H "Authorization: Bearer <USER_JWT>"
```

### 删除文件

`DELETE /storage/v1/object/{bucket}` · 认证：`Bearer`

删除存储桶中的文件。请求体中提供要删除的文件路径列表。

```bash
curl -X DELETE https://<BASE_URL>/storage/v1/object/avatars \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <USER_JWT>" \
  -d '{"prefixes": ["old-avatar.png"]}'
```

### 列出文件

`POST /storage/v1/object/list/{bucket}` · 认证：`Bearer`

列出存储桶中的文件。支持分页和前缀过滤。

```bash
curl -X POST https://<BASE_URL>/storage/v1/object/list/avatars \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <USER_JWT>" \
  -d '{"prefix": "", "limit": 100, "offset": 0}'
```

### 清空存储桶

`POST /storage/v1/bucket/{bucket}/empty` · 认证：`Bearer`

清空存储桶中的所有文件。

```bash
curl -X POST https://<BASE_URL>/storage/v1/bucket/avatars/empty \
  -H "Authorization: Bearer <USER_JWT>"
```

### 删除存储桶

`DELETE /storage/v1/bucket/{bucket}` · 认证：`Bearer`

删除存储桶。需要先清空桶内所有文件。

```bash
curl -X DELETE https://<BASE_URL>/storage/v1/bucket/avatars \
  -H "Authorization: Bearer <USER_JWT>"
```
