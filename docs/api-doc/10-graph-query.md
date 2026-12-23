# 查询与检索

Knowledge Graph 查询与检索接口：数据集查询、流式查询、查询上下文分析、跨数据集查询与搜索。

基础路径：`/rag/v1`（或 `/rag`），下列路径均相对基础路径，认证使用 `apikey`。认证与权限说明见 [Knowledge Graph API 概览](06-graph.md)。

### 流式查询数据集

`POST /datasets/{dataset_id}/query/stream` · 认证：`apikey`

以流式响应查询指定数据集，实时返回查询结果。

### 查询数据集

`POST /datasets/{dataset_id}/query` · 认证：`apikey`

查询指定数据集，结果限定在该数据集的内容范围内。

### 获取查询上下文

`GET /datasets/{dataset_id}/query/context` · 认证：`apikey`

分析指定数据集中某次查询可用的上下文统计信息。

### 跨数据集查询

`POST /datasets/cross-query` · 认证：`apikey`

并行查询多个数据集，合并结果并进行跨数据集重排。支持按数据集过滤文档 ID，每条结果标识来源数据集；部分数据集失败时返回可用的部分结果。

### 跨数据集上下文查询

`POST /datasets/cross-query/context` · 认证：`apikey`

从多个数据集检索并合并上下文信息，不生成最终回答，用于了解某次查询在各数据集中可用的信息。

### 跨数据集流式查询

`POST /datasets/cross-query/stream` · 认证：`apikey`

跨多个数据集执行流式查询，各数据集产生结果时实时返回，结果为 JSON 格式并标识来源数据集。

### 搜索数据集

`POST /datasets/{dataset_id}/search` · 认证：`apikey`

在指定数据集中搜索实体、关系或文本块。
