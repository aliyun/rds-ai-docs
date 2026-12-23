#!/usr/bin/env bash
# 供构建/发布脚本 source：精确同步锁定环境，不下载 CI 解释器。
# uv 来源：CI 由 GitHub Actions 的 astral-sh/setup-uv 步骤安装；本地用已安装的 uv。
export PATH="$HOME/.local/bin:$PATH"
command -v uv >/dev/null || { echo '✗ 未找到 uv：本地请先安装 uv；CI 请检查 setup-uv 步骤'; exit 1; }
if [[ -n "${DOCS_PYTHON:-}" ]]; then
  uv sync --locked --no-dev --no-python-downloads --python "$DOCS_PYTHON"
else
  uv sync --locked --no-dev --no-python-downloads
fi
export PATH="$PWD/.venv/bin:$PATH"
export UV_NO_SYNC=1
