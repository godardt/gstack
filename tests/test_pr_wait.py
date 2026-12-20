from __future__ import annotations

import importlib.machinery
import importlib.util
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
PR_WAIT_PATH = REPO_ROOT / "skills" / "babysit-pr" / "scripts" / "pr-wait"


def load_pr_wait():
    loader = importlib.machinery.SourceFileLoader("pr_wait_module", str(PR_WAIT_PATH))
    spec = importlib.util.spec_from_loader("pr_wait_module", loader)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def make_pr(
    *,
    state: str = "OPEN",
    is_draft: bool = False,
    head: str = "abcdef1234567890",
    base: str = "main",
    base_oid: str = "1111111222222222",
    merge_state: str = "CLEAN",
    review_decision: str | None = None,
    comments: list[dict] | None = None,
    reviews: list[dict] | None = None,
    threads: list[dict] | None = None,
) -> dict:
    return {
        "url": "https://github.com/owner/repo/pull/42",
        "state": state,
        "isDraft": is_draft,
        "headRefOid": head,
        "baseRefName": base,
        "mergeStateStatus": merge_state,
        "reviewDecision": review_decision,
        "author": {"login": "godardt"},
        "viewer": "godardt",
        "baseRef": {"target": {"oid": base_oid}},
        "comments": {"nodes": comments or []},
        "reviews": {"nodes": reviews or []},
        "reviewThreads": {"nodes": threads or []},
    }


def make_check(name: str, bucket: str = "pass", link: str = "https://ci.example/1", description: str = "") -> dict:
    return {"name": name, "bucket": bucket, "link": link, "description": description}


class PrWaitTests(unittest.TestCase):
    def setUp(self) -> None:
        self.mod = load_pr_wait()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state_patch = mock.patch.object(self.mod, "STATE_DIR", Path(self.tmp.name))
        self.state_patch.start()
        self.addCleanup(self.state_patch.stop)

    def _run_polls(
        self,
        polls: list[tuple[dict, dict[str, dict]]],
        *,
        until: str = "ready",
        required: set[str] | None = None,
        require_bots: tuple[str, ...] = (),
    ) -> tuple[int | None, str]:
        watcher = self.mod.Watcher("owner/repo", 42, until, 5, require_bots=require_bots)
        watcher.required = set(required) if required is not None else set()
        buf = io.StringIO()
        exit_code: int | None = None
        with (
            mock.patch.object(watcher, "behind", return_value=""),
            redirect_stdout(buf),
        ):
            for pr_data, checks_data in polls:
                with (
                    mock.patch.object(watcher, "fetch_pr", return_value=pr_data),
                    mock.patch.object(watcher, "fetch_checks", return_value=checks_data),
                ):
                    try:
                        watcher.poll()
                    except SystemExit as exc:
                        exit_code = exc.code if isinstance(exc.code, int) else 1
                        break
                    watcher.save()
                    watcher.baseline = False
        return exit_code, buf.getvalue()

    def test_ready_without_greptile_or_macroscope(self) -> None:
        pr = make_pr()
        checks = {"test": make_check("test", "pass")}
        code, out = self._run_polls([(pr, checks), (pr, checks)])
        self.assertEqual(code, 0)
        self.assertIn("ready on abcdef1", out)

    def test_ready_with_zero_checks_after_stable_empty_polls(self) -> None:
        pr = make_pr()
        code, out = self._run_polls([(pr, {}), (pr, {}), (pr, {})])
        self.assertEqual(code, 0)
        self.assertIn("ready on abcdef1: no CI checks", out)

    def test_open_code_review_emits_ocr_reminder(self) -> None:
        pr = make_pr()
        pending = {"open-code-review": make_check("open-code-review", "pending"), "test": make_check("test", "pass")}
        done = {"open-code-review": make_check("open-code-review", "pass"), "test": make_check("test", "pass")}
        code, out = self._run_polls(
            [(pr, pending), (pr, done), (pr, done)],
            required={"open-code-review"},
        )
        self.assertEqual(code, 0)
        self.assertIn("open-code-review finished on abcdef1 (pass): inspect findings with ocr.py", out)
        self.assertIn("open-code-review done (pass; inspect findings with ocr.py)", out)

    def test_non_required_ci_failure_blocks_ready(self) -> None:
        pr = make_pr()
        checks = {
            "open-code-review": make_check("open-code-review", "pass"),
            "test": make_check("test", "fail", "https://ci.example/fail"),
        }
        code, out = self._run_polls(
            [(pr, checks)],
            until="ready",
            required={"open-code-review"},
        )
        self.assertEqual(code, 1)
        self.assertIn("check failed: test https://ci.example/fail", out)

    def test_draft_pr_blocks_ready(self) -> None:
        pr = make_pr(is_draft=True)
        checks = {"test": make_check("test", "pass")}
        code, out = self._run_polls([(pr, checks), (pr, checks)])
        self.assertEqual(code, 1)
        self.assertIn("PR is still a draft", out)

    def test_changes_requested_without_threads_blocks_ready(self) -> None:
        pr = make_pr(review_decision="CHANGES_REQUESTED")
        checks = {"test": make_check("test", "pass")}
        code, out = self._run_polls([(pr, checks), (pr, checks)])
        self.assertEqual(code, 1)
        self.assertIn("blocked by changes requested review", out)

    def test_seen_gating_bot_waits_until_bot_finishes_on_head(self) -> None:
        pr_waiting = make_pr(
            comments=[
                {
                    "id": "c1",
                    "url": "https://github.com/owner/repo/pull/42#issuecomment-1",
                    "body": "Reviewed old commit 0000000",
                    "author": {"login": "greptile-apps", "__typename": "Bot"},
                }
            ]
        )
        pr_done = make_pr(
            comments=[
                {
                    "id": "c1",
                    "url": "https://github.com/owner/repo/pull/42#issuecomment-1",
                    "body": "Reviewed abcdef1. Confidence score: 5/5",
                    "author": {"login": "greptile-apps", "__typename": "Bot"},
                }
            ]
        )
        checks = {"test": make_check("test", "pass")}
        code, out = self._run_polls([(pr_waiting, checks), (pr_waiting, checks), (pr_done, checks)])
        self.assertEqual(code, 0)
        self.assertIn("greptile finished on abcdef1", out)
        self.assertIn("ready on abcdef1", out)

    def test_require_bot_promotes_coderabbit_without_duplication(self) -> None:
        pr = make_pr()
        checks_pending = {
            "test": make_check("test", "pass"),
            "CodeRabbit": make_check("CodeRabbit", "pending"),
        }
        checks_done = {
            "test": make_check("test", "pass"),
            "CodeRabbit": make_check("CodeRabbit", "pass"),
        }
        code, out = self._run_polls(
            [(pr, checks_pending), (pr, checks_done), (pr, checks_done)],
            require_bots=("coderabbit",),
        )
        self.assertEqual(code, 0)
        self.assertEqual(out.count("coderabbit done"), 1)
        self.assertNotIn("(advisory)", out)

    def test_head_change_resets_check_stability(self) -> None:
        pr1 = make_pr(head="1111111aaaaaaaaa")
        pr2 = make_pr(head="2222222bbbbbbbbb")
        checks = {"test": make_check("test", "pass")}
        code, _out = self._run_polls([(pr1, checks), (pr2, checks)])
        self.assertIsNone(code)


if __name__ == "__main__":
    unittest.main()
