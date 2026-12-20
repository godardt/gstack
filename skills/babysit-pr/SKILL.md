---
name: babysit-pr
description: Monitor a pull request through CI, OpenCodeReview, and human or bot reviews, fixing real findings until ready. Use when the user asks to monitor, watch, or babysit a PR.
---

# Babysit PR

## Waiting for events

Never write your own polling loop or `sleep` command. Use one watcher per PR:

- **In Paseo:** Handle any already-failed checks, open review comments, or open review findings first. Then call Paseo MCP `subscribe_change_request` with the PR URL (or once per PR in a multi-PR set) and end your turn silently so Paseo wakes you on check completions, failures, comments, reviews, approvals, or closure. Because an active watch keeps your Paseo agent status as waiting (suppressing notifications to parents and subscribers), always call `unsubscribe_change_request` before handing off, blocking, asking the user a question, or merging.
- **Outside Paseo:** Run `scripts/pr-wait <pr> [--repo owner/name] [--until ready|green|any-change]` from this skill's directory (exit `0` = ready or merged, `1` = action needed, `2` = bad input or another watcher already holds the lock).

If a wake requires no action (for example, an informational event while required checks or reviews are still running), end your turn silently instead of posting "still waiting" noise.

If GitHub GraphQL rate limits are exhausted (`gh api rate_limit --jq .resources.graphql`), fall back to REST endpoints (`gh api repos/<owner>/<repo>/pulls/<n>` and `gh api repos/<owner>/<repo>/commits/<sha>/check-runs`).

## Reviews and OpenCodeReview

- Act on checks and automated reviews for the latest pushed head, plus any still-unresolved human review threads.
- **OpenCodeReview:** If the repository runs `open-code-review` (check the PR checks or `AGENTS.md`), remember that the `open-code-review` commit status reports `success` whenever a review completes, even when blocking findings remain open. Once `open-code-review` completes on the latest head, inspect findings with the repository's `ocr.py` tool (for example `scripts/ocr.py view`, `../scripts/ocr.py view`, or the command documented in `AGENTS.md`). Fix every valid blocking finding (`critical`, `high`, `medium`) and push all fixes together in one push; you may include valid `low` fixes in that push, but never push solely for `low` findings. If you believe a finding is invalid, do not try to close it; report its ID and code-backed reasoning to the user. Never copy private OpenCodeReview finding text into GitHub comments, PR descriptions, or commit messages.
- **Other reviewers and bots:** Verify every finding against the actual code before editing anything. Dismiss false positives or out-of-scope suggestions with a concise, code-backed reply using `leaving-pr-comments`, and resolve the thread only after the reply posts. Treat advisory bots (such as CodeRabbit when installed) as non-blocking: fix real bugs they catch without holding readiness on them.
- **Keep fixes clean and scoped:** Fix root causes rather than adding surface workarounds. Add or update deterministic tests that cover changed behavior and the class of any bug fixed, while avoiding redundant or mock-only tests. If review fixes start expanding the PR's scope meaningfully, call `unsubscribe_change_request` and check with the user before going further.

## CI failures and flaky tests

- Never blindly retry a failed check or write off a failing test as a flake.
- Distinguish external infrastructure outages (such as AWS spot interruptions, GitHub 5xx errors, or registry rate limits) from failing tests.
- Treat any intermittently failing test as a real bug: if it is in code this PR touches, find and fix the root cause; if it is clearly unrelated to this PR, do not hide it with retries or weaker assertions, and report it to the user (following the repo's policy for filing a separate work item).

## Base branch, rebasing, and merging

- Resolve the PR's actual base branch (never assume `main`, since repositories like `peppy` use `dev`).
- **Do not rebase or force-push unnecessarily.** On repositories using OpenCodeReview, push fix commits on top of the reviewed head so incremental review state is preserved; rebasing or force-pushing triggers a full review of the entire set. Being behind the base branch without conflicts does not require a rebase unless the base branch enforces strict up-to-date checks (`BEHIND` merge state) or new base commits semantically affect this PR's files.
- Rebase (or merge the base branch if the repository prefers) and re-verify when the PR has conflicts (`DIRTY`), when branch protection strictly blocks on `BEHIND`, or when new base commits conflict conceptually with this PR.
- If the PR belongs to a multi-repo `merge-set`, monitor the whole set and follow the `merge-set` dashboard instructions rather than bypassing it.
- If another PR supersedes or obsoletes this PR, call `unsubscribe_change_request`, report the evidence to the user, and ask before closing unless closure was authorized.
- Merge only when explicitly authorized (for example by `full-send` or a direct user instruction). Otherwise call `unsubscribe_change_request` and report that the PR is ready.
