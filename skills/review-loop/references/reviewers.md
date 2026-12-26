# Running reviewers from other providers

`review-loop` and `council` both launch, brief, and close their reviewers this way.

## Choosing models

- A provider is the company behind the model: Anthropic (`claude`, `claude-peppy`), OpenAI (`codex`), or Google (`antigravity`). Two accounts of one company are the same provider, so pick the one with available quota.
- Use one flagship model per provider at high or extra-high reasoning effort, unless the user names a provider or model.

## Launching, following up, and closing

- **In Paseo:**
  - **Choose:** Call `list_profiles` first (if profiles exist, honor their notes and usage limits), then `list_providers`, `list_models`, and `inspect_provider` instead of guessing IDs.
  - **Launch:** Use `create_agent` in the current workspace (attached subagent, `subscribe: true` by default). Set `settings.modeId` from `inspect_provider` so the reviewer can run read-only commands unattended without stalling on permission prompts. Paseo notifies you as each reviewer settles.
  - **Follow up:** Use `send_agent_prompt` to the same agent (verify `subscribed: true`, or call `subscribe_agent`), or create a fresh agent if the previous one closed.
  - **Close:** Call `archive_agent` once the reviews end, unless the user asked to keep the reviewer active.
- **Outside Paseo:** Use the harness's cross-provider delegation or subagent tool. If it cannot run the providers the skill needs, stop and tell the user rather than substituting a model from a provider the skill rules out or already uses.

After each round, verify that no reviewer changed `git status --short`.

## Review brief (round 1)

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

## Follow-up brief (later rounds)

Include the original intent, what you fixed or disputed (with evidence), and the diff since the last round. Ask the reviewer to inspect only open findings and newly changed lines, marking each previous ID as `resolved` or `still open: <reason>`, so the review converges.
