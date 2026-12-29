#!/usr/bin/env python3
"""校验知识包内所有策展文件的 TOML 语法与下发表结构（CI / 本地可跑）。

用法：
    check_tables.py [知识库目录]      # 默认当前目录

对 `scripts/tables.py` 里所有 `packaged=True` 的文件做 TOML 解析；
对 `agent_table` 表额外校验结构（版本、分类 id 唯一、条目非空/长度/无控制字符/总数上限、
`exclude` 仅允许在声明支持的表里）。网关装载时会再校验一次，这里把错误挡在 PR 阶段。
"""

from __future__ import annotations

import pathlib
import sys

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11（macOS 自带 python3 可能是 3.9）：CI 用 3.12。
    print("需要 Python >= 3.11（tomllib）", file=sys.stderr)
    raise SystemExit(2)

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tables  # noqa: E402


def check_agent_table(root: pathlib.Path, table: tables.Table, data: dict) -> None:
    name = table.agent_table or table.file
    allowed_top = {table.version_key, "published_at", "category"}
    if table.allow_exclude:
        allowed_top.add("exclude")
    unknown_top = sorted(set(data) - allowed_top)
    if unknown_top:
        raise SystemExit(
            f"::error::{table.file}: 未知顶层字段 {', '.join(unknown_top)}"
        )
    version = data.get(table.version_key)
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        raise SystemExit(
            f"::error::{table.file}: {table.version_key} 必须是 >= 1 的整数（当前 {version!r}）"
        )
    categories = data.get("category")
    if categories is None:
        categories = []
    if not isinstance(categories, list):
        raise SystemExit(f"::error::{table.file}: category 必须是数组")
    if len(categories) > table.max_categories:
        raise SystemExit(
            f"::error::{table.file}: 分类数 {len(categories)} 超过上限 {table.max_categories}"
        )
    if not categories:
        raise SystemExit(f"::error::{table.file}: category 不能为空")
    seen_ids: set[str] = set()
    total = 0
    for category in categories:
        if not isinstance(category, dict):
            raise SystemExit(f"::error::{table.file}: category 条目必须是表")
        allowed_category = {"id", table.items_key}
        unknown_category = sorted(set(category) - allowed_category)
        if unknown_category:
            raise SystemExit(
                f"::error::{table.file}: category[{category.get('id', '?')}] 未知字段 "
                f"{', '.join(unknown_category)}"
            )
        category_id = category.get("id")
        if not isinstance(category_id, str) or not category_id.strip():
            raise SystemExit(f"::error::{table.file}: category.id 不能为空")
        if category_id.strip() in seen_ids:
            raise SystemExit(f"::error::{table.file}: category.id 重复：{category_id!r}")
        seen_ids.add(category_id.strip())
        items = category.get(table.items_key)
        if items is None:
            items = []
        if not isinstance(items, list):
            raise SystemExit(
                f"::error::{table.file}: category[{category_id}].{table.items_key} 必须是数组"
            )
        if not items:
            raise SystemExit(
                f"::error::{table.file}: category[{category_id}].{table.items_key} 不能为空"
            )
        for item in items:
            if not isinstance(item, str) or not item.strip():
                raise SystemExit(
                    f"::error::{table.file}: category[{category_id}].{table.items_key} 有空条目"
                )
            if len(item.strip()) > table.max_item_chars:
                raise SystemExit(
                    f"::error::{table.file}: {table.items_key} 条目超过 {table.max_item_chars} 字符：{item!r}"
                )
            if any(ord(ch) < 0x20 or 0x7F <= ord(ch) <= 0x9F for ch in item):
                raise SystemExit(
                    f"::error::{table.file}: {table.items_key} 条目含控制字符：{item!r}"
                )
        total += len(items)
    exclude = data.get("exclude", [])
    if exclude is None:
        exclude = []
    if not isinstance(exclude, list):
        raise SystemExit(f"::error::{table.file}: exclude 必须是数组")
    if exclude and not table.allow_exclude:
        raise SystemExit(f"::error::{table.file}: 这张表不允许 exclude")
    for item in exclude:
        if not isinstance(item, str) or not item.strip():
            raise SystemExit(f"::error::{table.file}: exclude 有空条目")
        if len(item.strip()) > table.max_item_chars:
            raise SystemExit(
                f"::error::{table.file}: exclude 条目超过 {table.max_item_chars} 字符：{item!r}"
            )
        if any(ord(ch) < 0x20 or 0x7F <= ord(ch) <= 0x9F for ch in item):
            raise SystemExit(
                f"::error::{table.file}: exclude 条目含控制字符：{item!r}"
            )
    total += len(exclude)
    if total > table.max_items:
        raise SystemExit(
            f"::error::{table.file}: 条目总数 {total} 超过上限 {table.max_items}"
        )
    print(f"ok {table.file} ({name}: categories={len(categories)} items={total})")


def main(argv: list[str]) -> int:
    root = pathlib.Path(argv[1] if len(argv) > 1 else ".").resolve()
    by_file = {t.file: t for t in tables.TABLES}
    for name in tables.PACKAGE_FILES:
        path = root / name
        if not path.exists():
            print(f"::error::缺文件：{path}", file=sys.stderr)
            return 1
        try:
            data = tomllib.loads(path.read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError as exc:
            print(f"::error::{name}: TOML 解析失败：{exc}", file=sys.stderr)
            return 1
        table = by_file[name]
        if table.agent_table:
            check_agent_table(root, table, data)
        else:
            print(f"ok {name}")
    # 未打包的文件（如 metrics-app-registry.toml）也检查 TOML 合法性（存在才查）。
    for table in tables.TABLES:
        if table.packaged:
            continue
        path = root / table.file
        if not path.exists():
            continue
        try:
            tomllib.loads(path.read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError as exc:
            print(f"::error::{table.file}: TOML 解析失败：{exc}", file=sys.stderr)
            return 1
        print(f"ok {table.file} (out-of-band)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
