#!/usr/bin/env python3
"""Fill the template with a made-up company, then check that brain_check.py passes it and catches planted mistakes.

Run from anywhere: python3 tests/test_template.py
"""

import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[1] / "Company Brain"
CHECKER = "Operations/Brain Maintenance/brain_check.py"
VALUES = {"{{COMPANY}}": "Moonberry Labs, Inc.", "{{OWNER}}": "Ada Fern", "{{DATE}}": dt.date.today().isoformat()}
FINANCE = "Finance & Tax/README.md"


class TemplateTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.brain = Path(tmp.name) / "Moonberry Brain"
        shutil.copytree(TEMPLATE, self.brain, ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
        for f in self.brain.rglob("*.md"):
            if f.name == "SETUP.md":
                continue
            text = f.read_text(encoding="utf-8")
            for key, value in VALUES.items():
                text = text.replace(key, value)
            f.write_text(text, encoding="utf-8")

    def check(self):
        run = subprocess.run([sys.executable, "-B", str(self.brain / CHECKER), "--json"], capture_output=True, text=True)
        self.assertEqual(run.stderr, "")
        return run.returncode, json.loads(run.stdout)["findings"]

    def edit(self, path, old, new):
        f = self.brain / path
        text = f.read_text(encoding="utf-8")
        self.assertIn(old, text)
        f.write_text(text.replace(old, new, 1), encoding="utf-8")

    def assert_caught(self, code, level, file):
        status, findings = self.check()
        self.assertIn((code, level, file), {(f["code"], f["level"], f["file"]) for f in findings})
        self.assertEqual(status, 1 if level == "FAIL" else 0)

    def test_filled_template_passes(self):
        status, findings = self.check()
        self.assertEqual(status, 0, findings)
        self.assertEqual([f["file"] for f in findings], ["SETUP.md"], findings)

    def test_every_department_has_its_agent(self):
        named = {re.search(r"Agent: `([a-z-]+)`", f.read_text(encoding="utf-8")).group(1)
                 for f in self.brain.glob("*/README.md") if "Agent: `" in f.read_text(encoding="utf-8")}
        files = {f.stem: f.read_text(encoding="utf-8") for f in (self.brain / ".claude/agents").glob("*.md")}
        self.assertEqual(named, set(files))
        for name, text in files.items():
            self.assertTrue(text.startswith(f"---\nname: {name}\ndescription: "), name)

    def test_secrets_are_caught(self):
        for line in [
            "SSN 123-45-6789",
            "The password is moonberry-2026-blue",
            "Password: moonberryblue",
            "https://app.docusign.com/sign/AbCdEf123456",
            "https://docuseal.com/s/AbCdEf123456",
            "Account number 123456789012",
            "EIN 12-3456789",
        ]:
            with self.subTest(line):
                before = (self.brain / FINANCE).read_text(encoding="utf-8")
                self.edit(FINANCE, "## Procedures", line + "\n\n## Procedures")
                self.assert_caught("B5", "FAIL", FINANCE)
                (self.brain / FINANCE).write_text(before, encoding="utf-8")

    def test_naming_where_a_password_is_kept_is_fine(self):
        self.edit(FINANCE, "## Procedures", "Password: 1Password. The password is required.\n\n## Procedures")
        self.assertEqual(self.check()[0], 0)

    def test_broken_path_is_caught(self):
        self.edit(FINANCE, "## Procedures", "See `Legal & Corporate/Nope.pdf`.\n\n## Procedures")
        self.assert_caught("B2", "FAIL", FINANCE)

    def test_unfilled_placeholder_is_caught(self):
        self.edit("BRAIN.md", "## 2. Storing a fact", "{{OWNER}}\n\n## 2. Storing a fact")
        self.assert_caught("B11", "FAIL", "BRAIN.md")

    def test_old_file_is_caught(self):
        old = (dt.date.today() - dt.timedelta(days=100)).isoformat()
        self.edit("COMPANY.md", "Last verified: " + VALUES["{{DATE}}"], "Last verified: " + old)
        self.assert_caught("B7", "FAIL", "COMPANY.md")

    def test_folder_missing_from_the_map_is_caught(self):
        (self.brain / "Finance & Tax/Loans").mkdir()
        self.assert_caught("B10", "FAIL", FINANCE)

    def test_google_link_is_a_warning(self):
        (self.brain / "Finance & Tax/budget.gsheet").write_text("{}", encoding="utf-8")
        self.assert_caught("B12", "WARN", "Finance & Tax/budget.gsheet")


if __name__ == "__main__":
    unittest.main()
