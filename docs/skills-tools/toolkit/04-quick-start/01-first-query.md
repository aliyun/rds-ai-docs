---
title: 第一个只读查询
---

# 教程一：第一个只读查询 + Agent 触发

本教程全程只读，不触发确认门，几分钟即可验证工具可用并了解 Toolkit 的两层架构。

## 前置

完成[快速入门](index.md)的共享前置：已安装 CLI 与 Skills，已配置 `RDS_AI_URL` 与 `RDS_AI_KG_API_KEY`（service key 模式）。

## 步骤

1. **环境检查**：

   ```bash
   rds-atk --help
   bash "<发布包目录>/scripts/install_skills.sh" --list
   ```

   `rds-atk --help` 应列出顶层命名空间；`--list` 只读预览已安装/待安装的 Skill 目标。

2. **确认凭证已配置**（占位值替换为控制台取得的真实值）：

   ```bash
   export RDS_AI_URL="https://<instance-gateway>"
   export RDS_AI_KG_API_KEY="<your-service-key>"
   ```

3. **运行第一条只读查询**：

   ```bash
   rds-atk kg dataset list
   ```

   预期结果：stdout 输出结构化 JSON，列出当前实例的数据集。诊断与提示信息走 stderr，stdout 仅保留 JSON，便于脚本与 Agent 解析。只读查询不触发确认门。

   !!! tip "输出约定"

       若命令失败，先看 stderr 的诊断与退出码：配置/用法错误退出码为 2，API 错误或中止为 1。详见 [CLI 通用约定](../06-cli-conventions.md)。

4. **在 Coding Agent 中触发 Skill**：

   打开已安装 Skills 的 Coding Agent，用自然语言提问，例如：

   ```text
   列出当前 RDS AI 实例上的数据集，并告诉我每个数据集的用途。
   ```

   Agent 会加载相应 Skill（如 `rds-agent` / `rds-ontology` 的只读入口），编排 `rds-atk` 原子调用完成查询。涉及写操作时，Skill 会先披露风险并征求确认，再执行——这就是"Skills 负责工作流与确认决策、CLI 负责原子调用"。

5. **下一步**：

   - 了解 Skill 任务路由：技能包指南（后续章节）。
   - 构建知识图谱：[本体建模入门](02-ontology-modeling.md)。
   - 凭证与安全细节：[凭证与身份](../03-credentials.md)。

## 小结

你已验证 CLI 可用、凭证配置正确，并体验了 Agent + Skill 的编排方式。后续模块页均遵循同一套[确认门与退出码约定](../06-cli-conventions.md)。