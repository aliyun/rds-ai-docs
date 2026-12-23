#!/usr/bin/env python3
"""存档安全检查：读取清单、校验树哈希，远端失败不得降级为首次部署。"""
from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

VERSION_RE = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9]+(?:[.-][A-Za-z0-9]+)*)?")


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], text=True, capture_output=True, check=check)


def validate_version(version: str) -> str:
    if not VERSION_RE.fullmatch(version):
        raise ValueError(f"非法版本号: {version!r}，应为 x.y.z 或 x.y.z-prerelease")
    return version


def manifest(path: Path = Path("archives/MANIFEST.md")) -> dict[str, str]:
    rows: dict[str, str] = {}
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        fields = [x.strip().strip("`") for x in line.strip("|").split("|")]
        if len(fields) < 3 or fields[0] == "版本" or fields[0].startswith("---"):
            continue
        version, tree = validate_version(fields[0]), fields[2]
        if version in rows:
            raise ValueError(f"MANIFEST 版本重复: {version}")
        if not re.fullmatch(r"[0-9a-f]{40}", tree):
            raise ValueError(f"MANIFEST 树哈希非法: {version}")
        rows[version] = tree
    return rows


def exists(ref: str) -> bool:
    return git("rev-parse", "--verify", ref, check=False).returncode == 0


def verify(ref: str, rows: dict[str, str]) -> None:
    for version, expected in rows.items():
        actual = git("rev-parse", f"{ref}:{version}").stdout.strip()
        if actual != expected:
            raise ValueError(f"冻结存档被改动: {version}，预期 {expected}，实际 {actual}")


def fetch(branch: str, rows: dict[str, str]) -> str | None:
    git("check-ref-format", f"refs/heads/{branch}")
    remote = git("ls-remote", "--exit-code", "origin", f"refs/heads/{branch}", check=False)
    if remote.returncode == 2:
        if rows:
            raise ValueError(f"远端 {branch} 不存在，但 MANIFEST 已有存档；拒绝丢弃历史版本")
        return None
    if remote.returncode:
        raise ValueError(f"无法查询远端存档分支: {remote.stderr.strip()}")
    ref = f"refs/remotes/origin/{branch}"
    git("fetch", "origin", f"+refs/heads/{branch}:{ref}")
    verify(ref, rows)
    return ref


def assert_new(version: str, branch: str, rows: dict[str, str], remote_ref: str | None) -> None:
    validate_version(version)
    tag = f"refs/tags/docs-archive-v{version}"
    if version in rows or exists(tag) or any(
        exists(f"{ref}:{version}") for ref in (branch, remote_ref) if ref
    ):
        raise ValueError(f"{version} 已存在；禁止重新冻结或覆盖耐久 tag")
    remote_tag = git("ls-remote", "origin", tag)
    if remote_tag.stdout.strip():
        raise ValueError(f"远端耐久 tag 已存在: {version}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare-ci", "prepare-release", "verify"])
    parser.add_argument("--branch", default="gh-pages")
    parser.add_argument("--version")
    args = parser.parse_args()
    try:
        rows = manifest()
        if args.action == "verify":
            verify(args.branch, rows)
            return 0
        version = validate_version(args.version or "")
        remote_ref = fetch(args.branch, rows)
        if args.action == "prepare-release":
            assert_new(version, args.branch, rows, remote_ref)
            if exists(args.branch):
                verify(args.branch, rows)
                if remote_ref and git("rev-parse", args.branch).stdout != git("rev-parse", remote_ref).stdout:
                    raise ValueError("本地存档分支与远端不同；请先人工核对，不自动覆盖本地存档")
        if remote_ref:
            git("update-ref", f"refs/heads/{args.branch}", git("rev-parse", remote_ref).stdout.strip())
        elif exists(args.branch):
            raise ValueError("远端存档不存在但本地分支已存在；请先核对本地状态")
        if args.action == "prepare-ci":
            # 已冻结版本只能复用，不能调用生成器重建。
            if version not in rows and exists(f"{args.branch}:{version}"):
                raise ValueError(f"{version} 已在存档分支但未记入 MANIFEST，拒绝覆盖")
            print("frozen" if version in rows else "current")
        return 0
    except (ValueError, subprocess.CalledProcessError) as exc:
        detail = exc.stderr if isinstance(exc, subprocess.CalledProcessError) else str(exc)
        print(f"✗ {detail}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
