---
title: 实例管控与阿里云 API
---

# 实例管控与阿里云 API

本页覆盖两个同属**阿里云 OpenAPI 域**的命名空间：`admin`（RDS AI 实例管控）与 `meta`（阿里云 API 元数据与长尾调用）。两者共享 `[aliyun]` 可选依赖与阿里云凭证链。

## 前置

- 安装 `[aliyun]` extra（见[安装与升级](02-installation.md)）。
- 配置阿里云凭证链（如 `ALIBABA_CLOUD_ACCESS_KEY_ID` / `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，或实例角色），见[凭证与身份](03-credentials.md)。
- 写操作需最小 RAM 授权；例如 PG 公网端点写需 `rds:AllocateInstancePublicConnection` / `rds:ReleaseInstancePublicConnection`。

实例本身的产品概念（开通、连接信息语义等）见 [RDS Supabase](../../supabase/index.md) 章节。

## 实例管控（admin）

对应 Skill：`rds-ai-admin`。

### 生命周期

```bash
rds-atk admin create --region <region> --app-name <name> --vswitch-id <vsw> --db-password '<password>' --dashboard-password '<password>' --wait
rds-atk admin wait --region <region> --instance <id>
rds-atk admin list --region <region>
rds-atk admin start|stop|restart --region <region> --instance <id>
rds-atk admin delete --region <region> --instance <id> [--delete-db] [--yes] [--wait]
```

`delete --delete-db` 会一并删除底层数据库，属高危操作，经[确认门](06-cli-conventions.md)。

### 连接信息

```bash
rds-atk admin info --region <region> --instance <id>
rds-atk admin authinfo --region <region> --instance <id>
rds-atk admin endpoints --region <region> --instance <id>
rds-atk admin url --region <region> --instance <id>
```

`endpoints` 返回 `.DBInstanceEndpoints[]`：按 `IpType=="vpc"` 取内网 `host:port`，按 `IpType=="public"` 判断是否存在公网端点。

### 网络与安全

```bash
rds-atk admin whitelist-get --region <region> --instance <id>
rds-atk admin whitelist-add --region <region> --instance <id> --ip auto
rds-atk admin ssl-get --region <region> --instance <id>
rds-atk admin ssl-set --region <region> --instance <id> --enabled --server-cert-file <cert> --server-key-file <key> --yes
rds-atk admin pg-public-enable --region <region> --instance <id> [--prefix <prefix>] [--port 5432]
rds-atk admin pg-public-disable --region <region> --instance <id> --yes
rds-atk admin reset-password --region <region> --instance <id> --db-password '<password>'
rds-atk admin reset-keys --region <region> --instance <id>
```

!!! danger "高危提示"

    `reset-keys` 会**重启实例**；`pg-public-disable`、`delete` 等经确认门。`--yes` 仅跳过提示，不是审批。凭证不得写入 argv/日志，密码示例仅为占位。

## 阿里云 API 元数据（meta）

对应 Skill：`aliyun-api-metadata`。

```bash
rds-atk meta fetch --product <product>      # 拉取并缓存产品元数据，无需 AK
rds-atk meta apis --product <product>       # 检索 API 动作
rds-atk meta params --product <product> --api <ApiName>   # 核对精确参数
rds-atk meta invoke --product <product> --api <ApiName> --json '<params>'   # 长尾调用，需 [aliyun] + AK
```

- `fetch`/`apis`/`params` 免 AK，用于查询元数据与核对参数。
- `invoke` 是无专用命令时的长尾接口调用，需阿里云凭证链。

**边界**：有专用命令（如 `admin`、`edge`）时优先用专用命令；`meta invoke` 仅用于长尾接口，不替代专用命令的确认门与合同。

## 相关页面

- [Edge Functions](09-edge-functions.md)
- [凭证与身份](03-credentials.md)
- [CLI 通用约定](06-cli-conventions.md)
- [RDS Supabase](../../supabase/index.md)