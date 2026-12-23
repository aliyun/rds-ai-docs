#!/usr/bin/env bash
# 生成器唯一调用点（版本化由 deploy.py 的 mike API 编排）。
# 替换生成器时同时评估 deploy.py 对兼容 fork 配置/API 的依赖。
#
#   ./scripts/build.sh              # 普通构建
#   ./scripts/build.sh --strict     # 警告即失败（CI 建议）
#
# 输出目录由 mkdocs.yml 的 site_dir 决定（默认 site/）；
# zensical build 不接受 --site-dir，故此处不透传输出路径。
set -euo pipefail
cd "$(dirname "$0")/.."
# shellcheck source=scripts/env.sh
if [[ "${UV_NO_SYNC:-}" != 1 ]]; then
  . scripts/env.sh
fi

CONFIG="${CONFIG_FILE:-mkdocs.yml}"
exec zensical build --config-file "$CONFIG" "$@"