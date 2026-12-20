---
name: council
description: Get parallel code or design reviews from flagship models across three providers and loop until they agree. Trigger this if the user says "council".
---

# Council

## Before starting

Address outstanding PR comments, open review findings, and known issues first, and run the relevant checks (skip fixing code that is about to be replaced). Only start a council when the user asks for it.

## Selecting and launching delegates

Run three review-only delegates in parallel, using one flagship model from each of three different providers at high or extra-high reasoning effort (unless the user names specific models):

- **In Paseo:** Call `list_profiles` first (if profiles exist, honor their notes and usage limits), then `list_providers`, `list_models`, and `inspect_provider` instead of guessing slugs. Pick one flagship model from each available provider (for example Anthropic `claude` or `claude-peppy`, OpenAI `codex`, and Google `antigravity`; if one Claude account is near its usage limit, pick the other).
- Launch all three delegates in parallel with Paseo MCP `create_agent` in the current workspace (attached subagents, `subscribe: true` by default). Configure `settings.modeId` from `inspect_provider` so delegates run unattended without stalling on read-only command prompts.
- Instruct every delegate strictly: review only; do not edit files, commit, push, comment on PRs, or spawn subagents; read the repository's `AGENTS.md` (and nested `AGENTS.md` files for touched directories) from the default branch before judging the diff; write in plain English without em-dashes.
- **Outside Paseo:** Use the harness's cross-provider delegation tool if available, or tell the user if three distinct providers cannot be run.

## Scoring and review criteria

For code reviews or `council N`, ask each delegate for a score out of 10 plus concrete, file-and-line findings (`blocker`, `should`, `nit`).

Ask delegates to verify:

- The change fixes root causes cleanly, obeys repository `AGENTS.md` rules, and leaves no legacy compatibility shims behind.
- Changed behavior and bug fixes have deterministic, high-signal test coverage.
- Redundant, flaky, or low-value tests are flagged, without penalizing narrow docs or UI-only polish that is directly verified when unit tests do not apply.

## Running rounds

- Paseo notifies you as each delegate settles. Verify each delegate's findings against the code as results arrive, but do not edit files until all blocking delegates finish the round. Do not wait for a delegate the user marked non-blocking.
- Confirm `git status --short` was not modified by any delegate.
- Fix real bugs and root-cause gaps, re-run checks, and send follow-up rounds (via `send_agent_prompt` to each delegate with the fixes, evidence-backed rebuttals, and delta since the previous round, asking them to inspect only open findings and newly changed lines) until every blocking delegate reaches `N/10` or approves.
- Fight scope creep: never add unnecessary abstractions or low-value tests just to chase scores. If review edits start expanding the PR's scope meaningfully, stop and check with the user.
- Once the council finishes, archive the temporary delegate subagents in Paseo (`archive_agent`) unless the user asked to keep them active.

## Reporting

Report all findings, changes made, declined items, and scores in the chat. If a PR is open, edit the PR description (do not post a comment) to place this table directly before the final model attribution line, using human-readable model names from the harness or catalog:

```markdown
## Council review

Rounds: 2

| Delegate | Round 1 | Round 2 |
| --- | --- | --- |
| Claude Fable 5.2 | 7/10 | 9/10 |
| GPT-6.3-Astra | 8/10 | 10/10 |
| Gemini Neon | 7/10 | 9/10 |
```

Write `no score` if a delegate omits one; never invent a score. Never copy private review findings (such as OpenCodeReview finding text from `review.peppy.bot`) into the PR description.
