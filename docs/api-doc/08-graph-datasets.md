# 数据集管理

Knowledge Graph 数据集管理接口：数据集 CRUD、模型配置、权限、技能集合，以及数据源与映射管理、数据同步、对账修补、分区与 DDL 变更等数据管理能力。

基础路径：`/rag/v1`（或 `/rag`），下列路径均相对基础路径，认证使用 `apikey`。认证与权限说明见 [Knowledge Graph API 概览](06-graph.md)。数据源接入概念见 Knowledge Graph 章节的[接入数据源](../knowledge-graph/05-data-sources.md)。

## 数据集

### 创建数据集

`POST /datasets` · 认证：`apikey`

按指定配置创建新数据集。以 Supabase Auth 用户身份访问时，当前用户自动成为数据集所有者。

### 列出数据集

`GET /datasets` · 认证：`apikey`

列出数据集，支持过滤和分页。apikey 访问返回全部数据集；Supabase Auth 用户访问仅返回该用户有权访问的数据集。

### 获取数据集

`GET /datasets/{dataset_id}` · 认证：`apikey`

按 ID 获取数据集详情。

### 更新数据集

`PUT /datasets/{dataset_id}` · 认证：`apikey`

更新数据集信息。

### 删除数据集

`DELETE /datasets/{dataset_id}` · 认证：`apikey`

删除数据集及其全部数据。操作不可逆，会移除所有文档、实体、关系及关联数据。

### 更新模型配置

`PUT /datasets/{dataset_id}/model-config` · 认证：`apikey`

更新数据集的 LLM、向量和重排模型配置，未设置时使用全局默认配置。

!!! warning "变更限制"
    数据集已有向量数据时，向量维度（`embedding.dim`）不可变更；`force=true` 可强制覆盖该检查，但可能导致检索失败，请谨慎使用。LLM 与重排配置可自由变更。数据集级配置优先于全局配置。

### 获取模型配置

`GET /datasets/{dataset_id}/model-config` · 认证：`apikey`

获取数据集当前模型配置，返回数据集级配置及与全局默认合并后的生效配置。

### 获取文档处理状态

`GET /datasets/{dataset_id}/track_status/{track_id}` · 认证：`apikey`

按跟踪 ID 查询指定数据集中关联文档的处理状态。

### 列出文档

`GET /datasets/{dataset_id}/documents` · 认证：`apikey`

分页列出指定数据集中的文档。

### 清空文档

`DELETE /datasets/{dataset_id}/documents` · 认证：`apikey`

清空数据集中的所有文档及其关联数据，包括处理状态、文本块、向量嵌入和相关图数据。删除在后台执行，不阻塞客户端连接。

### 检查实体是否存在

`GET /datasets/{dataset_uuid}/graph/entity/exists` · 认证：`apikey`

检查数据集知识图谱中是否存在指定实体。

### 更新实体

`POST /datasets/{dataset_uuid}/graph/entity/edit` · 认证：`apikey`

更新数据集知识图谱中实体的属性。

### 清除 LLM 缓存

`POST /datasets/{dataset_id}/clear_cache` · 认证：`apikey`

清除指定数据集的 LLM 响应缓存。

### 获取流水线状态

`GET /datasets/{dataset_id}/pipeline/status` · 认证：`apikey`

获取指定数据集的流水线处理状态，包括处理状态、文档数量和最近消息。

### 清除流水线缓存

`POST /datasets/{dataset_id}/pipeline/clear_cache` · 认证：`apikey`

重置指定数据集的流水线状态并清除缓存的处理状态。

### 列出数据集权限

`GET /datasets/{dataset_id}/permissions` · 认证：`apikey`

列出数据集的全部权限授权。

### 授予数据集权限

`POST /datasets/{dataset_id}/permissions` · 认证：`apikey`

授予用户对数据集的访问权限。

### 撤销数据集权限

`DELETE /datasets/{dataset_id}/permissions/{user_id}` · 认证：`apikey`

撤销用户对数据集的访问权限。

### 列出当前用户可访问的数据集

`GET /user/datasets` · 认证：`apikey`

列出当前用户可访问的全部数据集，包括拥有的数据集（管理权限）、公开数据集（读权限）和显式授权的数据集。仅在启用 Supabase Auth 时可用。

## 技能与集合

### 列出技能

`GET /datasets/{dataset_id}/skills` · 认证：`apikey`

### 创建技能集合

`POST /datasets/{dataset_id}/skill-collections` · 认证：`apikey`

### 列出技能集合

`GET /datasets/{dataset_id}/skill-collections` · 认证：`apikey`

### 获取技能集合

`GET /datasets/{dataset_id}/skill-collections/{collection_id}` · 认证：`apikey`

### 更新技能集合

`PUT /datasets/{dataset_id}/skill-collections/{collection_id}` · 认证：`apikey`

### 删除技能集合

`DELETE /datasets/{dataset_id}/skill-collections/{collection_id}` · 认证：`apikey`

## 数据源管理

### 创建数据源

`POST /datasets/{dataset_id}/data-mgmt/data-sources` · 认证：`apikey`

### 列出数据源

`GET /datasets/{dataset_id}/data-mgmt/data-sources` · 认证：`apikey`

### 获取数据源详情

`GET /datasets/{dataset_id}/data-mgmt/data-sources/{source_id}` · 认证：`apikey`

### 更新数据源

`PATCH /datasets/{dataset_id}/data-mgmt/data-sources/{source_id}` · 认证：`apikey`

### 删除数据源

`DELETE /datasets/{dataset_id}/data-mgmt/data-sources/{source_id}` · 认证：`apikey`

### 测试数据库连接（无需已创建数据源）

`POST /datasets/{dataset_id}/data-mgmt/test-connection` · 认证：`apikey`

### 测试已有数据源的连接

`POST /datasets/{dataset_id}/data-mgmt/data-sources/{source_id}/test-connection` · 认证：`apikey`

## Schema 内省与转换表达式

### 内省数据库 Schema（列出表和列信息）

`POST /datasets/{dataset_id}/data-mgmt/introspect-schema` · 认证：`apikey`

### 验证转换表达式语法

`POST /datasets/{dataset_id}/data-mgmt/validate-expr` · 认证：`apikey`

验证 `transform_expr` 的安全性和语法完整性。

输入：`{"expr": "CASE {sex} WHEN 0 THEN '女' END", "available_fields": ["sex", "name"]}`

输出：`{"valid": true}` 或 `{"valid": false, "error": "CASE/END 不配对"}`

### 查询源数据库可用函数

`POST /datasets/{dataset_id}/data-mgmt/list-functions` · 认证：`apikey`

输入：连接参数 + schema（可选）。输出：`{ functions: [{ schema, name, args, return_type }] }`

### 在源数据库上创建自定义函数

`POST /datasets/{dataset_id}/data-mgmt/create-function` · 认证：`apikey`

输入：`{ connection: {...}, ddl: "CREATE FUNCTION ..." }`。出于安全限制，DDL 只允许以 `CREATE [OR REPLACE] FUNCTION` 开头。

### LLM 生成转换表达式

`POST /datasets/{dataset_id}/data-mgmt/generate-expr` · 认证：`apikey`

输入：源列（名称、类型）、目标属性名与类型、自然语言描述、可用函数（可选）。输出：`{ expr, explanation, valid }`

### 对源表试运行转换表达式

`POST /datasets/{dataset_id}/data-mgmt/dry-run-expr` · 认证：`apikey`

输入：连接参数、源表、表达式映射（如 `{ "target_prop": "CONCAT({first_name}, ...)" }`）、行数限制。返回试运行结果。

## 自动建模映射

### 预览自动建模结果将创建的数据管理映射规则

`POST /datasets/{dataset_id}/data-mgmt/preview-flow-from-auto-model` · 认证：`apikey`

### 从自动建模结果创建数据源和映射规则

`POST /datasets/{dataset_id}/data-mgmt/flow-from-auto-model` · 认证：`apikey`

## 对象与字段映射

### 创建对象映射

`POST /datasets/{dataset_id}/data-mgmt/object-mappings` · 认证：`apikey`

### 列出对象映射

`GET /datasets/{dataset_id}/data-mgmt/object-mappings` · 认证：`apikey`

### 更新对象映射

`PATCH /datasets/{dataset_id}/data-mgmt/object-mappings/{mapping_id}` · 认证：`apikey`

### 删除对象映射

`DELETE /datasets/{dataset_id}/data-mgmt/object-mappings/{mapping_id}` · 认证：`apikey`

### 创建字段映射

`POST /datasets/{dataset_id}/data-mgmt/object-mappings/{mapping_id}/field-mappings` · 认证：`apikey`

### 列出字段映射

`GET /datasets/{dataset_id}/data-mgmt/object-mappings/{mapping_id}/field-mappings` · 认证：`apikey`

### 批量替换字段映射

`PUT /datasets/{dataset_id}/data-mgmt/object-mappings/{mapping_id}/field-mappings` · 认证：`apikey`

### 删除字段映射

`DELETE /datasets/{dataset_id}/data-mgmt/field-mappings/{field_mapping_id}` · 认证：`apikey`

## Link 映射

### 创建 Link 映射

`POST /datasets/{dataset_id}/data-mgmt/link-mappings` · 认证：`apikey`

### 列出 Link 映射

`GET /datasets/{dataset_id}/data-mgmt/link-mappings` · 认证：`apikey`

### 更新 Link 映射

`PATCH /datasets/{dataset_id}/data-mgmt/link-mappings/{mapping_id}` · 认证：`apikey`

### 删除 Link 映射

`DELETE /datasets/{dataset_id}/data-mgmt/link-mappings/{mapping_id}` · 认证：`apikey`

## 映射组

### 创建映射组

`POST /datasets/{dataset_id}/data-mgmt/mapping-groups` · 认证：`apikey`

### 列出映射组

`GET /datasets/{dataset_id}/data-mgmt/mapping-groups` · 认证：`apikey`

### 获取映射组详情

`GET /datasets/{dataset_id}/data-mgmt/mapping-groups/{group_id}` · 认证：`apikey`

### 更新映射组

`PATCH /datasets/{dataset_id}/data-mgmt/mapping-groups/{group_id}` · 认证：`apikey`

### 删除映射组

`DELETE /datasets/{dataset_id}/data-mgmt/mapping-groups/{group_id}` · 认证：`apikey`

## 映射预览与版本

### 预览映射转换结果

`POST /datasets/{dataset_id}/data-mgmt/preview-mapping` · 认证：`apikey`

输入：数据源 ID、对象类型、样例行（如 `{"customer_account_id": "C001", "customer_name": "张三", "sex": 3}`）。输出：转换后的属性字典。

### 预览导入 SQL

`POST /datasets/{dataset_id}/data-mgmt/preview-import-sql` · 认证：`apikey`

输入：数据源 ID、对象类型、过滤表达式（可选，如 `create_time >= '2026-01-01'`）。输出：生成的对象导入 SQL 和 Link 导入 SQL。

### 列出映射版本

`GET /datasets/{dataset_id}/data-mgmt/data-sources/{source_id}/versions` · 认证：`apikey`

### 保存映射版本快照

`POST /datasets/{dataset_id}/data-mgmt/data-sources/{source_id}/versions` · 认证：`apikey`

### 获取映射版本快照

`GET /datasets/{dataset_id}/data-mgmt/data-sources/{source_id}/versions/{version}` · 认证：`apikey`

## 数据同步

### 发起全量导入

`POST /datasets/{dataset_id}/data-mgmt/sync/full-import` · 认证：`apikey`

输入示例：

```jsonc
{
    "data_source_id": 1,
    "object_types": ["Customer", "Ticket"],  // 可选，空则导入全部
    "link_types": ["assigned_to"],           // 可选
    "include_objects": true,                 // 可选，false 时只导入 link_types
    "filter_expr": "create_time >= '2026-01-01'",  // 可选
    "write_strategy": "sql_direct",          // sql_direct | api_batch
    "mode": "auto",                          // auto | bulk | sql_direct
    "batch_size": 10000,                     // bulk 模式每批行数
    "large_table_threshold": 1000000         // auto 模式切换 bulk 的阈值
}
```

### 触发一次增量 CDC 消费

`POST /datasets/{dataset_id}/data-mgmt/sync/incremental` · 认证：`apikey`

手动触发一次增量同步，消费变更日志中的待处理条目。输入：数据源 ID、批大小（可选）。

### 列出同步任务

`GET /datasets/{dataset_id}/data-mgmt/sync/tasks` · 认证：`apikey`

### 获取任务详情

`GET /datasets/{dataset_id}/data-mgmt/sync/tasks/{task_id}` · 认证：`apikey`

### 删除同步任务元数据

`DELETE /datasets/{dataset_id}/data-mgmt/sync/tasks/{task_id}` · 认证：`apikey`

### 取消同步任务

`POST /datasets/{dataset_id}/data-mgmt/sync/tasks/{task_id}/cancel` · 认证：`apikey`

### 获取任务明细

`GET /datasets/{dataset_id}/data-mgmt/sync/tasks/{task_id}/details` · 认证：`apikey`

## CDC

### 安装 CDC Trigger（映射驱动）

`POST /datasets/{dataset_id}/data-mgmt/sync/setup-triggers` · 认证：`apikey`

输入：数据源 ID、源数据库连接（远程库时提供）。

### 迁移旧布局 CDC changelog 到独立 cdc_schema

`POST /datasets/{dataset_id}/data-mgmt/cdc/migrate-changelog` · 认证：`apikey`

输入：数据源 ID、源数据库连接（可选，覆盖数据源连接）。

### 启动 CDC 后台消费

`POST /datasets/{dataset_id}/data-mgmt/cdc/start` · 认证：`apikey`

输入：数据源 ID 列表（可选，空则启动全部实时 CDC 数据源）、轮询间隔秒数（默认 10）、每批消费条数（默认 100）。

### 获取 CDC 消费状态

`GET /datasets/{dataset_id}/data-mgmt/cdc/status` · 认证：`apikey`

### 停止 CDC 后台消费

`POST /datasets/{dataset_id}/data-mgmt/cdc/stop` · 认证：`apikey`

## 日志管理

### 获取日志统计

`GET /datasets/{dataset_id}/data-mgmt/logs/stats` · 认证：`apikey`

### 执行日志归档

`POST /datasets/{dataset_id}/data-mgmt/logs/archive` · 认证：`apikey`

### 获取归档配置

`GET /datasets/{dataset_id}/data-mgmt/logs/retention` · 认证：`apikey`

### 更新归档配置

`PUT /datasets/{dataset_id}/data-mgmt/logs/retention` · 认证：`apikey`

### 查询同步日志（分页）

`GET /datasets/{dataset_id}/data-mgmt/logs/sync` · 认证：`apikey`

查询同步日志，支持分页。`status_filter` 取 `success`（状态码 < 400）或 `failed`（状态码 >= 400）。返回：`{ items: [...], total: N }`。

## 对账与修补

### 发起数据对账

`POST /datasets/{dataset_id}/data-mgmt/reconciliation` · 认证：`apikey`

输入：数据源 ID、对象类型（可选）、对账级别（`L1` / `L2` / `L3`）、过滤表达式（可选）、L3 采样率。

### 获取对账报告

`GET /datasets/{dataset_id}/data-mgmt/reconciliation/{task_id}` · 认证：`apikey`

### 执行数据修补

`POST /datasets/{dataset_id}/data-mgmt/repair` · 认证：`apikey`

输入：数据源 ID、修补类型（`patch_value` / `insert_missing` / `delete_orphan` / `delete_duplicate`）、类型名、记录键列表（可选，空为全部）。

### 生成修补计划（预览，不执行）

`POST /datasets/{dataset_id}/data-mgmt/repair/plan` · 认证：`apikey`

输入对账任务 ID（`reconciliation_task_id`），返回修补计划。

## 建模变更管理

### 检测建模变更

`POST /datasets/{dataset_id}/data-mgmt/schema-diff` · 认证：`apikey`

对比当前本体模型与上次快照，返回变更列表。输入：新旧对象类型与 Link 类型定义（旧定义为空时从数据库读取当前模型）。

### 根据变更生成修复任务

`POST /datasets/{dataset_id}/data-mgmt/schema-diff/generate-tasks` · 认证：`apikey`

输入：`schema-diff` 返回的变更列表、数据源 ID（可选）。

### 列出待处理的本体建模变更

`GET /datasets/{dataset_id}/data-mgmt/schema-changes` · 认证：`apikey`

### 应用本体建模变更到映射规则和图数据

`POST /datasets/{dataset_id}/data-mgmt/schema-changes/apply` · 认证：`apikey`

### 忽略本体建模变更

`POST /datasets/{dataset_id}/data-mgmt/schema-changes/{change_id}/ignore` · 认证：`apikey`

### 检测并记录本体类型变更

`POST /datasets/{dataset_id}/data-mgmt/schema-changes/detect` · 认证：`apikey`

输入：旧类型定义与新类型定义（对象类型 JSON）。

### 应用映射规则变更到图数据

`POST /datasets/{dataset_id}/data-mgmt/mapping-changes/apply` · 认证：`apikey`

修改字段映射的源字段/转换表达式，或修改 Link 映射/对象映射配置后，调用此接口刷新图数据。输入示例：

```json
{
    "data_source_id": 1,
    "changes": [
        {"type": "field_mapping_update", "object_type": "Customer", "property": "level"},
        {"type": "link_mapping_update", "link_type": "assigned_to"},
        {"type": "object_mapping_update", "object_type": "Customer"}
    ]
}
```

## 分区管理

### 创建分区配置

`POST /datasets/{dataset_id}/data-mgmt/partition-config` · 认证：`apikey`

### 获取分区配置（按 data_source_id）

`GET /datasets/{dataset_id}/data-mgmt/partition-config` · 认证：`apikey`

### 更新分区配置

`PATCH /datasets/{dataset_id}/data-mgmt/partition-config/{config_id}` · 认证：`apikey`

### 删除分区配置

`DELETE /datasets/{dataset_id}/data-mgmt/partition-config/{config_id}` · 认证：`apikey`

### 列出分区实例

`GET /datasets/{dataset_id}/data-mgmt/partitions` · 认证：`apikey`

### 删除分区实例

`DELETE /datasets/{dataset_id}/data-mgmt/partitions/{partition_id}` · 认证：`apikey`

### 获取分区统计信息

`GET /datasets/{dataset_id}/data-mgmt/partitions/stats` · 认证：`apikey`

## 跨图查询

### 跨图查询对象

`GET /datasets/{dataset_id}/data-mgmt/multi-graph/objects/{object_type}` · 认证：`apikey`

自动路由到相关分区图，并行查询后合并去重。`filters` 为 JSON 字符串，如 `{"p_ts__gte": "2025-03-01"}`。

### 跨图查询链接

`GET /datasets/{dataset_id}/data-mgmt/multi-graph/links/{link_type}` · 认证：`apikey`

### 跨图统计对象数量

`GET /datasets/{dataset_id}/data-mgmt/multi-graph/count/{object_type}` · 认证：`apikey`

## 大批量导入与 DDL 变更

### 触发大批量流式导入

`POST /datasets/{dataset_id}/data-mgmt/sync/bulk-import` · 认证：`apikey`

从数据源流式读取，经分区路由后写入图数据库。输入：数据源 ID、对象类型（可选）、Link 类型（可选）、批大小（可选）。

### 保存源表 Schema 快照

`POST /datasets/{dataset_id}/data-mgmt/ddl/snapshot` · 认证：`apikey`

输入：`{"data_source_id": 1}`。

### 检测源表 DDL 变更

`POST /datasets/{dataset_id}/data-mgmt/ddl/detect` · 认证：`apikey`

输入：`{"data_source_id": 1}`。返回变更列表与建议操作。

### 查询 DDL 变更历史

`GET /datasets/{dataset_id}/data-mgmt/ddl/history` · 认证：`apikey`
