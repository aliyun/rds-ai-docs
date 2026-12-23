---
title: 全局数据源
---

# 全局数据源与查询配置

`rds-atk kg data-source` 管理**全局 UUID 数据源**，是知识图谱的数据主线。数据源、业务模型等概念见 Knowledge Graph 的[接入数据源](../../knowledge-graph/05-data-sources.md)。

## 前置

- 基础安装即含 `kg`（无需 extras）。
- 凭证：`RDS_AI_URL` + service key（`RDS_AI_KG_API_KEY`），见[凭证与身份](03-credentials.md)。

!!! note "全局 UUID 模型"

    数据源以全局 UUID 标识，不是旧的源整数或数据库 DSN。旧的 `kg data` 与 task-based automodel 入口已移除，请使用当前 `data-source` 入口，不能用通用 API 调用兜底。

## Provider 与连接

```bash
rds-atk kg data-source provider list
rds-atk kg data-source provider schema postgresql --out postgresql-config.schema.json
rds-atk kg data-source connection ...        # 连接配置（结构化 file/stdin 输入，不在 argv 传 DSN）
```

`provider schema` 返回 `config_schema`，`--out` 将结果原子写入文件。需要为数据源授权时，请在控制台完成，参见[接入数据源](../../knowledge-graph/05-data-sources.md)；CLI 不会发起浏览器登录。

## 生命周期

```bash
rds-atk kg data-source create --json @source.json
rds-atk kg data-source update <source-uuid> --json @source.json
rds-atk kg data-source get <source-uuid>
rds-atk kg data-source list
rds-atk kg data-source enable <source-uuid>
rds-atk kg data-source disable <source-uuid>
rds-atk kg data-source effective-config <source-uuid>
```

## 目录、资源与接入

```bash
rds-atk kg data-source catalog ...           # 原生目录浏览
rds-atk kg data-source resource ...          # 资源预览/采样/关联
rds-atk kg data-source relation ...          # 资源关联
rds-atk kg data-source http-endpoint ...     # 声明式 HTTP Endpoint 接入
rds-atk kg data-source document ...          # 文档渠道浏览/预览/选择/同步
```

连接测试是真实源接触并更新健康状态；预览会持久化状态，不是无害只读。资源选择与 prompt 排除**不是 ACL**，敏感列隔离须由源端权限或脱敏视图保证。

## 元数据、映射与查询配置

```bash
rds-atk kg data-source metadata ...
rds-atk kg data-source metadata-refresh ...           # 刷新是单独批准的写
rds-atk kg data-source mapping workspace get --source <uuid> --resource <uuid>
rds-atk kg data-source mapping workspace save ...
rds-atk kg data-source query ...                      # 查询配置与发布
rds-atk kg data-source reference ...
```

映射工作区以观测/指纹对（observation/fingerprint）维护；诊断/状态/列表请求不会自动提交刷新、映射保存或建模写。

## 相关页面

- [本体建模](11-kg-modeling.md)
- [文档 RAG](12-document-rag.md)
- [CLI 通用约定](06-cli-conventions.md)
- [接入数据源（Knowledge Graph）](../../knowledge-graph/05-data-sources.md)
