#!/usr/bin/env bash
# 冻结一个文档版本存档，并产出可校验的副本。
#
#   ./scripts/release-docs.sh 1.4.7            # 冻结并推送 gh-pages + 打耐久 tag
#   ./scripts/release-docs.sh 1.4.7 --no-push  # 只在本地演练，不动远端
#
# 存档原则：一个版本只在发布时构建一次，之后永不重建。
#
# 耐久性设计（存档不可变性由仓库自己保证，不依赖托管平台的回滚能力）：
#   1. gh-pages 分支保存冻结产物
#   2. 给该 commit 打 tag docs-archive-v<version> 并推送
#      → 即使 gh-pages 被删或被强推，打了 tag 的 commit 仍不可达丢失
#   3. 导出 zip + sha256 + 构建环境快照到 artifacts/（本地，gitignore）
#   4. 把 sha256 与 git 树哈希追加进 archives/MANIFEST.md（随仓库版本化）
set -euo pipefail
cd "$(dirname "$0")/.."

VERSION="${1:-}"
[[ $# -ge 1 && $# -le 2 && ( $# -eq 1 || "$2" == "--no-push" ) ]] || { echo "用法: $0 <version> [--no-push]"; exit 2; }
PUSH="--push"
[[ "${2:-}" == "--no-push" ]] && PUSH=""

BRANCH="${DOCS_BRANCH:-gh-pages}"
TAG="docs-archive-v${VERSION}"
ARTIFACTS="artifacts/$VERSION"

# shellcheck source=scripts/env.sh
. scripts/env.sh

[[ -z "$(git status --porcelain)" ]] || { echo '✗ 工作区不干净，请先提交变更'; exit 1; }
[[ -n "$(git config user.email)" ]] || { echo '✗ 请先配置 git 提交邮箱（对外发布建议使用 GitHub noreply 邮箱）'; exit 1; }
python3 scripts/archive.py prepare-release --branch "$BRANCH" --version "$VERSION"

echo "==> 构建环境快照（存档可复现的依据）"
mkdir -p "$ARTIFACTS"
uv pip freeze --python .venv/bin/python > "$ARTIFACTS/pip-freeze.txt"
cp pyproject.toml uv.lock .python-version "$ARTIFACTS/"
python3 --version > "$ARTIFACTS/python-version.txt"
uv --version > "$ARTIFACTS/uv-version.txt"
zensical --version > "$ARTIFACTS/tool-versions.txt" 2>&1 || true
mike --version >> "$ARTIFACTS/tool-versions.txt" 2>&1 || true

echo "==> 严格构建、校验并冻结 ${VERSION} 到 ${BRANCH}（本地）"
python3 scripts/deploy.py "$VERSION" --branch "$BRANCH"
mike set-default --branch "$BRANCH" latest
python3 scripts/archive.py verify --branch "$BRANCH"
STAGING="$(mktemp -d)"
trap 'rm -rf "$STAGING"' EXIT
git archive "$BRANCH" | tar -x -C "$STAGING"
python3 scripts/verify.py "$STAGING"

TREE="$(git rev-parse "${BRANCH}:${VERSION}")"
COMMIT="$(git rev-parse "$BRANCH")"

echo "==> 导出不可变存档副本"
git archive --format=zip --prefix="$VERSION/" -o "$ARTIFACTS/$VERSION.zip" "$BRANCH:$VERSION"
# Linux 用 sha256sum，macOS 用 shasum
( cd "$ARTIFACTS" \
  && if command -v sha256sum >/dev/null; then sha256sum "$VERSION.zip" > "$VERSION.zip.sha256"; \
     else shasum -a 256 "$VERSION.zip" > "$VERSION.zip.sha256"; fi )
SHA="$(awk '{print $1}' "$ARTIFACTS/$VERSION.zip.sha256")"
echo "sha256: $SHA"

if [[ -n "$PUSH" ]]; then
  echo "==> 打耐久 tag ${TAG}（保护存档 commit 不被分支删除/强推抹掉）"
  git tag "$TAG" "$COMMIT"
  # 分支与耐久 tag 同时成功或同时失败；拒绝覆盖已有 tag。
  git push --atomic origin "$BRANCH" "refs/tags/${TAG}"
else
  echo "✓ 本地演练完成：副本在 ${ARTIFACTS}/；未推送、未打正式 tag、未写 MANIFEST"
  exit 0
fi

echo "==> 记录到 archives/MANIFEST.md"
mkdir -p archives
[[ -f archives/MANIFEST.md ]] || cat > archives/MANIFEST.md <<'HDR'
# 文档存档清单

每版冻结时追加一行。用于校验存档是否被改动，以及将来复现构建环境。

- `tree` = `git rev-parse gh-pages:<version>`，该版本目录的 git 树哈希。**这个值永远不该变**。
- `zip sha256` = 导出 zip 的校验和（zip 本身在 `artifacts/`，未纳入版本控制）。
- 耐久 tag `docs-archive-v<version>` 指向冻结时的 gh-pages commit。

| 版本 | 冻结日期 | tree | zip sha256 | tag |
|---|---|---|---|---|
HDR
printf '| %s | %s | `%s` | `%s` | `%s` |\n' \
  "$VERSION" "$(date +%F)" "$TREE" "$SHA" "$TAG" >> archives/MANIFEST.md

echo
echo "✓ 冻结完成：${VERSION}"
echo "  存档分支 ${BRANCH}，树哈希 ${TREE}"
echo "  副本与校验和在 ${ARTIFACTS}/"
echo
echo "后续："
echo "  1. 把 archives/MANIFEST.md 的变更提交进 main"
echo "  2. 推 main 触发 GitHub Actions —— 它只读回 ${BRANCH} 并物化到 site/ 发布"
echo "     （CI 不 push ${BRANCH}，所以不会改动已冻结的存档）"
echo "  3. 如需切换工作版本：echo <新版本> > VERSION 后提交推送"
echo
echo "注意：存档不可变性由本仓库保证，不依赖托管平台回滚能力。"
echo "  ${BRANCH} 与 tag 是主副本；若要异地副本，把 ${ARTIFACTS}/ 上传到 OSS 或制品库。"