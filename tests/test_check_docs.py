"""Regression tests for the offline documentation verifier; no service/network."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("check_docs", ROOT / "scripts/check_docs.py")
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)


class JsonChecks(unittest.TestCase):
    def test_valid_values_keep_zero_and_false(self):
        self.assertEqual(checker.strict_json('{"zero":0,"flag":false}'), {"zero": 0, "flag": False})

    def test_invalid_json_is_rejected(self):
        with self.assertRaises(ValueError):
            checker.strict_json('{"broken":}')

    def test_nonfinite_numbers_are_rejected(self):
        for value in ("NaN", "Infinity", "-Infinity", "1e999"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                checker.strict_json('{"number":' + value + '}')

    def test_duplicate_keys_are_rejected(self):
        with self.assertRaises(ValueError):
            checker.strict_json('{"key":1,"key":2}')

    def test_matching_fences_and_line_numbers(self):
        text = 'intro\n````json\n{"key":1}\n````\n~~~json\nfalse\n~~~'
        self.assertEqual(checker.json_blocks(text), [(2, '{"key":1}'), (5, 'false')])

    def test_non_json_fences_do_not_contain_examples(self):
        self.assertEqual(checker.json_blocks('```text\n```json\nnot-json\n```'), [])

    def test_unclosed_fence_fails(self):
        with self.assertRaises(ValueError):
            checker.json_blocks('```json\n{}')

    def test_markdown_and_json_files_are_checked(self):
        with tempfile.TemporaryDirectory() as directory:
            docs = Path(directory)
            (docs / "page.md").write_text('```json\n{"broken":}\n```', encoding="utf-8")
            (docs / "example.json").write_text('{"flag":false}', encoding="utf-8")
            errors, count = checker.check_json(docs)
            self.assertEqual(count, 2)
            self.assertEqual(len(errors), 1)

    def test_documented_metadata_is_a_pending_synthetic_draft(self):
        example = checker.strict_json((ROOT / "docs/exemplos/metadata-tecnico-v1.json").read_text())
        self.assertEqual(example["schemaVersion"], "1.0")
        self.assertEqual(example["publicationStatus"], "DRAFT")
        self.assertFalse(example["runtimeValidated"])
        self.assertEqual(example["artifactHash"], "sha256:" + "0" * 64)
        self.assertEqual(example["review"]["status"], "PENDING_CLINICAL_REVIEW")
        self.assertEqual(example["training"]["metrics"], {})
        self.assertEqual(example["output"]["riskBands"], [])
        self.assertNotIn("positive_class_index", example["output"])
        self.assertNotIn("thresholds", example["output"])
        self.assertNotIn("messages", example["output"])
        self.assertEqual(example["output"]["targetClass"]["value"], 0)


class SiteChecks(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.site = Path(self.directory.name)

    def page(self, name, html):
        path = self.site / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(html, encoding="utf-8")

    def test_relative_directories_anchors_and_resources(self):
        self.page("index.html", '<a href="guide/#a%20b">guide</a><img src="image.png">')
        self.page("guide/index.html", '<h1 id="a b">Guide</h1><a href="../">home</a>')
        (self.site / "image.png").write_bytes(b"synthetic asset")
        self.assertEqual(checker.check_site(self.site), ([], 2))

    def test_missing_target_fails(self):
        self.page("index.html", '<a href="missing/">broken</a>')
        self.assertIn("missing target", checker.check_site(self.site)[0][0])

    def test_missing_resource_fails(self):
        self.page("index.html", '<script src="missing.js"></script>')
        self.assertIn("missing target", checker.check_site(self.site)[0][0])

    def test_missing_anchor_fails(self):
        self.page("index.html", '<a href="#absent">broken</a>')
        self.assertIn("missing anchor", checker.check_site(self.site)[0][0])

    def test_external_urls_do_not_require_network(self):
        self.page("index.html", '<a href="https://invalid.example/x#absent">external</a>'
                  '<a href="mailto:synthetic@example.com">mail</a><img src="//invalid.example/a">')
        self.assertEqual(checker.check_site(self.site), ([], 1))

    def test_targets_cannot_escape_site(self):
        self.page("index.html", '<a href="../outside.html">outside</a>')
        self.assertIn("escapes site", checker.check_site(self.site)[0][0])

    def test_missing_build_fails(self):
        errors, count = checker.check_site(self.site)
        self.assertEqual(count, 0)
        self.assertIn("Missing built site", errors[0])


if __name__ == "__main__":
    unittest.main()
