# 存储（Storage）

RDS Supabase Storage 用**存储桶**（bucket）隔离不同的访问规则，用**文件夹**组织路径，用**文件**存放图片、音视频等对象。公开资源和用户私有资料应放在不同的桶里。HTML 文件以纯文本提供，而不是作为网页执行。桶、文件夹和文件名请遵循 [OSS 命名规范](https://help.aliyun.com/zh/oss/terms-2)，分别参见[存储空间命名](https://help.aliyun.com/zh/oss/user-guide/bucket-naming-conventions)和[对象命名](https://help.aliyun.com/zh/oss/user-guide/object-naming-conventions)。

## 配置存储后端

项目默认提供内置的阿里云 OSS，无需在自己的 OSS 控制台创建或管理这个后端。如果使用自有 OSS 或其他兼容 S3 的对象存储，在项目的 Storage 配置中设置以下参数。

| 后端参数 | 说明 |
|---|---|
| `GLOBAL_S3_ENDPOINT` | 服务的 HTTPS 地址，例如 `https://oss-cn-beijing.aliyuncs.com`。 |
| `GLOBAL_S3_BUCKET` | 后端桶的名称，须符合对象存储的命名规则。 |
| `REGION` | 后端地域的小写代码，例如 `cn-beijing`。 |
| `TENANT_ID` | 用于存放项目文件的目录名，建议使用项目 ID；无需手动创建目录。 |
| `AWS_ACCESS_KEY_ID`、`AWS_SECRET_ACCESS_KEY` | 后端存储的访问凭证，通过服务端配置提供，不要放入应用前端。 |
| `AWS_SESSION_TOKEN` | 使用 STS 临时凭证时填写会话令牌；使用长期凭证时省略。 |
| `USE_DEFAULT_S3_BACKEND` | 使用自定义后端时设为 `false` 或留空，不能为 `true`；使用内置 OSS 时设为 `true`。 |
| `FILE_SIZE_LIMIT` | 独立于后端选择的通用参数。设置单个文件的大小上限，单位为字节，须为正整数；例如 `10485760` 表示 10 MiB。 |

!!! warning "切换后端前先备份文件、记录配置"

    切换到自定义后端会释放原有的内置 OSS。切回内置 OSS 会清空自定义 OSS 配置。不要把修改参数当作文件迁移操作。

## 开放 S3 协议访问

后端配置决定**文件保存在哪里**；S3 协议配置决定**应用能否使用 S3 客户端访问 Storage**。两者使用不同的参数和凭证。协议地址为 `<项目连接地址>/storage/v1/s3`，地域与实例一致。

| 协议参数 | 说明 |
|---|---|
| `S3_PROTOCOL_ENABLED` | `true` 启用 S3 协议访问；`false` 关闭。 |
| `S3_PROTOCOL_ACCESS_KEY_ID`、`S3_PROTOCOL_ACCESS_KEY_SECRET` | S3 客户端访问该地址时的凭证。可选，只允许字母和数字；未指定时由后台随机生成。 |

## 在 Dashboard 中管理文件

1. [登录 Supabase Dashboard](01-project-guide.md#登录-supabase-dashboard)，在左侧选择 **Storage > New bucket**，输入桶名。桶名创建后不能修改；默认类型 **Standard bucket** 兼容 S3。
2. 选择访问方式。默认是私有桶，读取文件需要授权。只有当桶内**所有文件都可以公开读取**时才开启 **Public bucket**，例如用于网站图标。可用 **Restrict file size** 和 **Restrict MIME types** 限制上传文件的大小和类型。单击 **Create** 后，桶会出现在列表中。
3. 打开桶，按需单击 **Create folder** 创建文件夹，再用 **Upload files** 上传一个或多个文件。
4. 上传完成后，在文件的 **…** 菜单中选择 **Download**、**Get URL**、**Move** 或 **Delete**。获取 URL 本身不会把私有对象变为公开对象。

## 使用 JavaScript SDK 管理文件

在受信任的服务端安装 `@supabase/supabase-js`，将项目 URL 和[项目 ServiceKey](01-project-guide.md#获取-service-api-key)以环境变量 `SUPABASE_URL`、`SUPABASE_SERVICE_KEY` 注入。不要在浏览器使用此密钥。用户端上传文件时应使用匿名密钥和用户会话，并按下节设置 RLS 策略。

下面的服务端示例创建一个**用于公开演示文件的新桶**，上传文本、取得公开 URL，再下载文件并列出目录内容。每次测试请选择未使用的桶名；如果桶已存在，应先确认其用途和访问规则，跳过创建步骤，不要为了运行示例而改变已有桶的可见性。

```javascript
import { createClient } from '@supabase/supabase-js';

const supabase = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_KEY);
const bucketName = 'demo-public-assets';
const objectPath = `examples/message-${Date.now()}.txt`;
const { error: createError } = await supabase.storage.createBucket(bucketName, { public: true });
if (createError) throw createError;

const bucket = supabase.storage.from(bucketName);
const file = new Blob(['Hello, Supabase Storage!'], { type: 'text/plain' });
const { error: uploadError } = await bucket.upload(objectPath, file, {
  cacheControl: '3600', upsert: false,
});
if (uploadError) throw uploadError;

const { data: link } = bucket.getPublicUrl(objectPath);
const { data: downloaded, error: downloadError } = await bucket.download(objectPath);
if (downloadError) throw downloadError;
const { data: files, error: listError } = await bucket.list('examples');
if (listError) throw listError;
console.log(link.publicUrl, downloaded.size, files.map(file => file.name));
```

相关 API：[创建桶](https://supabase.com/docs/reference/javascript/storage-createbucket)、[上传文件](https://supabase.com/docs/reference/javascript/storage-from-upload)、[下载文件](https://supabase.com/docs/reference/javascript/storage-from-download)。

## 设置存储访问策略

Storage Policies 通过 PostgreSQL 行级安全（RLS）控制对 `storage.objects` 的操作。**公开读取**和**仅限本人访问**是不同需求，不要把下面两个示例用于同一个私有桶。

**在界面中设置**：

1. 在 Dashboard 选择 **Storage > Policies**，定位目标桶并单击 **New Policy**。
2. 选择 **Get a policy from a template** 使用模板，或 **Create a new policy from scratch** 自行定义。
3. 填写 **Policy name**、**Allowed operation**（如 `SELECT` 读取或列举，`INSERT` 上传）、**Target roles**（如已登录用户 `authenticated`）和 **Policy definition**（如 `bucket_id = 'avatars'`）。
4. 单击 **Review** 核对生成的 SQL，再单击 **Save policy**。

**在 SQL Editor 中设置**：也可以直接执行 `CREATE POLICY`。例如，下面的策略允许任何人读取 `public-assets` 桶中的对象；不要对含敏感资料的桶使用此策略。

```sql
CREATE POLICY "Read public assets" ON storage.objects FOR SELECT
USING (bucket_id = 'public-assets');
```

对于私有桶 `avatars`，以下两条策略只允许已登录用户上传、读取其个人目录中的文件。对象路径的第一段必须为该用户的 ID，例如 `<用户 ID>/avatar.png`。这两条策略**不授予更新或删除权限**。

```sql
CREATE POLICY "Upload own avatars" ON storage.objects FOR INSERT TO authenticated
WITH CHECK (bucket_id = 'avatars' AND (storage.foldername(name))[1] = auth.uid()::text);

CREATE POLICY "Read own avatars" ON storage.objects FOR SELECT TO authenticated
USING (bucket_id = 'avatars' AND (storage.foldername(name))[1] = auth.uid()::text);
```

更多策略示例见 [Supabase 行级安全文档](https://supabase.com/docs/guides/database/postgres/row-level-security)。

来源：[阿里云帮助中心 · 存储（Storage）](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/storage)。
