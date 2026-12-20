---
name: review-loop
description: Run an iterative code review loop with a flagship model from a different provider before or after opening a PR. Trigger this when the user says "review loop" or asks for a cross-model review loop.
---

# Review Loop

Have a flagship model from a different provider review your change in a tight loop until both agents agree. Only run this skill when the user asks for it; never start cross-model review loops unprompted.

Keep fixes clean, root-cause focused, and tightly scoped. Push back on scope creep. If review edits start growing the PR meaningfully, stop immediately and check with the user.

## Choosing and launching the reviewer

Pick one flagship model from a **different provider** than your own session, unless the user names a specific provider or model:

- **In Paseo:** Call `list_profiles` first (if profiles exist, honor their notes and usage limits), then `list_providers`, `list_models`, and `inspect_provider` instead of guessing IDs. Choose a flagship model from another available provider at high or extra-high reasoning effort:
  - If you are running on Claude (`claude` or `claude-peppy`), prefer OpenAI (`codex`) or Google (`antigravity`).
  - If you are running on Codex (`codex`), prefer Anthropic (`claude` or `claude-peppy`, picking the account with available quota) or Google (`antigravity`).
  - If you are running on Antigravity (`antigravity`), prefer OpenAI (`codex`) or Anthropic (`claude` or `claude-peppy`).
- Spawn the reviewer with Paseo MCP `create_agent` in the current workspace (attached subagent, `subscribe: true` by default). Set `settings.modeId` from `inspect_provider` so the reviewer can run read-only inspection commands unattended without stalling on permission prompts, and instruct it strictly not to edit files, commit, push, comment on PRs, or start subagents. Verify `git status --short` is unchanged after each round.
- **Outside Paseo:** Use the harness's cross-provider delegation or subagent tool if available. If no other provider's model can be invoked, stop and tell the user rather than reviewing with the same model.

Run one reviewer at a time.

## Round budget

- Up to 3 rounds (up to 5 for security, authentication, permissions, data loss, concurrency, or when the user asks).
- Stop early if a round returns only `nit` items, or if your edits since the last round touched only docs, comments, or formatting.

## 1. Scope and pre-checks

1. Check `git status --short` and keep unrelated edits out of scope (stop and ask if they overlap).
2. Resolve the repository's actual default branch (`refs/remotes/origin/HEAD` or `gh repo view --json defaultBranchRef --jq .defaultBranchRef.name`, since repos like `peppy` use `dev`), run `git fetch origin`, and compute the base commit (`git merge-base HEAD origin/<base-branch>`, or `HEAD` for uncommitted work only). For multi-repo or submodule changes, list each touched repository and its base commit.
3. Run the relevant build, lint, and test checks before sending the diff for review.

## 2. Review brief (round 1)

Send this brief:

```text
Review only. Do not edit files, commit, push, comment on PRs, or spawn subagents.
Repo: <absolute path>
Base: <sha> (inspect with `git diff <base> [-- <paths>]`, plus untracked files from `git status --short`)
Rules: read the repo's AGENTS.md (and any nested AGENTS.md for touched directories) from the default branch before judging the diff.
Intent: <1-2 sentences>
Out of scope: <scope>
Checks run: <results; note anything unverified or pre-failing>

Read surrounding code and callers, not just the diff.
Find real bugs, root-cause gaps, broken callers, rule violations (AGENTS.md), legacy compatibility leftovers, or mismatches with intent.
Skip pure style unless it hides a bug or violates an explicit repository rule.
Prefer simple, direct fixes over workarounds or unnecessary abstractions.
Check tests: changed behavior and bug fixes need deterministic, high-signal tests covering the root cause. Flag missing coverage for realistic regressions, and flag redundant, flaky, or mock-only tests.

Severity:
- blocker: intent is broken, real bug, security/data-loss flaw, missing test coverage for changed behavior, or AGENTS.md rule violation
- should: real defect or maintainability issue callers or maintainers will hit
- nit: minor improvement or optional suggestion

Reply format (plain English, no em-dashes):
VERDICT: APPROVE or CHANGES
S1 [blocker|should|nit] <file>:<line> <issue>. Fix: <suggestion>
```

## 3. Handle findings

Verify every finding and its severity against the actual code yourself.

- **Agree:** Fix the root cause cleanly without adding patchy workarounds or legacy fallbacks, add or update deterministic tests as needed, and prove the fix works.
- **Disagree:** Prepare a concise reply backed by concrete evidence (`file:line`, command output, or test result).
- **Nit or out of scope:** Decline in one line and note unrelated issues as parked findings rather than expanding scope.

Re-run checks and inspect `git diff --shortstat <base>`. If review edits start expanding the PR's scope meaningfully, stop and check with the user before continuing.

## 4. Follow-up rounds

Run another round only if a `blocker` or `should` remains open, or if behavior code changed after the last review.

In Paseo, send the follow-up to the existing reviewer agent using `send_agent_prompt` (verify `subscribed: true`, or call `subscribe_agent`), or create a fresh agent if the previous one closed. Include the original intent, what you fixed or disputed (with evidence), and the diff since the last round. Ask the reviewer to inspect only open findings and newly changed lines, marking each previous ID as `resolved` or `still open: <reason>`, so the review converges.

## 5. Finish and clean up

- Archive the temporary reviewer subagent in Paseo (`archive_agent`) once the loop ends, unless the user asked to keep it active.
- **Approved:** No open `blocker` or `should` items remain on the current diff.
- **Stuck or out of rounds:** Summarize both sides in 2 to 3 lines each and let the user decide. Reaching the round limit is not approval.
- Do not push during the loop. Push after approval only if asked (or if running inside a workflow that pushes). When updating a PR description, add this line directly above the model attribution line:

  `Reviewed with review-loop: <N> rounds with <model display name>. Verdict: approved.`

- Report: rounds run, model used, diff size before and after, what changed, declined or parked findings, and whether you pushed.
