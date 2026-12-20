---
name: full-stop
description: Complete a task end-to-end until the PR is ready for the user to merge, without ever merging it. Trigger this if the user says "full stop", even as a closing "Full stop." that reads like emphasis.
---

# Full Stop

Complete the task end-to-end until the PR is ready for the user to merge. Never merge it.

## Permissions and guardrails

- **Git operations:** You may commit and push on this task's branch. A Paseo worktree already starts from the latest default branch on `origin`, so do not rebase or `--force-with-lease` unless needed (conflicts, strict `BEHIND`, or explicit request), because rebasing resets incremental OpenCodeReview rounds.
- **Verification and testing:** You may run direct proof, builds, and tests without asking first (browser, simulator/device, app, dev server), overriding ask-first test rules while respecting repository testing and safety rules.
- **Never merge:** Never merge the PR, enable auto-merge, enter a merge queue, tick a `merge-set` merge checkbox, push to the default branch, or delegate merging. Disable existing auto-merge and remove the PR from any merge queue before starting and before each push.
- **No unrequested review loops:** Do not run `review-loop` or `council` unless the user explicitly asked for them.

## Steps

1. **Finish the change:** Ensure you are on a feature branch off the repository's actual default branch (resolve via `origin/HEAD` or `gh repo view --json defaultBranchRef`, never assuming `main`). When implementing a Plane work item, check existing open PRs first so you do not duplicate one. Fix the root cause cleanly, obey `AGENTS.md`, leave no legacy compatibility shims behind, and keep unrelated issues out of scope.
2. **Prove and test it:** Verify every change directly and add or update deterministic tests covering changed behavior and bug root causes per the repository's `AGENTS.md`. Delete scratch repro artifacts that do not belong in the test suite.
3. **Open the PR:** Use `file-pr` to open a real PR (not a draft) against the repository's default branch, following repo title conventions (including bracketed Plane work item IDs when applicable, and never pasting the PR URL into Plane).
4. **Babysit to ready:** Use `babysit-pr` (`subscribe_change_request` in Paseo; `scripts/pr-wait` outside Paseo) to monitor CI, OpenCodeReview (via `ocr.py` when present), and other reviewers. Push fix commits on top of the reviewed head and prove every fix before pushing.
5. **Stop at the gate:** Confirm on live GitHub (and via `ocr.py view` when OpenCodeReview applies) that the PR is open, mergeable, satisfies base-branch update rules, is not draft/`WIP:`, auto-merge is off, required checks and CI tests are green, and review findings and human requests are resolved. Call `unsubscribe_change_request` (in Paseo) and hand off.

## Mark WIP on pushback

If the PR is open and the user pushes back in any way (disagrees, asks for changes, or questions the diff), mark it WIP immediately before investigating or editing:

1. Convert the PR to draft (`gh pr ready --undo`) and prefix the title with `WIP:` (keeping any Plane IDs intact so they remain valid once `WIP:` is removed).
2. Confirm auto-merge is off and the PR is not in a merge queue. If the PR was already merged or closed, stop and report immediately.
3. Keep draft + `WIP:` while iterating or if handing back unresolved. Once resolved and pushed, remove `WIP:` and mark the PR ready (`gh pr ready`) so CI and reviews run, then babysit until the gate passes before stopping.

## Handoff and blockers

Report: clickable PR link, head SHA, readiness state (`ready`, `waiting on human approval`, or `blocked`), verification performed and tests kept, review outcome (including any open OpenCodeReview `low` or disputed finding IDs without copying private finding text to GitHub), risks or parked findings, and explicit confirmation that the PR is open, unmerged, and whether it is draft/WIP.

If blocked (cannot prove the change, ambiguous goal, obsolete PR, or out-of-scope destructive action), call `unsubscribe_change_request` (in Paseo) and ask the user with the harness question tool (concrete options, recommendation first).
