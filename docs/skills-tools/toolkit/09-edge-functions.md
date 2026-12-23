---
title: Edge Functions
---

# Edge Functions CLI

`rds-atk edge` 管理 RDS Supabase Edge Functions 的部署、调用与 secrets。对应 Skill：`rds-edge-function`。Edge Functions 的产品能力与通用口径见 [RDS Supabase](../../supabase/index.md) 章节。

## 前置

- 基础安装即含 `edge`（无需 extras）。
- 凭证：`RDS_AI_URL` + `RDS_AI_ANON_KEY`。**Edge 只用 anon key，不读取 service key**，见[凭证与身份](03-credentials.md)。

## 部署与管理

```bash
rds-atk edge deploy <name> --source <目录|zip|远程URL>     # 部署：本地目录、ZIP 包或远程 URL
rds-atk edge ensure <name> --source <...>                  # 不存在则部署
rds-atk edge update <name> --json '{"verify_jwt":false}'   # 更新配置
rds-atk edge get <name>
rds-atk edge list
rds-atk edge delete <name> --yes
rds-atk edge delete-all --yes
rds-atk edge redeploy-all --yes
rds-atk edge redeploy-status
```

部署源的具体合同（监听端口、目录排除规则等）以 `edge deploy --help` 与已验证口径为准。删除/批量重部署经[确认门](06-cli-conventions.md)。

## 调用

```bash
rds-atk edge invoke <name> --json '<payload>'
rds-atk edge invoke <name> --no-auth          # 匿名调用（函数需允许）
rds-atk edge body <name> --out <file>         # 导出函数体
```

## Secrets

```bash
rds-atk edge secret set <name> --key <KEY> --value '<value>'
rds-atk edge secret set-json <name> --json @secrets.json
rds-atk edge secret update <name> --key <KEY> --value '<value>'
rds-atk edge secret list <name>
rds-atk edge secret delete <name> --key <KEY> --yes
rds-atk edge secret delete-batch <name> --keys <K1,K2> --yes
```

!!! important "更新后需重新部署生效"

    修改 secret 后，函数须**重新部署**才能读取新值。密钥不得写入 argv/日志/提交；支持时用 `@file` / stdin 传入。

## 相关页面

- [实例管控与阿里云 API](08-admin-and-meta.md)
- [凭证与身份](03-credentials.md)
- [CLI 通用约定](06-cli-conventions.md)
- [RDS Supabase](../../supabase/index.md)