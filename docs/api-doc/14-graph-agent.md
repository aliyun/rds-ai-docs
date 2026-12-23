# 沙箱代理 Agent

Knowledge Graph 沙箱代理接口：任务执行、会话管理、会话日志、沙箱状态、环境变量、对话管理、记忆管理与注入文件配置。

基础路径：`/rag/v1`（或 `/rag`），下列路径均相对基础路径，认证使用 `apikey`。认证与权限说明见 [Knowledge Graph API 概览](06-graph.md)。Agent 概念见 Knowledge Graph 章节的[创建与发布 Agent](../knowledge-graph/08-agents.md)。

## 任务与会话

### 执行任务

`POST /datasets/{dataset_id}/agent/task` · 认证：`apikey`

### 列出会话

`GET /agent/sessions` · 认证：`apikey`

### 中断会话

`POST /datasets/{dataset_id}/agent/sessions/interrupt` · 认证：`apikey`

软取消当前轮次。通过 `session_id` 或 `archive_id` 定位会话（二者恰好提供一个）。

### 销毁会话

`POST /datasets/{dataset_id}/agent/sessions/teardown` · 认证：`apikey`

终止沙箱，可选持久化归档。通过 `session_id` 或 `archive_id` 定位会话。

### 关闭会话

`POST /datasets/{dataset_id}/agent/sessions/close` · 认证：`apikey`

关闭会话，不持久化归档。通过 `session_id` 或 `archive_id` 定位会话。

### 重置会话

`POST /datasets/{dataset_id}/agent/sessions/reset` · 认证：`apikey`

开始新的会话日志，不删除归档历史。空闲的活跃会话会被终止，同一 `archive_id` 的后续请求将开始新会话。归档历史（存储、数据库记录和对话）保留；如需彻底清除，使用清除归档接口。

请求体：`{"archive_id": "<归档 ID>"}`

### 清除归档

`POST /datasets/{dataset_id}/agent/sessions/clear` · 认证：`apikey`

删除全部持久化归档数据（存储、数据库和对话），不可恢复。该 `archive_id` 没有可清除的数据时返回 404。

请求体：`{"archive_id": "<归档 ID>"}`

## 会话日志

### 列出归档会话日志

`GET /agent/archive/session-logs` · 认证：`apikey`

按 `archive_id` 列出会话日志，自动解析所属数据集。

### 获取归档会话日志

`GET /agent/archive/session-log` · 认证：`apikey`

按 `archive_id` 获取单条会话日志，自动解析所属数据集。

## 沙箱状态与技能

### 检查沙箱状态

`GET /agent/sandbox/check` · 认证：`apikey`

检查沙箱基础设施是否就绪（是否存在可用的沙箱模板）。就绪时返回模板列表；未就绪时返回原因（如 `no_templates`）。

### 列出可用技能

`GET /datasets/{dataset_id}/agent/available-skills` · 认证：`apikey`

列出将注入当前数据集沙箱的技能集，附带展示元数据。同名技能以当前数据集优先。

## 环境变量

### 列出环境变量

`GET /agent/env` · 认证：`apikey`

### 创建或更新环境变量

`POST /agent/env` · 认证：`apikey`

### 删除环境变量

`DELETE /agent/env/{key}` · 认证：`apikey`

## UI 状态

### 保存 UI 状态

`PUT /datasets/{dataset_id}/agent/ui-state` · 认证：`apikey`

保存前端对话 UI 状态（对话消息、标题等）到存储。请求体为原始 JSON。

### 读取 UI 状态

`GET /datasets/{dataset_id}/agent/ui-state` · 认证：`apikey`

从存储读取前端对话 UI 状态。

## 对话管理

### 创建对话

`POST /agent/conversations` · 认证：`apikey`

创建对话元数据。

### 列出对话

`GET /agent/conversations` · 认证：`apikey`

列出数据集的对话元数据，按更新时间降序排列。

### 获取对话

`GET /agent/conversations/{conversation_id}` · 认证：`apikey`

获取单条对话元数据。

### 更新对话

`PUT /agent/conversations/{conversation_id}` · 认证：`apikey`

更新对话元数据，可更新字段：标题、`session_id`、`archive_id`、状态、消息数。

### 删除对话

`DELETE /agent/conversations/{conversation_id}` · 认证：`apikey`

删除对话元数据（软删除，状态置为 `closed`）。

## 沙箱日志

### 查询沙箱日志（全局）

`GET /agent/logs` · 认证：`apikey`

### 查询沙箱日志（数据集）

`GET /datasets/{dataset_id}/agent/logs` · 认证：`apikey`

## 记忆管理（归档级）

### 记忆暂存统计

`GET /datasets/{dataset_id}/agent/archives/{archive_id}/memory/staging/summary` · 认证：`apikey`

获取记忆暂存候选统计，按候选类型与状态分组。

### 列出记忆暂存候选

`GET /datasets/{dataset_id}/agent/archives/{archive_id}/memory/staging` · 认证：`apikey`

列出归档的记忆暂存候选。默认返回待处理（pending）状态，可指定 promoted、discarded、expired 或 all。

### 记忆召回调试

`POST /datasets/{dataset_id}/agent/archives/{archive_id}/memory/recall-debug` · 认证：`apikey`

返回结构化的记忆召回跟踪信息，用于调试。

### 记忆概览

`GET /datasets/{dataset_id}/agent/archives/{archive_id}/memory/overview` · 认证：`apikey`

记忆数据集概览：图统计与暂存统计。

### 提升记忆暂存候选

`POST /datasets/{dataset_id}/agent/archives/{archive_id}/memory/staging/{staging_id}/promote` · 认证：`apikey`

将暂存候选提升到记忆数据集。跨归档操作会被拒绝。

### 丢弃记忆暂存候选

`POST /datasets/{dataset_id}/agent/archives/{archive_id}/memory/staging/{staging_id}/discard` · 认证：`apikey`

软删除暂存候选。

### 重新应用记忆模板

`POST /datasets/{dataset_id}/agent/archives/{archive_id}/memory/reapply-template` · 认证：`apikey`

重新应用记忆模板以补充新类型。幂等：已存在的类型自动跳过，不修改或删除已有对象和链接。

### 发现记忆 Schema

`POST /datasets/{dataset_id}/agent/archives/{archive_id}/memory/discover-schema` · 认证：`apikey`

手动 Schema 发现：分析文本，在当前 Schema 不足时建议新的对象类型/链接类型。建议进入暂存区待处理，不自动注册。需要提供 `model_name` 和 `api_key`。

### 记忆链

`GET /datasets/{dataset_id}/agent/archives/{archive_id}/memory/chains` · 认证：`apikey`

### 清除记忆

`POST /datasets/{dataset_id}/agent/archives/{archive_id}/memory/purge` · 认证：`apikey`

### 获取记忆固化开关

`GET /datasets/{dataset_id}/agent/archives/{archive_id}/memory/consolidation` · 认证：`apikey`

### 设置记忆固化开关

`PATCH /datasets/{dataset_id}/agent/archives/{archive_id}/memory/consolidation` · 认证：`apikey`

## 记忆管理（全局）

### 列出记忆暂存候选（按归档）

`GET /agent/memory/staging` · 认证：`apikey`

### 记忆暂存统计（按归档）

`GET /agent/memory/staging/summary` · 认证：`apikey`

### 提升记忆暂存候选（按归档）

`POST /agent/memory/staging/promote` · 认证：`apikey`

### 丢弃记忆暂存候选（按归档）

`POST /agent/memory/staging/discard` · 认证：`apikey`

### 记忆召回调试（按归档）

`POST /agent/memory/recall-debug` · 认证：`apikey`

### 记忆概览（按归档）

`GET /agent/memory/overview` · 认证：`apikey`

## 注入文件配置

### 读取全局注入文件配置

`GET /agent/settings` · 认证：`apikey`

### 更新全局注入文件配置

`PUT /agent/settings` · 认证：`apikey`

更新全局注入文件配置，下一个新建沙箱或冷重启时生效。JSON 文件使用 `application/json` 请求体；文本文件使用 `text/plain` 请求体，空文本表示删除配置。请求体最大 64 KB。

### 读取归档级注入文件配置

`GET /datasets/{dataset_id}/agent/settings` · 认证：`apikey`

### 设置归档级注入文件配置

`PUT /datasets/{dataset_id}/agent/settings` · 认证：`apikey`

设置归档级注入文件覆盖，该归档的下一轮次生效。JSON 文件使用 `application/json` 请求体；文本文件使用 `text/plain` 请求体，空文本表示删除覆盖。请求体最大 64 KB。

### 删除归档级注入文件配置

`DELETE /datasets/{dataset_id}/agent/settings` · 认证：`apikey`

删除归档级文件覆盖，回退到全局配置。
