# 文档存档清单

每版冻结时追加一行。用于校验存档是否被改动，以及将来复现构建环境。

- `tree` = `git rev-parse gh-pages:<version>`，该版本目录的 git 树哈希。**这个值永远不该变**。
- `zip sha256` = 导出 zip 的校验和（zip 本身在 `artifacts/`，未纳入版本控制）。
- 耐久 tag `docs-archive-v<version>` 指向冻结时的 gh-pages commit。

| 版本 | 冻结日期 | tree | zip sha256 | tag |
|---|---|---|---|---|
