---
title: 调用约定
---

# 调用约定

## 结果包络

所有工具返回统一包络，同时位于 MCP `content` 文本与 `structuredContent`：

成功：

```json
{"ok": true, "data": {}, "meta": {"request_id": "...", "catalog_version": "..."}}
```

失败（MCP 层同时置 `isError: true`）：

```json
{"ok": false, "error": {"code": "RESOURCE_NOT_ACCESSIBLE", "message": "...", "retryable": false}, "meta": {"request_id": "...", "catalog_version": "..."}}
```

- `meta.request_id`/`catalog_version`：请求与目录版本标识。
- `meta.audit_status`：仅当审计后记录未确认时出现（`pending`/`unknown`）；执行结果无论成败均保留。
- 错误只包含白名单字段，不携带上游原始响应、堆栈或凭据。

## 输出预算

单工具输出有字节预算（最大 1 MiB）。超预算整体返回 `OUTPUT_LIMIT_EXCEEDED`，不截断 JSON；遇到时收窄查询范围（如减小 `limit`）后重试。

## 分页

- 两种分页制式：`page`/`page_size`（page 从 1 开始）与 `limit`/`offset`（offset 从 0 开始）；具体工具用其一，不混用，范围以 `inputSchema` 为准。
- KG 数据集列表与结构化读取的 `total`/`has_more` 恒为 `null`：短页不证明数据完整，不要据此推断总量。

## 错误码

| 错误码 | 含义 | 可重试 |
|---|---|---|
| `INVALID_ARGUMENT` | 工具参数无效（未知字段、越界等） | 否 |
| `AUTHENTICATION_REQUIRED` | 缺少凭据或后端凭据过期 | 否 |
| `RESOURCE_NOT_ACCESSIBLE` | 目标资源不存在或不可访问 | 否 |
| `RATE_LIMITED` | 后端限流 | 是（退避后） |
| `TIMEOUT` | 后端请求超出时间预算 | 是 |
| `CANCELLED` | 请求被取消 | 否 |
| `BACKEND_UNAVAILABLE` | 后端不可用 | 是 |
| `OUTCOME_UNKNOWN` | 操作可能已提交，结果未知 | 否（先回读） |
| `AUDIT_UNAVAILABLE` | 审计确认不可用，操作未执行 | 否 |
| `OUTPUT_LIMIT_EXCEEDED` | 输出超出预算 | 否（收窄范围） |

## 写入恢复与幂等

- 治理写单次发送，平台不做自动网络重试。
- 返回 `OUTCOME_UNKNOWN` 时写入可能已生效：先用对应读工具（如 `kg_dataset_get`、`agent_get`、`eval_set_get`）回读确认状态，再决定下一步，不要盲目重发。
- 幂等键（如 `eval_set_publish` 的 `request_key`、`kg_modeling_turn_start` 的 `request_id`）同参只重放原受理回执，不启动第二次执行；不要用同一键发送不同参数。
- CAS 冲突（如 `expected_revision`/`expected_version` 不匹配）会携带当前版本；回读后基于最新状态修订，不自动以旧版本覆盖。

## 审计

- 治理写（数据集/类型治理、Agent 定义治理、建模 apply、特权 SQL 等）执行前需审计确认；审计不可用时返回 `AUDIT_UNAVAILABLE` 且不执行。
- `meta.audit_status` 为 `pending`/`unknown` 表示审计后记录未确认，执行结果本身保留。

## 凭证安全

- service key 只经 `apikey` 请求头携带；工具参数不接受任何凭据，也不能覆盖身份头。
- 不把 service key 写入代码仓库、日志、浏览器/前端代码或下游执行代码；详见[连接与验证](02-connection.md)。
