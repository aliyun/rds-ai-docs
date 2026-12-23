---
title: 快速入门
---

# 快速入门

两个教程帮助你跑通第一个任务。它们共享同一组前置条件，按你的目标选择其一即可。

## 共享前置

1. 已安装 CLI 与 Skills：见[安装与升级](../02-installation.md)。
2. 已有 RDS AI 实例，并已从阿里云 RDS AI 控制台取得网关地址与 service key：见[凭证与身份](../03-credentials.md)。
3. 已配置环境变量（占位值替换为真实值）：

   ```bash
   export RDS_AI_URL="https://<instance-gateway>"
   export RDS_AI_KG_API_KEY="<your-service-key>"
   ```

## 教程一：第一个只读查询 + Agent 触发

[第一个只读查询](01-first-query.md)

零风险、几分钟可验证。先跑通一条只读 CLI 查询，再在 Coding Agent 中用自然语言触发 Skill，体验"Skills 负责工作流与确认决策、CLI 负责原子调用"的两层架构。适合首次接触 Toolkit 的用户。

## 教程二：本体建模入门

[本体建模入门](02-ontology-modeling.md)

从一个已就绪的数据库数据源出发，经过建模会话生成草稿、审阅质检、票据化应用，得到可查询的知识图谱。涉及写操作与确认门，适合需要构建图谱的用户。建议由 `rds-ontology` Skill 在 Coding Agent 中编排，教程同时透明展示底层 CLI 步骤。

## 如何选择

- 只想确认工具可用、了解工作方式 → 教程一。
- 已有数据库数据源、想构建图谱 → 教程二（可先做教程一熟悉环境）。
