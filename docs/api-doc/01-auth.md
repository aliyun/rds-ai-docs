# 认证 Auth

GoTrue 认证服务，提供用户注册、登录、OAuth 和管理员管理接口。

基础路径：`/auth/v1/`。所有示例中的 `<BASE_URL>` 请替换为实例连接地址。

!!! note "认证要求"
    开放路由（verify、callback、authorize）无需 apikey，可直接调用。受保护的路由需要同时提供 `apikey` 头（anon key 或 service_role key）和用户 JWT（Authorization 头）。管理员路由（`/auth/v1/admin/*`）仅允许 service_role key 访问。

### 用户注册

`POST /auth/v1/signup` · 认证：`apikey`

用户注册。支持邮箱注册和手机号注册，返回用户信息和访问令牌。

```bash
curl -X POST https://<BASE_URL>/auth/v1/signup \
  -H "Content-Type: application/json" \
  -H "apikey: <ANON_KEY>" \
  -d '{"email": "user@example.com", "password": "your-password"}'
```

### 用户登录

`POST /auth/v1/token?grant_type=password` · 认证：`apikey`

用户登录，获取访问令牌。支持密码登录和刷新令牌（grant_type=refresh_token）。

```bash
curl -X POST "https://<BASE_URL>/auth/v1/token?grant_type=password" \
  -H "Content-Type: application/json" \
  -H "apikey: <ANON_KEY>" \
  -d '{"email": "user@example.com", "password": "your-password"}'
```

### 获取当前用户

`GET /auth/v1/user` · 认证：`apikey`

获取当前登录用户的信息。需要在 Authorization 头中传入用户 JWT。

```bash
curl https://<BASE_URL>/auth/v1/user \
  -H "apikey: <ANON_KEY>" \
  -H "Authorization: Bearer <USER_JWT>"
```

### 更新当前用户

`PUT /auth/v1/user` · 认证：`apikey`

更新当前用户信息（邮箱、密码、用户数据等）。

```bash
curl -X PUT https://<BASE_URL>/auth/v1/user \
  -H "Content-Type: application/json" \
  -H "apikey: <ANON_KEY>" \
  -H "Authorization: Bearer <USER_JWT>" \
  -d '{"data": {"name": "新名字"}}'
```

### 用户登出

`POST /auth/v1/logout` · 认证：`apikey`

用户登出，使当前会话的刷新令牌失效。

```bash
curl -X POST https://<BASE_URL>/auth/v1/logout \
  -H "apikey: <ANON_KEY>" \
  -H "Authorization: Bearer <USER_JWT>"
```

### 验证邮箱/短信

`POST /auth/v1/verify` · 认证：`OPEN`

验证邮箱或短信验证码。此接口无需认证即可访问。

```bash
curl -X POST https://<BASE_URL>/auth/v1/verify \
  -H "Content-Type: application/json" \
  -d '{"type": "signup", "token": "verification-token"}'
```

### OAuth 登录

`GET /auth/v1/authorize` · 认证：`OPEN`

启动 OAuth 登录流程（支持 GitHub、Google 等第三方登录）。此接口无需认证。

```bash
curl -L "https://<BASE_URL>/auth/v1/authorize?provider=github"
```

### OAuth 回调

`GET /auth/v1/callback` · 认证：`OPEN`

OAuth 回调地址，由第三方认证服务商重定向到此接口完成登录。此接口无需认证。

### 管理员：列出所有用户

`GET /auth/v1/admin/users` · 认证：`ADMIN`

管理员：列出所有用户。需要 service_role key 认证。

```bash
curl https://<BASE_URL>/auth/v1/admin/users \
  -H "apikey: <SERVICE_ROLE_KEY>" \
  -H "Authorization: Bearer <SERVICE_ROLE_KEY>"
```

### 管理员：删除用户

`DELETE /auth/v1/admin/users/{user_id}` · 认证：`ADMIN`

管理员：删除指定用户。需要 service_role key 认证。

```bash
curl -X DELETE https://<BASE_URL>/auth/v1/admin/users/user-uuid-here \
  -H "apikey: <SERVICE_ROLE_KEY>" \
  -H "Authorization: Bearer <SERVICE_ROLE_KEY>"
```
