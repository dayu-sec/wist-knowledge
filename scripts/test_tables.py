#!/usr/bin/env python3
"""知识库脚本自检（注册表 / 表结构 / 内容版本单调性）。

运行（需要 Python >= 3.11，tomllib）：
    python3 scripts/test_tables.py
"""

from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    print("需要 Python >= 3.11（tomllib）", file=sys.stderr)
    raise SystemExit(2)

SCRIPTS = pathlib.Path(__file__).resolve().parent
ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))

import check_content_versions  # noqa: E402
import tables  # noqa: E402


class RegistryTests(unittest.TestCase):
    def test_registry_covers_every_toml_in_repo(self) -> None:
        on_disk = {path.name for path in ROOT.glob("*.toml")}
        registered = {table.file for table in tables.TABLES}
        self.assertEqual(on_disk, registered, "目录里的 TOML 与 tables.py 注册表不一致")
        self.assertEqual(
            set(tables.FILE_TO_KEY), set(tables.PACKAGE_FILES), "打包清单与版本映射不一致"
        )
        self.assertTrue(all(not path.startswith(".") for path in tables.PACKAGE_FILES))

    def test_agent_tables_declare_fields_matching_their_files(self) -> None:
        self.assertEqual(
            [table.agent_table for table in tables.AGENT_TABLES],
            ["server_software", "security_libraries", "governed_software"],
        )
        for table in tables.AGENT_TABLES:
            data = tomllib.loads((ROOT / table.file).read_text(encoding="utf-8"))
            version = data.get(table.version_key)
            self.assertIsInstance(version, int, f"{table.file} 缺整数版本键")
            self.assertGreaterEqual(version, 1)
            if table.products:
                products = data.get("products")
                self.assertIsInstance(products, list, f"{table.file} 缺 products")
                self.assertGreater(len(products), 0)
                seen_product_ids: set[str] = set()
                seen_patterns: set[str] = set()
                total = 0
                for product in products:
                    pid = product["id"].strip()
                    self.assertTrue(pid)
                    self.assertNotIn(pid, seen_product_ids, f"{table.file}: 产品 id 重复 {pid!r}")
                    seen_product_ids.add(pid)
                    self.assertTrue(product.get("category", "").strip(), f"{table.file}: {pid} 缺 category")
                    items = product.get("patterns")
                    self.assertIsInstance(items, list, f"{table.file}: {pid} 缺 patterns")
                    self.assertGreater(len(items), 0)
                    for item in items:
                        self.assertIsInstance(item, str)
                        self.assertTrue(item.strip())
                        self.assertLessEqual(len(item.strip()), table.max_item_chars)
                        key = item.strip().lower()
                        self.assertNotIn(key, seen_patterns, f"{table.file}: pattern 重复 {item!r}")
                        seen_patterns.add(key)
                    total += len(items)
                exclude = data.get("exclude", [])
                if not table.allow_exclude:
                    self.assertFalse(exclude, f"{table.file} 不应有 exclude")
                total += len(exclude)
                self.assertLessEqual(total, table.max_items, f"{table.file} 条目超限")
                continue
            categories = data.get("category")
            self.assertIsInstance(categories, list, f"{table.file} 缺 category")
            self.assertGreater(len(categories), 0)
            seen_ids: set[str] = set()
            total = 0
            for category in categories:
                category_id = category["id"].strip()
                self.assertTrue(category_id)
                self.assertNotIn(category_id, seen_ids)
                seen_ids.add(category_id)
                items = category.get(table.items_key)
                self.assertIsInstance(items, list, f"{table.file}: {category_id} 缺 {table.items_key}")
                self.assertGreater(len(items), 0)
                for item in items:
                    self.assertIsInstance(item, str)
                    self.assertTrue(item.strip())
                    self.assertLessEqual(len(item.strip()), table.max_item_chars)
                total += len(items)
            exclude = data.get("exclude", [])
            if not table.allow_exclude:
                self.assertFalse(exclude, f"{table.file} 不应有 exclude")
            total += len(exclude)
            self.assertLessEqual(total, table.max_items, f"{table.file} 条目超限")

    def test_manifest_version_extraction_matches_agent_table_versions(self) -> None:
        # 与 package.sh 同一口径：顶层键在第一个 [section] 之前。
        def top_level(text: str, key: str):
            for line in text.splitlines():
                stripped = line.strip()
                if stripped.startswith("["):
                    break
                if stripped.startswith(key) and "=" in stripped:
                    lhs, rhs = stripped.split("=", 1)
                    if lhs.strip() == key and rhs.strip().isdigit():
                        return int(rhs.strip())
            return None

        for table in tables.MANIFEST_TABLES:
            text = (ROOT / table.file).read_text(encoding="utf-8")
            if table.version_mode == "list":
                continue
            value = top_level(text, table.version_key)
            self.assertIsNotNone(value, f"{table.file} 缺 manifest 版本键 {table.version_key}")
            self.assertGreaterEqual(value, 1)


class ContentVersionTests(unittest.TestCase):
    def test_version_bumped_scalar_and_list_semantics(self) -> None:
        bumped = check_content_versions.version_bumped
        self.assertFalse(bumped(3, 3))
        self.assertTrue(bumped(3, 4))
        self.assertFalse(bumped(4, 3))
        self.assertFalse(bumped(None, 4))
        # templates 列表：改一个模板抬最大值 → 涨；新增一个 version=1 的模板也允许。
        self.assertTrue(bumped([4, 24, 26], [4, 24, 27]))
        self.assertTrue(bumped([4, 24, 26], [1, 4, 24, 26]))
        self.assertFalse(bumped([4, 24, 26], [4, 24, 26]))
        self.assertFalse(bumped([4, 24, 26], [3, 24, 26]))
        self.assertFalse(bumped([4, 24, 26], [4, 24, 25]))

    def _run_versions(self, prev: dict, new: dict) -> int:
        with tempfile.TemporaryDirectory() as tmp:
            prev_path = pathlib.Path(tmp) / "prev.json"
            new_path = pathlib.Path(tmp) / "new.json"
            prev_path.write_text(json.dumps(prev), encoding="utf-8")
            new_path.write_text(json.dumps(new), encoding="utf-8")
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS / "check_content_versions.py"),
                    str(prev_path),
                    str(new_path),
                ],
                capture_output=True,
                text=True,
            )
            return result.returncode

    def test_changed_file_without_bump_fails_and_with_bump_passes(self) -> None:
        prev = {
            "files": {"catalog.toml": "aaa", "packs.toml": "bbb"},
            "content_versions": {"catalog_version": 45},
        }
        changed = {
            "files": {"catalog.toml": "ccc", "packs.toml": "bbb"},
            "content_versions": {"catalog_version": 45},
        }
        self.assertEqual(self._run_versions(prev, changed), 1)
        bumped = {
            "files": {"catalog.toml": "ccc", "packs.toml": "bbb"},
            "content_versions": {"catalog_version": 46},
        }
        self.assertEqual(self._run_versions(prev, bumped), 0)

    def test_adding_a_low_version_template_passes_and_dropping_max_fails(self) -> None:
        def manifest(template_versions, digest="t1"):
            return {
                "files": {"templates.toml": digest},
                "content_versions": {"template_version": template_versions},
            }

        self.assertEqual(
            self._run_versions(manifest([4, 24, 26], "t1"), manifest([1, 4, 24, 26], "t2")),
            0,
        )
        self.assertEqual(
            self._run_versions(manifest([4, 24, 26], "t1"), manifest([4, 24, 26], "t2")),
            1,
        )
        self.assertEqual(
            self._run_versions(manifest([4, 24, 26], "t1"), manifest([4, 24, 25], "t2")),
            1,
        )

    def test_unmapped_packaged_file_is_rejected(self) -> None:
        prev = {"files": {}, "content_versions": {}}
        new = {
            "files": {"new-table.toml": "x"},
            "content_versions": {},
        }
        self.assertEqual(self._run_versions(prev, new), 1)


class CheckTablesCliTests(unittest.TestCase):
    def test_real_repo_passes(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "check_tables.py"), str(ROOT)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)

    def test_bad_table_fails_the_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp)
            for name in tables.PACKAGE_FILES:
                shutil.copy(ROOT / name, target / name)
            bad = target / "server-software.toml"
            text = bad.read_text(encoding="utf-8")
            # 在文件末尾追加一个未知顶层字段（TOML 语法合法，但网关/校验器会拒）。
            bad.write_text(text + "\nunknown_field = true\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "check_tables.py"), str(target)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(result.returncode, 0, "未知字段应被拒")
            # 恢复 server-software.toml，下面只坏 security-libraries，确认错误确实来自它。
            shutil.copy(ROOT / "server-software.toml", target / "server-software.toml")
            # 空分类的条目也要拒。
            broken = target / "security-libraries.toml"
            broken.write_text(
                "security_libraries_version = 1\n[[category]]\nid = \"crypto\"\nstems = []\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "check_tables.py"), str(target)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(result.returncode, 0, "空 stems 应被拒")
            # 零分类也要拒（否则 agentd 收到空表只能静默跳过）。
            broken.write_text("security_libraries_version = 1\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "check_tables.py"), str(target)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(result.returncode, 0, "零分类应被拒")
            # 非 allow_exclude 的表带 exclude 也要拒。
            broken.write_text(
                "security_libraries_version = 1\nexclude = [\"x\"]\n"
                "[[category]]\nid = \"crypto\"\nstems = [\"libssl\"]\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "check_tables.py"), str(target)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(result.returncode, 0, "非 allow_exclude 表带 exclude 应被拒")

    def test_bad_products_table_fails_the_cli(self) -> None:
        def run_with(products_body: str) -> int:
            with tempfile.TemporaryDirectory() as tmp:
                target = pathlib.Path(tmp)
                for name in tables.PACKAGE_FILES:
                    shutil.copy(ROOT / name, target / name)
                (target / "server-software.toml").write_text(
                    "server_software_version = 4\n" + products_body,
                    encoding="utf-8",
                )
                result = subprocess.run(
                    [sys.executable, str(SCRIPTS / "check_tables.py"), str(target)],
                    capture_output=True,
                    text=True,
                )
                return result.returncode

        valid = (
            "[[products]]\nid = \"nginx\"\ncategory = \"web\"\npatterns = [\"nginx\"]\n"
        )
        self.assertEqual(run_with(valid), 0, "最小合法产品表应当通过")
        for label, body in [
            (
                "产品 id 重复",
                valid
                + "[[products]]\nid = \"nginx\"\ncategory = \"web\"\npatterns = [\"nginx2\"]\n",
            ),
            (
                "pattern 跨产品重复（大小写不敏感）",
                valid
                + "[[products]]\nid = \"dup\"\ncategory = \"web\"\npatterns = [\"NGINX\"]\n",
            ),
            (
                "产品缺 category",
                "[[products]]\nid = \"nginx\"\npatterns = [\"nginx\"]\n",
            ),
            (
                "产品空 patterns",
                "[[products]]\nid = \"nginx\"\ncategory = \"web\"\npatterns = []\n",
            ),
            (
                "产品未知字段",
                "[[products]]\nid = \"nginx\"\ncategory = \"web\"\npatterns = [\"nginx\"]\nbogus = 1\n",
            ),
            (
                "同时给 category 与 products",
                "category = []\n" + valid,
            ),
            ("products 为空", "products = []\n"),
        ]:
            self.assertNotEqual(run_with(body), 0, f"{label} 应被拒")


if __name__ == "__main__":
    unittest.main()
