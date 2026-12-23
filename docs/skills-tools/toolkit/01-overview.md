---
title: 概览
---

# 什么是 RDS Agent Toolkit

RDS Agent Toolkit 是面向开发者与 AI Coding Agent 的**本地工具集**，通过统一的 `rds-atk` 命令行与专业技能包（Skills），完成 RDS AI 平台上的实例管理、知识图谱建模、文档 RAG、Agent 运行与评测、数据集工作流、Supabase 应用开发及 Edge Function 部署。

## 两层架构

- **CLI 层（`rds-atk`）**：负责确定性的原子调用、参数校验、确认门与结构化输出。
- **Skills 层**：面向 Coding Agent，负责场景判定、分步编排、风险披露与异常恢复。**Skills 负责工作流与确认决策，CLI 负责原子调用。**
- **可选本地 MCP 层（`rds-atk mcp`）**：供不能直接执行命令行的客户端通过本地 stdio 调用精选工具集，详见[本地 MCP](07-local-mcp.md)。

按任务意图选择 Skill，从需要的阶段开始；信息不足时先澄清，跨模块任务按需组合。技能路由见[技能包指南](05-skills.md)。

## 能力映射

| 命名空间 | 对应 Skill | 目标后端 | 可选依赖 | 典型任务 |
|---|---|---|---|---|
| `admin` | rds-ai-admin | 阿里云 OpenAPI | `[aliyun]` | 实例生命周期、连接信息、白名单、SSL |
| `auth` | — | RDS Supabase Auth | 基础 | 用户登录会话：OAuth 2.1 浏览器登录、账号密码登录、状态、登出 |
| `kg` | rds-ontology / rds-rag | Agentic KG | 基础 | 数据源、本体建模、实体图、文档 RAG |
| `agent` | rds-agent | Agentic KG | 基础 | Agent 注册、对话、任务、运行资产 |
| `evaluation-set` | rds-agent-eval | Agentic KG | 基础 | 评测集、生题、运行、改判、复测 |
| `workflow` | rds-workflow | Agentic KG | 基础 | 数据集工作流规划与云端执行 |
| `task-runtime` | — | Agentic KG（datasource 域） | 基础 | 查询数据源调度配置、作业及执行记录 |
| `edge` | rds-edge-function | Supabase 网关 | 基础 | Edge Function 部署、调用、secrets |
| `sandbox` | — | Sandbox 数据面 | `[e2b]` | 沙箱代码执行与文件传输 |
| `meta` | aliyun-api-metadata | 阿里云 OpenAPI 元数据 | fetch/apis/params 免 AK；invoke 需 `[aliyun]` | API 元数据查询、参数核对、长尾调用 |
| `mcp` | — | 本地 stdio | `[mcp]` | 本地 MCP 适配器 |

命令与参数以各命令 `--help` 为准；工具/命令数量以版本化发布为准，本文不写死。

## 如何选择接入方式

| 方式 | 适合 |
|---|---|
| 直接用 `rds-atk` CLI | 脚本化、确定性原子操作 |
| 加载 Skills 让 Agent 编排 | 需要工作流判定、风险披露与确认决策 |
| [本地 MCP](07-local-mcp.md) | 不能执行命令行、但支持本地 stdio MCP 的客户端 |

各命名空间使用的凭证不同，请按任务配置，详见[凭证与身份](03-credentials.md)。

## 与其他章节的边界

Toolkit 章节聚焦**如何用 CLI 与 Skills 操作平台能力**；产品概念与 console 操作指向对应章节：

- 知识图谱概念与建模：[Knowledge Graph](../../knowledge-graph/index.md)
- 实例管理、Supabase 应用开发、Edge Functions 产品能力：[RDS Supabase](../../supabase/index.md)
- Agent 运行契约与运维：[Agent Runtime](../../agent-runtime/index.md)

## 适用版本

本文档基于 rds-agent-toolkit **0.4.7**，最新版本以 OSS `latest.json` 为准。安装见[安装与升级](02-installation.md)。
