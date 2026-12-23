# 内置依赖的来源与重建方式

## mike-2.2.0+zensical.0.1.0-py3-none-any.whl

Zensical 官方 versioning 指南要求使用 mike 的兼容 fork，而它**只以 git 源码形式发布**（未上传 PyPI）：

- 上游：`https://github.com/squidfunk/mike.git`
- pin 的 commit：`2d4ad799442f4592db8ad53b179bfb33db8c69ac`
- 基线版本：upstream mike `2.2.0`，只修兼容性、不加新功能

部分 CI 环境无法访问 `github.com`，因此把它打成 wheel 内置进仓库，
保证锁定环境离线可复现。该 wheel 是纯 Python（`py3-none-any`），跨平台通用，不含编译产物。

### 重建步骤

```bash
git clone https://github.com/squidfunk/mike.git /tmp/mikefork
cd /tmp/mikefork
git checkout 2d4ad799442f4592db8ad53b179bfb33db8c69ac
uv build --wheel --out-dir <repo>/vendor
rm -f <repo>/vendor/.gitignore   # uv build 会生成一个忽略一切的 .gitignore
```

### 注意

- 这是**过渡依赖**。Zensical 原生 versioning 落地后应重新评估，届时 `extra.version.provider: mike` 配置可保留。
- 升级 fork 时务必同步更新 `pyproject.toml` 的本地 wheel 路径与本文件的 commit 记录，并重新跑构建 + 校验。
- `zensical` 与 `zensical-ui` 从锁文件固定的公网镜像（`mirrors.aliyun.com`）安装。