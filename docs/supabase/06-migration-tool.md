# Supabase 迁移工具

Supabase 迁移工具支持两条路径：**Supabase Cloud → RDS Supabase**，以及 **RDS Supabase → RDS Supabase**。目标端均为已开通的 RDS Supabase 项目。可以通过 Web UI 查看进度，也可以通过 CLI 在终端、CI/CD 或 Kubernetes Job 中按需迁移。

## 迁移内容与顺序

全量迁移只运行已启用的管道，顺序固定为 **Auth → Database → Storage → Edge Functions**。业务表可能引用 `auth.users`，因此不能先恢复业务表、再恢复其引用的用户。

| 管道 | 迁移内容 | 目标端行为与限制 |
|---|---|---|
| Auth | 默认迁移 `auth.users`、`auth.identities` 的数据，可选 `auth.mfa_factors`。 | GoTrue 已管理目标端 `auth` Schema，不迁移 DDL。工具以复制模式导入数据，跳过触发器和相应约束检查；重复键按警告处理。请对比用户数据，不要只检查进程退出状态。 |
| Database | 用 `pg_dump` 和 `pg_restore` 等工具迁移表结构与数据。可选 Schema、角色，以及 `custom`（推荐）或 `plain` 转储格式。 | 可在恢复前删除并重建选中的 Schema。目标库名应为 `supabase_db`，不要误填 `postgres`。 |
| Storage | 通过 Storage REST API 流式复制桶和文件，保留 MIME `Content-Type`。可按桶或按对象清单迁移，默认并发数为 5。 | 缺少的桶会创建；已有桶的属性不变。上传使用 upsert，**覆盖同路径的目标文件**。 |
| Edge Functions | 下载源函数的 eszip 包并部署，可按函数名选择范围。 | 迁往 RDS 推荐 `api` 模式，以 multipart 表单调用 `POST /functions/v1/manage/deploy?slug={slug}`；也可选择 `cli`，使用 `supabase functions deploy`。API 模式依赖目标端的函数运行服务。 |

!!! warning "先核对目标端，尤其是非空实例"

    `migration.database.clean_target_before_restore` 会在恢复前执行 `DROP SCHEMA … CASCADE` 并重建 Schema，目标数据和依赖对象会被删除。**RDS 实例间迁移模板启用了该选项**。目标端有业务数据时务必先关闭，并检查 Auth 的 `truncate_before_restore` 同样未开启。确认备份可恢复后再开始；关闭清理也不能阻止 Storage 覆盖同名文件。

## 迁移前准备

1. [开通目标项目](01-project-guide.md#开通-rds-supabase-项目)，确认运行正常。记录项目的 API 地址和关联 PostgreSQL 的连接地址，二者用途不同。
2. 在目标项目详情的 **白名单信息** 中添加迁移机的出口 IP；在关联 RDS PostgreSQL 实例上另行[设置 IP 白名单](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/configure-an-ip-address-whitelist-for-an-apsaradb-rds-for-postgresql-instance)，允许数据库直连。源端也须放行同一出口 IP。按官网的 RDS 实例间迁移方案，源、目标 PostgreSQL 实例均需开放公网端点，并分别设置白名单。
3. 准备受信任的迁移机。Docker 镜像的构建文件包含 Python 3.12 和 PostgreSQL 18 客户端；本地源码部署需 Python 3.10 及以上，并安装 `pg_dump`、`pg_restore`、`psql`。客户端版本不得低于源端、目标端数据库版本中的较高者。

## 步骤一：下载工具并配置迁移范围

下载官网的[迁移工具源码包](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260717/ijwqhi/supabase-migration-master-v1.2.zip)，解压后进入含 `Dockerfile`、`docker-compose.yaml` 和 `config/` 的目录。按场景**二选一**，复制模板为 `config/default.yaml`（随包 Compose 默认挂载这个文件）：

```bash
cp config/default.yaml.example config/default.yaml
```

```bash
cp config/rds-to-rds.example.yaml config/default.yaml
```

### 填写源端和目标端连接信息

| 字段 | Supabase Cloud 源端 | RDS Supabase 源端 |
|---|---|---|
| `source.project_ref` | 项目标识，即 `<project_ref>.supabase.co` 中的 `<project_ref>`。 | 留空。 |
| `source.database_url` | 从 Dashboard **Settings > Database > Connection string (URI)** 获取，供 `pg_dump` 直连。 | 从关联 RDS PostgreSQL 实例获取连接地址，库名为 `supabase_db`。 |
| `source.service_role_key` | 在 Dashboard **Settings > API** 获取 `service_role` 密钥，供源端项目 API 使用。 | 在项目详情获取 [ServiceKey](01-project-guide.md#获取-service-api-key)。 |
| `source.management_api_token` | 在 **Account > Access Tokens** 获取管理 API 令牌，用于 Edge Functions 管理。非空时工具识别为 Cloud 源端。 | 留空，工具使用 RDS 项目自身的函数管理 API。 |
| `source.api_base` | `https://<project_ref>.supabase.co`。 | 源项目的网关连接地址，不是数据库地址。 |

两种迁移路径的**目标端配置相同**：

| 字段 | 从哪里获取、用于什么 |
|---|---|
| `target.project_url` | RDS 项目详情 **网络信息** 中的项目连接地址。 |
| `target.api_base` | 目标项目的 API 网关地址，通常与 `target.project_url` 相同。 |
| `target.database_url` | 关联 RDS PostgreSQL 的直连 URI，使用数据库账号、密码及实例连接地址，端口通常为 `5432`，数据库名填写 `supabase_db`。 |
| `target.service_role_key` | 在目标项目详情 **获取 API Key** 中复制 `ServiceKey`，用于目标 Storage、Auth 和 Functions API。 |

凭证可以通过受保护的环境变量注入，覆盖模板中的值。变量前缀为 `MIGRATOR_`，双下划线 `__` 表示层级。例如，`MIGRATOR_SOURCE__DATABASE_URL` 对应 `source.database_url`，`MIGRATOR_TARGET__SERVICE_ROLE_KEY` 对应 `target.service_role_key`。不要将真实值提交到仓库或记录到日志。

### 按场景选择管道

编辑模板已有的 `migration` 配置。以下片段示例仅迁移 `public` Schema 和存储文件，不清理目标 Schema。**Cloud 源端**可能无权导出 Auth 数据，先显式设置 `auth.enabled: false`，确认需要且有权限后再启用；**RDS 实例间**若业务表引用源端用户，应启用 Auth，先迁用户再迁数据库。

```yaml
migration:
  auth:
    enabled: false
  database:
    enabled: true
    schemas: [public]
    dump_format: custom
    clean_target_before_restore: false
  storage:
    enabled: true
  edge_functions:
    enabled: false
    deploy_method: api
```

根据需要在对应管道设置 `database.include_roles`、`auth.include_mfa_factors`、`storage.buckets` 或 `edge_functions.functions`。本地部署若未将客户端加入 `PATH`，在 `migration.database.pg_bin_path` 填写 PostgreSQL 客户端工具所在目录；Docker 部署使用镜像内的目录，不要沿用宿主机路径。

### 按对象清单补迁 Storage 文件

只需补迁部分文件时，提供**完整对象路径**（`桶名/对象路径`，支持多级目录）。提供清单后工具跳过全桶扫描，优先使用清单，忽略 `buckets` 过滤条件。以下三种方式任选其一：

- 少量对象用 `--objects`，多个路径以逗号分隔：

    ```bash
    rds-supabase-migrator migrate storage -c config/default.yaml \
      --objects 'media/lessons/intro.mp4,avatars/demo/profile.png'
    ```

- 大量对象用 `--objects-file`。文件中每行一条路径，空行和以 `#` 开头的行会被忽略：

    ```bash
    rds-supabase-migrator migrate storage -c config/default.yaml --objects-file objects.txt
    ```

- 在 `migration.storage.objects` 中配置列表，CLI 和 Web UI 均会读取；也可在 Web UI 的 Storage 配置区填写。一次性重试还可使用随包的 `scripts/retry_storage.py`。

    ```yaml
    migration:
      storage:
        enabled: true
        objects:
          - media/lessons/intro.mp4
          - avatars/demo/profile.png
    ```

## 步骤二：部署工具

**Docker Compose（推荐）**：确认已填好 Compose 挂载的 `config/default.yaml`，在解压目录运行：

```bash
docker compose up -d
```

工具的 Web UI 使用 `8080` 端口。它可以修改配置和执行迁移；请通过防火墙、容器端口绑定或受控网络限制为仅迁移操作者可访问，不要将管理端口暴露到公网。

**Docker run**：无 Compose 时，先构建镜像，再选择挂载文件或传入环境变量。将下列 `MIGRATOR_BIND_ADDRESS` 设为迁移机的回环地址或受保护的管理网地址。

```bash
docker build -t supabase-migrator .
docker run --rm -p "${MIGRATOR_BIND_ADDRESS:?}:8080:8080" \
  -v "$PWD/config/default.yaml:/app/config/default.yaml:ro" supabase-migrator
```

不挂载配置文件时，可使用 `-e` 转发已安全注入宿主环境的配置。以下以 Cloud 源端为例，请同时传入所需的管道开关和范围，启动后先在界面核对配置：

```bash
docker run --rm -p "${MIGRATOR_BIND_ADDRESS:?}:8080:8080" \
  -e MIGRATOR_SOURCE__PROJECT_REF -e MIGRATOR_SOURCE__DATABASE_URL \
  -e MIGRATOR_SOURCE__SERVICE_ROLE_KEY -e MIGRATOR_SOURCE__MANAGEMENT_API_TOKEN \
  -e MIGRATOR_SOURCE__API_BASE -e MIGRATOR_TARGET__DATABASE_URL \
  -e MIGRATOR_TARGET__SERVICE_ROLE_KEY -e MIGRATOR_TARGET__API_BASE \
  -e MIGRATOR_MIGRATION__AUTH__ENABLED=false supabase-migrator
```

仅执行一次 CLI 任务时，无需启动 Web UI 或映射端口。例如先试运行；确认源端、目标端和范围无误后，正式执行时再去掉 `--dry-run`：

```bash
docker run --rm -v "$PWD/config/default.yaml:/app/config/default.yaml:ro" \
  supabase-migrator rds-supabase-migrator migrate all -c /app/config/default.yaml --dry-run
```

**本地源码部署**：安装符合源、目标版本要求的 PostgreSQL 客户端（例如两端均为 17 时，macOS 可用 `brew install postgresql@17`），用 `pg_dump --version` 或其完整路径检查版本。在工具的解压目录创建虚拟环境并安装工具：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -e .
rds-supabase-migrator --help
```

使用 CLI 可直接进入下一步。需要界面时运行 `rds-supabase-migrator serve -c config/default.yaml --port 8080`；未安装可编辑包时，也可在已安装依赖的环境执行 `PYTHONPATH=src python -m uvicorn supabase_migrator.main:app --port 8080`。在迁移机的浏览器中打开对应的管理地址。

## 步骤三：验证连接并执行迁移

### 使用 CLI

1. 检查源、目标端连通性，再检查本次任务配置。这两条命令不会执行迁移：

    ```bash
    rds-supabase-migrator validate -c config/default.yaml
    rds-supabase-migrator migrate all -c config/default.yaml --dry-run
    ```

2. 核对目标项目、数据库名、备份和覆盖策略。全量迁移按固定顺序执行已启用的管道：

    ```bash
    rds-supabase-migrator migrate all -c config/default.yaml
    ```

3. 如果只需重试一个阶段，用 `auth`、`database`、`storage` 或 `edge-functions` 代替 `all`。例如 `rds-supabase-migrator migrate storage -c config/default.yaml` 只处理 Storage。日志输出到终端；每次任务结束后工具会清理中间文件，但**不会撤销已经写入目标端的数据**。

### 使用 Web UI

1. 打开迁移工具的 Web UI，在 **配置** 页确认源端、目标端、管道和范围，单击 **测试连接**。
2. 在 **迁移** 页选择 **开始全量迁移** 或单管道的 **仅迁移** 操作。迁移期间保持浏览器和工具进程运行。
3. 在 **日志** 页查看当前管道、进度和错误。中断后可重新执行；重试前先核对已经完成的管道和文件覆盖范围。

## 验证迁移结果

| 对象 | 在目标端检查什么 |
|---|---|
| 用户 | 在 Dashboard 的 **Authentication > Users** 比对源、目标用户总数，检查冲突警告。 |
| 业务表 | 连接目标 `supabase_db`，在源、目标两端统计相同 Schema 的表数和关键表行数。 |
| 文件 | 在 **Storage** 比对桶和对象列表，抽查文件能否预览或下载，并确认目标桶的访问属性。 |
| 函数 | 在 **Edge Functions** 核对函数列表，并在授权环境通过 Dashboard 或 HTTP 调用验证预期结果。 |

例如，在两端分别执行以下查询，替换 `your_table` 为需要核对的实际表名：

```sql
SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public';
SELECT count(*) FROM public.your_table;
```

## CLI 命令参考

基本格式为 `rds-supabase-migrator <命令> [管道] [选项]`。`validate` 检查配置及连通性，`migrate` 执行迁移，`serve` 启动 Web UI。`migrate` 支持 `all`、`auth`、`database`、`storage` 和 `edge-functions`。

| 选项 | 用途 |
|---|---|
| `-c, --config` | 指定本次任务使用的 YAML 文件。 |
| `--source-db-url`、`--target-db-url` | 临时覆盖源端或目标端数据库连接串。 |
| `--source-service-role-key`、`--target-service-role-key` | 临时覆盖服务端密钥；避免把凭证写入 shell 历史或暴露在进程参数中，优先使用受保护的环境变量。 |
| `--dry-run` | 只检查配置和连通性，不执行迁移。 |
| `-v, --verbose` | 显示调试日志；分享日志前先脱敏。 |
| `--objects`、`--objects-file` | 仅适用于 `migrate storage`，分别从逗号分隔的字符串或清单文件读取对象路径。 |

退出码：`0` 表示成功；`1` 表示配置错误或连接失败；`2` 表示迁移过程中有管道失败；`130` 表示用户中断（例如按下 Ctrl+C）。

## Web UI 的 HTTP 接口

下列接口由**迁移工具**提供，不是 RDS 实例的管理 API。只允许受信任的调用方访问。

| 方法 | 路径 | 作用 |
|---|---|---|
| GET | `/api/config` | 获取当前配置，密钥字段脱敏 |
| PUT | `/api/config` | 更新配置 |
| POST | `/api/config/validate` | 测试源、目标端连接 |
| POST | `/api/migrate/all` | 按顺序执行已启用的管道 |
| POST | `/api/migrate/auth` | 仅迁移认证数据 |
| POST | `/api/migrate/database` | 仅迁移业务数据库 |
| POST | `/api/migrate/storage` | 仅迁移存储文件 |
| POST | `/api/migrate/edge-functions` | 仅部署函数 |
| POST | `/api/migrate/cancel` | 取消正在执行的任务 |
| GET | `/api/status` | 查询状态和进度 |
| GET | `/api/logs` | 通过服务器发送事件（SSE）读取实时日志流 |

## 常见问题

| 现象或问题 | 处理方法 |
|---|---|
| 测试连接失败 | 分别检查源、目标的数据库和项目白名单、迁移机出口 IP、数据库名，以及服务端密钥是否完整。RDS 实例间还要检查两端的 PostgreSQL 公网端点。 |
| `pg_dump version mismatch` | 安装不低于两端数据库最高版本的客户端，将 `pg_bin_path` 指向对应工具目录。 |
| 只需迁移失败的阶段或文件 | 选择对应的 CLI 子命令、Web UI 按钮或单管道 HTTP 接口。对于少量文件，使用对象清单重试，不需要重扫所有桶。 |
| 目标已有文件或已有桶 | 同路径文件会被覆盖；已有桶不会重建或修改属性。 |
| Edge Functions 部署失败 | 检查 `target.api_base` 是否为项目网关，并确认目标端的函数运行服务正常，使用 RDS 推荐的 `api` 部署模式。 |
| 去哪里看日志？ | Web UI 查看 **日志**，Compose 部署使用 `docker compose logs -f migrator`。CLI 日志直接输出到终端；如需保存，限制日志文件访问权限，不要对外分发未脱敏日志。 |
| 两种迁移场景最大的区别是什么？ | Cloud 源端填写管理令牌和项目标识；RDS 源端这两项留空，使用自身的项目 API。两种场景都应按目标端是否已有业务数据来决定清理策略。 |

来源：[阿里云帮助中心 · Supabase 迁移工具](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/supabase-migration-tool)。
