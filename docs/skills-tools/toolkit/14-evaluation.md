---
title: 日常评测
---

# Agent 日常评测

`rds-atk evaluation-set` 管理平台评测集，配合 `agent evaluation` 完成日常评测闭环。对应 Skill：`rds-agent-eval`。评测与改进的产品口径见 Knowledge Graph 的[创建与发布 Agent](../../knowledge-graph/08-agents.md)。

## 前置

- 基础安装即含 `evaluation-set` / `agent`。
- 凭证：`RDS_AI_URL` + service key，见[凭证与身份](03-credentials.md)。
- 评测集是 principal-scoped，既不属于数据集也不属于 Agent；无 dataset/agent 参数。

## 评测集生命周期（v2）

```bash
rds-atk evaluation-set list|get|version|archive|usage
rds-atk evaluation-set create --json '{"format_version":2,...}'
rds-atk evaluation-set questions-import ...
rds-atk evaluation-set draft|draft-save ...
rds-atk evaluation-set draft-from-run --note "<...>"      # 从历史运行采样，写 question.expected
rds-atk evaluation-set publish ...                        # digest 必须来自 draft
```

- `create`/`save` 要求整数 `format_version:2`；`publish` 重读并匹配已审阅草稿后一次 POST（revision CAS 服务端）。
- `draft-from-run --note` 写 `question.expected` 用于判分，不自动复制原答案；新 revision 重复采样可能追加用例。
- 旧的 `import`/`precheck`/`prepare` 已移除，日常 v2 用 `check-run`/`run`，无旧命令重映射。

## 生题

```bash
rds-atk evaluation-set generation-start ...
rds-atk evaluation-set generation-get ...
rds-atk evaluation-set generation-batch ...     # 强制 request key + 模型成本披露（即使 --yes）
rds-atk evaluation-set generation-accept ...    # 仅追加到日常草稿
```

start 不调用生成模型；batch 有强制 request key 与 stderr 成本披露；accept 仅追加草稿。无自动续批、换键、重试或运行。

## 运行与改判

```bash
rds-atk evaluation-set check-run ...            # 运行前预检
rds-atk evaluation-set run ...                  # 启动评测（HTTP 200 受理 ≠ 执行完成）
rds-atk agent evaluation state ...
rds-atk agent evaluation experiment-results ... # 保留 cases/summary/execution，不重算
rds-atk agent evaluation experiment-rating ...  # 改判有效质量，不覆盖原始判定
rds-atk agent evaluation experiment-retry ...   # 独立子集运行
rds-atk agent evaluation experiment-action ...  # 仅 cancel
```

- 日常运行通过 `evaluation-set run` 启动；cancel 受理 `cancelling`（观察状态）与 `cancelled`（已终态）。
- rating/retry/run 的 HTTP 200 不是执行完成或发布受理。

- 复核评测质量时，请对照用例的预期结果查看实际执行记录；需要改判时使用 `experiment-rating`，保留原始判定。

## 相关页面

- [Agent](13-agent.md)
- [CLI 通用约定](06-cli-conventions.md)
- [创建与发布 Agent（Knowledge Graph）](../../knowledge-graph/08-agents.md)
- [Agent Runtime](../../agent-runtime/index.md)
