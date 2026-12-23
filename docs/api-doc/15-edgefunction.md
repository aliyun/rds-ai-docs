# 边缘函数 Edge Function

边缘函数、Secret（环境变量）与沙箱模板管理 API。所有请求经 Kong 网关认证。

基础路径：函数管理与调用 `/functions/v1/`，Secrets 管理 `/secrets/v1`，沙箱模板 `/sandbox/v1/`。所有示例中的 `<BASE_URL>` 请替换为实例连接地址。

!!! note "认证方式"
    认证支持 `apikey`（anon key 或 service_role key）或 `Authorization: Bearer <token>`，网关会自动将 Bearer 转换为 apikey。函数调用接口的额外认证要求见该接口说明。

## 函数管理 Management

### 列出所有边缘函数

`GET /functions/v1/manage` · 认证：`apikey` 或 `Bearer`

返回所有已注册边缘函数的列表。

### 删除所有边缘函数

`DELETE /functions/v1/manage` · 认证：`apikey` 或 `Bearer`

批量删除所有已注册边缘函数，依次删除每个函数的沙箱、Kong 路由和数据库记录。

### 部署边缘函数

`POST /functions/v1/manage/deploy` · 认证：`apikey` 或 `Bearer`

部署边缘函数：函数不存在时创建，已存在时更新。支持三种内容类型：multipart 多文件上传、multipart 单 zip 包上传、带 `downloadUrl` 的 JSON 请求体。通过 multipart 上传文件时，文件会先上传到 Storage 并自动生成 `downloadUrl`。

### 获取边缘函数详情

`GET /functions/v1/manage/{function_slug}` · 认证：`apikey` 或 `Bearer`

按 slug 查询指定边缘函数的详细信息。

### 更新边缘函数

`PATCH /functions/v1/manage/{function_slug}` · 认证：`apikey` 或 `Bearer`

更新已有边缘函数，仅传入需要修改的字段。支持通过 `name` 字段重命名（同步更新 Kong 路由）。`downloadUrl` 或 `command` 变更时会重建沙箱。

### 删除边缘函数

`DELETE /functions/v1/manage/{function_slug}` · 认证：`apikey` 或 `Bearer`

按 slug 删除指定边缘函数，同时移除关联的沙箱和 Kong 路由。

### 获取边缘函数源码

`GET /functions/v1/manage/{function_slug}/body` · 认证：`apikey` 或 `Bearer`

下载函数 zip 包并解压，以 multipart/form-data 格式返回元数据和全部源码文件（兼容 Supabase 社区格式）：第一部分为元数据 JSON，后续部分为各源码文件。

### 获取边缘函数运行日志

`GET /functions/v1/manage/{function_slug}/logs` · 认证：`apikey` 或 `Bearer`

读取边缘函数容器在 1 小时时间窗口内的运行日志，聚合时间戳落在 `[start, end]` 内的日志行。沙箱处于暂停状态时，读取日志会自动恢复沙箱（响应中 `resumed` 为 `true`）。

### 获取结构化日志

`GET /functions/v1/manage/{function_slug}/logs.all` · 认证：`apikey` 或 `Bearer`

获取边缘函数沙箱的结构化日志，支持分页，日志条目按时间戳降序排列。

## 函数调用 Invoke

### 调用边缘函数

`POST /functions/v1/{function_slug}` · 认证：`apikey` 或 `Bearer`

调用已部署的边缘函数，请求经 Kong 网关转发到函数沙箱。认证取决于函数的 `verify_jwt` 设置：为 `true`（默认）时需要有效的 Bearer token；为 `false` 时无需认证。响应格式由边缘函数自身决定。

## Secrets 管理

### 列出所有 Secrets

`GET /secrets/v1` · 认证：`apikey` 或 `Bearer`

返回所有 Secret 的列表。`value` 字段为实际值的 SHA256 十六进制摘要（兼容 Supabase 社区格式），不会返回真实密钥值。

### 创建或更新 Secrets

`POST /secrets/v1` · 认证：`apikey` 或 `Bearer`

批量创建 Secret（环境变量）。名称已存在时覆盖其值（upsert 语义）。

### 更新 Secrets

`PUT /secrets/v1` · 认证：`apikey` 或 `Bearer`

批量更新已有 Secret。不存在的名称不会被创建，会列入响应的 `not_found` 列表。

### 批量删除 Secrets

`DELETE /secrets/v1` · 认证：`apikey` 或 `Bearer`

批量删除指定 Secret。请求体为 Secret 名称的 JSON 字符串数组。不存在的名称列入响应的 `not_found` 列表。

### 删除单个 Secret

`DELETE /secrets/v1/{secret_name}` · 认证：`apikey` 或 `Bearer`

通过路径参数按名称删除单个 Secret。Secret 不存在时返回 404。

## Sandbox 模板

### 列出所有沙箱模板

`GET /sandbox/v1/templates` · 认证：`apikey` 或 `Bearer`

返回所有可用的沙箱模板列表，用于创建沙箱实例。
