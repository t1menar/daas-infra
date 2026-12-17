#!/usr/bin/env python3
"""Негативные проверки: битая ссылка, длинное тире, схема, .env, фикстуры."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_docs  # noqa: E402
import check_fixture_refs  # noqa: E402

EM = chr(0x2014)
EN = chr(0x2013)


def run_docs(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_docs.py"), "--root", str(root)],
        capture_output=True,
        text=True,
        check=False,
    )


def write_base(root: Path) -> None:
    (root / "docs").mkdir(parents=True)
    (root / "docs" / "page.md").write_text("Страница.\n", encoding="utf-8")
    (root / "README.md").write_text("[страница](docs/page.md)\n", encoding="utf-8")
    (root / ".env.example").write_text(
        "DAAS_LLM_API_KEY=\nPOSTGRES_PASSWORD=change-me\n",
        encoding="utf-8",
    )


def assert_caught(test: unittest.TestCase, proc: subprocess.CompletedProcess[str], needle: str) -> None:
    test.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
    test.assertIn(needle, proc.stdout)
    test.assertNotIn("check_docs: ok", proc.stdout)


class DocsNegativeTests(unittest.TestCase):
    def test_clean_tree_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_base(root)
            proc = run_docs(root)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("check_docs: ok", proc.stdout)

    def test_broken_link_is_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_base(root)
            (root / "README.md").write_text("[нет](docs/missing.md)\n", encoding="utf-8")
            proc = run_docs(root)
        assert_caught(self, proc, "битая ссылка")

    def test_long_dashes_are_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_base(root)
            (root / "docs" / "page.md").write_text(f"a {EM} b {EN} c\n", encoding="utf-8")
            proc = run_docs(root)
        assert_caught(self, proc, "символ emdash")
        self.assertIn("символ endash", proc.stdout)

    def test_invalid_schema_is_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_base(root)
            schema_dir = root / "docs" / "contracts" / "llm"
            schema_dir.mkdir(parents=True)
            schema = {
                "$schema": "https://json-schema.org/draft/2020-12/schema",
                "type": "not-a-type",
            }
            (schema_dir / "sample.schema.json").write_text(json.dumps(schema), encoding="utf-8")
            proc = run_docs(root)
        assert_caught(self, proc, "схема не Draft 2020-12")

    def test_invalid_example_is_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_base(root)
            schema_dir = root / "docs" / "contracts" / "llm"
            examples = schema_dir / "examples"
            examples.mkdir(parents=True)
            schema = {
                "$schema": "https://json-schema.org/draft/2020-12/schema",
                "type": "object",
                "additionalProperties": False,
                "required": ["ok"],
                "properties": {"ok": {"type": "boolean"}},
            }
            (schema_dir / "sample.schema.json").write_text(json.dumps(schema), encoding="utf-8")
            (examples / "sample.json").write_text("{}\n", encoding="utf-8")
            proc = run_docs(root)
        assert_caught(self, proc, "sample.json")

    def test_env_file_is_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_base(root)
            (root / ".env").write_text("DAAS_LLM_API_KEY=not-empty\n", encoding="utf-8")
            proc = run_docs(root)
        assert_caught(self, proc, "файл .env запрещён")

    def test_filled_api_key_is_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_base(root)
            (root / ".env.example").write_text(
                "DAAS_LLM_API_KEY=not-empty\nPOSTGRES_PASSWORD=change-me\n",
                encoding="utf-8",
            )
            proc = run_docs(root)
        assert_caught(self, proc, "DAAS_LLM_API_KEY должно быть пустым")

    def test_password_placeholder_is_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_base(root)
            (root / ".env.example").write_text(
                "DAAS_LLM_API_KEY=\nPOSTGRES_PASSWORD=hunter2\n",
                encoding="utf-8",
            )
            proc = run_docs(root)
        assert_caught(self, proc, "POSTGRES_PASSWORD должно быть change-me")

    def test_url_password_is_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_base(root)
            text = (
                "DAAS_LLM_API_KEY=\n"
                "POSTGRES_PASSWORD=change-me\n"
                "DAAS_DATABASE_URL=postgres://daas_core:hunter2@postgres:5432/daas\n"
            )
            (root / ".env.example").write_text(text, encoding="utf-8")
            proc = run_docs(root)
        assert_caught(self, proc, "пароль в URL должен быть change-me")

    def test_secret_pattern_is_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_base(root)
            (root / "docs" / "page.md").write_text("key " + "AKIA" + ("A" * 16) + "\n", encoding="utf-8")
            proc = run_docs(root)
        assert_caught(self, proc, "похоже на секрет")

    def test_real_env_and_schemas(self) -> None:
        errors: list[str] = []
        check_docs.check_env(errors, ROOT)
        check_docs.check_schemas(errors, ROOT)
        self.assertEqual(errors, [])


def fixture_tree(root: Path, schema: dict, doc: dict, readme: str = "a\nb\nc\n") -> None:
    base = root / "demo-services" / "svc"
    base.mkdir(parents=True)
    (base / "README.md").write_text(readme, encoding="utf-8")
    schema_dir = root / "docs" / "contracts" / "llm"
    schema_dir.mkdir(parents=True)
    (schema_dir / "documentation.schema.json").write_text(json.dumps(schema), encoding="utf-8")
    fix = root / "mocks" / "llm-mock" / "fixtures" / "svc"
    fix.mkdir(parents=True)
    (fix / "documentation.json").write_text(json.dumps(doc), encoding="utf-8")


LOOSE_SCHEMA = {"$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object"}
STRICT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "required": ["sections"],
    "properties": {"sections": {"type": "array", "minItems": 1}},
}
KEYS = {"svc": "demo-services/svc"}


def ref_doc(path: str, end_line: int, start_line: int = 1) -> dict:
    return {
        "sections": [
            {"source_refs": [{"path": path, "start_line": start_line, "end_line": end_line}]}
        ]
    }


class FixtureNegativeTests(unittest.TestCase):
    def test_real_fixtures_pass(self) -> None:
        self.assertEqual(check_fixture_refs.collect_errors(), [])

    def test_valid_fixture_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture_tree(root, LOOSE_SCHEMA, ref_doc("README.md", 2))
            errors = check_fixture_refs.collect_errors(
                root, KEYS, ("documentation",), with_graph=False
            )
        self.assertEqual(errors, [])

    def test_invalid_fixture_schema_is_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture_tree(root, STRICT_SCHEMA, {})
            errors = check_fixture_refs.collect_errors(
                root, KEYS, ("documentation",), with_graph=False
            )
        self.assertTrue(errors)
        self.assertTrue(any("sections" in item for item in errors))

    def test_end_line_is_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture_tree(root, LOOSE_SCHEMA, ref_doc("README.md", 99))
            errors = check_fixture_refs.collect_errors(
                root, KEYS, ("documentation",), with_graph=False
            )
        self.assertTrue(any("end_line 99" in item for item in errors), errors)

    def test_missing_path_is_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture_tree(root, LOOSE_SCHEMA, ref_doc("gone.md", 1))
            errors = check_fixture_refs.collect_errors(
                root, KEYS, ("documentation",), with_graph=False
            )
        self.assertTrue(any("нет файла" in item for item in errors), errors)

    def test_start_after_end_is_caught(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture_tree(root, LOOSE_SCHEMA, ref_doc("README.md", 1, start_line=3))
            errors = check_fixture_refs.collect_errors(
                root, KEYS, ("documentation",), with_graph=False
            )
        self.assertTrue(any("больше end_line" in item for item in errors), errors)


def local_tag_sha(name: str) -> str | None:
    proc = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"{name}^{{commit}}"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


def run_traceability() -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_traceability.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


class TraceabilityTagTests(unittest.TestCase):
    """Локальный тег spec-v1.1 создаётся и удаляется. На origin он не уходит."""

    def setUp(self) -> None:
        self.tag = "spec-v1.1"
        self.saved = local_tag_sha(self.tag)
        if self.saved is not None:
            subprocess.run(["git", "tag", "-d", self.tag], cwd=ROOT, check=True, capture_output=True)

    def tearDown(self) -> None:
        subprocess.run(
            ["git", "tag", "-d", self.tag],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        if self.saved is not None:
            subprocess.run(["git", "tag", self.tag, self.saved], cwd=ROOT, check=True, capture_output=True)

    def test_without_tag_warns_and_passes(self) -> None:
        proc = run_traceability()
        output = proc.stdout + proc.stderr
        self.assertEqual(proc.returncode, 0, output)
        self.assertIn("тег spec-v1.1 не найден в репозитории", proc.stdout)
        self.assertIn("check_traceability: ok", proc.stdout)

    def test_local_tag_without_spec_commit_warns_and_passes(self) -> None:
        subprocess.run(["git", "tag", self.tag, "HEAD"], cwd=ROOT, check=True, capture_output=True)
        proc = run_traceability()
        output = proc.stdout + proc.stderr
        self.assertEqual(proc.returncode, 0, output)
        self.assertIn("поле spec_commit в матрице отсутствует", proc.stdout)
        self.assertIn("docs/acceptance сверены с тегом", proc.stdout)
        self.assertIn("check_traceability: ok", proc.stdout)
        self.assertNotIn("не найден в репозитории", proc.stdout)
        self.assertNotIn("spec_commit None", proc.stdout)


if __name__ == "__main__":
    unittest.main()
