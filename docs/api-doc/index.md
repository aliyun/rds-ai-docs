# API 参考文档

本文档描述通过 Kong AI Gateway 暴露的所有 Supabase 模块 API 接口，包括认证方式、请求路径和访问控制策略。所有 API 均以实例连接地址作为 Base URL。

接口清单为当前版本快照；最新接口与在线调试以实例 One Console 的 API Docs 页面为准。

## 占位符约定

示例中的占位符请替换为您的实际值：

| 占位符 | 含义 |
|--------|------|
| `<BASE_URL>` | 实例连接地址 |
| `<ANON_KEY>` | 实例 anon key |
| `<SERVICE_ROLE_KEY>` | 实例 service_role key |
| `<USER_JWT>` | 用户登录后获得的用户 JWT |
| `<API_KEY>` | Knowledge Graph 访问密钥（由平台管理员提供） |

!!! danger "密钥安全"
    请妥善保管密钥，不要写入代码仓库、前端页面或公开文档。建议从环境变量读取。

## 认证方式概览

| 认证方式 | 标签 | 说明 | 适用接口 |
|----------|------|------|----------|
| APIKEY | KEY-AUTH | 在请求头中添加 `apikey` 字段，值为 Supabase anon key 或 service_role key | 大部分受保护接口 |
| BEARER | BEARER | 使用 `Authorization: Bearer <token>` 头，网关自动转换为 apikey | 边缘函数、LLM 代理 |
| COOKIE | SSO | 通过 One Console 登录态（Session Cookie）自动鉴权，无需手动传 key | Studio、Knowledge Graph |
| OPEN | 无认证 | 公开接口，无需任何认证凭据即可访问 | Auth 回调 |
| ADMIN | 仅管理员 | 仅允许 service_role key（admin ACL 组）访问，anon key 将被拒绝 | pg-meta |

## 模块索引

| 模块 | 基础路径 | 说明 |
|------|----------|------|
| [认证 Auth](01-auth.md) | `/auth/v1/` | GoTrue 认证服务：用户注册、登录、OAuth 和管理员管理 |
| [数据库 REST](02-rest.md) | `/rest/v1/` | PostgREST 自动将 PostgreSQL 表映射为 RESTful API |
| [实时订阅 Realtime](03-realtime.md) | `/realtime/v1/` | 基于 Phoenix Channels 的 WebSocket 实时订阅 |
| [对象存储 Storage](04-storage.md) | `/storage/v1/` | 文件上传、下载和存储桶管理 |
| [数据库管理 pg-meta](05-pgmeta.md) | `/pg/` | PostgreSQL 元数据管理和 SQL 查询（仅管理员） |
| [Knowledge Graph](06-graph.md) | `/rag/v1/` · `/rag` | 知识图谱服务：数据集、文档、查询检索、本体、Agent 等 |
| [边缘函数 Edge Function](15-edgefunction.md) | `/functions/v1/` · `/secrets/v1` · `/sandbox/v1/` | 边缘函数、Secret 与沙箱模板管理 |
| [LLM 代理](16-llm.md) | `/llm/v1/` | 转发请求到上游 LLM 服务，支持 OpenAI 兼容与 Anthropic 协议 |

## 最佳实践

阿里云官方实战配置指南：

**认证 Auth**

- [邮件认证及邮件模板配置](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/configure-email-authentication-and-templates-for-rds-supabase)：配置 SMTP 邮件服务器，实现邮箱注册、登录验证、密码重置及自定义邮件模板。
- [第三方认证登录（支付宝）](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/configure-alipay-as-a-third-party-authentication-provider-for-rds-supabase)：集成支付宝 OAuth，实现支付宝账号一键登录。
- [第三方认证登录（GitHub）](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/github-oauth-for-rds-supabase)：集成 GitHub OAuth 2.0，实现 GitHub 账号无密码登录。
- [短信认证（SMS Webhook / 阿里云 SMS Provider）](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/use-sms-webhook-or-sms-provider-to-configure-sms-based-authentication-for-rds-supabase)：通过阿里云短信服务实现手机号 + 验证码认证。

**实时订阅 Realtime**

- [构建安全的实时聊天应用](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/building-a-secure-real-time-chat-application-with-rds-and-supabase-realtime)：结合 RLS 行级安全，构建数据库层强制访问控制的端到端实时聊天应用。

**边缘函数 Edge Function**

- [使用沙箱和边缘函数](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/using-sandboxes-and-edge-functions)：基于 e2b SDK 的安全隔离沙箱与 Deno 运行时的边缘函数：启用、部署、Secret 管理全流程。
