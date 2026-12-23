# 产品介绍与项目管理

[Supabase](https://supabase.com/docs) 是基于 PostgreSQL 的开源后端服务平台（BaaS），可以自托管，也可以按需使用其中的组件。RDS Supabase 将这些能力适配到阿里云 RDS PostgreSQL。本页介绍如何选择配置、开通项目、访问 Supabase Dashboard，以及不再使用项目时如何处理关联资源。

## 功能与适用场景

| 能力 | 在项目中可以做什么 |
|---|---|
| [数据库](02-database.md) | 使用 PostgreSQL 及其扩展，通过自动生成的 RESTful 或 GraphQL API 访问数据。 |
| [认证与授权](03-authentication.md) | 将用户注册、登录和第三方身份认证集成到应用，也可独立使用认证模块。 |
| [对象存储](04-storage.md) | 使用内置的阿里云 OSS 后端或对接自有 OSS，存储文件，支持断点续传及存储压缩。 |
| [实时消息](05-realtime.md) | 通过频道订阅数据库变更、在客户端之间广播消息，以及同步在线用户状态。 |
| 向量与 AI | 通过 [pgvector](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/pgvector-use-guide) 在业务数据库中存储、索引和检索嵌入向量。应用可接入 LLM 和嵌入模型 API（如 Hugging Face、SageMaker），通过 [rds_ai](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/ai-rds-ai) 对接百炼或 PAI。内置 AI 助手通过百炼使用通义千问。 |

- **验证原型（MVP）**：定义表结构后即可使用数据 API，再按需添加认证和实时订阅，无需先开发整套后端。
- **开发 AI 应用**：将多模态数据的向量与业务数据一起存储、检索，通过应用 API 和模型服务处理查询。
- **搭建 SaaS 或企业协作平台**：用数据库记录项目进展，用存储管理内容资产，用实时消息同步状态。

## 开通前：授权、计费与规格

首次使用时，在创建项目页面单击 **前往授权**，授权服务关联角色 `AliyunServiceRoleForRds`、`AliyunServiceRoleForRdsPgsqlOnEcs` 和 `AliyunServiceRoleForRDSAISupabase`。角色授权本身不收费。

如果使用 RAM 用户，按[RAM 资源授权](https://help.aliyun.com/zh/rds/use-ram-for-resource-authorization#reference-lnh-1mn-12b)配置以下权限。只读权限用于查看，创建、删除项目需要管理权限。

| 权限策略 | 用途 |
|---|---|
| `AliyunRDSAIReadOnlyAccess` 或 `AliyunRDSAIFullAccess` | 只读访问或管理 RDS AI 应用开发资源 |
| `AliyunVPCFullAccess` | 管理专有网络（VPC） |
| `AliyunRDSFullAccess` | 管理 RDS 实例 |
| `AliyunRAMReadOnlyAccess` | 查看 RAM 用户、组和授权信息 |

**计费**：Supabase 模块免费，创建项目时同时创建的 RDS PostgreSQL 实例按[实例规格](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/billable-items-billing-methods-and-pricing#b53bebc736ltm)和[存储空间](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/billable-items-billing-methods-and-pricing#1da116ea966k8)计费，付费类型与项目一致。

**免费试用**：此前未在 RDS 产生过付费金额的新用户，可从[试用创建页](https://yaochi-buy.aliyun.com/rds-ai-create?custom=true&request=%7B%22rds_nodetype%22%3A%22HighAvailability%22%2C%22rds_class%22%3A%22pg.n2.2c.2m%22%2C%22rds_storage%22%3A%2250%22%2C%22duration%22%3A%221%22%7D)申请高可用系列、通用型 `pg.n2.2c.2m`（2 核 4 GB）、50 GB 存储空间的实例。试用存储空间只能选 50 GB。申请前请查看[免费试用规则](https://free.aliyun.com/)和[RDS Supabase 免费试用教程](https://help.aliyun.com/zh/document_detail/2978769.html)。如果未领取过试用但无法按此规格创建，可[提交试用申请](https://page.aliyun.com/form/act1688317272/index.htm)。

**引擎与日志限制**：支持 RDS PostgreSQL 17 和 18。低于 17 的实例不能用于开通该项目，应新建受支持版本的项目。如计划释放原实例，请先确认备份及业务迁移已完成，再关闭释放保护、释放实例，并在回收站核对状态。Dashboard 的 **Logs & Analytics** 需要至少 4 核；低于 4 核时不会启用 Analytics，查不到日志。升级到 4 核及以上后会联动启用该模块。

## 开通 RDS Supabase 项目

1. 登录 [RDS 控制台](https://rdsnext.console.aliyun.com/dashboard/cn-hangzhou)，选择 **AI 能力中心 > Agent 开发**。
2. 选择地域，打开 **RDS AI Application Platform（原 RDS Supabase）** 页签，单击 **创建项目**。
3. 按下表配置项目。如需开通 Supabase，**RDS AI 应用模块**必须勾选 `supabase`。
4. 核对配置、付费类型和金额，再单击 **立即购买**。创建完成后，返回该地域的项目列表即可看到新项目及其关联实例。

| 参数 | 如何选择 |
|---|---|
| RDS AI 应用项目名称、SLR 角色授权 | 输入便于识别的项目名称；首次使用需完成服务关联角色授权。 |
| 地域、VPC、主可用区及网络 | 选择项目地域、VPC、主可用区和交换机。可选择已有或默认网络，也可按网络规划[创建 VPC 和交换机](https://help.aliyun.com/zh/vpc/vpc-and-vswitch#task-1012575)。 |
| RDS AI 应用模块 | 本文使用 `supabase`。创建页还列有知识图谱、沙箱和边缘函数、mem0 等模块，按需选择。 |
| Dashboard 用户名、Dashboard 密码 | 用户名默认为 `supabase`；设置其登录密码。此密码与数据库密码用途不同。 |
| 付费类型、引擎 | 按量付费或包年包月；引擎选择 PostgreSQL 17 或 18。 |
| 产品系列 | 基础系列为单节点，适合学习或测试，故障恢复和重启时间较长；高可用系列有主、备节点，适合生产环境。 |
| 规格分类、规格 | 通用型独享内存和 I/O，共享 CPU 和存储；独享型独享内存、I/O、CPU 和存储。基础系列不支持独享型。可选规格以控制台及[RDS PostgreSQL 实例规格列表](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/primary-apsaradb-rds-for-postgresql-instance-types)为准。 |
| 存储空间、数据库密码 | 设置关联数据库的容量和密码。数据库密码与 Dashboard 密码均为 8～32 位，须包含大写字母、小写字母、数字、下划线中的至少三类。 |

!!! warning "保留系统创建的数据库和账号"

    不要删除或修改项目自动创建的数据库及其关联账号，否则项目将不可用。需要重置密码时，使用对应的控制台入口。

## 登录 Supabase Dashboard

1. 在上述地域和项目列表中，单击目标项目的 **ProjectID** 或 **查看详情**，打开 **基本信息**。
2. 在 **白名单信息** 中单击 **添加白名单分组**，添加访问 Dashboard 的客户端出口 IP。已配置时可跳过。
3. 单击 **网络信息 > 外网连接地址**。如果从同一 VPC 的 ECS 访问，建议改用 **内网连接地址**。
4. 使用开通时设置的 Dashboard 用户 `supabase` 及其密码登录。进入 Dashboard 后，可管理数据库、认证、存储等资源。首次开发应用可参见 [Supabase 入门](https://supabase.com/docs/guides/getting-started)。

## 获取 service API key

服务端管理任务（如迁移数据）需要项目的 `ServiceKey`。只在受信任的服务端使用，不要将其嵌入浏览器、移动应用或日志。客户端接入所需的项目 URL 和匿名密钥请参见 [RDS Supabase SDK 使用指南](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/use-rds-supabase-sdks)。

- **通过控制台获取**：在 RDS 项目列表中单击 **ProjectID**，在 **基本信息** 页右上角单击 **获取 API Key**，从 **ApiKeys** 对话框复制 `ServiceKey`。
- **通过 API 获取**：调用[查询 RDS AI 应用实例认证信息](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/api-rdsai-2025-05-07-describeinstanceauthinfo-postgresql)。其他项目管理接口见 [Supabase API 参考](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/api-rdsai-2025-05-07-dir-instances-rds-supabase-postgresql/)。

## 删除项目

1. 在 RDS 控制台 **AI 能力中心 > Agent 开发** 中选择地域，打开 **RDS AI Application Platform（原 RDS Supabase）**。
2. 核对项目名称和 ProjectID，单击该项目后的 **删除**，在提示框中单击 **确定**。

!!! warning "删除项目不会释放关联数据库"

    创建项目时生成的 RDS PostgreSQL 实例仍然存在，并按其实例配置计费。如果也不再需要数据库，请先确认数据已备份，再按[释放或退订实例](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/release-or-unsubscribe-from-an-apsaradb-rds-for-postgresql-instance)单独处理。

## 常见问题

**两个“重置密码”入口有什么区别？** RDS 实例 **账号管理 > 重置密码** 仅修改所选自建账号的密码；Supabase 页面的 **重置数据库密码** 会同步修改 `postgres`、`supabase_admin` 等系统账号的密码，并触发实例重启。

**如何直接查看 PostgreSQL 中的数据？** 在项目列表单击 **Project 关联实例**。进入 RDS 实例后，打开 **数据库管理** 查看系统创建的数据库及账号，使用开通时设置的数据库密码。在 **白名单与安全组** 中[设置数据库白名单](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/configure-an-ip-address-whitelist-for-an-apsaradb-rds-for-postgresql-instance#concept-sfx-kdg-wdb)，再[连接 PostgreSQL 数据库](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/connect-to-an-apsaradb-rds-for-postgresql-instance)。数据库白名单与 Dashboard 的项目白名单是两个入口。

来源：[阿里云帮助中心 · Supabase](https://help.aliyun.com/zh/rds/apsaradb-rds-for-postgresql/supabase)。
