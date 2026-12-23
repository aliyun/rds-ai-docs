---
title: 本地 MCP
---

# 本地 stdio MCP

`rds-atk mcp` 是 Toolkit 可选提供的**本地 stdio MCP 适配器**（preview 阶段），供不能直接执行命令行的客户端通过 MCP 协议调用精选工具集。它在本地运行、**不开任何 HTTP 监听**。需要实例侧的远程 MCP（HTTP）服务时，参见 [RDS Agent MCP](../agent-mcp/index.md)；两者进程、配置与权限模型不同，不混用。

## 安装与健康检查

本地 MCP 需 `[mcp]` 可选依赖（见[安装与升级](02-installation.md)）。安装不会自动注册或启动 MCP。

```bash
rds-atk mcp doctor [--toolsets ...]
```

`doctor` 做**零网络**本地配置检查，报告 `configured_mode`、就绪状态与本地缺失项，不打印凭证或 URL 值；渲染 not-ready 报告退出码 0。

## Toolset 选择

适配器提供 5 个 toolset：

| Toolset | 覆盖 |
|---|---|
| `query`（默认） | 数据集、本体 schema/object/link/graph 读取、源查询发现/元数据/dry-run/执行、结果读取 |
| `knowledge-use` | 文档 RAG（带披露审批）、文档/pipeline 状态、知识空间、Wiki 页面/引用（只读） |
| `modeling` | 全局源绑定、建模会话、草稿/质检（不含 apply/import） |
| `agent-use` | Agent 对话与 Prompt 任务 |
| `agent-workflow` | Agent 绑定工作流的发现、执行、取消重试与审批通道 |

```bash
rds-atk mcp serve --toolsets query,knowledge-use,agent-use
```

- `--toolsets` 接受逗号分隔名称，可重复；`--toolset` 是等价选项。名称大小写敏感，首尾空白忽略，重复保留首次位置。
- 空值或未知名称（**包括 `all`**）在加载 MCP SDK 前以退出码 2 失败；无预设组合名。
- 省略 `--toolsets` 仅启动 `query`。面向消费侧知识与 Agent 用 `query,knowledge-use,agent-use`；需运行 Agent 固定工作流再加 `agent-workflow`。
- 工具数量以版本化发布为准，本文不写死。

## 客户端配置

通用 host 启动配置示例（凭证放在 host 的受保护环境，**不要提交到配置文件**）：

```json
{
  "mcpServers": {
    "rds-atk": {
      "command": "rds-atk",
      "args": ["mcp", "serve", "--toolsets", "query,knowledge-use,modeling,agent-use,agent-workflow"]
    }
  }
}
```

## 行为契约

- **确认走客户端 elicitation**：RAG 查询与写入/披露操作通过客户端 elicitation 机制触发确认，**不读取** `RDS_AI_ASSUME_YES` 等 CLI 变量。
- **结果引用**：`result_ref` 随 MCP 进程过期；`workflow_id`/`run_id`/`request_key` 是耐久平台 ID，用于恢复。
- **流与超时**：Prompt 任务是同步流，工作流执行通过轮询 get/events 观察；按运行时长配置客户端超时。**关闭流不是安全 detach**。
- **使用 CLI 的服务身份**：在启动适配器的受保护环境中配置 service key（见[凭证与身份](03-credentials.md)）。
- **缺配置 fail closed**：缺配置仍可 serve/list tools，但业务工具以 `configuration_error` 失败关闭。

## 能力排除项

本地 MCP **不暴露**：建模 `apply`、任意 SQL/API/shell、生成代码执行、工作流产物下载。它是精选原子能力的协议适配，不是完整 CLI 的等价替代。

## 相关页面

- [CLI 通用约定](06-cli-conventions.md)
- [凭证与身份](03-credentials.md)
- [RDS Agent MCP](../agent-mcp/index.md)（平台远程 MCP）
