---
title: 技能包指南
---

# 技能包指南

Skills 是面向 Coding Agent 的工作流资产：负责场景判定、分步编排、风险披露与确认决策，底层调用 `rds-atk` 原子命令。安装方法见[安装与升级](02-installation.md)。

## 任务路由

按任务意图选择 Skill，从需要的阶段开始：

| 想做什么 | Skill | 主要入口 | 模块页 |
|---|---|---|---|
| 从数据库构建/调整知识图谱、生成查询技能 | `rds-ontology` | `rds-atk kg` + `agent session` | [本体建模](11-kg-modeling.md) |
| 文档入库与证据优先的 RAG 检索 | `rds-rag` | `kg document` / `pipeline` / `query` | [文档 RAG](12-document-rag.md) |
| 普通数据集工作流 | `rds-workflow` | `rds-atk workflow` | [工作流与作业调度](15-workflow-and-tasks.md) |
| Agent 注册生命周期、对话/任务、运行资产 | `rds-agent` | `rds-atk agent`（不含 session/evaluation） | [Agent](13-agent.md) |
| Agent 日常评测：评测集、生题、运行、改判、复测 | `rds-agent-eval` | `evaluation-set` + `agent evaluation` | [日常评测](14-evaluation.md) |
| 创建/运维 RDS AI 实例 | `rds-ai-admin` | `rds-atk admin` | [实例管控与阿里云 API](08-admin-and-meta.md) |
| Edge Function 部署、调用与 secrets | `rds-edge-function` | `rds-atk edge` | [Edge Functions](09-edge-functions.md) |
| 阿里云 API 元数据查询与参数核对 | `aliyun-api-metadata` | `rds-atk meta` | [实例管控与阿里云 API](08-admin-and-meta.md) |
| Supabase 应用、Auth、RLS、SQL、Storage、Realtime、SSR | `rds-supabase` | supabase-js（不经 CLI） | [RDS Supabase](../../supabase/index.md) |

`rds-supabase` 走 supabase-js 客户端，不属于 CLI 工具链，其应用开发口径见 [RDS Supabase](../../supabase/index.md) 章节。Sandbox 直接使用 CLI，无独立工作流 Skill，见[沙箱](16-sandbox.md)。

## Skill 与 CLI 的关系

- Skill 不替代 CLI：它编排原子调用、在写操作前披露风险并征求确认，不绕过[确认门](06-cli-conventions.md)。
- 信息不足时 Skill 先澄清上游业务决策，再处理依赖细节；一轮一个主决策。
- `--yes` 仅跳过提示，不是审批；Skill 不会把先前的宽泛请求当作持续同意。

## 跨模块组合

跨模块任务按需组合多个 Skill，但各自保持独立的批准范围：

- 建模（`rds-ontology`）与文档 RAG（`rds-rag`）是不同任务：结构化图谱验证走 `obj`/`link`/`graph` 或经过审阅的生成查询技能，**不与 RAG 索引互通**。
- 评测（`rds-agent-eval`）依赖已注册的 Agent（`rds-agent`）。
- 仓库内的工作流 Skills 与服务端生成的 per-ontology 查询技能是不同资产，不要混用。

## 安装到 Coding Agent

`install_skills.sh` 默认实体复制到 `~/.agents/skills`，可用 `--agent` 指定目标技能目录、`--dir` 自定义目录。官方已发布 5 个桌面端插件包（Qoder/Codex/Claude/Antigravity/Cursor），其他 Agent 可通过通用发布包 + 安装 prompt 安装。详见[安装与升级](02-installation.md)。

!!! note "更新与隔离"

    更新仓库/发布包后需重新复制 Skills；旧 wheel 与已复制 Skill 不会自动更新。`--link` 仅供仓库开发，不构成隔离。