#!/usr/bin/env python3
"""Tests for dossier_check.py: the worked example passes, and each deliberate break fails with its named error.

Usage: python3 -I plan/kit/tasks/project-dossier/test_dossier_check.py
Standard library only. Each test copies example/ into a temporary folder and breaks one thing.
"""
import contextlib
import importlib.util
import io
import os
import re
import shutil
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("dossier_check", os.path.join(HERE, "dossier_check.py"))
dc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dc)
EXAMPLE = os.path.join(HERE, "example")
TEMPLATE = os.path.join(HERE, "TEMPLATE")


def run(path, *flags):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = dc.main([path, *flags])
    return code, out.getvalue()


class Broken(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.d = os.path.join(self.tmp, "dossier")
        shutil.copytree(EXAMPLE, self.d)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def edit(self, rel, old, new, count=1):
        path = os.path.join(self.d, rel)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn(old, text, f"test setup: {old!r} not in {rel}")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text.replace(old, new, count))

    def assertFails(self, code_name, *flags):
        code, out = run(self.d, "--docs-only", *flags)
        self.assertEqual(code, 1, out)
        self.assertRegex(out, rf"ERROR\s+R\d+ {re.escape(code_name)}:", out)
        return out

    def test_block_doc_missing(self):
        os.remove(os.path.join(self.d, "docs/blocks/B7-display.md"))
        self.assertFails("block-doc-missing")

    def test_block_section_empty(self):
        self.edit("docs/blocks/B4-face-encoder.md",
                  "| `encodings` | B5 | K4 | `[[-0.11, 0.08, …]]` |", "| ... | ... | ... | ... |")
        self.assertFails("section-empty")

    def test_arrow_without_contract(self):
        self.edit("docs/02-architecture.md", "-->|K3 face boxes|", "-->|face boxes|")
        out = self.assertFails("edge-no-contract")
        self.assertIn("contract-no-arrow", out)  # K3's row now labels nothing

    def test_contract_without_example(self):
        self.edit("docs/03-contracts.md", "| `[[-0.11, 0.08, …]]` (128 values) |", "| — |")
        self.assertFails("contract-no-example")

    def test_contract_ends_disagree(self):
        self.edit("docs/03-contracts.md", "| K1 | B1 → B3 |", "| K1 | B1 → B4 |")
        self.assertFails("contract-ends")

    def test_flow_uses_unknown_step(self):
        self.edit("docs/04-flows.md", "| B1.2 → B3.2 → B4.1 → B5.3 |", "| B1.2 → B3.2 → B4.1 → B5.7 |")
        self.assertFails("flow-unknown-step")

    def test_too_few_sequence_diagrams(self):
        path = os.path.join(self.d, "docs/04-flows.md")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text.replace("```mermaid\nsequenceDiagram", "```text\nsequenceDiagram", 4))
        self.assertFails("sequences-few")

    def test_log_step_not_in_block_doc(self):
        self.edit("logs/flow.sample.jsonl", '"block":"B4","step":1', '"block":"B4","step":9')
        self.assertFails("log-unknown-step")

    def test_log_event_not_in_block_doc(self):
        self.edit("logs/flow.sample.jsonl", '"event":"faces_found"', '"event":"faces_seen"')
        self.assertFails("log-unknown-event")

    def test_log_counts_hold_a_name(self):
        self.edit("logs/flow.sample.jsonl", '"best_id":"P02"', '"best_id":"Fakename"')
        self.assertFails("log-counts-text")

    def test_log_missing_field(self):
        self.edit("logs/flow.sample.jsonl", '"trace":"f-000412",', "")
        self.assertFails("log-field-missing")

    def test_flow_does_not_replay(self):
        path = os.path.join(self.d, "logs/flow.sample.jsonl")
        with open(path, encoding="utf-8") as fh:
            lines = [l for l in fh if '"event":"cooldown_skip"' not in l]
        with open(path, "w", encoding="utf-8") as fh:
            fh.writelines(lines)
        out = self.assertFails("flow-no-replay")
        self.assertIn("F2", out)

    def test_findings_need_file_line(self):
        self.edit("docs/08-findings.md", "`execute.py:64-68`", "the matcher")
        self.assertFails("finding-no-evidence")

    def test_too_few_findings(self):
        path = os.path.join(self.d, "docs/08-findings.md")
        with open(path, encoding="utf-8") as fh:
            lines = [l for l in fh if not re.match(r"^\| FN([3-9]|1\d) ", l)]
        with open(path, "w", encoding="utf-8") as fh:
            fh.writelines(lines)
        self.assertFails("findings-few")

    def test_open_fence(self):
        path = os.path.join(self.d, "docs/02-architecture.md")
        with open(path, "a", encoding="utf-8") as fh:
            fh.write("\n```mermaid\nflowchart LR\n  A --> B\n")
        self.assertFails("fence-open")

    def test_email_in_docs(self):
        self.edit("docs/07-risks.md", "## Security", "Contact: someone.real@gmail.com\n\n## Security")
        self.assertFails("pii-email")

    def test_phone_in_docs(self):
        self.edit("docs/07-risks.md", "## Security", "Call 98765 43210 if it breaks.\n\n## Security")
        self.assertFails("pii-phone")

    def test_photo_committed(self):
        with open(os.path.join(self.d, "P01.jpg"), "wb") as fh:
            fh.write(b"\xff\xd8\xff")
        self.assertFails("media-file")

    def test_denied_name_is_found_but_not_printed(self):
        self.edit("docs/01-problem.md", "| Session lead |", "| Session lead (Zyxwname) |")
        deny = os.path.join(self.tmp, "deny.txt")
        with open(deny, "w", encoding="utf-8") as fh:
            fh.write("# local only\nZyxwname\n")
        out = self.assertFails("pii-name", "--deny", deny)
        self.assertNotIn("Zyxwname", out)
        self.assertIn("line 2 of your --deny file", out)

    def test_deny_list_inside_dossier_is_refused(self):
        deny = os.path.join(self.d, "deny.txt")
        with open(deny, "w", encoding="utf-8") as fh:
            fh.write("Zyxwname\n")
        code, _ = run(self.d, "--docs-only", "--deny", deny)
        self.assertEqual(code, 2)

    def test_code_required_without_docs_only(self):
        code, out = run(self.d)
        self.assertEqual(code, 1)
        for name in ("src-missing", "tests-missing", "requirements-missing"):
            self.assertIn(name, out)


class Shipped(unittest.TestCase):
    def test_example_passes(self):
        code, out = run(EXAMPLE, "--docs-only")
        self.assertEqual(code, 0, out)
        self.assertIn("0 errors", out)

    def test_template_fails_until_filled(self):
        code, out = run(TEMPLATE)
        self.assertEqual(code, 1, out)
        self.assertIn("section-empty", out)


if __name__ == "__main__":
    unittest.main(verbosity=1)
