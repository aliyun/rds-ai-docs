---
title: 工具参考
---

# 工具参考

工具目录固定且版本化。本页按模块列出当前可用工具与关键约束；**精确输入参数与输出字段以 `tools/list` 返回的 `inputSchema`/`outputSchema` 为准**。所有工具输入拒绝未知字段；资源 ID（如 `dataset_id`、`agent_id`）是资源选择器，不是身份凭据。

## platform：身份与自描述

| 工具 | 用途 |
|---|---|
| `platform_hello` | 连通性测试，返回固定文本 `hello`；不读取身份、环境或业务数据 |
| `platform_whoami` | 返回当前身份类型（developer）、实例标识与主体；不返回密钥或原始 claims |
| `platform_capabilities` | 返回目录版本（`catalog_version`）、工具分组与数量、后端契约版本；不是实时健康承诺 |

## kg：知识图谱

### 数据集元信息

| 工具 | 用途 |
|---|---|
| `kg_datasets_list` | 分页列出数据集（`page`/`page_size`）；不返回模型/源密钥配置 |
| `kg_dataset_get` | 读取单个数据集公开元信息（`dataset_id`） |

### 结构化读取

| 工具 | 用途 |
|---|---|
| `kg_schema_get` | 读取本体类型定义，可选 object/link/action 族；组合读取非原子 |
| `kg_objects_query` | 按类型与结构化过滤器查询对象 |
| `kg_object_get` | 读取单个对象 |
| `kg_links_list` | 按链接类型列出链接 |
| `kg_graph_traverse` | 图遍历（起点、方向、深度/条数上限） |
| `kg_graph_path` | 两点间有界路径查询 |

约束：

- 过滤器当前仅支持等值/IN；`limit` 范围 1..1000。
- `total`/`has_more` 恒为 `null`：短页不证明数据完整，不要据此推断总量。
- action 类型只返回身份字段（name/display_name/description），不返回可执行定义。

### 自动化建模

会话与源：

| 工具 | 用途 |
|---|---|
| `kg_modeling_session_create` | 创建建模会话；无幂等键，重试会创建新会话 |
| `kg_modeling_session_get` | 读取会话状态 |
| `kg_modeling_session_sources` | 列出会话绑定的数据源 |
| `kg_modeling_session_catalog` | 读取会话源目录 |
| `kg_modeling_introspect` | 源结构内省 |
| `kg_modeling_candidates_list` | 列出建模候选类型 |
| `kg_modeling_candidate_resources` | 读取候选关联资源 |

轮次与草稿：

| 工具 | 用途 |
|---|---|
| `kg_modeling_turn_start` | 发起建模轮次；按 `request_id` 去重，复用同一 id 会重放原轮次；仅生成草稿，不自动 apply |
| `kg_modeling_turn_get` | 读取轮次进度与结果；`turn_start` 受理后须用本工具回读 |
| `kg_modeling_drafts_list` | 列出模型草稿 |
| `kg_modeling_draft_get` | 读取模型草稿 |
| `kg_modeling_draft_save` | 保存草稿（CAS `expected_version`；409 携带 `current_version`，回读后再修订） |
| `kg_modeling_draft_validate` | 草稿 lint 校验 |
| `kg_modeling_draft_prove` | 草稿一致性试证；会读取绑定的客户源数据库 |
| `kg_modeling_schema_validate` | Schema 编译校验 |

应用（apply）：

| 工具 | 用途 |
|---|---|
| `kg_modeling_apply_prepare` | 生成 apply 计划（治理写，审计前置） |
| `kg_modeling_apply_operations` | 读取 apply 计划的可执行项供审阅；计划有过期时间 |
| `kg_modeling_apply_run` | 执行 apply；要求显式非空 `confirmations` 确认清单，且只能是计划的 add-only 子集 |

### 数据集与类型治理

| 工具 | 用途 |
|---|---|
| `kg_dataset_create` | 创建数据集（`name`、`dataset_kind`、可选 `description`） |
| `kg_dataset_update` | 更新数据集描述（当前仅支持 `description`） |
| `kg_dataset_delete` | 删除数据集；以删除回执为准 |
| `kg_type_create` | 创建 object/link 类型；object 名 PascalCase，link 名 snake_case |
| `kg_type_update` | 更新类型定义（显式 patch 字段） |
| `kg_type_delete` | 删除类型 |

治理写审计前置；当前 update/delete 不接受 `expected_version`。

## agent：Agent 治理与评测

### 注册与定义治理

| 工具 | 用途 |
|---|---|
| `agent_list` | 列出注册 Agent（白名单投影，不含他人草稿/私有历史） |
| `agent_get` | 读取单个 Agent |
| `agent_definition_create` | 创建 Agent 草稿（治理写，审计前置） |
| `agent_definition_update` | 更新草稿（CAS revision） |
| `agent_version_freeze` | 冻结当前草稿为显式版本 |
| `agent_archive` | 归档 Agent（状态写） |
| `agent_permissions_get` | 读取 per-Agent 权限授予 |
| `agent_permissions_set` | 授予/撤销 per-Agent 权限；当前合同无服务端 CAS，并发写可能后写覆盖先写 |

Agent 版本发布、对话、任务执行与工作流工具不在当前目录。

### 日常评测

读取：

| 工具 | 用途 |
|---|---|
| `eval_sets_list` | 列出评测集 |
| `eval_set_get` | 读取评测集摘要与已发布版本摘要 |
| `eval_draft_get` | 读取评测集草稿 |
| `eval_run_check` | 评测运行预检（**不执行**；`passable=true` 只是预检报告） |
| `eval_state_get` | 读取 Agent 评测状态摘要 |
| `eval_results_get` | 读取单个 experiment 的结果（执行/判分分列） |

写入：

| 工具 | 用途 |
|---|---|
| `eval_set_create` | 创建评测集草稿（日常 v2） |
| `eval_draft_save` | 保存草稿（CAS `expected_revision`） |
| `eval_questions_import` | 按来源类型导入或采样评测题目 |
| `eval_set_publish` | 发布草稿为不可变内容版本（revision CAS + `request_key` 幂等；发布后比对回执 digest，不匹配返回 `OUTCOME_UNKNOWN`，不能回滚） |
| `eval_rating_set` | 人工改判单条 case 结果（CAS；仅终态且有成功输出的结果可改判） |
| `eval_run_cancel` | 请求取消 experiment（协作式取消，回读状态确认终态） |

`eval_run_start`/`eval_run_retry` 不提供：启动与重试运行使用 [ATK 日常评测](../toolkit/14-evaluation.md)。

## supabase：开发者操作

| 工具 | 用途 |
|---|---|
| `supabase_schema_inspect` | Schema 目录检查（固定 SELECT 模板；`sections` 取 tables/columns/indexes/policies/constraints，1–5 个；审计前置） |
| `supabase_sql_execute` | 执行 SQL（实例级特权操作，见下方警告；单次发送，无写重试） |
| `supabase_auth_users_list` | 分页列出 Auth 用户（最小投影） |
| `supabase_auth_user_get` | 读取单个 Auth 用户（不返回 token/密码） |
| `supabase_auth_user_invite` | 按邮箱邀请用户（不接受明文密码） |
| `supabase_auth_user_disable` | 封禁/解除封禁用户 |

!!! danger "supabase_sql_execute 是特权操作"

    - 使用 service key 经 `/pg/query` 执行，**绕过 RLS**；`SELECT` 不是只读保证，任意 SQL 都可能读出业务秘密。
    - 仅供受信开发者与获准的模型处理环境使用；不要将此能力授予代最终用户执行的 Agent。
    - 审计前置；单次发送，不自动写重试；结果未知时先回读。

## 暂不可用的工具

- **数据集授权治理**：当前目录可能列出 `kg_authorization_me`、`kg_access_policy_get/set`、`kg_users_list`、`kg_user_state_set`、`kg_roles_*`、`kg_groups_*`、`kg_bindings_*` 等工具，其后端接口尚未开放，调用返回 `RESOURCE_NOT_ACCESSIBLE`，请勿使用。
- **评测执行**：`eval_run_start`、`eval_run_retry` 未注册。
- **Agent 发布与运行**：`agent_version_publish`、对话/任务/workflow 工具不在当前目录。
- **KG 文档 RAG 与数据源**、**Supabase 行级 CRUD 与 Storage**：不在当前目录，替代入口见[概览](01-overview.md)的能力边界。

以上范围随目录版本变化，以 `tools/list` 与平台发布说明为准。
