#!/usr/bin/env python3
"""严格构建、校验后写入本地存档分支；不推送、不覆盖冻结版本。

使用 mike 的版本化 API 而不是 CLI deploy，保留 MIKE_DOCS_VERSION 注入，
同时让所有构建都经过 build.sh。兼容 API 由 uv.lock 固定的 fork 提供。
"""
from __future__ import annotations

import argparse
import os
import subprocess

from mike import commands, utils

import archive


def deploy(version: str, branch: str) -> None:
    archive.validate_version(version)
    rows = archive.manifest()
    if version in rows or archive.exists(f"{branch}:{version}"):
        raise ValueError(f"{version} 已存在，拒绝覆盖存档")
    cfg = utils.load_config("mkdocs.yml")
    with commands.deploy(
        cfg, version, aliases=["latest"], update_aliases=True,
        alias_type=commands.AliasType.copy, branch=branch,
    ):
        env = os.environ.copy()
        env[utils.docs_version_var] = version
        subprocess.run(["./scripts/build.sh", "--strict"], env=env, check=True)
        subprocess.run(["python3", "scripts/verify.py", cfg["site_dir"]], check=True)
        subprocess.run(["python3", "scripts/check-policy.py"], check=True)
    archive.verify(branch, rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    parser.add_argument("--branch", default="gh-pages")
    args = parser.parse_args()
    try:
        deploy(args.version, args.branch)
        return 0
    except (ValueError, subprocess.CalledProcessError) as exc:
        print(f"✗ 版本化构建失败: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
