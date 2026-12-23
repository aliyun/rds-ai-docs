---
title: 文档 RAG
---

# 文档 RAG 与知识能力

`rds-atk kg` 的文档 RAG 面负责文档入库与证据优先的检索。对应 Skill：`rds-rag`。知识空间、抽取、Wiki 等概念见 Knowledge Graph 的[管理知识空间](../../knowledge-graph/07-knowledge.md)。

## 前置

- 基础安装即含 `kg`。
- 凭证：`RDS_AI_URL` + service key，见[凭证与身份](03-credentials.md)。
- 文档 RAG 数据集要求 `rag_type=rag`（不是本体建模的 `ontology`）。

## 文档入库与处理

```bash
rds-atk kg dataset create --name docs-rag --json '{"rag_type":"rag"}'
rds-atk kg document upload <file> --dataset <dataset> [--wait] [--max-bytes 52428800]
rds-atk kg document text --file <file>|- --dataset <dataset> [--source <label>]
rds-atk kg document list --dataset <dataset> [--status <status>]
rds-atk kg document status <track-id> --dataset <dataset> [--wait]
rds-atk kg document stats --dataset <dataset>
rds-atk kg document delete <id>... --dataset <dataset> --yes
rds-atk kg pipeline status --dataset <dataset>
```

- 上传支持 `txt/md/pdf/docx/pptx/xlsx`；text 为 UTF-8。`--max-bytes` 是本地输入限制，不是服务端上限；拒绝叶子 symlink。
- `--wait` 单独使用不证明完整入库或检索就绪；观察超时开始于受理之后。
- 删除需显式数据集与实际跟踪 ID，仅受理 `deletion_started`。

!!! note "核对解析结果"

    支持上传 PDF 不代表其中的扫描文字或复杂版式能被准确识别。将这类文档用于检索前，请对照原文核对解析结果。

## 证据优先检索

```bash
rds-atk kg query "<question>" --dataset <dataset> [--mode naive|mix] [--only-context] [--context-stats]
```

- 检索返回带依据的结果；`--only-context` 仅返回上下文链，`--context-stats` 为 advisory 计数。
- `kg query` 接受合并的 `--json @file` / `--json -` 输入。
- 返回上下文须能关联到本问题与批准的来源；无 list 字段的纯 context/search 回复会被拒绝，避免陈旧答案证据。

**结构化验证不走 RAG**：对已建模图谱的结构化查询用 `obj`/`link`/`graph` 或经过审阅的生成查询技能（见[本体建模](11-kg-modeling.md)），与 RAG 索引不互通。

## 知识空间、抽取与 Wiki

```bash
rds-atk kg knowledge-space ...     # spaces / subscriptions / documents
rds-atk kg extraction ...          # scheme draft/adopt/publish/trials/reextract + templates
rds-atk kg wiki ...                # state / enable / settings / pages / runs
```

## 其他知识能力

```bash
rds-atk kg context ...             # catalog / tools / call / agent-call（工具失败 HTTP 200 ok:false + 退出码 1）
```

如需管理存储桶和文件，请参见[存储（Storage）](../../supabase/04-storage.md)。

## 相关页面

- [全局数据源](10-kg-data-source.md)
- [本体建模](11-kg-modeling.md)
- [CLI 通用约定](06-cli-conventions.md)
- [管理知识空间（Knowledge Graph）](../../knowledge-graph/07-knowledge.md)
