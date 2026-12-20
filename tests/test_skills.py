from __future__ import annotations

import os
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
README_PATH = REPO_ROOT / "README.md"
PR_WAIT_PATH = SKILLS_DIR / "babysit-pr" / "scripts" / "pr-wait"

FORBIDDEN_IN_SKILLS = (
    "T3 Code",
    "delegate_task",
    "watch_pull_request",
    "unwatch_pull_request",
    "t3_thread_organize",
    "sol-loop",
    "tstack",
    "context: fork",
)


def parse_frontmatter(text: str) -> dict[str, str]:
    match = re.match(r"\A---\n(.*?)\n---\n", text, flags=re.DOTALL)
    if not match:
        raise AssertionError("missing YAML frontmatter")
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
    return fields


class SkillSuiteTests(unittest.TestCase):
    def test_every_skill_has_valid_frontmatter_and_openai_yaml(self) -> None:
        skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
        self.assertGreaterEqual(len(skill_dirs), 10)
        readme = README_PATH.read_text(encoding="utf-8")

        for skill_dir in skill_dirs:
            skill_md = skill_dir / "SKILL.md"
            self.assertTrue(skill_md.is_file(), f"missing SKILL.md in {skill_dir.name}")
            content = skill_md.read_text(encoding="utf-8")
            fm = parse_frontmatter(content)
            self.assertEqual(fm.get("name"), skill_dir.name, f"frontmatter name mismatch in {skill_md}")
            self.assertTrue(fm.get("description"), f"missing description in {skill_md}")
            self.assertNotIn("context", fm, f"context frontmatter should not be set in {skill_md}")

            openai_yaml = skill_dir / "agents" / "openai.yaml"
            self.assertTrue(openai_yaml.is_file(), f"missing agents/openai.yaml in {skill_dir.name}")
            yaml_text = openai_yaml.read_text(encoding="utf-8")
            self.assertIn(f"${skill_dir.name}", yaml_text, f"default_prompt should mention ${skill_dir.name}")

            self.assertIn(f"`{skill_dir.name}`", readme, f"README.md missing skill {skill_dir.name}")

    def _iter_skill_files(self) -> list[Path]:
        return [
            p
            for p in sorted(SKILLS_DIR.rglob("*"))
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"
        ]

    def test_no_em_dashes_or_en_dashes_in_repo_text(self) -> None:
        paths = [README_PATH, *self._iter_skill_files(), *sorted((REPO_ROOT / "tests").rglob("*.py"))]
        for path in paths:
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, f"em-dash found in {path.relative_to(REPO_ROOT)}")
            self.assertNotIn("\u2013", text, f"en-dash found in {path.relative_to(REPO_ROOT)}")

    def test_no_stale_harness_or_skill_references(self) -> None:
        paths = [README_PATH, *self._iter_skill_files()]
        for path in paths:
            text = path.read_text(encoding="utf-8")
            for forbidden in FORBIDDEN_IN_SKILLS:
                self.assertNotIn(
                    forbidden,
                    text,
                    f"unexpected {forbidden!r} in {path.relative_to(REPO_ROOT)}",
                )

    def test_pr_wait_is_executable(self) -> None:
        self.assertTrue(PR_WAIT_PATH.is_file())
        self.assertTrue(os.access(PR_WAIT_PATH, os.X_OK), "pr-wait must be executable")


if __name__ == "__main__":
    unittest.main()
