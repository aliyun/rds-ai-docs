#!/usr/bin/env bash
# 日常完整检查入口；不发布、不操作存档分支。
set -euo pipefail
cd "$(dirname "$0")/.."
. scripts/env.sh
python3 -m unittest discover -s tests -v
./scripts/build.sh --strict
python3 scripts/verify.py site
python3 scripts/check-policy.py
