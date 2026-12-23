#!/usr/bin/env python3
"""构建后校验：内部链接、中文锚点、图片是否全部可达。

存档型文档最怕静默断链——旧版本一旦冻结就不会再修，所以必须在发布前拦住。

支持两种目标：
  site/    单版本构建产物
  public/  多版本物化产物（每个版本目录各自为一个站点根，逐个校验）

用法: python3 scripts/verify.py [target_dir]
退出码非 0 表示存在问题，CI 会因此失败。
"""
from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

SKIP_SCHEMES = ("http:", "https:", "mailto:", "tel:", "data:", "javascript:")
TAG_RE = re.compile(r"<(?:a|img|link|script)\b[^>]*>", re.I)
ATTR_RE = re.compile(r'(?:href|src)\s*=\s*"([^"]*)"', re.I)
ID_RE = re.compile(r'\bid\s*=\s*"([^"]+)"')


def discover_roots(target: Path) -> list[Path]:
    """单版本产物自身即根；多版本产物取每个含 sitemap.xml 的一级子目录。"""
    if (target / "sitemap.xml").exists():
        return [target]
    roots = sorted(p.parent for p in target.glob("*/sitemap.xml"))
    return roots or [target]


def base_path(root: Path) -> str:
    """从该根的 sitemap.xml 推导站点路径前缀（如 /group/project/1.4.7）。

    主题在 404.html 等页面使用站点根绝对路径，必须剥掉该前缀再解析。
    取所有页面 URL 的最长公共目录前缀，因此能自动跟随 !ENV / DOCS_SITE_URL
    的实际生效值，无需解析 YAML 标签。
    """
    sm = root / "sitemap.xml"
    if not sm.exists():
        return ""
    locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sm.read_text(encoding="utf-8"))
    paths = [p for p in (urlsplit(html.unescape(u)).path for u in locs) if p]
    if not paths:
        return ""
    common = paths[0]
    for p in paths[1:]:
        while not p.startswith(common):
            common = common.rsplit("/", 1)[0]
            if not common:
                return ""
    if not common.endswith("/"):
        common = common.rsplit("/", 1)[0]
    return common.rstrip("/")


def check(root: Path) -> tuple[int, int, list[str], list[str], bool | None]:
    base = base_path(root)
    pages = sorted(root.rglob("*.html"))
    ids = {p.resolve(): set(ID_RE.findall(p.read_text(encoding="utf-8", errors="replace"))) for p in pages}

    broken: list[str] = []
    missing: list[str] = []
    checked = 0

    for page in pages:
        text = page.read_text(encoding="utf-8", errors="replace")
        rel = page.relative_to(root)
        for tag in TAG_RE.findall(text):
            for raw in ATTR_RE.findall(tag):
                raw = html.unescape(raw).strip()
                if not raw or raw.startswith(SKIP_SCHEMES) or raw.startswith("//"):
                    continue
                parts = urlsplit(raw)
                path, frag = unquote(parts.path), unquote(parts.fragment)
                checked += 1

                if not path:  # 同页锚点
                    if frag and frag not in ids[page.resolve()]:
                        missing.append(f"{rel} → #{frag}")
                    continue

                if path.startswith("/"):
                    if base and path.startswith(base + "/"):
                        relpath = path[len(base) + 1:]
                    elif base and path == base:
                        relpath = ""
                    else:
                        relpath = path.lstrip("/")
                    target = (root / relpath).resolve()
                else:
                    target = (page.parent / path).resolve()
                if target.is_dir():
                    target = target / "index.html"
                if not target.exists():
                    broken.append(f"{rel} → {raw}")
                    continue
                if frag and target.suffix == ".html" and frag not in ids.get(target, set()):
                    missing.append(f"{rel} → {raw}")

    lang_ok = None
    sj = root / "search.json"
    if sj.exists():
        try:
            cfg = json.loads(sj.read_text(encoding="utf-8")).get("config", {})
            lang_ok = any(str(x).lower().startswith("zh") for x in cfg.get("lang", []))
        except (ValueError, TypeError, AttributeError) as exc:
            print(f"  ✗ search.json 解析失败: {exc}")
            lang_ok = False

    return len(pages), checked, broken, missing, lang_ok


def structure_errors(target: Path) -> list[str]:
    """多版本清单必须完整，latest 必须为实体目录且指向清单版本。"""
    errors: list[str] = []
    versions_file = target / "versions.json"
    if not versions_file.exists():
        return errors
    try:
        versions = json.loads(versions_file.read_text(encoding="utf-8"))
        if not isinstance(versions, list) or not versions:
            raise ValueError("版本清单必须为非空数组")
        names: set[str] = set()
        aliases: set[str] = set()
        for item in versions:
            name = item["version"]
            item_aliases = item.get("aliases", [])
            if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name):
                raise ValueError("版本目录名非法")
            if not isinstance(item_aliases, list):
                raise ValueError("aliases 必须为数组")
            if name in names:
                raise ValueError(f"版本重复: {name}")
            names.add(name)
            for alias in item_aliases:
                if not isinstance(alias, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", alias):
                    raise ValueError("别名非法")
                if alias in aliases:
                    raise ValueError(f"别名重复: {alias}")
                aliases.add(alias)
        if names & aliases:
            raise ValueError("版本名与别名冲突")
        if "latest" not in aliases:
            errors.append("版本清单缺少 latest 别名")
        for name in names | aliases:
            root = target / name
            if root.is_symlink() or not root.is_dir():
                errors.append(f"{name} 必须为实体目录")
            for file in ("index.html", "sitemap.xml"):
                if not (root / file).is_file():
                    errors.append(f"{name} 缺少 {file}")
        if not (target / "index.html").is_file():
            errors.append("多版本站点缺少根入口 index.html")
    except (ValueError, TypeError, KeyError) as exc:
        errors.append(f"versions.json 非法: {exc}")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", default="site")
    parser.add_argument("--allow-no-search", action="store_true", help="仅在明确禁用搜索时使用")
    args = parser.parse_args(argv)
    target = Path(args.target)
    if not target.is_dir():
        print(f"✗ 目标目录不存在: {target}")
        return 1

    errors = structure_errors(target)
    for error in errors:
        print(f"✗ {error}")
    roots = discover_roots(target)
    failed = bool(errors)
    total_checked = 0

    for root in roots:
        n, checked, broken, missing, lang_ok = check(root)
        total_checked += checked
        label = root.relative_to(target) if root != target else Path(".")
        print(f"[{label}] 页面 {n} 个，引用 {checked} 处，base={base_path(root) or '/'}")
        if n == 0 or not (root / "index.html").is_file():
            print("  ✗ 空产物或缺少 index.html")
            failed = True
        if not (root / "sitemap.xml").is_file():
            print("  ✗ 缺少 sitemap.xml")
            failed = True
        if lang_ok is None and not args.allow_no_search:
            print("  ✗ 缺少 search.json（明确禁用搜索时使用 --allow-no-search）")
            failed = True
        if lang_ok is True:
            print("  ✓ 搜索语言含 zh（中文分词由浏览器 Intl.Segmenter 承担）")
        elif lang_ok is False:
            print("  ✗ search.json 的 lang 不含 zh —— 中文搜索会退化，检查 theme.language")
            failed = True
        for name, items in (("断链", broken), ("锚点缺失", missing)):
            if items:
                failed = True
                print(f"  ✗ {name} {len(items)} 处:")
                for it in items[:20]:
                    print(f"     {it}")
                if len(items) > 20:
                    print(f"     … 另有 {len(items) - 20} 处")

    print(f"\n共 {len(roots)} 个站点根，{total_checked} 处引用")
    print("✗ 校验未通过" if failed else "✓ 校验通过")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())