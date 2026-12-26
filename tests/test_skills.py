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

# The one file that may tell harnesses or their providers apart by name.
REVIEWERS_PATH = SKILLS_DIR / "review-loop" / "references" / "reviewers.md"
HARNESS_NAMES = re.compile(r"\b(claude code|claude-peppy|codex|antigravity|agy|AskUserQuestion|ask_question)\b", re.IGNORECASE)
# Harness and MCP tools are the backticked snake_case names, such as `create_agent`.
TOOL_NAME = re.compile(r"`([a-z]+(?:_[a-z]+)+)`")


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
    def test_every_skill_has_portable_frontmatter_and_readme_entry(self) -> None:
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
            self.assertEqual({"name", "description"}, set(fm), f"harness-specific frontmatter in {skill_md}")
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

    def _iter_skill_docs(self) -> list[Path]:
        return [p for p in self._iter_skill_files() if p.suffix == ".md"]

    def test_no_per_harness_files(self) -> None:
        shared = {"SKILL.md", "references", "scripts", "assets"}
        for skill_dir in sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir()):
            extra = {p.name for p in skill_dir.iterdir()} - shared
            self.assertFalse(extra, f"{skill_dir.name} has files only some harnesses read: {sorted(extra)}")

    def test_each_harness_tool_is_documented_in_one_file(self) -> None:
        owners: dict[str, set[str]] = {}
        for path in self._iter_skill_docs():
            for tool in TOOL_NAME.findall(path.read_text(encoding="utf-8")):
                owners.setdefault(tool, set()).add(str(path.relative_to(SKILLS_DIR)))
        self.assertIn("create_agent", owners)
        repeated = {tool: sorted(files) for tool, files in owners.items() if len(files) > 1}
        self.assertFalse(repeated, "document each tool in one file and refer to it from the others")

    def test_only_the_reviewer_reference_names_harnesses(self) -> None:
        for path in self._iter_skill_docs():
            if path == REVIEWERS_PATH:
                continue
            found = HARNESS_NAMES.findall(path.read_text(encoding="utf-8"))
            self.assertFalse(found, f"harness-specific wording in {path.relative_to(REPO_ROOT)}: {found}")

    def test_referenced_skill_files_exist(self) -> None:
        for path in self._iter_skill_docs():
            text = path.read_text(encoding="utf-8")
            for ref in re.findall(r"(?:\.\./[a-z-]+/)?references/[\w./-]+\.md", text):
                candidates = [path.parent / ref, SKILLS_DIR / "review-loop" / ref]
                self.assertTrue(any(c.is_file() for c in candidates), f"{path.relative_to(REPO_ROOT)} refers to missing {ref}")

    def test_pr_wait_is_executable(self) -> None:
        self.assertTrue(PR_WAIT_PATH.is_file())
        self.assertTrue(os.access(PR_WAIT_PATH, os.X_OK), "pr-wait must be executable")


if __name__ == "__main__":
    unittest.main()
