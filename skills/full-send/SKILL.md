---
name: full-send
description: Complete a task end-to-end unattended, from current state to a merged PR. Trigger this only when the user explicitly says "full send".
---

# Full Send

Complete the task end-to-end unattended, from current state to a merged PR. Only assume this autonomy when the user explicitly says "full send".

## Permissions and boundaries

- **Merging:** Saying "full send" authorizes merging the PR once the merge gate passes on a standalone PR. Always merge through the repository's normal method and never pass `--admin`. Never bypass `CODEOWNERS`, required human approvals, or a multi-repo `merge-set` workflow; if a human approval or `merge-set` step blocks merging, stop watching and hand off to the user.
- **Verification and testing:** You may run whatever direct proof, builds, and tests the change needs without asking first (including browser, simulator/device, app, or dev-server checks). This overrides ask-first test rules, not repository rules on how to test, safety/network limits, or what permanent tests to keep.
- **Rebasing and force-pushing:** Rebase or force-push only when the base-branch rules in `babysit-pr` call for it.
- **No unrequested review loops:** Do not run `review-loop` or `council` unless the user explicitly asked for them.

## Steps

1. **Finish the change:** Ensure you are on a feature branch off the repository's actual default branch (resolve via `origin/HEAD` or `gh repo view --json defaultBranchRef`, never assuming `main`). When implementing a Plane work item, check existing open PRs first so you do not duplicate one. Fix the root cause cleanly, obey `AGENTS.md`, leave no legacy compatibility shims behind, and keep unrelated issues out of scope (record them under parked findings instead).
2. **Prove and test it:** Verify every change directly (reproduction before and after, repo checks/linters, builds, and running the app or UI when applicable). Add or update deterministic tests covering changed behavior and bug root causes per the repository's `AGENTS.md`. Delete scratch repro artifacts that do not belong in the test suite.
3. **Open the PR:** Use `file-pr` to open a real PR (not a draft) against the repository's default branch, following repo title conventions (including bracketed Plane work item IDs when applicable, and never pasting the PR URL into Plane).
4. **Babysit to green:** Use `babysit-pr` to stay active through CI, OpenCodeReview (via `ocr.py` when present), and other reviews. Push fix commits on top of the reviewed head and prove every fix before pushing.
5. **Merge:** When the merge gate passes on the latest commit, end the PR watch and merge via the repository's normal method (never `--admin`). If a merge queue or auto-merge is used, wait until GitHub shows the PR as merged.
6. **Report:** Share the clickable PR link, merge commit, verification performed, tests kept, any parked findings, and decisions made.

## Merge gate

All of these must hold on the latest commit:

- Direct verification and deterministic tests cover every change in the diff.
- Required checks and CI tests are green, with no uninvestigated test failures.
- Reviews are clear: OpenCodeReview has no open valid blocking findings (`critical`, `high`, `medium`), review bots finished (real findings fixed, false positives dismissed with evidence via `leaving-pr-comments`), and no human review still requests changes.
- Branch is mergeable and satisfies base-branch update rules (`DIRTY` or strict `BEHIND` means update and re-verify).
- No unsatisfied `CODEOWNERS` requirement or multi-repo `merge-set` human gate blocks merging.

## Asking the user

If blocked (cannot prove the change, merge gate cannot pass, ambiguous goal, obsolete PR, missing human `CODEOWNERS` approval, multi-repo `merge-set` awaiting human confirmation, or an out-of-scope destructive action like prod/data deletion), end the PR watch and ask the user with the harness's question tool, or a concise question in chat if it has none. Include the clickable PR link, the blocker, and concrete options with your recommendation first. Decide routine implementation details yourself and list those calls in the final report.
