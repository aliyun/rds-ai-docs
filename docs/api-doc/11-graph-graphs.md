# 知识图谱

Knowledge Graph 图数据接口：图统计、节点标签与图数据查询，用于知识图谱可视化。

基础路径：`/rag/v1`（或 `/rag`），下列路径均相对基础路径，认证使用 `apikey`。认证与权限说明见 [Knowledge Graph API 概览](06-graph.md)。图建模概念见 Knowledge Graph 章节的[构建业务模型](../knowledge-graph/06-ontology.md)。

### 获取图统计

`GET /datasets/{dataset_id}/graphs/statistics` · 认证：`apikey`

获取指定数据集知识图谱的统计信息。

### 获取节点标签

`GET /datasets/{dataset_id}/graphs/labels` · 认证：`apikey`

获取指定数据集知识图谱中所有可用的节点标签。

### 查询图数据

`GET /datasets/{dataset_id}/graphs` · 认证：`apikey`

获取指定数据集的图数据（节点和边），用于知识图谱可视化展示。
