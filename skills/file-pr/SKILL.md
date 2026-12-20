---
name: file-pr
description: File or update a concise, problem-first pull request. Use when the user asks to file, open, or create a PR.
---

# File PR

## Pre-flight checks

1. Check whether a PR already exists for this branch (`gh pr view` or `gh pr list --head <branch>`). If implementing an issue or Plane work item, also search open PRs (`gh pr list --state open --search "<ID>"`) so you do not open a duplicate.
2. Resolve the repository's actual default branch (`git symbolic-ref refs/remotes/origin/HEAD` or `gh repo view --json defaultBranchRef --jq .defaultBranchRef.name`), because some repositories use `dev` or another base branch rather than `main`.
3. Read the repository's `AGENTS.md` (and any nested `AGENTS.md` for touched directories) to follow project-specific PR title, branch, and testing rules.
4. Review the full local diff against `origin/<default-branch>` to confirm every change belongs to the task and no unrelated edits or debug artifacts slipped in.
5. In a superproject with submodules, open PRs in each changed submodule using the aligned feature branch name against each submodule's own default branch. Do not open a superproject PR whose only change is bumping submodule gitlinks unless explicitly asked.

## Title

PR titles often become squash-merge commit messages, so follow the repository's title conventions (check `AGENTS.md` and recently merged PRs). Write a concise, plain-English title that explains why the change matters:

BAD

> ❌ perf(server): negotiate permessage-deflate on the websocket

GOOD

> ✅ perf(server): cut websocket frame size by 70%+ with gzipping

When the work implements one or more Plane work items, include each ID in brackets in the form the repository requires (for example `[FRAMEWORK-123] Subject`, or `feat(scope): subject [PLATFORM-123]` when the repository uses conventional prefixes). Plane's GitHub integration links the PR automatically from bracketed IDs in the title, so never paste the PR URL into a Plane comment or description.

## Description

Open with a plain-English explanation of the problem based on the user's request or work item, then briefly explain the solution. Do not lead with a file-by-file inventory:

BAD

> ❌ Removed implicit workspace carry-over from every "new thread" entry point (cmd+n / cmd+shift+o, sidebar v1/v2 buttons, command palette). New threads inherit only the project from context; branch, worktree, and env mode always come from the configured defaults. Deleted buildContextualThreadOptions, startNewThreadInProjectFromContext, and the v1 sidebar's seed-context machinery.

GOOD

> ✅ The "new worktree" default was ignored when starting new threads from existing worktrees. Now configured defaults always apply.

Include a brief **Verification** section stating how you proved the change (reproduction before and after, test suites and linters run, scenario runs, or screenshots when helpful). State which tests were added or updated, and clearly disclose anything left unverified. Never claim a check passed without running it.

If you spotted unrelated issues outside the task scope, list them briefly under **Parked findings** rather than folding unrelated fixes into the PR.

End the description with the model and harness that produced the change, for example `Created with <model> in <harness>.` Include subagent models that wrote part of the change. Use the human-readable model name reported by the harness, runtime info, or model catalog rather than a raw slug, and trust harness-reported names even if unfamiliar. Use the harness name alone only when no model identity is exposed, and never substitute another model's name. Never add LLM `Co-Authored-By` trailers to git commits.

## Safety and style check

Before submitting, check the title, description, quotes, and attachments:

- Remove any secrets, tokens, private details, or local-only file paths.
- Never copy private review findings (such as OpenCodeReview findings from `review.peppy.bot`) into the PR title, description, or commit messages.
- Write in clear, plain English and never use em-dashes (U+2014).

## Submitting

Open a real PR rather than a draft (unless the user asked for a draft or WIP) so CI and automated reviews run. Target the repository's default branch explicitly (`--base <default-branch>`).

If `gh pr create` fails due to GitHub GraphQL rate limits, create the PR through REST:

```bash
gh api repos/<owner>/<repo>/pulls -f title="..." -f head="<branch>" -f base="<default-branch>" -F body=@<body-file>
```

If the user also asked to monitor or babysit the PR, continue with `babysit-pr`. Do not post an extra follow-up PR comment unless it serves the user's request; whenever a comment is needed, use `leaving-pr-comments`.
