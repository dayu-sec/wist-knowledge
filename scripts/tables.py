#!/usr/bin/env python3
"""知识库内容表注册表 —— 单一来源。

新增 / 修改一份策展数据只改这里（以及内容文件本身）：

* `PACKAGE_FILES`：进知识包的策展文件清单（`scripts/package.sh` 用）；
* `FILE_TO_KEY`：文件 → 内容版本键（`scripts/check_content_versions.py` 用）；
* `AGENT_TABLES`：需要经网关下发给 agentd 的模式表（文件、版本键、条目键、上限）；
* `MANIFEST_TABLES`：由哪份文件往 `manifest.json.content_versions` 提取版本键。

`scripts/package.sh`、`scripts/check_content_versions.py`、`scripts/check_tables.py` 与
CI 都从这里取清单，避免出现「加了文件但漏了某一处列表」。
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Table:
    """一份策展数据。"""

    file: str
    # 内容版本键：这份文件变了，这个键必须严格变大（回滚靠它判新旧）。
    version_key: str
    # 是否打进知识包；False = 目录里存在但走独立配置（如 metrics-app-registry.toml）。
    packaged: bool = True
    # 是否从本文件提取版本键写入 manifest.content_versions。
    # packs / sensitivity-policy / service-faces 共用 catalog_version，由 catalog.toml 提供。
    manifest: bool = True
    # 版本值是单个整数还是多个整数（templates 每个模板一个 template_version）。
    version_mode: str = "scalar"
    # 需要下发给 agentd 的模式表名（None = 网关侧消费，不下发）。
    agent_table: str | None = None
    # 表内条目字段名（`patterns` / `stems`）。
    items_key: str = "patterns"
    # 是否允许顶层 `exclude`。
    allow_exclude: bool = False
    # 条目总数上限（含 exclude）与总分类数上限、单条长度上限。
    max_items: int = 512
    max_categories: int = 64
    max_item_chars: int = 64
    # 文件是否走「产品层」：`[[products]]`（id / category / name / patterns，可选 canonical），
    # 类别由网关从产品派生展平下发（`server-software.toml` v4 起）。
    products: bool = False
    max_products: int = 512
    # 表内条目的匹配语义（文档用）：token_substring / substring / stem_prefix。
    match: str = ""


TABLES: tuple[Table, ...] = (
    Table("catalog.toml", "catalog_version"),
    Table("packs.toml", "catalog_version", manifest=False),
    Table("templates.toml", "template_version", version_mode="list"),
    Table("purpose-rules.toml", "purpose_version"),
    Table("aspect-policies.toml", "policy_version"),
    Table("sensitivity-policy.toml", "catalog_version", manifest=False),
    Table("service-faces.toml", "catalog_version", manifest=False),
    Table("exporters.toml", "exporters_version"),
    Table(
        "server-software.toml",
        "server_software_version",
        agent_table="server_software",
        items_key="patterns",
        allow_exclude=True,
        max_items=2048,
        products=True,
        match="token_substring",
    ),
    Table(
        "security-libraries.toml",
        "security_libraries_version",
        agent_table="security_libraries",
        items_key="stems",
        max_items=512,
        match="stem_prefix",
    ),
    Table(
        "governed-software.toml",
        "governed_software_version",
        agent_table="governed_software",
        items_key="patterns",
        max_items=512,
        match="substring_ordered",
    ),
    # 不随知识包下发：网关通过 `[metrics] registry_file` 单独装载。
    Table(
        "metrics-app-registry.toml",
        "schema_version",
        packaged=False,
        manifest=False,
        match="registry",
    ),
)

PACKAGE_FILES: tuple[str, ...] = tuple(t.file for t in TABLES if t.packaged)
MANIFEST_TABLES: tuple[Table, ...] = tuple(t for t in TABLES if t.manifest)
AGENT_TABLES: tuple[Table, ...] = tuple(t for t in TABLES if t.agent_table)
FILE_TO_KEY: dict[str, str] = {t.file: t.version_key for t in TABLES if t.packaged}


def _main() -> None:
    import sys

    args = sys.argv[1:]
    if args == ["--package-files"]:
        print("\n".join(PACKAGE_FILES))
        return
    if args == ["--agent-tables"]:
        for table in AGENT_TABLES:
            print(f"{table.agent_table}\t{table.file}\t{table.version_key}\t{table.items_key}")
        return
    if args == ["--help"]:
        print(
            "用法：tables.py --package-files | --agent-tables\n"
            "  无参数时打印包内文件清单（同 --package-files）。"
        )
        return
    print("\n".join(PACKAGE_FILES))


if __name__ == "__main__":
    _main()
