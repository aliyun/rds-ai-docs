# 文档管理

Knowledge Graph 文档管理接口：文档上传（本地/远程）、文本插入、分页查询、删除、统计与扫描。

基础路径：`/rag/v1`（或 `/rag`），下列路径均相对基础路径，认证使用 `apikey`。认证与权限说明见 [Knowledge Graph API 概览](06-graph.md)。

### 上传文档

`POST /datasets/{dataset_id}/documents/upload` · 认证：`apikey`

上传文档到指定数据集。统一入口同时支持本地文件上传和远程文件处理，文件在后台处理并建立索引，完成后可被检索。

**上传方式：**

1. **本地文件上传**：以 multipart/form-data 提供 `file` 参数。
2. **远程文件上传**：提供 `remote_file_path`、`remote_storage_type`、`remote_storage_config` 参数。

**支持的远程存储：** 阿里云 OSS（`aliyun-oss`）、Supabase Storage（`supabase`）、Amazon S3（`s3`）。

**存储配置参数**（推荐标准化格式，须为所选存储源提供完整配置）：

- Supabase：`SUPABASE_URL`、`SUPABASE_API_KEY`、`SUPABASE_BUCKET_NAME`
- 阿里云 OSS：`ALIYUN_OSS_ACCESS_KEY`、`ALIYUN_OSS_SECRET_KEY`、`ALIYUN_OSS_ENDPOINT`、`ALIYUN_OSS_BUCKET_NAME`

**处理选项：** 默认为标准文档处理；提供 `multimodal_config` 时使用 MinerU 进行多模态处理。

示例：

```bash
# 本地文件上传
curl -X POST "https://<BASE_URL>/rag/v1/datasets/<数据集 ID>/documents/upload" \
  -H "apikey: <API_KEY>" \
  -F "file=@document.pdf"

# 远程文件上传（Supabase Storage）
curl -X POST "https://<BASE_URL>/rag/v1/datasets/<数据集 ID>/documents/upload" \
  -H "apikey: <API_KEY>" \
  -F "remote_file_path=documents/file.pdf" \
  -F "remote_storage_type=supabase" \
  -F 'remote_storage_config={"SUPABASE_URL":"<SUPABASE_URL>","SUPABASE_API_KEY":"<SUPABASE_API_KEY>","SUPABASE_BUCKET_NAME":"<BUCKET_NAME>"}' \
  -F "original_filename=document.pdf"

# 远程文件上传（阿里云 OSS）
curl -X POST "https://<BASE_URL>/rag/v1/datasets/<数据集 ID>/documents/upload" \
  -H "apikey: <API_KEY>" \
  -F "remote_file_path=documents/file.pdf" \
  -F "remote_storage_type=aliyun-oss" \
  -F 'remote_storage_config={"ALIYUN_OSS_ACCESS_KEY":"<ACCESS_KEY>","ALIYUN_OSS_SECRET_KEY":"<SECRET_KEY>","ALIYUN_OSS_ENDPOINT":"oss-cn-hangzhou.aliyuncs.com","ALIYUN_OSS_BUCKET_NAME":"<BUCKET_NAME>"}' \
  -F "original_filename=document.pdf"
```

### 插入文本

`POST /datasets/{dataset_id}/documents/text` · 认证：`apikey`

向指定数据集插入文本内容，系统在后台处理并建立索引。

### 分页查询文档

`POST /datasets/{dataset_id}/documents/paginated` · 认证：`apikey`

分页查询指定数据集的文档，支持过滤和排序，适用于大规模文档集合。

### 删除文档

`DELETE /datasets/{dataset_id}/documents/delete_document` · 认证：`apikey`

删除指定文档及其全部关联数据，包括处理状态、文本块、向量嵌入和相关图数据。删除在后台执行，不阻塞客户端连接。

### 获取文档统计

`GET /datasets/{dataset_id}/documents/statistics` · 认证：`apikey`

获取指定数据集的文档统计信息。

### 扫描新文档

`POST /datasets/{dataset_id}/documents/scan` · 认证：`apikey`

触发后台扫描任务，扫描输入目录中的新文档并处理入库。
