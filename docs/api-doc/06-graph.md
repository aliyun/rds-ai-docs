# Knowledge Graph

Knowledge Graph 服务 API 参考，覆盖基础能力、数据集管理、文档管理、查询与检索、知识图谱、Skills 管理、Ontology 本体与沙箱代理 Agent。

## 服务地址与认证

| 项目 | 说明 |
|------|------|
| 基础路径 | `/rag/v1`（API）与 `/rag`（Web UI 与登录态路由） |
| 认证方式 | API 接口在请求头 `apikey` 中传入访问密钥；Web UI 与登录态路由使用 One Console 登录态（SSO） |

各页接口路径均相对基础路径。例如 `POST /datasets` 的实际请求为 `POST https://<实例连接地址>/rag/v1/datasets`。访问密钥由平台管理员提供。

!!! note "权限说明"
    apikey 访问具有管理级权限；以 Supabase Auth 用户身份访问时，按该用户的数据集权限（读/写/管理）校验。

入门指引与常用接口示例见 Knowledge Graph 章节的 [API 与 SDK](../knowledge-graph/10-api-sdk.md)。

## 接口分组

| 分组 | 说明 | 接口数 |
|------|------|--------|
| [基础能力](07-graph-base.md) | 健康状态、模型服务（向量/分块/重排/对话）、Supabase 存储代理、登录态与 Web UI | 22 |
| [数据集管理](08-graph-datasets.md) | 数据集 CRUD、模型配置、权限、技能集合、数据源与映射、数据同步、对账修补、分区 | 104 |
| [文档管理](09-graph-documents.md) | 文档上传（本地/远程）、文本插入、分页查询、删除、统计、扫描 | 6 |
| [查询与检索](10-graph-query.md) | 数据集查询、流式查询、上下文分析、跨数据集查询、搜索 | 7 |
| [知识图谱](11-graph-graphs.md) | 图统计、节点标签、图数据查询 | 3 |
| [Skills 管理](12-graph-skills.md) | 技能上传、查询、安装、下载、版本、集合成员管理 | 11 |
| [Ontology 本体](13-graph-ontology.md) | 类型定义、对象与链接实例、图遍历、动作执行、自动建模、数据同步、模板 | 79 |
| [沙箱代理 Agent](14-graph-agent.md) | 任务执行、会话管理、对话、记忆管理、沙箱与注入文件配置 | 46 |
