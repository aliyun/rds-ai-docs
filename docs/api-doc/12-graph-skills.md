# Skills 管理

Knowledge Graph 技能管理接口：技能上传、查询、安装、下载、版本与技能集合成员管理。技能集合本身的增删改查见[数据集管理](08-graph-datasets.md)。

基础路径：`/rag/v1`（或 `/rag`），下列路径均相对基础路径，认证使用 `apikey`。认证与权限说明见 [Knowledge Graph API 概览](06-graph.md)。技能概念见 Knowledge Graph 章节的[技能与工作流](../knowledge-graph/09-skills-workflows.md)。

### 上传技能

`POST /datasets/{dataset_id}/skills/upload` · 认证：`apikey`

### 获取技能详情

`GET /datasets/{dataset_id}/skills/{skill_id}` · 认证：`apikey`

### 删除技能

`DELETE /datasets/{dataset_id}/skills/{skill_id}` · 认证：`apikey`

### 获取相关技能

`GET /datasets/{dataset_id}/skills/{skill_id}/related` · 认证：`apikey`

### 安装技能

`POST /datasets/{dataset_id}/skills/{skill_id}/install` · 认证：`apikey`

生成技能包的安装命令。此接口不在服务端安装技能，而是解析下载地址并返回可直接复制到本地执行的 shell 命令。支持 Supabase 存储（公开 URL）和本地存储（服务端下载接口）两种方式。

### 下载技能

`GET /datasets/{dataset_id}/skills/{skill_id}/download` · 认证：`apikey`

从本地存储下载技能 zip 包。适用于以本地文件存储上传的技能（未配置 Supabase 时）；存储在 Supabase 的技能请使用安装接口返回的公开下载 URL。

### 按名称获取技能

`GET /datasets/{dataset_id}/skills/by-name/{name}` · 认证：`apikey`

### 列出技能版本

`GET /datasets/{dataset_id}/skills/by-name/{name}/versions` · 认证：`apikey`

### 恢复技能

`POST /datasets/{dataset_id}/skills/{skill_id}/restore` · 认证：`apikey`

### 向集合添加技能

`POST /datasets/{dataset_id}/skill-collections/{collection_id}/skills/{skill_id}` · 认证：`apikey`

### 从集合移除技能

`DELETE /datasets/{dataset_id}/skill-collections/{collection_id}/skills/{skill_id}` · 认证：`apikey`
