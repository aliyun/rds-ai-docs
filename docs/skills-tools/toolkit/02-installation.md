---
title: 安装与升级
---

# 安装与升级

RDS Agent Toolkit 以**发布包**形式分发，包含统一的 `rds-atk` 命令行工具、专业技能包（Skills），以及可选的本地 MCP 适配器。发布包托管在阿里云 OSS，可通过一段安装 prompt 交给任意 Coding Agent 自动完成下载、校验与安装，也可手动安装。

!!! note "适用版本"

    本文档基于 rds-agent-toolkit **0.4.7**。最新版本以 OSS 上的 `latest.json` 指针为准；命令与参数以各命令 `--help` 输出为准，本文不逐一罗列全部参数。

## 前置要求

- 操作系统：macOS 或 Linux。
- [uv](https://docs.astral.sh/uv/) >= 0.5（未安装可执行 `curl -LsSf https://astral.sh/uv/install.sh | sh`）。Python >= 3.10 可由 uv 管理。
- 网络：安装时需可达 PyPI（拉取 CLI 依赖）；实际使用时需可达目标阿里云 OpenAPI 与实例网关。
- 确认发布通道：解压目录根 `MANIFEST.json` 的 `channel` 字段为 `formal` 才是正式版本；`candidate` 是绑定构建时刻 commit 的预发布产物，不作为正式分发。

## 获取发布包

发布包布局（bucket `rds-agent-toolkit`，oss-cn-hangzhou）：

| 路径 | 说明 |
|---|---|
| `releases/latest/rds-agent-toolkit-release.zip` | 当前正式版的无版本别名，随发布更新 |
| `releases/v<版本>/rds-agent-toolkit-release-<版本>.zip` | 指定版本的不可变制品，发布后不再覆盖 |
| `latest.json` | 唯一可变指针，记录当前 `version`、`tag`、`git_commit` 与各制品的 `url` / `sha256` |

每个 zip 旁有同名 `.sha256` 校验文件。校验和与包同源，只能发现下载损坏，不能证明未被投毒。

### 安装最新版（交给 Coding Agent）

将以下 prompt 交给你的 Coding Agent：

```text
按照以下步骤帮我安装 `rds-agent-toolkit`：
1. 下载 https://rds-agent-toolkit.oss-cn-hangzhou.aliyuncs.com/releases/latest/rds-agent-toolkit-release.zip 到本地；
2. 使用 https://rds-agent-toolkit.oss-cn-hangzhou.aliyuncs.com/releases/latest/rds-agent-toolkit-release.zip.sha256 对压缩包进行校验；
3. 校验通过后解压 rds-agent-toolkit-release.zip 并按照目录中 INSTALL.md 的内容完成安装。
```

### 安装指定历史版本

需要可复现的具体版本时，改用带版本名的不可变对象（版本号可从 `latest.json` 或 `releases/v<版本>/release.json` 查得）：

```text
按照以下步骤帮我安装 `rds-agent-toolkit` 历史版本 <version>（例如 0.4.6）：
1. 下载 https://rds-agent-toolkit.oss-cn-hangzhou.aliyuncs.com/releases/v<version>/rds-agent-toolkit-release-<version>.zip 到本地；
2. 使用 https://rds-agent-toolkit.oss-cn-hangzhou.aliyuncs.com/releases/v<version>/rds-agent-toolkit-release-<version>.zip.sha256 对压缩包进行校验；
3. 校验通过后解压 rds-agent-toolkit-release-<version>.zip 并按照目录中 INSTALL.md 的内容完成安装。
```

### 手动下载与校验

```bash
curl -fLO https://rds-agent-toolkit.oss-cn-hangzhou.aliyuncs.com/releases/latest/rds-agent-toolkit-release.zip
curl -fLO https://rds-agent-toolkit.oss-cn-hangzhou.aliyuncs.com/releases/latest/rds-agent-toolkit-release.zip.sha256
shasum -a 256 -c rds-agent-toolkit-release.zip.sha256
```

校验通过后解压，按目录中 `INSTALL.md` 完成安装。包内容：

| 内容 | 说明 |
|---|---|
| `wheels/` | 唯一一个 `rds_atk_cli` wheel，提供 `rds-atk` 命令；安装后解压目录可删除 |
| `skills/` | 全部 Skill 运行时内容（实际清单以 `MANIFEST.json` 的 `skills` 字段为准） |
| `scripts/` | `install_skills.sh`、`validate_skills.py` |
| `INSTALL.md` / `README.md` / `NOTICE.md` | 安装升级指南、包说明、第三方声明 |
| `MANIFEST.json` | 构建信息：`channel`、`cli_version`、`git_commit`、`wheel.filename` / `wheel.sha256`、各 Skill 的 `version` / `sha256` |

## 安装步骤

安装顺序：**先只读预览 Skills 目标 → 再安装 CLI → 最后安装 Skills**。本机已有旧安装时改走[从旧版本升级](#从旧版本升级)，不要只替换 CLI 而把旧 Skills 留在原地。

以下 `<发布包目录>` 指解压后的目录；`<wheel 文件名>` 从包根 `MANIFEST.json` 的 `wheel.filename` 读出（形如 `rds_atk_cli-<版本>-py3-none-any.whl`）。

1. **预览 Skills 目标**（只读，不写盘）：

   ```bash
   bash "<发布包目录>/scripts/install_skills.sh" --list
   ```

   按当次输出的技能清单逐项核对目标目录无同名冲突（目标数量以实际清单为准）。指定具体 Agent 时追加 `--agent <name>`。发现冲突改走升级流程。

2. **安装 CLI 基础版**：

   ```bash
   uv tool install "<发布包目录>/wheels/<wheel 文件名>"
   rds-atk --help
   ```

   基础版含 `rds-atk auth`、`kg`、`agent`、`evaluation-set`、`task-runtime`、`workflow`、`edge` 与 `meta fetch|apis|params`。可执行文件位于 `~/.local/bin`，请确认该目录在 `PATH` 中。

3. **按需追加可选依赖**（在同一 wheel 路径后加 extras）：

   | 场景 | extras | 示例 |
   |---|---|---|
   | `admin`、`meta invoke` | `[aliyun]` | `uv tool install "<发布包目录>/wheels/<wheel 文件名>[aliyun]"` |
   | Sandbox 数据面 | `[e2b]` | `...<wheel 文件名>[e2b]` |
   | 同时调用阿里云 OpenAPI 和沙箱数据面 | `[aliyun,e2b]` | `...<wheel 文件名>[aliyun,e2b]` |
   | 本地 MCP `mcp serve/doctor` | `[mcp]` | `...<wheel 文件名>[mcp]` |

   !!! warning "无需 extras 不代表无需凭证"

       基础版命令访问服务时仍需按[凭证与身份](03-credentials.md)配置相应凭证。安装 `[mcp]` 不会自动注册或启动服务，客户端配置见[本地 stdio MCP](07-local-mcp.md)。

4. **安装 Skills**（与第 1 步预览同一组参数；默认实体复制到 `~/.agents/skills`）：

   ```bash
   bash "<发布包目录>/scripts/install_skills.sh"
   ```

   不带 `--force` 时同名已有目录会被跳过（stderr 提示 `SKIP ... use --force`）。安装后本解压目录可删除。

5. **校验 Skills 源完整性**（校验的是解压目录 source，不代表本机已安装成功）：

   ```bash
   uv run --no-project --with pyyaml python "<发布包目录>/scripts/validate_skills.py" --resources
   ```

## 桌面端插件包

除通用发布包外，官方为以下 **5 个桌面端 Coding Agent** 发布了预配置插件包（与主包同版本、同 `git_commit`）：

| 平台 | target | 最新版别名 |
|---|---|---|
| Qoder | `qoder` | `releases/latest/rds-agent-toolkit-qoder.zip` |
| Codex | `codex` | `releases/latest/rds-agent-toolkit-codex.zip` |
| Claude | `claude` | `releases/latest/rds-agent-toolkit-claude.zip` |
| Antigravity | `antigravity` | `releases/latest/rds-agent-toolkit-antigravity.zip` |
| Cursor | `cursor` | `releases/latest/rds-agent-toolkit-cursor.zip` |

别名完整前缀为 `https://rds-agent-toolkit.oss-cn-hangzhou.aliyuncs.com/`，每个 zip 旁有同名 `.sha256`；指定版本改取 `releases/v<版本>/rds-agent-toolkit-<target>-<版本>.zip`。

!!! warning "操作系统验证范围"

    桌面端插件包的安装仅在 **macOS** 上验证。CLI 支持 macOS 和 Linux。其他 Coding Agent 可使用通用发布包安装（`install_skills.sh` 支持 `--agent` 指定目标技能目录、`--dir` 自定义目录，默认 `~/.agents/skills`）。

## 从旧版本升级

发行包名已由 `rds-cli` 改为 `rds-atk-cli`。升级要**同时替换 CLI 与已安装 Skills**，并先检查冲突、取得同意：

- `uv tool install --reinstall` 新 wheel **不会跨包名替换**旧 `rds-cli` 安装，两者会并存争用 `rds-atk` 入口；须先 `uv tool uninstall rds-cli`（仅当记录到旧包名安装）。
- CLI 替换没有自动备份，替换前应保留旧 wheel 或可重建的准确源码版本。
- Skills 用 `install_skills.sh --force` 替换，同名实体目录会备份到目标同级 `skills-backup-<日期>/`；复制非原子，失败时只回滚该项，已发布项不回退。
- 升级后用 `rds-atk --help`、`uv tool list --show-version-specifiers` 验证，并核对安装目标内 `SKILL.md` 的 `metadata.version` 与 `MANIFEST.json` 一致。

完整升级与失败处理步骤见发布包内 `INSTALL.md`。

## 卸载

```bash
uv tool uninstall rds-atk-cli
rm -rf ~/.agents/skills/{rds-ontology,rds-rag,rds-workflow,rds-agent,rds-agent-eval,rds-supabase,rds-ai-admin,rds-edge-function,aliyun-api-metadata}
```

若安装到了特定 Agent 目录，删除对应 `~/.<agent>/skills/` 下的同名目录。

## 下一步

- 配置凭证：[凭证与身份](03-credentials.md)
- 跑通第一个任务：[快速入门](04-quick-start/index.md)
