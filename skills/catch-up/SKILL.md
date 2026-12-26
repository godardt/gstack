---
name: catch-up
description: Get back into flow on an older workspace or thread by dropping obsolete work or modernizing active work and summarizing where it stands. Trigger this if the user says "catch up" or "catch me up".
---

# Catch Up

Get the user back into flow on an older workspace or thread with minimal cognitive load, or clear it out cleanly if the work is no longer needed.

## Authorization

A "catch up" request authorizes closing this workspace's own obsolete GitHub PRs and issues, posting a teammate handoff comment, rebasing with `--force-with-lease`, stopping task-started processes/scripts/terminals, and cleaning up watches and temporary subagents on Drop. Never merge or close a teammate's PR, and never modify Plane work items without user approval. Use `leaving-pr-comments` for every GitHub comment.

## 1. Check whether the work is still needed

In Paseo, inspect the current workspace (`inspect_workspace`) and local checkouts (including submodules in a superproject) to identify every branch and PR tied to this session. Fetch latest `origin` and verify against live GitHub and each repository's actual default branch:

- Was our PR (or multi-repo PR set) already merged or closed?
- Does the problem still exist on the default branch (not already fixed, removed, or obsoleted by newer architecture)?
- Is a teammate already further along (merged fix or further-along open PR)?
- Is the work still significant enough to deserve the user's attention?

Choose **DROP** only when the evidence is clear. Choose **CONTINUE** when the work is still needed or when dropping is a borderline call.

## 2A. DROP: close, notify, clean up, report

1. **Close:** Close this session's own open GitHub PR(s) and obsolete GitHub issues we opened, with a concise one-line reason using `leaving-pr-comments`. If closing in favor of a teammate's *open* PR, leave any shared bug/feature issue open for their PR to close. If a Plane work item is linked, report its status in the receipt instead of closing it unilaterally.
2. **Notify:** If closed in favor of a teammate's open PR, comment on their PR (using `leaving-pr-comments`) linking our closed PR and asking them to let the user know directly if theirs will not merge.
3. **Clean up:**
   - End any active PR watches as `babysit-pr` describes, and close any finished temporary review subagents this session started as `references/reviewers.md` in `review-loop` describes.
   - Stop task-started processes and resources (dev servers, watchers, tunnels, preview processes, Paseo workspace scripts via `stop_workspace_script`, Paseo terminals via `kill_terminal`, temporary databases or scratch branches) strictly by recorded handle (task ID, script name, terminal ID, PID after checking its command line, DB or branch name), never by port, process name, or wildcard pattern. Never restart the Paseo daemon. Leave shared data, unhandled items, and user-owned dirty worktree files untouched and note them.
4. **Report:** If every close and comment succeeded, post a brief receipt listing what was closed and cleaned up, and note that the Paseo workspace is ready to archive (do not force-archive the active workspace out from under yourself; only call `archive_workspace` without `force` if the user explicitly asked to archive it). On any failure, report the blocker clearly.

## 2B. CONTINUE: modernize and summarize

1. **Modernize:**
   - Inspect base-branch changes since divergence for conceptual conflicts (changed APIs, invariants, or deleted/moved paths). A clean rebase does not prove the implementation still fits.
   - If the goal still holds but the implementation no longer fits, stop before pushing and note the smallest clean rewrite in the summary.
   - If an open PR is in an active OpenCodeReview round and has no conflicts or base drift affecting its files, do not force-push just to rebase; otherwise rebase onto the freshly fetched base branch (use a disposable worktree if the active one has uncommitted user edits), verify intent with `git range-diff`, run focused checks for the touched area, and push with `--force-with-lease` against the pre-rebase head SHA.
   - With no PR yet, rebase a clean local branch onto the latest base and leave dirty edits untouched.
2. **Quick summary:** Summarize in plain English so the user can scan it in 15 seconds (no commit logs, no diff play-by-play, no em-dashes):
   - **What this is:** one sentence on the problem and why it still matters.
   - **Where it stands:** clickable PR and work-item links, what is built, rebase or rework status, and live CI and review state (including OpenCodeReview status via `ocr.py view` when applicable).
   - **What is left:** 1 to 3 bullets on real blockers or remaining work.
   - **Next step:** one concrete action or single decision, recommendation first.
