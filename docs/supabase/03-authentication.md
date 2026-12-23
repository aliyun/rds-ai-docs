# 认证（Authentication）

RDS Supabase Auth 提供注册、登录、用户信息更新和退出登录功能，可独立接入应用。先在 RDS 控制台为目标项目配置需要的登录方式，再用项目 URL 和匿名密钥[初始化 JavaScript SDK](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/use-rds-supabase-sdks)。下文的 `email`、`phone`、`password` 等变量均来自用户输入；手机号使用含国家或地区代码的格式。SMTP 密码、短信服务凭证和 OAuth 客户端密钥仅在服务端配置。

## 邮箱注册

1. 在阿里云控制台打开目标项目的 **Supabase Auth** 配置，启用邮箱注册并填写 SMTP（邮件发送服务）参数。
2. 根据应用配置前端地址、回调可访问地址、是否验证邮箱和邮件模板。
3. 在应用中调用 `signUp()`。如果未启用自动确认，用户需按收到的邮件完成确认。

| 基础参数 | 用途 |
|---|---|
| `GOTRUE_EXTERNAL_EMAIL_ENABLED` | 是否允许邮箱注册和登录 |
| `GOTRUE_SMTP_HOST`、`GOTRUE_SMTP_PORT` | SMTP 服务器和端口，例如 587 或 465，以邮件服务商要求为准 |
| `GOTRUE_SMTP_USER`、`GOTRUE_SMTP_PASS` | 登录 SMTP 服务的用户名和密码（或应用专用密码） |
| `GOTRUE_SMTP_ADMIN_EMAIL`、`GOTRUE_SMTP_SENDER_NAME` | 系统邮件的发件邮箱和发件人显示名称 |
| `GOTRUE_MAILER_AUTOCONFIRM` | 是否跳过邮箱验证，自动确认账号；需要验证邮箱所有权时不要开启 |
| `GOTRUE_SITE_URL`、`API_EXTERNAL_URL` | 用户操作完成后的前端地址，以及外部可访问的 API 地址 |

| 邮件模板参数 | 发送时机 |
|---|---|
| `GOTRUE_MAILER_TEMPLATES_CONFIRMATION` | 注册后确认邮箱 |
| `GOTRUE_MAILER_TEMPLATES_MAGIC_LINK` | 发送一次性登录链接 |
| `GOTRUE_MAILER_TEMPLATES_RECOVERY` | 重置密码 |
| `GOTRUE_MAILER_TEMPLATES_EMAIL_CHANGE` | 确认变更绑定邮箱 |
| `GOTRUE_MAILER_TEMPLATES_INVITE` | 邀请新用户 |
| `GOTRUE_MAILER_TEMPLATES_REAUTHENTICATION` | 敏感操作前重新认证 |

以 163 邮箱为例的完整配置步骤（获取 SMTP 授权码、配置邮箱认证和白名单、示例应用验证及自定义邮件模板）见 [RDS Supabase 邮件认证及邮件模板配置](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/configure-email-authentication-and-templates-for-rds-supabase)。

```javascript
const { data, error } = await supabase.auth.signUp({ email, password });
```

## 手机号注册

可以使用自有 **SMS Webhook**，也可以使用**阿里云 SMS Provider**。如果两者同时配置，**Webhook 优先**。

| 方式 | 在 Supabase Auth 中配置什么 |
|---|---|
| SMS Webhook | 设置 `GOTRUE_HOOK_SEND_SMS_ENABLED`，在 `GOTRUE_HOOK_SEND_SMS_URI` 中填写短信服务的 HTTPS 地址，在 `GOTRUE_HOOK_SEND_SMS_SECRETS` 中安全配置签名密钥（`v1,whsec_` 前缀，后接 Base64 编码值）。 |
| 阿里云 SMS Provider | 在[短信服务控制台](https://dysms.console.aliyun.com/overview)准备签名和模板。设置 `GOTRUE_SMS_PROVIDER=aliyun`，配置 `GOTRUE_SMS_ALIYUN_REGION_ID`、`GOTRUE_SMS_ALIYUN_SIGN_NAME`、`GOTRUE_SMS_ALIYUN_TEMPLATE_CODE`；地域见[服务接入点](https://help.aliyun.com/zh/sms/developer-reference/api-dysmsapi-2017-05-25-endpoint)。 |
| 阿里云 SMS 身份与模式 | 通过 `GOTRUE_SMS_ALIYUN_ACCESS_KEY_ID`、`GOTRUE_SMS_ALIYUN_ACCESS_KEY_SECRET` 配置服务身份，官网列出的权限为 `AliyunDysmsFullAccess` 和 `AliyunDypnsFullAccess`。使用[号码认证服务](https://dypns.console.aliyun.com/smsServiceOverview)自带的签名和模板时，设置 `GOTRUE_SMS_ALIYUN_IS_TEST=true`；使用自有签名和模板时留空或设为 `false`。 |
| 两种方式通用 | 需要验证手机号时设置 `GOTRUE_SMS_AUTOCONFIRM=false`；`GOTRUE_SMS_OTP_EXP` 指定一次性验证码的有效期（秒），例如 `60`。 |

```javascript
const { data, error } = await supabase.auth.signUp({
  phone, password, options: { channel: 'sms' },
});
```

完整配置步骤（SMS Webhook 的函数计算部署、阿里云 SMS Provider 凭证配置、白名单和公网访问设置）见 [RDS Supabase 短信认证配置（SMS Webhook + 阿里云 SMS Provider）](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/use-sms-webhook-or-sms-provider-to-configure-sms-based-authentication-for-rds-supabase)。更多说明见[手机号登录](https://supabase.com/docs/guides/auth/phone-login)和 [Send SMS Hook](https://supabase.com/docs/guides/auth/auth-hooks/send-sms-hook?queryGroups=language&language=http)。

## 第三方登录

1. 在第三方平台创建应用，取得应用 ID（或 OAuth 客户端 ID）与应用密钥。
2. 在项目的 **Supabase Auth** 配置中启用对应提供方，填写下表参数。回调地址应指向项目的 `/auth/v1/callback`，并与在第三方平台登记的地址一致。
3. 调用 `signInWithOAuth()`。将 `provider` 设置为表中对应的值，用户将跳转到该平台完成授权。

| 提供方 / `provider` | 启用、客户端 ID、密钥、回调地址参数 |
|---|---|
| 支付宝 `alipay` | `GOTRUE_EXTERNAL_ALIPAY_ENABLED`、`GOTRUE_EXTERNAL_ALIPAY_CLIENT_ID`、`GOTRUE_EXTERNAL_ALIPAY_SECRET`、`GOTRUE_EXTERNAL_ALIPAY_REDIRECT_URI` |
| 微信 `wechat` | `GOTRUE_EXTERNAL_WECHAT_ENABLED`、`GOTRUE_EXTERNAL_WECHAT_CLIENT_ID`、`GOTRUE_EXTERNAL_WECHAT_SECRET`、`GOTRUE_EXTERNAL_WECHAT_REDIRECT_URI` |
| Google `google` | `GOTRUE_EXTERNAL_GOOGLE_ENABLED`、`GOTRUE_EXTERNAL_GOOGLE_CLIENT_ID`、`GOTRUE_EXTERNAL_GOOGLE_SECRET`、`GOTRUE_EXTERNAL_GOOGLE_REDIRECT_URI` |
| GitHub `github` | `GOTRUE_EXTERNAL_GITHUB_ENABLED`、`GOTRUE_EXTERNAL_GITHUB_CLIENT_ID`、`GOTRUE_EXTERNAL_GITHUB_SECRET`、`GOTRUE_EXTERNAL_GITHUB_REDIRECT_URI` |

```javascript
const { data, error } = await supabase.auth.signInWithOAuth({ provider: 'alipay' });
```

微信认证只支持配置一组 AppID 和 AppSecret。微信开放平台为网站应用、移动应用分别分配 AppID，不能在同一个 RDS Supabase 实例同时配置两组凭证。需要多端登录时，可选邮箱或支付宝认证等方式。

支付宝、GitHub 的完整接入步骤（第三方平台创建应用与密钥配置、回调地址及网络配置）见 [RDS Supabase 第三方认证登录（支付宝）](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/configure-alipay-as-a-third-party-authentication-provider-for-rds-supabase)、[RDS Supabase 第三方认证登录（GitHub）](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/github-oauth-for-rds-supabase)。

## 登录、更新信息和退出

**密码登录**：按用户的注册方式选择其中一种调用；第三方账号使用上节的 OAuth 流程。

```javascript
const { data, error } = await supabase.auth.signInWithPassword({ email, password });
```

```javascript
const { data, error } = await supabase.auth.signInWithPassword({ phone, password });
```

**更新用户**：必须处于登录状态。传入新邮箱或新密码；启用邮箱验证时应按邮件提示完成确认。

```javascript
const { data, error } = await supabase.auth.updateUser({ email: newEmail });
```

```javascript
const { data, error } = await supabase.auth.updateUser({ password: newPassword });
```

**退出登录**：结束会话，而不是删除用户账号。

```javascript
const { error } = await supabase.auth.signOut();
```

相关参考：[Supabase Auth](https://supabase.com/docs/guides/auth)、[JavaScript Auth API](https://supabase.com/docs/reference/javascript/auth-api)。

来源：[阿里云帮助中心 · 认证（Authentication）](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/authentication)。
