---
name: review-loop
description: Run an iterative code review loop with a flagship model from a different provider before or after opening a PR. Trigger this when the user says "review loop" or asks for a cross-model review loop.
---

# Review Loop

Have a flagship model from a different provider review your change in a tight loop until both agents agree. Only run this skill when the user asks for it; never start cross-model review loops unprompted.

Keep fixes clean, root-cause focused, and tightly scoped. Push back on scope creep. If review edits start growing the PR meaningfully, stop immediately and check with the user.

## The reviewer

Use one reviewer at a time: a flagship model from a **different provider** than your own session. Read [references/reviewers.md](references/reviewers.md) for how to choose, launch, brief, follow up with, and close it.

## Round budget

- Up to 3 rounds (up to 5 for security, authentication, permissions, data loss, concurrency, or when the user asks).
- Stop early if a round returns only `nit` items, or if your edits since the last round touched only docs, comments, or formatting.

## 1. Scope and pre-checks

1. Check `git status --short` and keep unrelated edits out of scope (stop and ask if they overlap).
2. Resolve the repository's actual default branch (`refs/remotes/origin/HEAD` or `gh repo view --json defaultBranchRef --jq .defaultBranchRef.name`, since repos like `peppy` use `dev`), run `git fetch origin`, and compute the base commit (`git merge-base HEAD origin/<base-branch>`, or `HEAD` for uncommitted work only). For multi-repo or submodule changes, list each touched repository and its base commit.
3. Run the relevant build, lint, and test checks before sending the diff for review.

## 2. Round 1

Launch the reviewer with the review brief from `references/reviewers.md`.

## 3. Handle findings

Verify every finding and its severity against the actual code yourself.

- **Agree:** Fix the root cause cleanly without adding patchy workarounds or legacy fallbacks, add or update deterministic tests as needed, and prove the fix works.
- **Disagree:** Prepare a concise reply backed by concrete evidence (`file:line`, command output, or test result).
- **Nit or out of scope:** Decline in one line and note unrelated issues as parked findings rather than expanding scope.

Re-run checks and inspect `git diff --shortstat <base>`. If review edits start expanding the PR's scope meaningfully, stop and check with the user before continuing.

## 4. Follow-up rounds

Run another round only if a `blocker` or `should` remains open, or if behavior code changed after the last review.

Send the follow-up brief from `references/reviewers.md` to the same reviewer.

## 5. Finish and clean up

- Close the reviewer once the loop ends.
- **Approved:** No open `blocker` or `should` items remain on the current diff.
- **Stuck or out of rounds:** Summarize both sides in 2 to 3 lines each and let the user decide. Reaching the round limit is not approval.
- Do not push during the loop. Push after approval only if asked (or if running inside a workflow that pushes). When updating a PR description, add this line directly above the model attribution line:

  `Reviewed with review-loop: <N> rounds with <model display name>. Verdict: approved.`

- Report: rounds run, model used, diff size before and after, what changed, declined or parked findings, and whether you pushed.
