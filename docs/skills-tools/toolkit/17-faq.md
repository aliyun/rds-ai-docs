---
title: 常见问题
---

# 常见问题与排查

按现象定位原因与处理方法。通用约定见 [CLI 通用约定](06-cli-conventions.md)。

## 安装与升级

| 现象 | 原因 | 处理 |
|---|---|---|
| `rds-atk: command not found` | `~/.local/bin` 不在 PATH | 将 `~/.local/bin` 加入 PATH |
| 提示缺少 `[aliyun]`/`[e2b]`/`[mcp]` | 未装对应可选依赖 | 按[安装与升级](02-installation.md)在 wheel 路径后加 extras 重装 |
| 升级后旧 Skill 仍调用 `rds` 入口失效 | 只换了 CLI，旧 Skills 未替换 | 同时用 `install_skills.sh --force` 替换 Skills |
| `rds-atk` 入口争用/版本不对 | 旧包名 `rds-cli` 与新 `rds-atk-cli` 并存 | 先 `uv tool uninstall rds-cli`，再 `--reinstall` 新 wheel |

## 凭证与身份

| 现象 | 原因 | 处理 |
|---|---|---|
| `ConfigError`，退出码 2 | 缺/无效本地配置 | 按[凭证与身份](03-credentials.md)核对最小配置 |
| KG 请求 404/路径错误 | `RDS_AI_URL` 误带 `/rag/v1` | URL 用网关根地址（不带路径），CLI 自动追加 |
| Edge 鉴权失败 | Edge 误配 service key | Edge 只用 anon key，不读 service key |
| stderr 出现旧变量弃用提示 | 使用了 `SUPABASE_*` 旧名 | 改用 `RDS_AI_*` 新名（新名优先） |

## 确认与写操作

| 现象 | 原因 | 处理 |
|---|---|---|
| 非交互终端命令退出码 2 | 触发确认门但无 `--yes`/`RDS_AI_ASSUME_YES` | 按 stderr 修复提示处理；自动化用一次性环境变量 |
| 写结果未知/超时 | 受理回执歧义 | 先读回当前状态再决定，用相同幂等键恢复，不盲目重试 |
| CAS 冲突 409 | `--expected-revision`/`--expected-version` 陈旧 | 读回当前版本，不覆盖重试 |

## 模块常见提示

| 现象 | 原因 | 处理 |
|---|---|---|
| Edge 部署后调用失败 | 函数未监听约定端口/目录排除 | 以 `edge deploy --help` 合同核对 |
| Edge secret 更新未生效 | 未重新部署 | 修改 secret 后重新部署函数 |
| `workflow doctor` 报依赖缺口 | 环境/配置不全 | 按 doctor 输出补齐 |
| 本地 MCP `result_ref` 失效 | 引用随 MCP 进程过期 | 用耐久平台 ID（workflow_id/run_id/request_key）恢复 |

## 相关页面

- [安装与升级](02-installation.md)
- [凭证与身份](03-credentials.md)
- [CLI 通用约定](06-cli-conventions.md)
- [本地 MCP](07-local-mcp.md)
