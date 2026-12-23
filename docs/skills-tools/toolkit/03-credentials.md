---
title: 凭证与身份
---

# 凭证与身份

Toolkit 按任务使用不同凭证。请遵循**最小配置**原则：只把当前任务需要的凭证配置到运行环境，不要把全部密钥配置到每个环境。

## 从控制台获取凭证

在**阿里云 RDS AI 控制台**获取以下信息：

| 凭证 | 用途 |
|---|---|
| `RDS_AI_URL` | 实例网关根地址（不带路径） |
| service key | 操作者身份密钥，用于 KG / Agent / workflow / 评测 / task-runtime |
| anon key | 匿名公钥，用于 Edge Functions、Supabase 应用，以及[用户登录会话](#用户登录会话rds-atk-auth) |

!!! note "KG API KEY 就是 service key"

    `RDS_AI_KG_API_KEY` 与 `RDS_AI_SERVICE_KEY` 是同一个 service key 的不同变量名，取值相同。配置其一即可，新名优先。

阿里云 OpenAPI 操作（`admin`、`meta invoke`）使用阿里云凭证链（如 `ALIBABA_CLOUD_ACCESS_KEY_ID` / `ALIBABA_CLOUD_ACCESS_KEY_SECRET`），与上述实例凭证不同。`meta fetch/apis/params` 无需 AK。

## 环境变量解析链

- **URL**：`RDS_AI_KG_URL`（完整覆盖地址，原样使用、不追加后缀）> `RDS_AI_URL`（网关根地址，CLI 自动追加 `/rag/v1`）> 旧名 `SUPABASE_URL` + `/rag/v1`。
- **Key**：`RDS_AI_KG_API_KEY` > `RDS_AI_SERVICE_KEY` > 旧名 `SUPABASE_SERVICE_ROLE_KEY`。
- 新名优先；空字符串或纯空白视为未设置；旧名仅在实际回退时打印一次 stderr 弃用提示。
- `RDS_AI_URL` 必须是不带路径的网关根地址；独立/本地 KG 服务用 `RDS_AI_KG_URL` 完整覆盖。

KG 服务配置示例（仅占位值，请替换为控制台取得的真实值）：

```bash
export RDS_AI_URL="https://<instance-gateway>"      # 网关根地址，不带路径
export RDS_AI_KG_API_KEY="<your-service-key>"       # 即 service key，仅当前操作者会话
```

## 按任务的最小配置

| 任务 | 最小配置 |
|---|---|
| KG / Agent / workflow / evaluation-set / task-runtime | `RDS_AI_URL` + `RDS_AI_KG_API_KEY`（或 `RDS_AI_SERVICE_KEY`） |
| Edge Functions / Supabase 应用 | `RDS_AI_URL` + `RDS_AI_ANON_KEY`；Edge 不使用 service key |
| 阿里云 OpenAPI（admin / meta invoke） | 阿里云凭证链（AK/SK 或实例角色）；`meta fetch/apis/params` 无需 AK |
| Sandbox 数据面 | `E2B_DOMAIN` + `E2B_API_KEY`；可选 `RDS_AI_SANDBOX_ID` |
| 以用户身份使用 KG / Agent 等 | `RDS_AI_URL` + `RDS_AI_ANON_KEY` + `rds-atk auth login`，并设置 `RDS_AI_AUTH_MODE=user`，见[用户登录会话](#用户登录会话rds-atk-auth) |

## 身份模型

- 默认服务身份使用 `apikey` 头携带 service key。**service key 不等于用户 JWT**，它是操作者/CLI 的特权身份，不是用户权限证明。
- 访问 KG、Agent、工作流及评测接口时，默认配置优先使用 service key。若需显式限定为服务身份，设置 `RDS_AI_AUTH_MODE=service`；此时必须提供 service key。
- 需要以用户本人身份访问时，用 `rds-atk auth` 登录，见下节。
- `edge`、`admin`、`sandbox`、`meta` 不读取用户会话。

## 用户登录会话（`rds-atk auth`）

`rds-atk auth` 用实例的 RDS Supabase Auth 账号登录，并在本机保存登录会话。`kg`、`agent`、`workflow`、`evaluation-set`、`task-runtime` 可以使用该会话，以用户本人的身份调用平台，而不是共享一把特权密钥。

| 命令 | 说明 |
|---|---|
| `rds-atk auth login --oauth` | OAuth 2.1 浏览器登录（授权码 + PKCE） |
| `rds-atk auth login --email <邮箱>` | 账号密码登录 |
| `rds-atk auth status` | 查看本机保存的会话和当前生效的身份，不发网络请求 |
| `rds-atk auth logout` | 尝试撤销当前会话，并删除本机会话 |

### 前置条件

- 已配置 `RDS_AI_URL` 与 `RDS_AI_ANON_KEY`。登录与刷新只携带 anon key，不使用 service key。
- 用户在当前实例的 Auth 中有账号。
- 使用 OAuth 登录时，实例已开启 RDS Supabase Auth 的 OAuth 2.1 Server（该功能需手动开启，说明见 Edge MCP 的[开启 OAuth 2.1 Server](../edge-mcp/03-connection.md#开启-oauth-21-server)），并满足以下任一条件：
    - 实例允许动态客户端注册。未指定客户端时，CLI 自动注册一个公共客户端，并在本机记住，之后的登录直接复用。
    - 已为 CLI 预先注册一个公共客户端（不使用客户端密钥，允许授权码和刷新令牌），并登记了 CLI 使用的回调地址。登录时用 `--client-id` 或 `RDS_AI_OAUTH_CLIENT_ID` 指定该客户端。

### 登录

```bash
export RDS_AI_URL="https://<instance-gateway>"   # 网关根地址，不带路径
export RDS_AI_ANON_KEY="<your-anon-key>"

# OAuth 2.1 浏览器登录
rds-atk auth login --oauth
rds-atk auth login --oauth --no-browser          # 不自动打开浏览器，在终端打印授权链接
rds-atk auth login --oauth --client-id "<client-id>" --timeout 300

# 账号密码登录：密码通过隐藏提示或标准输入读取，不能写在命令行参数中
rds-atk auth login --email "<email>"
rds-atk auth login --email "<email>" --password-stdin < password.txt
```

- OAuth 登录会打开默认浏览器。在实例 Auth 的页面中登录并同意授权后，浏览器跳回本机回调地址，CLI 完成登录并保存会话。授权需要在运行 CLI 的同一台机器上完成。
- 回调地址默认为 `http://127.0.0.1:57170/oauth/callback/<实例标识>`，可用 `--redirect-uri` 或 `RDS_AI_OAUTH_REDIRECT_URI` 指定，必须是 `http://127.0.0.1:<端口>/<路径>` 形式，且与客户端登记的地址完全一致。端口被占用时登录直接失败，不会自动换端口。
- `--timeout` 为 OAuth 登录的总时限，范围 1～600 秒，默认 180 秒。
- `--oauth` 不能与 `--email`、`--password-stdin` 同时使用；`--client-id`、`--redirect-uri`、`--no-browser`、`--timeout` 只能与 `--oauth` 一起使用。

登录成功后输出会话摘要，其中 `effective_mode` 表示业务请求实际使用的身份。

### 选择业务请求的身份

`RDS_AI_AUTH_MODE` 决定 `kg`、`agent` 等命令使用哪种身份，不影响 `auth` 命令本身：

| 取值 | 使用的身份 |
|---|---|
| `auto`（默认） | 配置了 service key 时优先使用 service key，即使已经登录；没有 service key 时使用登录会话；未登录时只携带 anon key，以匿名身份访问 |
| `service` | 只使用 service key，忽略登录会话；未配置 service key 时报错 |
| `user` | 只使用登录会话（anon key + 用户访问令牌）；没有可用会话时报错（退出码 2），不会回退到 service key |

!!! tip "同时配置了 service key 时"

    登录不会改变 `auto` 模式下的身份。要以用户身份执行业务命令，请显式设置 `RDS_AI_AUTH_MODE=user`，例如 `RDS_AI_AUTH_MODE=user rds-atk kg dataset list`。用 `rds-atk auth status` 可以确认当前生效的身份。

### 会话与登出

- 会话按实例网关分别保存在 `~/.config/rds-atk/auth`（可用 `RDS_AI_AUTH_DIR` 修改），文件仅当前用户可读写。
- 访问令牌临近过期时自动刷新。会话失效或刷新失败时命令报配置错误，需要重新登录；CLI 不会自动改用 service key。
- `auth logout` 尝试撤销当前会话，并始终删除本机会话文件。已签发的访问令牌在过期前仍然有效。部分 Auth 版本会拒绝在登出时撤销 OAuth 会话，此时 CLI 会给出提示；需要彻底撤销时，请撤销该用户对 CLI 客户端的授权。

!!! note "用户身份的权限范围"

    登录本身已可正常使用。以用户身份调用时，能访问的数据与操作由平台按该用户的权限决定；Knowledge Graph 侧对用户身份（包括 OAuth 登录会话）的权限适配仍在完善，部分 KG 与 Agent 接口在用户身份下可能被拒绝。需要稳定执行这类操作时，请使用 service key。

## 安全约定

- 密钥**不可硬编码或提交**，避免写入 argv、日志、长期 shell profile 或项目 `.env`。支持时优先用 `@file` / stdin 传入。
- service key 仅限操作者/CLI 使用，**不放入浏览器、Edge Function、沙箱或委托子代理**。
- anon key 是公开公钥，与 service key 严格隔离；Edge 只用 anon key，不读取 service key。
- `/pg/query` 会绕过 RLS，`reset-keys` 会重启实例——这类高权限/高危操作使用前须披露并确认，详见各模块页与 [CLI 通用约定](06-cli-conventions.md)。

## 下一步

- 安装工具：[安装与升级](02-installation.md)
- 跑通第一个任务：[快速入门](04-quick-start/index.md)
