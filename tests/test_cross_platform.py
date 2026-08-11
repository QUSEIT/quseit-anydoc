"""Cross-platform contract tests for convert-documents-to-markdown.

Verifies the skill doc is Windows/macOS/Linux portable:
- No shell scripts, no hardcoded /tmp
- Windows (PowerShell) equivalents documented
- Frontmatter complete per Hermes spec
"""
import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]


class CrossPlatformContract(unittest.TestCase):
    def test_no_shell_scripts(self):
        scripts = SKILL_DIR / "scripts"
        if scripts.exists():
            for sh in scripts.glob("*.sh"):
                self.fail(f"scripts/{sh.name} is a bash script - Windows users have no bash. Use .py instead.")

    def test_no_hardcoded_tmp(self):
        for p in SKILL_DIR.rglob("*.py"):
            if p == Path(__file__).resolve():
                continue  # this test file itself mentions the literal for the assertion message
            txt = p.read_text(encoding="utf-8")
            self.assertNotIn("/tmp/", txt, f"{p} hardcodes a POSIX tmp path - does not exist on Windows")

    def test_skill_doc_mentions_windows_and_powershell(self):
        skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Windows", skill, "SKILL.md never mentions Windows - not truly cross-platform")
        self.assertIn("PowerShell", skill, "SKILL.md lacks PowerShell equivalents for bash-isms")

    def test_frontmatter_complete(self):
        import yaml
        skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        assert skill.startswith("---"), "frontmatter must start at byte 0"
        m = re.search(r"\n---\s*\n", skill[3:])
        assert m, "closing --- delimiter missing"
        fm = yaml.safe_load(skill[3 : m.start() + 3])
        for field in ("name", "description", "version", "author", "license", "platforms"):
            self.assertIn(field, fm, f"frontmatter missing {field}")
        self.assertLessEqual(len(fm["description"]), 1024)
        self.assertTrue(fm["description"].startswith("Use when"), "description should start with 'Use when'")
        self.assertEqual(fm["platforms"], ["linux", "macos", "windows"])
        self.assertTrue(fm["metadata"]["hermes"]["tags"])
        self.assertTrue(fm["metadata"]["hermes"]["related_skills"])

    def test_stdin_csv_has_powershell_equivalent(self):
        skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Get-Content data.csv | npx", skill,
                      "stdin redirection '<' is bash-only; PowerShell pipeline form must be documented")


if __name__ == "__main__":
    unittest.main()
