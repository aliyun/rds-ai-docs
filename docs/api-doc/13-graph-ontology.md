# Ontology 本体

Knowledge Graph 本体接口：ORBAC 授权、对象/链接/动作类型定义、对象与链接实例管理、图遍历与路径查找、动作执行、自动本体建模、数据同步触发器、建模模板与技能生成。

基础路径：`/rag/v1`（或 `/rag`），下列路径均相对基础路径，认证使用 `apikey`。认证与权限说明见 [Knowledge Graph API 概览](06-graph.md)。本体建模概念见 Knowledge Graph 章节的[构建业务模型](../knowledge-graph/06-ontology.md)。

!!! note "权限级别"
    本页接口标注的 READ / WRITE / ADMIN 为本体操作的权限级别要求。

## ORBAC 授权

### 批量授权 ORBAC mapping

`POST /datasets/{dataset_id}/orbac/mappings` · 认证：`apikey`

### 查询 ORBAC mapping

`GET /datasets/{dataset_id}/orbac/mappings` · 认证：`apikey`

### 批量撤销 ORBAC mapping

`DELETE /datasets/{dataset_id}/orbac/mappings` · 认证：`apikey`

### 从外部源同步 ORBAC mapping

`POST /datasets/{dataset_id}/orbac/mappings/sync` · 认证：`apikey`

### 查询当前用户 ORBAC scopes

`GET /datasets/{dataset_id}/orbac/my-scopes` · 认证：`apikey`

## 对象类型

### 注册对象类型

`POST /datasets/{dataset_id}/ontology/object-types` · 认证：`apikey`

注册新的对象类型。需要 WRITE 权限。

### 列出所有对象类型

`GET /datasets/{dataset_id}/ontology/object-types` · 认证：`apikey`

列出所有已注册的对象类型。需要 READ 权限。

### 获取对象类型定义

`GET /datasets/{dataset_id}/ontology/object-types/{type_name}` · 认证：`apikey`

获取指定对象类型的定义。需要 READ 权限。

### 更新对象类型

`PATCH /datasets/{dataset_id}/ontology/object-types/{type_name}` · 认证：`apikey`

更新对象类型的元数据。需要 WRITE 权限。

### 删除对象类型

`DELETE /datasets/{dataset_id}/ontology/object-types/{type_name}` · 认证：`apikey`

删除对象类型。需要 ADMIN 权限。

## 链接类型

### 注册链接类型

`POST /datasets/{dataset_id}/ontology/link-types` · 认证：`apikey`

注册新的链接类型。需要 WRITE 权限。

### 列出所有链接类型

`GET /datasets/{dataset_id}/ontology/link-types` · 认证：`apikey`

列出所有已注册的链接类型。需要 READ 权限。

### 获取链接类型定义

`GET /datasets/{dataset_id}/ontology/link-types/{type_name}` · 认证：`apikey`

获取指定链接类型的定义。需要 READ 权限。

### 更新链接类型

`PATCH /datasets/{dataset_id}/ontology/link-types/{type_name}` · 认证：`apikey`

更新链接类型的元数据（如追加属性）。需要 WRITE 权限。

### 删除链接类型

`DELETE /datasets/{dataset_id}/ontology/link-types/{type_name}` · 认证：`apikey`

删除链接类型。需要 ADMIN 权限。

## 动作类型

### 注册动作类型

`POST /datasets/{dataset_id}/ontology/action-types` · 认证：`apikey`

注册新的动作类型。需要 ADMIN 权限（敏感操作，可能包含 webhook 配置）。

### 列出所有动作类型

`GET /datasets/{dataset_id}/ontology/action-types` · 认证：`apikey`

列出所有已注册的动作类型。需要 READ 权限。

### 获取动作类型定义

`GET /datasets/{dataset_id}/ontology/action-types/{type_name}` · 认证：`apikey`

获取指定动作类型的定义。需要 READ 权限。

### 更新动作类型

`PATCH /datasets/{dataset_id}/ontology/action-types/{type_name}` · 认证：`apikey`

更新动作类型。需要 ADMIN 权限（敏感操作）。

### 删除动作类型

`DELETE /datasets/{dataset_id}/ontology/action-types/{type_name}` · 认证：`apikey`

删除动作类型。需要 ADMIN 权限。

## 对象实例

### 批量 upsert 对象

`POST /datasets/{dataset_id}/ontology/objects/batch-upsert` · 认证：`apikey`

批量 upsert 对象实例。需要 WRITE 权限。

### 创建对象

`POST /datasets/{dataset_id}/ontology/objects/{object_type}` · 认证：`apikey`

创建对象实例。需要 WRITE 权限。

### 查询对象列表

`GET /datasets/{dataset_id}/ontology/objects/{object_type}` · 认证：`apikey`

查询指定类型的对象列表。需要 READ 权限。

支持 `filters` 对对象属性进行服务端过滤：

- 精确匹配：`{"store_code": "S001"}`
- 范围过滤：`{"create_time__gte": "2026-03-16", "create_time__lt": "2026-03-17"}`
- 支持后缀：`__gte`（>=）、`__gt`（>）、`__lte`（<=）、`__lt`（<）

### 高级查询对象列表

`POST /datasets/{dataset_id}/ontology/objects/{object_type}/query` · 认证：`apikey`

通过 POST 请求体查询对象列表。需要 READ 权限。用于大 ID 列表、复杂过滤和字段投影，避免 GET 查询字符串长度限制。

### 查询对象 ID 列表（轻量级）

`GET /datasets/{dataset_id}/ontology/objects/{object_type}/ids` · 认证：`apikey`

只返回匹配对象的 ID 列表，无排序无分页，用于预过滤场景。

### 按字段去重查询对象值

`GET /datasets/{dataset_id}/ontology/objects/{object_type}/distinct` · 认证：`apikey`

返回指定对象类型下某字段的去重值列表。需要 READ 权限。用于预过滤等需要按字段去重取候选集的场景，在服务端一次查询完成去重。

### 查询已软删除的对象

`GET /datasets/{dataset_id}/ontology/objects/{object_type}/deleted` · 认证：`apikey`

查询已软删除的对象列表。需要 READ 权限。

### 获取对象

`GET /datasets/{dataset_id}/ontology/objects/{object_type}/{object_id}` · 认证：`apikey`

获取单个对象实例。需要 READ 权限。

### 更新对象

`PATCH /datasets/{dataset_id}/ontology/objects/{object_type}/{object_id}` · 认证：`apikey`

更新对象属性。需要 WRITE 权限。

### 删除对象

`DELETE /datasets/{dataset_id}/ontology/objects/{object_type}/{object_id}` · 认证：`apikey`

删除对象实例。需要 WRITE 权限。支持 `soft_delete=true` 进行软删除。

### 恢复软删除的对象

`POST /datasets/{dataset_id}/ontology/objects/{object_type}/{object_id}/restore` · 认证：`apikey`

恢复软删除的对象实例。需要 WRITE 权限。

### 清理过期的软删除对象

`DELETE /datasets/{dataset_id}/ontology/objects/purge-expired` · 认证：`apikey`

物理删除所有已过期的软删除对象。需要 WRITE 权限。

## 链接管理

### 创建链接

`POST /datasets/{dataset_id}/ontology/links` · 认证：`apikey`

创建链接。需要 WRITE 权限。

### 批量创建链接

`POST /datasets/{dataset_id}/ontology/links/batch` · 认证：`apikey`

批量创建链接。需要 WRITE 权限。

### 查询链接

`GET /datasets/{dataset_id}/ontology/links/{link_type}` · 认证：`apikey`

查询指定类型的链接。需要 READ 权限。

支持 `target_filters` 对目标节点进行服务端过滤，避免客户端拉取全量数据：

- 精确匹配：`{"source": "web"}`
- 范围过滤：`{"follow_time__gte": "2026-03-03", "follow_time__lt": "2026-03-04"}`
- 支持后缀：`__gte`（>=）、`__gt`（>）、`__lte`（<=）、`__lt`（<）

### 按起点终点删除链接

`DELETE /datasets/{dataset_id}/ontology/links/{link_type}` · 认证：`apikey`

按 `source_id` 和 `target_id` 删除链接，适用于仅知道起点和终点的场景。需要 WRITE 权限。

### 链接聚合

`POST /datasets/{dataset_id}/ontology/links/{link_type}/aggregate` · 认证：`apikey`

在服务端按链接两端节点属性聚合，可选物化为结果集。需要 READ 权限。

### 按 link_id 删除链接

`DELETE /datasets/{dataset_id}/ontology/links/{link_type}/{link_id}` · 认证：`apikey`

按链接 ID（UUID）删除链接。需要 WRITE 权限。

## 物化结果集

### 查询物化结果集

`GET /datasets/{dataset_id}/ontology/result-sets/{set_id}` · 认证：`apikey`

### 删除物化结果集

`DELETE /datasets/{dataset_id}/ontology/result-sets/{set_id}` · 认证：`apikey`

### 物化对象 ID 结果集

`POST /datasets/{dataset_id}/ontology/result-sets/object-graph-ids` · 认证：`apikey`

按对象过滤生成对象 ID 结果集，用于加速链接查询。

### 批量删除物化结果集

`POST /datasets/{dataset_id}/ontology/result-sets/delete-batch` · 认证：`apikey`

### 清理过期物化结果集

`POST /datasets/{dataset_id}/ontology/result-sets/cleanup-expired` · 认证：`apikey`

## 图索引与遍历

### 补齐边表遍历索引

`POST /datasets/{dataset_id}/ontology/graph/ensure-link-indexes` · 认证：`apikey`

### 图遍历

`POST /datasets/{dataset_id}/ontology/graph/traverse` · 认证：`apikey`

执行图遍历。需要 READ 权限。

### 批量图遍历

`POST /datasets/{dataset_id}/ontology/graph/traverse/batch` · 认证：`apikey`

一次 HTTP 请求执行多个图遍历。

### 路径查找

`POST /datasets/{dataset_id}/ontology/graph/path` · 认证：`apikey`

查找两个对象之间的路径。需要 READ 权限。分区模式下自动定位起始对象所在的分区图执行路径查找。

### 图统计信息

`GET /datasets/{dataset_id}/ontology/graph/stats` · 认证：`apikey`

获取图统计信息。需要 READ 权限。分区模式下聚合所有分区图。

### 获取知识图谱数据

`GET /datasets/{dataset_id}/ontology/graph/knowledge` · 认证：`apikey`

获取知识图谱数据（节点和边），用于前端可视化展示。需要 READ 权限。返回格式与标准知识图谱 API 兼容。

## 场景验证

### DB 下推场景验证

`POST /datasets/{dataset_id}/ontology/scenarios/validate` · 认证：`apikey`

将场景 DSL 编译到数据库执行，只返回匹配的对象 ID。

### 创建 DB 下推场景验证任务

`POST /datasets/{dataset_id}/ontology/scenarios/validate/jobs` · 认证：`apikey`

### 查询 DB 下推场景验证任务状态

`GET /datasets/{dataset_id}/ontology/scenarios/validate/jobs/{job_id}` · 认证：`apikey`

### 分页查询 DB 下推场景验证任务结果

`GET /datasets/{dataset_id}/ontology/scenarios/validate/jobs/{job_id}/results` · 认证：`apikey`

## 动作执行

### 执行动作

`POST /datasets/{dataset_id}/ontology/actions/{action_type}/execute` · 认证：`apikey`

执行动作。需要 ADMIN 权限（敏感操作；外部 Runner 模式下仅创建或确认执行记录）。

### 确认动作

`POST /datasets/{dataset_id}/ontology/actions/{action_id}/confirm` · 认证：`apikey`

确认待确认的动作。需要 ADMIN 权限。

### 上报动作执行结果（外部 Runner）

`POST /datasets/{dataset_id}/ontology/actions/{action_id}/report` · 认证：`apikey`

外部 Runner 上报执行结果，服务端按声明的效果受控回写本体图。需要 ADMIN 权限。

### 取消动作

`POST /datasets/{dataset_id}/ontology/actions/{action_id}/cancel` · 认证：`apikey`

取消待确认的动作。需要 ADMIN 权限。

### 获取动作执行历史

`GET /datasets/{dataset_id}/ontology/actions/history` · 认证：`apikey`

获取动作执行历史。需要 READ 权限。

## 自动本体建模

### 提交异步自动本体建模任务

`POST /datasets/{dataset_id}/ontology/auto-model/tasks` · 认证：`apikey`

### 提交异步本体精炼任务

`POST /datasets/{dataset_id}/ontology/auto-model/refine/tasks` · 认证：`apikey`

### 查询异步自动建模任务状态

`GET /datasets/{dataset_id}/ontology/auto-model/tasks/{task_id}` · 认证：`apikey`

### 获取异步自动建模任务结果

`GET /datasets/{dataset_id}/ontology/auto-model/tasks/{task_id}/result` · 认证：`apikey`

### 自动本体建模

`POST /datasets/{dataset_id}/ontology/auto-model` · 认证：`apikey`

从外部 PostgreSQL 数据库自动推断本体定义。

返回 NDJSON 流式响应（每行一个 JSON），消息类型：

- `{"type": "phase", "phase": "..."}`：阶段通知
- `{"type": "heartbeat"}`：心跳保活（每 15 秒）
- `{"type": "result_start" / "result_chunk" / "result_end"}`：分片最终结果
- `{"type": "error", "detail": "..."}`：错误

### 精炼本体定义

`POST /datasets/{dataset_id}/ontology/auto-model/refine` · 认证：`apikey`

根据自然语言指令精炼本体定义。返回 NDJSON 流式响应，消息类型与自动本体建模一致（阶段通知、心跳、分片结果、错误）。

### 编译检查本体定义

`POST /datasets/{dataset_id}/ontology/auto-model/compile` · 认证：`apikey`

对自动建模/精炼的本体结果执行编译检查，返回结构化编译报告（ok/errors/warnings）。需要 ADMIN 权限。

### 确认并物化自动建模候选

`POST /datasets/{dataset_id}/ontology/auto-model/materialize` · 认证：`apikey`

将人工确认的建模候选物化为可执行映射元数据。只处理当前自动建模结果中已完成验证、需要人工确认的候选，不重新调用 LLM，也不重新内省数据库。

### 批量注册本体定义（NDJSON 流式）

`POST /datasets/{dataset_id}/ontology/auto-model/batch-register` · 认证：`apikey`

将自动建模生成的本体定义批量注册到当前数据集，按依赖顺序注册：对象类型 → 链接类型 → 动作类型。需要 ADMIN 权限。

返回 NDJSON 流式响应（每行一个 JSON），消息类型：

- `{"type": "phase", "phase": "...", "progress": {current, total}}`：注册进度
- `{"type": "heartbeat"}`：心跳保活（每 10 秒）
- `{"type": "result", "data": {...}}`：最终结果
- `{"type": "error", "detail": "..."}`：错误

### 启动数据同步后台任务

`POST /datasets/{dataset_id}/ontology/auto-model/data-sync` · 认证：`apikey`

启动后台数据同步任务，立即返回任务 ID，使用查询数据同步任务进度接口轮询。需要 ADMIN 权限。

### 查询数据同步任务进度

`GET /datasets/{dataset_id}/ontology/auto-model/data-sync/{task_id}` · 认证：`apikey`

查询后台数据同步任务的实时进度。

## 数据同步触发器

### 预览将要安装的触发器（不执行）

`POST /datasets/{dataset_id}/ontology/data-sync/preview-triggers` · 认证：`apikey`

预览将要安装的触发器信息，包括每个表的映射关系（源表 → 本体类型）、每个触发器的 DDL SQL 和主键列信息。不执行任何 DDL，仅返回预览数据。

### 安装 changelog 触发器到源数据库

`POST /datasets/{dataset_id}/ontology/data-sync/setup-triggers` · 认证：`apikey`

在源 PostgreSQL 数据库上安装 changelog 表和 AFTER 触发器。触发器将源表的 INSERT/UPDATE/DELETE 变更写入 changelog 表，供增量同步消费。需要 ADMIN 权限。

### 卸载 changelog 触发器

`DELETE /datasets/{dataset_id}/ontology/data-sync/setup-triggers` · 认证：`apikey`

移除源数据库上的全部 changelog 触发器和 changelog 表。

### 启动增量数据同步后台任务

`POST /datasets/{dataset_id}/ontology/data-sync/incremental` · 认证：`apikey`

消费 changelog 表执行增量同步，使用查询数据同步任务进度接口轮询。需要 ADMIN 权限。

### 查询数据同步状态

`GET /datasets/{dataset_id}/ontology/data-sync/status` · 认证：`apikey`

获取增量同步的配置状态，包括水位（watermark）和触发器安装情况。

## 建模模板

### 列出可用的建模模板

`GET /ontology/templates` · 认证：`apikey`

列出所有可用的本体建模模板。

### 一键应用建模模板

`POST /datasets/{dataset_id}/ontology/templates/{template_id}/apply` · 认证：`apikey`

将预定义建模模板一键应用到当前数据集，按依赖顺序注册：对象类型 → 链接类型 → 动作类型，已存在的类型自动跳过。需要 ADMIN 权限。

## 技能生成

### 启动从 Ontology 建模生成 Agent Skill 的后台任务

`POST /datasets/{dataset_id}/ontology/generate-skill` · 认证：`apikey`

启动后台技能生成任务，立即返回任务 ID，通过查询任务状态接口轮询。

### 下载生成的 Skill ZIP 包（不发布）

`GET /datasets/{dataset_id}/ontology/generate-skill/download` · 认证：`apikey`

生成技能 ZIP 包并以文件流返回，不发布到技能库。适用于需要先预览或手动调整后再上传的场景。

### 查询 Skill 生成后台任务状态

`GET /datasets/{dataset_id}/ontology/generate-skill/{task_id}` · 认证：`apikey`
