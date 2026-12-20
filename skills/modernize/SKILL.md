---
name: modernize
description: Rebase an aging pull request onto its current base branch and evaluate whether it still belongs. Use when asked to rebase a PR or "modernize".
---

# Modernize

Modernize the idea, not just the branch. A clean rebase does not prove the PR still belongs.

## Guardrails

- Use a disposable worktree if the active checkout has uncommitted edits or is in use.
- Modernizing authorizes rebasing and updating the PR branch with `--force-with-lease` against the pre-rebase head SHA only. Never merge, close, retarget, or post unasked PR comments (use `leaving-pr-comments` if asked to comment).
- Always resolve the PR's actual base branch (never assume `main`, since repositories like `peppy` use `dev`).
- On repositories with OpenCodeReview, note that rebasing resets incremental review state and triggers a full review on the next push.

## Check intent and drift

Fetch the latest base branch and PR head, record the pre-rebase head SHA, and read the PR's goal, reviews (including OpenCodeReview findings via `ocr.py` if present), and full diff. Inspect commits and merged or open PRs on the base branch since divergence for conceptual conflicts:

- Was the problem already solved or replaced?
- Did APIs, types, schemas, or ownership boundaries change?
- Was the touched code deleted, moved, or intentionally simplified?
- Would landing this restore removed behavior, reintroduce legacy compatibility layers, or create two ways to do the same thing?

## Choose a disposition before pushing

- **MODERNIZE:** Goal and design still fit. Rebase onto the fetched base branch, resolve conflicts to preserve intent and newer invariants (reassess if a conflict reveals an architecture clash), inspect `git range-diff` and the final diff, run focused checks and tests, and push with `--force-with-lease` against the pre-rebase head SHA.
- **REWORK:** Goal still holds, but a mechanical rebase keeps the wrong design. Explain the smallest clean rewrite and stop before pushing unless rework was asked.
- **CLOSE:** Superseded, obsolete, or no longer worth landing. Cite concrete evidence and stop. Do not rebase or close without permission.

## Report

Lead with `MODERNIZE`, `REWORK`, or `CLOSE` and the reason. Include the clickable PR link, meaningful base-branch changes or conceptual conflicts, rebase/push and check results, and any remaining decision or unverified gaps.
