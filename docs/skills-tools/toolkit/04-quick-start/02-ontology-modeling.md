---
title: 本体建模入门
---

# 教程二：本体建模入门

本教程从一个已就绪的数据库数据源出发，构建可查询的知识图谱。主线为：**确认数据集 → 确认数据源与业务问题 → 建模会话生成草稿 → 审阅质检与票据化应用 → 生成查询技能 → 验证查询**。

建模涉及写操作与确认门，建议由 `rds-ontology` Skill 在 Coding Agent 中编排（它会逐步披露风险、征求确认）；下面透明展示底层 CLI 步骤，帮助你理解每一步在做什么。概念背景见 Knowledge Graph 的[基本概念](../../../knowledge-graph/02-concepts.md)与[构建业务模型](../../../knowledge-graph/06-ontology.md)。

!!! important "前置与身份"

    - 使用 **service key 模式**（见[凭证与身份](../03-credentials.md)）。service key 是特权操作者身份，不是用户权限证明。
    - 已有一个**已批准、已就绪的全局数据库数据源**（global UUID）。建模不限于 PostgreSQL：可用的数据库类型以 `rds-atk kg data-source provider list` 返回的部署能力为准，候选数据源与所选资源须返回 `modeling_ready: true`。不支持的数据库，以及 CSV/JSON/Excel、非结构化文件等输入，需要另经批准的接入流程，本教程不承诺自动转换或原生自动建模。
    - 敏感列隔离须由源端权限或脱敏视图保证；资源选择与 prompt 排除**不是 ACL**。
    - `--yes` 仅跳过提示，**不是审批**。每个写操作都需各自批准；确认门与退出码见 [CLI 通用约定](../06-cli-conventions.md)。

以下 `<dataset>`、`<source>`、`<session>`、`<version>`、`<request-id>` 均为占位符，替换为实际返回的 UUID/标识。

## 1. 确认数据集

本体建模要求数据集 `rag_type=ontology`（不是默认的 `rag`）。创建是需单独批准的写操作：

```bash
rds-atk kg dataset create --name orders-kg --description "订单知识图谱" --json '{"rag_type":"ontology"}'
rds-atk kg dataset get "<dataset>"
```

复用已有数据集时先读取确认；不要因显示名不确定就新建替代。

## 2. 确认数据源、资源与业务问题

在批准的数据库命名空间（如 database/schema）与表资源白名单范围内探查，选定实际资源 UUID，并从候选输出构造绑定快照 `bindings.json`（**不要猜测 revision/token/hash**）：

```bash
rds-atk agent session candidate list --dataset "<dataset>"
rds-atk agent session candidate resources "<source>" --dataset "<dataset>"
rds-atk agent session create --dataset "<dataset>" --kind modeling --sources @bindings.json --yes
```

每条绑定携带 `binding_key`、`source_kind:"global"`、`source_ref:<source UUID>`，以及快照字段 `resource_ids`、`expected_connection_revision`、`expected_connection_binding_token`、`expected_resource_fingerprints`（取自候选输出）。创建后读回 `session sources` 核对；绑定缺失或过期应停止，不自动刷新。

同时确认领域含义与至少一个由用户来源/确认的具体业务问题（CQ），作为建模目标。

## 3. 生成草稿（draft-only）

在已确认 scope 的会话中，取得写会话上下文与模型预算的批准后，发起一个**全新、未用过的 request-id** 的 draft-only 整源建模轮次：

```bash
rds-atk kg modeling turn introspect "<session>" --dataset "<dataset>" --yes
rds-atk agent session catalog "<session>" --dataset "<dataset>" --coverage
rds-atk kg automodel session-run "<session>" --dataset "<dataset>" \
  --request-id "<request-id>" --prompt "<确认的范围、目标、CQ、排除项；仅生成草稿>" --yes
```

新建 `session-run` 轮次使用 `full_source:true`，禁用自动应用。随后观察并导出确切的草稿版本（轮次号不是草稿版本）：

```bash
rds-atk kg modeling turn current "<session>" --dataset "<dataset>"
rds-atk kg automodel session-status "<session>" "<turn>" --dataset "<dataset>" --wait
rds-atk kg modeling draft list "<session>" --dataset "<dataset>"
rds-atk kg automodel session-result "<session>" --version "<version>" --dataset "<dataset>" --out onto.v1.json
```

`completed` 只证明轮次结束，不证明整源覆盖；草稿须与所有选定资源匹配。失败/取消/超时停止推进；超时或 detach 不等于取消。

## 4. 审阅、质检与票据化应用

对导出的确切版本编译、质检、审阅，再票据化应用（均为 dataset-ADMIN 写，403 是授权边界而非重试信号）：

```bash
rds-atk kg schema validate --dataset "<dataset>" --ontology onto.v1.json --out compile-report.json
rds-atk kg modeling draft validate "<session>" "<version>" --dataset "<dataset>" --yes
rds-atk kg quality lint --ontology onto.v1.json                              # 本地质检
rds-atk kg modeling apply prepare "<session>" "<version>" --dataset "<dataset>" --yes
rds-atk kg modeling apply operations "<session>" "<version>" --dataset "<dataset>"   # 读回票据操作
rds-atk kg modeling apply run "<session>" "<version>" --dataset "<dataset>" \
  --operation "<operation>" --confirm object_types:<Type> --confirm link_types:<Link> --yes
```

- `schema validate` 是披露的云端计算（POST），要求 `ok=true` 且 `errors=[]`。
- `apply prepare` 是**写操作**，追加一个带 TTL 的变更票据，不是预览。
- `apply run` 需**显式 scope**：用审阅过的 `--operation` 与逐项 `--confirm kind:name`（如 `object_types:Customer`）；保持 additions-only，不使用 `--all`，不猜测 ID。
- 精确修订用本地编辑到新文件，再经批准的 `draft save --expected-version <current>`（CAS 追加）；陈旧 409 应读回当前版本，不覆盖重试。

## 5. 生成查询技能

为已应用的图谱生成服务端查询技能包（独立异步请求），下载后审阅：

```bash
rds-atk kg skill generate --dataset "<dataset>" --skill-name orders-kg-agent --no-publish   # 异步生成，默认轮询到终态
rds-atk kg skill download --dataset "<dataset>" --skill-name orders-kg-agent --out skill.zip
rds-atk kg skill inspect --package skill.zip --strict   # 本地审阅，不执行
```

!!! warning "下载不等于可执行"

    生成包下载后须先审阅并建立真实隔离再执行；临时目录不等于沙箱。生成查询技能与文档 RAG 索引不互通。

## 6. 验证查询

用经过审阅的生成查询技能，或 `kg obj` / `kg link` / `kg graph` 结构化读取，验证业务问题（CQ）能得到预期答案。结构化验证不走 RAG 检索。

## 小结与注意

- 默认**保留资产**：不自动删除会话/数据集/源，不清理；任何清理需独立明确授权与确切 ID。
- 删除会话不会撤销已应用的类型；建模会话（`agent session`）与文档 RAG（`rds-rag`）是不同任务，不要混用。
- 完整建模参考、版本中心与实体图操作见后续「本体建模」章节；概念见 [构建业务模型](../../../knowledge-graph/06-ontology.md)。
