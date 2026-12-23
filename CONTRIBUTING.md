# 贡献指南

感谢你有兴趣为 RDS AI 平台文档做贡献！本仓库是阿里云 RDS AI 平台的对客文档源，正文为中文。

## 开始之前

- 阅读 [README](README.md) 了解仓库结构与构建方式
- 遵守[行为准则](CODE_OF_CONDUCT.md)
- 能力描述、产品术语与功能边界以官方已发布的产品文档为准；无法核实的内容请先提 Issue 讨论，不要提交猜测性描述

## 贡献流程

1. Fork 本仓库，从 `main` 创建主题分支（如 `fix/supabase-auth-typo`）
2. 完成修改后在本地运行完整离线检查：

   ```bash
   uv sync --locked
   ./scripts/check.sh
   ```

3. 提交 Pull Request，说明修改动机、影响范围与涉及的章节/页面
4. 维护者会评审 PR，请及时响应评审意见

## 内容约定

- **只写已上线且可核实的能力**：不把规划、内部工具清单或单次成功调用写成普遍可用能力
- **不提交内部资料**：内部报告、验收断言、内部实例名/部署版本号、内网地址、真实凭证（AK/SK、JWT、密码）与客户业务数据一律不得进入正文、截图、提交或日志
- 示例中的待替换值使用明确占位符（如 `<your-service-key>`、`example.com`）并说明用途
- 正文中文；文件名沿用 `NN-kebab-case.md`；图片放同级 `images/` 目录，优先 `.webp`，并提供描述操作或界面的替代文本
- 站内链接使用相对 `.md` 路径，跨章节用 `../`；修改标题、删除或移动页面时检查站内引用与锚点兼容性
- 导航顶层顺序不随意调整；跨章节重组请先在 Issue 中讨论
- 截图须脱敏凭证、账号、实例与业务数据，裁剪到相关操作区域，确保文字可读

## 提交与版本

- 提交信息使用 `type(scope): imperative English summary`，type/scope 小写、无末尾句号，如 `docs(supabase): clarify storage upload limits`
- 当前工作版本由 `VERSION` 文件指定；已冻结的历史版本永不回改，内容修正请针对当前工作版本
- 不要手工改写 `archives/MANIFEST.md` 的已有冻结记录或 `gh-pages` 存档分支

## 许可

提交贡献即表示你同意你的贡献以本仓库的 [Apache License 2.0](LICENSE) 许可发布。
