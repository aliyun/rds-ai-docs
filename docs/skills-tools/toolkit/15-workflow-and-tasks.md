---
title: 工作流与作业调度
---

# 数据集工作流与作业调度

本页覆盖 `rds-atk workflow`（普通数据集工作流）与 `rds-atk task-runtime`（数据源域作业调度）。对应 Skill：`rds-workflow`。技能与工作流的产品口径见 Knowledge Graph 的[技能与工作流](../../knowledge-graph/09-skills-workflows.md)。

## 前置

- 基础安装即含 `workflow` / `task-runtime`。
- 凭证：`RDS_AI_URL` + service key，见[凭证与身份](03-credentials.md)。
- 作用域命令必须显式 `--dataset`，无默认数据集。

## 数据集工作流（workflow）

```bash
rds-atk workflow doctor --dataset <dataset>          # 环境预检
rds-atk workflow schema --dataset <dataset>
rds-atk workflow template ...                        # 模板优先
rds-atk workflow plan --dataset <dataset> --prompt "<...>"
rds-atk workflow clarify|replan ...                  # 云端规划与澄清
rds-atk workflow execute --dataset <dataset> ...
rds-atk workflow wait|get|events|result|artifacts|retry|list ...
```

关键合同：

- **模板优先**，未匹配时使用云端规划。
- **执行仅云端**：无本地执行引擎，不上传/部署本地 Skill 或脚本。
- 执行前审查**已保存的真实 DAG** 并确认单个 workflow；`execute` 无 expected-version 参数，`planned` 预检是读回 race-guard，不是版本保证。
- SOURCE 输入（`--prompt`/`--json`/`--answers`/`--parameters`）接受字面量/`@file`/`-`，1 MiB 上限、UTF-8、错误不回显。
- 规划状态 `200 planned` / `202 planning`；`wait` 在 planned/clarifying/completed/failed/cancelled 停止（只读）。超时/Ctrl+C 是观察边界，不是取消。

## 数据源作业调度（task-runtime）

```bash
rds-atk task-runtime config                                 # 查看实例级调度配置
rds-atk task-runtime job list|get|children|attempts ...
```

!!! important "仅 datasource 域"

    `task-runtime` 只接受 datasource 命名空间。本节用于查看数据源调度配置和作业执行记录，不用于控制其他平台任务。

## 相关页面

- [Agent](13-agent.md)
- [全局数据源](10-kg-data-source.md)
- [CLI 通用约定](06-cli-conventions.md)
- [技能与工作流（Knowledge Graph）](../../knowledge-graph/09-skills-workflows.md)
