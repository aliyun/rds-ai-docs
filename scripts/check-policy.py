#!/usr/bin/env python3
"""检查当前站点配置与主题硬约束（不修改历史存档）。"""
from pathlib import Path

import yaml


class ConfigLoader(yaml.SafeLoader):
    pass


# 只保留标签内容，不执行配置内 Python callable。
def tagged(loader, suffix, node):
    if isinstance(node, yaml.SequenceNode):
        return loader.construct_sequence(node)
    if isinstance(node, yaml.MappingNode):
        return {"tag": suffix, "value": loader.construct_mapping(node)}
    return loader.construct_scalar(node)


ConfigLoader.add_multi_constructor("!", tagged)
ConfigLoader.add_multi_constructor("tag:yaml.org,2002:python/", tagged)


def policy_errors(config: dict, page: str) -> list[str]:
    errors = []
    theme = config.get("theme", {})
    features = theme.get("features", [])
    for feature in ("navigation.instant", "navigation.sections"):
        if any(f == feature or f.startswith(feature + ".") for f in features):
            errors.append(f"禁止启用 {feature}")
    if theme.get("font") is not False:
        errors.append("theme.font 必须为 false")
    if theme.get("variant") != "modern":
        errors.append("theme.variant 必须为 modern")
    toc = next((x["toc"] for x in config.get("markdown_extensions", []) if isinstance(x, dict) and "toc" in x), {})
    slug = toc.get("slugify", {})
    if not isinstance(slug, dict) or "pymdownx.slugs.slugify" not in slug.get("tag", ""):
        errors.append("必须保留 Unicode slugify")
    mike = next((x["mike"] for x in config.get("plugins", []) if isinstance(x, dict) and "mike" in x), {})
    if mike.get("alias_type") != "copy":
        errors.append("mike.alias_type 必须为 copy")
    if "md-nav__toggle" not in page:
        errors.append("构建首页缺少折叠导航开关")
    if "fonts.googleapis" in page or "fonts.gstatic" in page:
        errors.append("构建首页包含 Google Fonts 请求")
    return errors


def main() -> int:
    config = yaml.load(Path("mkdocs.yml").read_text(encoding="utf-8"), Loader=ConfigLoader)
    page = Path("site/index.html").read_text(encoding="utf-8")
    errors = policy_errors(config, page)
    for error in errors:
        print(f"✗ {error}")
    if not errors:
        print("✓ 主题/导航/中文锚点配置约束通过")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
