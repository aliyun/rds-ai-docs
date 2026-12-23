#!/usr/bin/env python3
"""从公开站点物化产物中隐藏指定版本；存档本体绝不动。

读取 archives/HIDDEN-VERSIONS（每行一个版本，# 注释），在物化目标目录（site/）
移除对应目录并同步过滤 versions.json。gh-pages 分支、耐久 tag 与 MANIFEST 不受
影响；从清单移除对应行即可恢复公开可见。

硬守卫：当前工作版本与持有 latest 别名的版本不可隐藏；本脚本只操作物化目录，
不写 gh-pages，不删除任何存档资产。
"""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

DEFAULT_LIST = Path("archives/HIDDEN-VERSIONS")


def read_hidden(path: Path) -> list[str]:
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            rows.append(line)
    return rows


def hide(target: Path, hidden: list[str], current: str) -> list[str]:
    """移除 target 中被隐藏的版本/别名目录与清单条目，返回实际移除的名称。"""
    if not hidden:
        return []
    versions_file = target / "versions.json"
    rows = json.loads(versions_file.read_text(encoding="utf-8"))
    hidden_set = set(hidden)
    if current in hidden_set:
        raise ValueError(f"不能隐藏当前工作版本: {current}")
    removed: list[str] = []
    kept = []
    for row in rows:
        name = row["version"]
        aliases = row.get("aliases", [])
        if "latest" in aliases and (name in hidden_set or hidden_set & set(aliases)):
            raise ValueError(f"不能隐藏持有 latest 别名的版本: {name}")
        if name in hidden_set:
            removed.append(name)
            removed.extend(a for a in aliases if a != "latest")
            continue
        keep_aliases = [a for a in aliases if a not in hidden_set]
        removed.extend(a for a in aliases if a in hidden_set)
        if keep_aliases != aliases:
            row = {**row, "aliases": keep_aliases}
        kept.append(row)
    # 清单中未出现在 versions.json 的游离目录也移除（仍不碰 current 与 latest）
    for name in hidden_set - {current, "latest"}:
        if (target / name).is_dir() and name not in removed:
            removed.append(name)
    for name in sorted(set(removed)):
        path = target / name
        if path.is_dir():
            shutil.rmtree(path)
    versions_file.write_text(
        json.dumps(kept, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return sorted(set(removed))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", default="site")
    parser.add_argument("--current", required=True, help="当前工作版本（VERSION），不可隐藏")
    parser.add_argument("--list", type=Path, default=DEFAULT_LIST)
    args = parser.parse_args(argv)
    hidden = read_hidden(args.list)
    if not hidden:
        print("==> HIDDEN-VERSIONS 为空，不隐藏任何版本")
        return 0
    try:
        removed = hide(Path(args.target), hidden, args.current)
    except ValueError as exc:
        print(f"✗ {exc}")
        return 1
    detail = ", ".join(removed) if removed else "（无匹配版本）"
    print(f"==> 已从公开站点隐藏: {detail}（gh-pages/tag/MANIFEST 存档不变）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
