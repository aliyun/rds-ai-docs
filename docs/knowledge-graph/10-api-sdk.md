# API 与 SDK

Knowledge Graph 的功能都可以通过 HTTP API 调用。您可以把数据集管理、文档导入、知识检索等能力集成到自己的应用中。

## 在线 API 文档

在控制台设置菜单中单击「API 文档」，或从命令面板打开「API 文档」，即可查看全部接口的说明，并直接在页面上调试。

![API 文档](images/06-api-docs.webp)

**图 1** 在线 API 文档，按功能分组列出全部接口。单击「Authorize」填入访问凭证后，可以在页面上直接调用接口。

## 服务地址与认证

| 项目 | 说明 |
|------|------|
| 服务地址 | `https://<您的服务域名>/rag/v1`，以平台管理员提供的地址为准 |
| 认证方式 | 在请求头 `apikey` 中传入访问密钥 |

访问密钥由平台管理员提供。

!!! danger "密钥安全"
    请妥善保管访问密钥，不要写入代码仓库、前端页面或公开文档。建议从环境变量读取。

以下示例统一使用这两个变量：

```bash
export BASE_URL="https://<您的服务域名>/rag/v1"
export API_KEY="<您的访问密钥>"
```

## 常用接口

### 创建数据集

```bash
curl -s -X POST "$BASE_URL/datasets" \
  -H "apikey: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "product-docs", "description": "产品手册", "chunk_engine": "token"}'
```

| 参数 | 必填 | 说明 |
|------|------|------|
| `name` | 是 | 数据集名称，1～255 个字符，不能与已有数据集重名 |
| `description` | 否 | 描述，最多 2000 个字符 |
| `chunk_engine` | 否 | 分块方式：`token`（按长度，默认）、`sentence`（按句子）、`semantic`（按语义）、`recursive`（按文档结构） |
| `models_config` | 否 | 为数据集单独指定对话、向量和重排模型；不设置时使用平台默认模型 |

返回结果中的 `dataset.dataset_uuid` 是数据集 ID，后续接口都使用它。

### 上传文件

```bash
curl -s -X POST "$BASE_URL/datasets/<数据集 ID>/documents/upload" \
  -H "apikey: $API_KEY" \
  -F "file=@manual.pdf"
```

上传后文档进入处理队列，处理完成后可以被检索。

### 写入文本

```bash
curl -s -X POST "$BASE_URL/datasets/<数据集 ID>/documents/text" \
  -H "apikey: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"text": "退款须在签收后 7 天内申请。", "file_source": "policy-note"}'
```

### 检索并回答

```bash
curl -s -X POST "$BASE_URL/datasets/<数据集 ID>/query" \
  -H "apikey: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query": "退款规则是什么？", "mode": "mix"}'
```

| 参数 | 说明 |
|------|------|
| `query` | 问题，必填 |
| `mode` | 查询模式，默认 `mix`。各模式说明见 [管理知识空间](07-knowledge.md#查询模式) |
| `top_k`、`chunk_top_k` | 召回数量，取值 1～100 |
| `max_total_tokens` | 提供给模型的内容总长度上限 |
| `only_need_context` | 为 `true` 时只返回检索到的内容，不生成回答 |
| `conversation_history` | 多轮对话的历史消息 |
| `user_prompt` | 附加给模型的要求 |
| `enable_rerank` | 是否对结果重新排序 |

需要逐段返回回答时，调用 `POST /datasets/<数据集 ID>/query/stream`，响应每行一个 JSON 对象。

### 跨数据集检索

`POST /datasets/cross-query` 可以一次检索 1～10 个数据集，结果合并排序并注明来源。

### 检查服务状态

```bash
curl -s "$BASE_URL/health"
```

返回 `"status": "healthy"` 表示服务正常。

## 更多接口

克隆业务模型、业务口径、元数据更新、本地文件数据源、技能语义索引、评测和通知等功能也提供接口。接口路径、参数和返回结构以控制台的 [在线 API 文档](#在线-api-文档) 为准。

通过命令行或 Coding Agent 操作平台时，请参见 [RDS Agent Toolkit](../skills-tools/toolkit/index.md)。

## OpenAI 兼容接口

平台提供与 OpenAI 接口格式兼容的对话和向量接口。已有的 OpenAI 客户端只需把 `base_url` 改为平台服务地址即可使用。

```bash
curl -s -X POST "$BASE_URL/chat/completions" \
  -H "apikey: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "用一句话介绍知识图谱"}]}'
```

| 接口 | 说明 |
|------|------|
| `POST /chat/completions` | 对话。`model` 可以省略，省略时使用平台默认模型；`stream` 为 `true` 时以流式返回 |
| `POST /embeddings` | 生成向量。`input` 为字符串或字符串数组 |

## SDK

平台提供 Python 和 TypeScript SDK，封装了数据集、文档、检索和图谱接口，支持自动重试和流式返回。

| 语言 | 安装包 | 版本 |
|------|--------|------|
| Python | `rag-agent-sdk` | 0.1.1 |
| TypeScript | `@aliyun-rds/rag-agent-sdk` | 0.1.1 |

!!! warning "密钥参数"
    访问密钥通过 `supabase_service_key`（Python）或 `supabaseServiceKey`（TypeScript）参数传入，SDK 会把它放入 `apikey` 请求头。不要使用 `api_key` 参数传入该密钥，`api_key` 对应的是另一种请求头。

### Python

```python
from rag_agent_sdk import SyncRagAgentClient

client = SyncRagAgentClient(
    base_url="https://<您的服务域名>/rag/v1",
    supabase_service_key="<您的访问密钥>",
)
response = client.query.query("<数据集 ID>", "这个数据集里有哪些信息？")
print(response.response)
```

需要异步调用时，使用 `RagAgentClient`。

### TypeScript

```typescript
import { RagAgentClient } from "@aliyun-rds/rag-agent-sdk";

const client = new RagAgentClient({
  baseUrl: "https://<您的服务域名>/rag/v1",
  supabaseServiceKey: "<您的访问密钥>",
});

const response = await client.query.query(
  "<数据集 ID>",
  "这个数据集里有哪些信息？",
  { mode: "mix" }
);
console.log(response.response);
```

## 另见

- [API DOC — Knowledge Graph](../api-doc/06-graph.md)：经网关暴露的 Knowledge Graph 接口完整清单，按功能分组。
