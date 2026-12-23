---
title: Agent
---

# Agent 注册、对话与任务

`rds-atk agent` 管理**全局** Agent 注册表（`/agents`）及其对话、任务与运行资产。对应 Skill：`rds-agent`（不含 `session` 与 `evaluation`）。Agent 创建与发布的产品口径见 Knowledge Graph 的[创建与发布 Agent](../../knowledge-graph/08-agents.md)；运行契约见 [Agent Runtime](../../agent-runtime/index.md)。

## 前置

- 基础安装即含 `agent`（无需 extras）。
- 凭证：`RDS_AI_URL` + service key，见[凭证与身份](03-credentials.md)。

## 区分四类运行面

| 运行面 | 入口 | 页面 |
|---|---|---|
| 建模会话 | `agent session` | [本体建模](11-kg-modeling.md) |
| 注册 Agent 运行 | `agent`（本页） | 本页 |
| 沙箱 | `sandbox` | [沙箱](16-sandbox.md) |
| 数据源作业调度 | `task-runtime` | [工作流与作业调度](15-workflow-and-tasks.md) |

## 注册表管理

```bash
rds-atk agent list|get
rds-atk agent create --json @agent.json
rds-atk agent update <agent> --json @agent.json --expected-revision <N>
rds-atk agent resources|semantics-digest|versions <agent>
rds-atk agent freeze <agent> --expected-revision <N>
rds-atk agent publish <agent> ...
rds-atk agent archive <agent> ...
rds-atk agent runs|activity|impacts <agent>
rds-atk agent permission grant ...
```

- 注册表是全局资源；草稿/版本 CAS 写需显式 `--expected-revision`（`create` 与 `permission grant` 不带）。
- 旧的 `/datasets/{id}/agents` 挂载不实现。

## 对话与任务

```bash
rds-atk agent conversation create|list|get|update|delete ...
rds-atk agent task <agent> --prompt "<...>" --turn-id <id> [--out <file>] [--full]
```

- `task` 是流式命令，支持 Prompt 与 Workflow 模式。`--turn-id` 是运行幂等键：Prompt 模式同 ID 重发返回 409，Workflow 模式同 ID 重附着。
- 标准输出默认只保留有界摘要（结果文本最多 4000 字符）。`--out` 原子留存完整未截断摘要到本地；`--full` 在标准输出直接输出未截断的结果文本（已配置的密钥值仍会掩码）。两者都可能包含敏感对话/工具输出，**不解包、不执行**，不要贴到聊天或交接中。
- Prompt 模式断线仅在仍 `starting` 时记 `incomplete`；已观察到的终态保留，用 `runs` 读回。

## 运行资产（worker-local）

```bash
rds-atk agent runtime upload|ui-state|logs|sessions|interrupt|close|teardown|reset|clear|debug|recover-lock ...
```

均为 worker-local 视图；`recover-lock` 的 CAS token 来自 `debug`。

## Agent 绑定工作流与审批

```bash
rds-atk agent workflow instantiate|get|execute|cancel|retry|delete|events|artifacts ...
rds-atk agent workflow approvals pending|reply --snapshot <snapshot> ...
```

- Agent 绑定工作流（`agwf_`）是 agent-scoped 生命周期，运行创建者私有。
- `approvals reply` 的 `--snapshot` 是审阅绑定，confirm 立即执行。

上述审批命令用于 Agent 绑定的工作流，不是通用的对话审批接口。

## 相关页面

- [日常评测](14-evaluation.md)
- [工作流与作业调度](15-workflow-and-tasks.md)
- [沙箱](16-sandbox.md)
- [创建与发布 Agent（Knowledge Graph）](../../knowledge-graph/08-agents.md)
- [Agent Runtime](../../agent-runtime/index.md)
