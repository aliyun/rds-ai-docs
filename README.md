# RDS AI 平台文档

阿里云 RDS AI 平台的对客说明文档与功能手册，涵盖 RDS Supabase、Knowledge Graph、Agent Runtime、Skills & Tools（RDS Agent Toolkit）与 API 参考。正文为中文，独立仓库维护，不从模块仓库自动同步。

- 站点地址：`https://<org>.github.io/rds-ai-docs/`（GitHub Pages；仓库创建后由 CI 按实际仓库自动推导）
- 许可证：[Apache License 2.0](LICENSE)

## 技术栈

| 组件 | 版本 | 作用 |
|---|---|---|
| [Zensical](https://zensical.org) | `0.1.4` | 静态站点生成器（MIT，Material for MkDocs 团队的后继项目） |
| [mike fork](https://github.com/squidfunk/mike) | `2.2.0+zensical.0.1.0` | 版本化组装（内置 wheel 于 `vendor/`，见 [vendor/README.md](vendor/README.md)） |
| GitHub Actions + Pages | `.github/workflows/docs.yml` | 构建并发布 |
| uv | 项目模式 | `pyproject.toml` 声明依赖，`uv.lock` 锁定完整依赖与制品 |

配置沿用 `mkdocs.yml` 格式。`scripts/build.sh` 是生成器唯一调用点；`deploy.py` 使用锁定 mike fork 的 API 编排版本注入、严格构建、校验与写分支。替换生成器须评估版本化 API 兼容性。

## 本地开发

需要 Python >= 3.11（本地默认版本见 `.python-version`）与 [uv](https://docs.astral.sh/uv/)。

```bash
uv sync --locked

./scripts/build.sh --strict        # 自动同步锁定环境，只构建当前版本到 site/
uv run --locked zensical serve     # 本地预览
uv run --locked python scripts/verify.py site
./scripts/check.sh                 # 单元测试 + 严格构建 + 链接/主题约束
```

本仓库是非打包 Python 项目（`tool.uv.package = false`），不发布 Python 包；文档版本仅由 `VERSION` 管理。
依赖索引使用阿里云公网镜像（`mirrors.aliyun.com`），锁文件记录镜像制品 URL；CI 禁止更新锁文件。
升级依赖时修改 `pyproject.toml`，运行 `uv lock`，再构建、校验并一起提交 `uv.lock`。

正文、图片、导航、主题、依赖或脚本变更提交前运行 `./scripts/check.sh`。
构建和链接检查不替代产品口径、操作步骤与截图脱敏的复核。

## 版本模型

**同一时间只有一个最新有效版本，旧版本是永不回改的存档。**

- 当前工作版本由仓库根的 **`VERSION`** 文件指定
- `gh-pages` 分支保存**已冻结的历史存档**；`latest` 始终指向当前有效版本
- 每次部署 = 取回存档并校验 MANIFEST + 构建未冻结的当前版本 + 物化成 `site/`；若 `VERSION` 已冻结则直接复用，不重建
- **历史版本目录从不重建**，逐字节保持冻结时的样子
- 旧版本页面自动显示"不是最新版本"提示；`canonical_version: latest` 让搜索引擎以最新版为权威

若需更正旧版本内容，请发布新版本，而不是修改存档。

## 发布

### 前置设置

仓库 Settings → Pages → Build and deployment → Source 选择 **GitHub Actions**。

### 日常更新

推送 `main` 触发 `.github/workflows/docs.yml`：运行测试、组装多版本产物（`scripts/build-pages.sh`）、校验链接/中文锚点/图片，然后发布到 GitHub Pages。Pull Request 只运行构建与检查，不发布。
未冻结的当前版本可以持续更新；若 `VERSION` 已冻结，CI 会复用存档，内容修正须切换新版本。

### 冻结一个版本存档

发布新版本时，先把上一版冻结进 `gh-pages`，再改 `VERSION`。以下操作需要仓库维护者的明确授权；版本号须替换为实际值：

```bash
./scripts/release-docs.sh <version>      # 冻结并原子推送 gh-pages + 耐久 tag
# 将 archives/MANIFEST.md 的更新提交进 main
echo <new-version> > VERSION             # 切换当前工作版本，提交并推送触发发布
```

`release-docs.sh` 拒绝覆盖已有版本或耐久 tag；工作区必须干净、已配置 git 提交身份。
构建后的实际存档先校验，再原子推送分支与 tag（远端必须支持 atomic push，不降级为分步推送）。
`--no-push` 仅在本地演练，产出副本但不写正式 MANIFEST、不打正式 tag；**演练仍会创建本地存档提交，不是只读检查。**

脚本会导出 `zip + sha256 + pip-freeze.txt` 以及依赖锁、Python/uv 版本快照到 `artifacts/`（gitignore）。
这些文件是本地副本，不等于已有异地备份；异地备份应在明确目标与授权后附到 GitHub Release 或上传对象存储。

## 目录结构

```
VERSION                      当前工作版本号
pyproject.toml + uv.lock     构建依赖声明与锁文件
.python-version              本地 Python 默认版本
docs/                        中文对客正文与同级 images/ 图片
├── index.md                 平台首页
├── supabase/                RDS Supabase 项目管理、应用开发与迁移指南
├── knowledge-graph/         Knowledge Graph 手册
├── agent-runtime/           Agent Runtime 沙箱与边缘函数指南
├── skills-tools/            Toolkit / Agent MCP / Edge MCP 指南
└── api-doc/                 API 参考
vendor/                      内置 mike fork wheel（锁定环境离线可复现）
scripts/
├── deploy.py                单次严格构建、校验后写入存档（mike API）
├── check.sh                 不发布的完整检查入口
├── check-policy.py          主题/导航/中文锚点配置约束
├── archive.py               版本/清单/远端存档安全检查
├── env.sh                   本地/CI 共用锁定环境
├── build.sh                 生成器唯一调用点
├── build-pages.sh           部署产物组装：取回存档 + 叠加当前版本 + 物化 + 校验
├── release-docs.sh          冻结存档：校验后原子推送 + zip + sha256 + 环境快照
├── hide_versions.py         从公开站点隐藏指定存档版本（存档本体不变）
└── verify.py                校验链接/中文锚点/图片
archives/                    MANIFEST.md 冻结清单与 HIDDEN-VERSIONS 隐藏清单
tests/                       构建、存档与站点策略的离线回归测试
```

## 已知约束

- **全站搜索索引是公开的**：`search.json` 把所有页面正文打包成公开可取资源。若将来启用路径级访问控制，必须关闭全站搜索或排除受限内容。
- **中文搜索依赖浏览器 `Intl.Segmenter`**（运行时分词）；老旧浏览器降级为不分词。
- **`alias_type: copy`**：`latest` 是实体目录而非 symlink，避免静态托管打包/服务时 symlink 失效。
- **`canonical_version: latest` 的副作用**：mike 把每个版本的 `site_url` 重写为 `/latest/`，存档版的 `sitemap.xml` 与 `404.html` 绝对路径指向 latest；正文页用相对路径，存档内容自包含不受影响。这是已接受的 SEO 取舍。
- **mike fork 是过渡依赖**：Zensical 原生 versioning 落地后需评估切换（`extra.version.provider: mike` 可保留）。
- Zensical 处于 `0.x`，升级前必须本地构建 + 校验，不要盲目跟版本。

## 贡献

请阅读[贡献指南](CONTRIBUTING.md)与[行为准则](CODE_OF_CONDUCT.md)。贡献以 [Apache License 2.0](LICENSE) 许可发布。
