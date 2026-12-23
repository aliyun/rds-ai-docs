---
title: 本体建模
---

# 本体建模与实体图

`rds-atk kg modeling` 是建模会话的执行面，配合 `agent session`（会话与源绑定）完成从数据库到知识图谱的建模。对应 Skill：`rds-ontology`。概念见 Knowledge Graph 的[构建业务模型](../../knowledge-graph/06-ontology.md)；端到端教程见[本体建模入门](04-quick-start/02-ontology-modeling.md)。

## 前置

- 基础安装即含 `kg` / `agent`。
- 凭证：`RDS_AI_URL` + service key，见[凭证与身份](03-credentials.md)。
- 已就绪的全局数据库数据源（见[全局数据源](10-kg-data-source.md)）与 `rag_type=ontology` 数据集。建模不限于 PostgreSQL：可用的数据库类型以 `kg data-source provider list` 返回的部署能力为准，候选数据源与所选资源须返回 `modeling_ready: true`。

## 建模主线

**全局数据源 → 显式绑定建模会话 → draft-only 整源轮次 → 审阅确切草稿 → 票据化应用。**

```bash
# 会话与源绑定（agent session）
rds-atk agent session candidate list --dataset <dataset>
rds-atk agent session candidate resources <source> --dataset <dataset>
rds-atk agent session create --dataset <dataset> --kind modeling --sources @bindings.json --yes

# 生成草稿（kg automodel 会话适配器 + kg modeling）
rds-atk kg modeling turn introspect <session> --dataset <dataset> --yes
rds-atk kg automodel session-run <session> --dataset <dataset> --request-id <req> --prompt "<scope; draft only>" --yes
rds-atk kg automodel session-status <session> <turn> --dataset <dataset> --wait
rds-atk kg automodel session-result <session> --version <version> --dataset <dataset> --out onto.v1.json

# 审阅、质检与票据化应用
rds-atk kg schema validate --dataset <dataset> --ontology onto.v1.json --out compile-report.json
rds-atk kg modeling draft validate <session> <version> --dataset <dataset> --yes
rds-atk kg quality lint --ontology onto.v1.json
rds-atk kg modeling apply prepare <session> <version> --dataset <dataset> --yes
rds-atk kg modeling apply run <session> <version> --dataset <dataset> --operation <op> --confirm object_types:<Type> --yes
```

关键合同：

- 新建 `session-run` 轮次用 `full_source:true`，禁用自动应用；初始轮次用**全新未用过的 request-id**。轮次号不是草稿版本。
- `schema validate` 是披露的云端编译（POST），要求 `ok=true` 且 `errors=[]`；`quality`（gate/lint/diff/cq-check/hash）与 `skill inspect` 是本地零网络检查。
- `apply prepare` 是**写**（追加带 TTL 的变更票据），不是预览；`apply run` 需显式 `--operation` 与逐项 `--confirm`，保持 additions-only，**不使用 `--all`**，不猜测 ID。
- 精确修订用本地编辑到新文件 + `draft save --expected-version <current>`（CAS 追加）；陈旧 409 读回当前版本，不覆盖重试。
- `turn interrupt` 是显式停止；detach/超时不等于取消。

!!! note "当前受限能力"

    此流程不支持导入全局业务数据，也不支持下载指定修订的 Studio 草稿包。

## 版本中心与实体图

```bash
rds-atk kg ontology-version ...      # release/workspace/operation/compare/family（写需 --dataset，异步 202 需轮询）
rds-atk kg type object|link|action ...
rds-atk kg obj list|get|create|update|delete|batch-delete|restore|purge-expired ...   # 含软删除生命周期
rds-atk kg link create|list|update|batch|delete|batch-delete|delete-between ...
rds-atk kg graph traverse|stats|path ...
rds-atk kg function ...              # 类型生命周期、query-only invoke、动作确认阶梯
```

- `graph traverse` 用审阅过的 `max_depth` 与 `path_pattern`/`path_patterns`；`link_types` 属于 graph path，不用于 traverse scope。响应较大时可在请求中加 `compact` 或 `projection`（`node_fields` / `edge_fields`）缩减返回内容。
- `graph stats` 默认返回近似统计；需要精确计数时加 `--exact`。
- `obj delete --cascade` 同时删除该对象的关联链接，需显式 `--dataset`。
- `obj batch-delete` / `link batch-delete` 一次删除 1～500 项（`{"items":[...]}`），需显式 `--dataset`；批量删除是单次提交，结果未知时先读回，不盲目重试。
- `link update` 修改链接属性（`{"properties":{...}}`），需显式 `--dataset`。
- 对象或链接 ID 含 `/`、`\`、`%`、`?`、`#` 等特殊字符时，单项读取、修改、删除和恢复会自动改用按 ID 查询的接口，无需手动转义。

## 生成查询技能

```bash
rds-atk kg skill generate --dataset <dataset> --skill-name <name> --no-publish   # 异步生成，默认轮询到终态
rds-atk kg skill download --dataset <dataset> --skill-name <name> --out skill.zip
rds-atk kg skill inspect --package skill.zip --strict  # 本地审阅，不解压到盘、不执行
rds-atk kg skill-library ...                           # 数据集技能包/集合/系统技能
```

`generate` 是异步任务（提交后默认 `--wait` 轮询到终态）。常用参数：`--skill-name`（slug）、`--scene-title`、`--description`、`--publish/--no-publish`（默认不发布到 SkillHub）、`--use-llm/--no-llm`（默认用 LLM）、`--llm-model` / `--llm-api-key` / `--llm-base-url`、`--extra-sections`、`--json`（合并额外 GenerateSkillRequest 字段）、`--interval` / `--timeout` / `--out`；`--api-url` 默认取解析到的 KG URL。

!!! warning "下载不等于可执行"

    生成包下载后须先审阅并建立真实隔离再执行；临时目录不等于沙箱。生成查询技能与文档 RAG 索引**不互通**；结构化验证走 `obj`/`link`/`graph` 或经过审阅的生成技能。

## 相关页面

- [全局数据源](10-kg-data-source.md)
- [文档 RAG](12-document-rag.md)
- [本体建模入门](04-quick-start/02-ontology-modeling.md)
- [构建业务模型（Knowledge Graph）](../../knowledge-graph/06-ontology.md)
