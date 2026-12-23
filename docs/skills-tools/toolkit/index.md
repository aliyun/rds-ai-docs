---
title: RDS Agent Toolkit
---

# RDS Agent Toolkit

RDS Agent Toolkit 是面向开发者与 AI Coding Agent 的**本地工具集**：统一的 `rds-atk` 命令行 + 专业技能包（Skills）+ 可选本地 stdio MCP，覆盖实例管理、知识图谱建模、文档 RAG、Agent 运行与评测、数据集工作流、Edge Function 部署等能力。

访问知识图谱、Agent、工作流和评测接口时，请使用 service key（`apikey`）；其他任务所需凭证见[凭证与身份](03-credentials.md)。

## 阅读路径

**首次使用**：[概览](01-overview.md) → [安装与升级](02-installation.md) → [凭证与身份](03-credentials.md) → [快速入门](04-quick-start/index.md)。

**Agent 用户**：[概览](01-overview.md)的能力映射 + [技能包指南](05-skills.md)的任务路由，按任务进入模块页。

**公共约定**：所有命令共享[CLI 通用约定](06-cli-conventions.md)（输入输出、确认门、退出码、读回恢复）。

## 章节导航

- [概览](01-overview.md)
- [安装与升级](02-installation.md)
- [凭证与身份](03-credentials.md)
- [快速入门](04-quick-start/index.md)
  - [第一个只读查询](04-quick-start/01-first-query.md)
  - [本体建模入门](04-quick-start/02-ontology-modeling.md)
- [技能包指南](05-skills.md)
- [CLI 通用约定](06-cli-conventions.md)
- [本地 MCP](07-local-mcp.md)
- [实例管控与阿里云 API](08-admin-and-meta.md)
- [Edge Functions](09-edge-functions.md)
- KG & RAG
  - [全局数据源](10-kg-data-source.md)
  - [本体建模](11-kg-modeling.md)
  - [文档 RAG](12-document-rag.md)
- Agent & Workflow
  - [Agent](13-agent.md)
  - [日常评测](14-evaluation.md)
  - [工作流与作业调度](15-workflow-and-tasks.md)
  - [沙箱](16-sandbox.md)
- [常见问题](17-faq.md)

## 适用版本

本章节基于 rds-agent-toolkit **0.4.7**，最新版本以 OSS `latest.json` 为准。命令与参数以各命令 `--help` 为准。
