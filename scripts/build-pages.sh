#!/usr/bin/env bash
# GitHub Pages 部署产物组装。
#
# 模型：gh-pages 分支保存【已冻结的历史存档】；当前工作版本由 VERSION 文件指定。
# 每次部署 = 取回存档（只读） + 把当前版本叠加上去 + 物化成 site/ 交给 deploy-pages。
#
# 关键性质：
#   - 历史版本目录从不重建，逐字节保持冻结时的样子
#   - 本脚本不 push gh-pages；正式冻结一份存档由 scripts/release-docs.sh 显式完成
#   - 因此当前版本可以反复改，已发布的历史版本不会被动到
set -euo pipefail
cd "$(dirname "$0")/.."

echo "==> 运行环境"
python3 -V || { echo "✗ 镜像缺少 python3"; exit 1; }
git --version
V="$(tr -d '[:space:]' < VERSION)"
BRANCH="${DOCS_BRANCH:-gh-pages}"
echo "当前工作版本: $V  存档分支: $BRANCH"

echo "==> 同步锁定构建环境"
# CI 使用 setup-python 已提供的解释器，不依赖 uv 在线下载 Python。
export DOCS_PYTHON="${DOCS_PYTHON:-$(command -v python3)}"
# shellcheck source=scripts/env.sh
. scripts/env.sh
python3 -m unittest discover -s tests -v
zensical --version
mike --version

# mike 靠 git commit 写分支，CI 容器默认无 git 身份。
# 这里只写本地分支、不 push，所以身份仅用于本地提交。
git config user.name  >/dev/null 2>&1 || git config user.name  'github-actions[bot]'
git config user.email >/dev/null 2>&1 || git config user.email '41898282+github-actions[bot]@users.noreply.github.com'

echo "==> 取回存档并核验 MANIFEST"
STATE="$(python3 scripts/archive.py prepare-ci --branch "$BRANCH" --version "$V")" || { echo "$STATE"; exit 1; }

if [[ "$STATE" == frozen ]]; then
  echo "==> $V 已冻结，复用原始产物（修改正文前请切换 VERSION）"
else
  echo "==> 叠加当前工作版本（仅本地，不 push）"
  python3 scripts/deploy.py "$V" --branch "$BRANCH"
fi
mike alias --branch "$BRANCH" --alias-type copy --update-aliases "$V" latest
mike set-default --branch "$BRANCH" latest
python3 scripts/archive.py verify --branch "$BRANCH"

echo "==> 物化为部署产物 site/"
rm -rf site && mkdir -p site
git archive "$BRANCH" | tar -x -C site
test -f site/versions.json
test -d site/latest
test -d "site/$V"

echo "==> 按 HIDDEN-VERSIONS 从公开站点隐藏版本（存档不变）"
python3 scripts/hide_versions.py site --current "$V"

echo "==> 校验所有版本根的链接 / 中文锚点 / 图片"
python3 scripts/verify.py site

echo "==> 完成"
cat site/versions.json