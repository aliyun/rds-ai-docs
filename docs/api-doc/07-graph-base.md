# 基础能力

Knowledge Graph 基础能力接口：健康状态与流水线状态、模型服务（向量、分块、重排、对话）、Supabase 存储代理，以及登录态与 Web UI 路由。

基础路径：`/rag/v1`（或 `/rag`），下列路径均相对基础路径。认证与权限说明见 [Knowledge Graph API 概览](06-graph.md)。

!!! note "网关认证"
    本页的存储代理、登录态与 Web UI 路由在 Knowledge Graph 服务内部为开放路由，但经网关访问时仍受网关认证保护（One Console 登录态或 apikey），未认证请求会被拒绝（401）。

## 健康与流水线状态

### 获取数据集健康状态

`GET /datasets/{dataset_id}/health` · 认证：`apikey`

获取指定数据集的健康状态，包括数据可用性、图连通性和改进建议。

### 获取系统状态

`GET /health` · 认证：`apikey`

获取当前系统状态。

### 获取流水线状态概览

`GET /pipeline/status/overview` · 认证：`apikey`

获取所有数据集与全局流水线的状态概览，包括全局流水线状态和各数据集的流水线状态。

## 模型服务

### 创建向量（OpenAI 兼容）

`POST /embeddings` · 认证：`apikey`

为输入文本创建向量表示，兼容 OpenAI Embedding API。

### 文本分块

`POST /chunks` · 认证：`apikey`

按指定分块策略将输入文本切分为块，支持 token、sentence、semantic、recursive 四种策略。

### 文档重排（Jina/Cohere 兼容）

`POST /rerank` · 认证：`apikey`

按与查询的相关性对文档重排序，兼容 Jina/Cohere Rerank API 格式。

### 聊天补全（OpenAI 兼容）

`POST /chat/completions` · 认证：`apikey`

为对话会话创建模型响应，兼容 OpenAI Chat Completion API。

## Supabase 存储代理

### 列出 Supabase 存储桶

`GET /storage/supabase/buckets` · 认证：`SSO`

代理请求到 Supabase Storage API，列出所有可用的存储桶。

### 创建 Supabase 存储桶

`POST /storage/supabase/buckets` · 认证：`SSO`

创建新的 Supabase 存储桶。

### 列出 Supabase 存储对象

`POST /storage/supabase/buckets/{bucket_name}/list` · 认证：`SSO`

列出指定存储桶中的对象，支持按前缀（文件夹路径）过滤和分页。

### 上传文件到 Supabase 存储

`POST /storage/supabase/buckets/{bucket_name}/upload` · 认证：`SSO`

上传文件到 Supabase 存储桶。

### 删除 Supabase 存储文件

`POST /storage/supabase/buckets/{bucket_name}/delete` · 认证：`SSO`

批量删除存储桶中的文件或文件夹。文件夹按前缀处理：所选路径下存在子对象时，会递归展开并删除其中的对象。

### 获取下载 URL

`POST /storage/supabase/buckets/{bucket_name}/download` · 认证：`SSO`

为 Supabase 存储中的文件生成带签名的下载 URL。

### 移动文件

`POST /storage/supabase/buckets/{bucket_name}/move` · 认证：`SSO`

移动或重命名存储桶中的文件。

### 创建文件夹

`POST /storage/supabase/buckets/{bucket_name}/folder` · 认证：`SSO`

在存储桶中创建文件夹（通过占位文件实现）。

### 删除 Supabase 存储桶

`DELETE /storage/supabase/buckets/{bucket_name}` · 认证：`SSO`

删除 Supabase 存储桶。桶必须为空。

## Anthropic 代理

### Anthropic Messages 代理

`POST /anthropic-proxy/v1/messages` · 认证：`SSO`

转发 Anthropic Messages 协议请求。

## 登录态与 Web UI

### 获取认证状态

`GET /auth-status` · 认证：`SSO`

查询当前认证状态。

### 登录

`POST /login` · 认证：`SSO`

统一登录入口，支持 Supabase Auth（邮箱）登录，返回用于数据集访问控制的访问令牌。

### 刷新访问令牌

`POST /auth/refresh` · 认证：`SSO`

使用刷新令牌获取新的 Supabase Auth 访问令牌。

### 根路径重定向

`GET /` · 认证：`SSO`

将根路径重定向到 `/rag` Web UI。

### Web UI 路径重定向

`GET /rag` · 认证：`SSO`

将 `/rag` 重定向到 `/rag/`，保证路径处理一致。
