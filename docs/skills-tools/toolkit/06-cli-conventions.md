---
title: CLI 通用约定
---

# CLI 通用约定

所有 `rds-atk` 命令共享一套输入输出、确认门、退出码与恢复约定。各模块页不再重复这些公共规则，请以本页为准。

## 命令结构

```bash
rds-atk <命名空间> <子命令> [参数]
rds-atk <命名空间> <子命令> --help
```

本指南涉及的命名空间包括 `admin`、`auth`、`kg`、`agent`、`evaluation-set`、`workflow`、`task-runtime`、`edge`、`sandbox`、`meta`、`mcp`。命令与参数以 `--help` 输出为准。

## 输入与输出约定

- **stdout 仅输出结构化 JSON**，便于脚本与 Agent 解析；确认提示、无效输入消息、超时消息与诊断均走 **stderr**。
- SOURCE 类输入（`--json`、`--prompt`、`--answers`、`--parameters` 等）接受三种形式：字面量、`@file`（从文件读取）、`-`（从 stdin 读取）。输入有 **1 MiB 上限**、仅 UTF-8；本地解析错误**不回显内容**，避免泄露密钥。
- `--out` 将结果**原子落盘**到指定文件。敏感输出（如对话/工具结果）仅本地留存，不解包、不执行。
- 成功输出会做启发式脱敏，但 API 错误保留服务端 detail/payload；两者都不保证绝对无密钥，请勿在 argv/日志中传入密钥。

## 确认门（Confirmation Gates）

破坏性/写操作使用共享确认门。

- **绕过优先级**：显式 `--yes` 最强，其次 `RDS_AI_ASSUME_YES`，再次 `RDS_AI_NON_INTERACTIVE`。`RDS_AI_ASSUME_YES` 与 `RDS_AI_NON_INTERACTIVE` 的真值为 `1`/`true`/`yes`（忽略大小写与首尾空白），其他值忽略。
- **非交互 stdin** 且未带 `--yes` 或 `RDS_AI_ASSUME_YES=1` 时，命令以退出码 **2** 失败，并给出可复制的修复提示。`RDS_AI_NON_INTERACTIVE=1` 会在需要确认时强制退出码 2（即使 stdin 看起来交互）。
- **交互 stdin** 回答 `n`/`no` 或发送 EOF 触发 `Aborted`，退出码 **1**。
- 交互确认默认 **60 秒**总超时；`RDS_AI_CONFIRM_TIMEOUT` 可设正整数自定义、`-1` 恢复无限等待。

!!! danger "`--yes` 不是审批"

    `--yes` 仅跳过提示，**不代表自动审批**。创建、执行、删除、发布需各自批准的范围。`RDS_AI_CONFIRM_TIMEOUT=-1` 只用于人工终端，**不要**放进 Agent/CI/自动化配置（pty 式 harness 可能保持 stdin 交互而造成无限挂起）。建议用一次性环境变量（如 `RDS_AI_ASSUME_YES=1 rds-atk ...`），不要在 shell profile 中长期 export。

本地 MCP 适配器的写入/披露确认走客户端 elicitation 机制，**不读取** `RDS_AI_ASSUME_YES` 等 CLI 变量；详见本地 MCP 章节。

## 退出码

| 码 | 含义 |
|---|---|
| 0 | 成功（含下游管道提前关闭的 BrokenPipe） |
| 1 | `ApiError`（服务端/API/传输失败）；也包括交互确认中止（`n`/`no` 或 EOF）渲染的 `Aborted`。两者共用 1，按 stderr 内容区分 |
| 2 | `ConfigError`（本地配置缺失/无效）或命令行用法错误 |
| 3 | 未预期内部错误；设 `RDS_AI_DEBUG=1` 显示完整 traceback |

## 写结果未知时先读回

写操作结果未知（超时、断线、歧义回执）时，**先读回当前状态再决定**，不盲目重试：

- 用相应的 `get` / `current` / `list` / `runs` 读回实际状态与标识。
- 重试须用**相同 request-id / 幂等键**做同键恢复，不在已有 ID 下改 prompt/mode，也不换键伪装重发。
- **HTTP 200 受理不等于执行完成**；评测运行、工作流执行等需观察终态。
- 超时或 detach 是观察边界，**不等于取消**；取消是单独授权的操作。

## 作用域与并发控制

- `agent` 注册是**全局**资源；`agent session` 与 `workflow` 的作用域命令必须显式 `--dataset`，无默认数据集。
- 草稿/版本 CAS 写需显式 `--expected-revision`（或草稿 `--expected-version`）；陈旧冲突返回 409 时读回当前版本，不覆盖重试。
- 部分写操作（如建模 `apply run`）需显式 scope 与逐项 `--confirm`，不使用 `--all`。

## 相关页面

- [凭证与身份](03-credentials.md)
- [安装与升级](02-installation.md)
- [快速入门](04-quick-start/index.md)
- [本地 stdio MCP](07-local-mcp.md)
