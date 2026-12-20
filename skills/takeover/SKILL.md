---
name: takeover
description: Take over and finish someone else's PR, branch, or Paseo agent thread while preserving contributor credit. Use when the user asks to take over a PR, branch, or thread, or requests a takeover.
---

# Takeover

Take responsibility for finishing the original goal while preserving the original human contributors' credit. Do not defend an implementation just because another agent or contributor already built it.

## Understand what you are inheriting

- Read the source PR, branch, or thread, including review findings (and OpenCodeReview findings via `ocr.py` when present) and the user's later corrections.
- In Paseo, you can inspect another agent's history with `list_agents` and `get_agent_activity` (avoid reading archived agents unnecessarily unless the user points to one).
- Resolve the handoff to the actual code and current head, and account for uncommitted edits or multi-repo submodule branches. Treat the handoff summary as context, not proof.

## Branching and contributor credit

- For a replacement PR, import the original commits onto a new branch off the repository's actual default branch (never assume `main`, since repositories like `peppy` use `dev`) and add your fixes as separate commits. Honor an explicitly requested in-place or stacked continuation instead. Do not overwrite unrelated work or change the original PR without authorization.
- Preserve Git authorship and existing human `Co-Authored-By` trailers. Credit the original human contributors in the PR description and link the original PR when there is one.
- If the work will be squashed, preserve human author and co-author credit in the merge commit too using verified identities rather than guessed emails.
- Never add LLM `Co-Authored-By` trailers to git commits, and never treat model attribution as a substitute for contributor credit.

## Modernize, rework, and verify

- Use `modernize` to update the continuation against its intended base branch and current architecture. Rework what is necessary to finish the same goal (fixing root causes and removing legacy compatibility shims), not unrelated features. Simplify the implementation without dropping intended behavior or surfaces. Recheck the source PR too in case it improved while you worked.
- Independently verify the original failure and realistic workflows, following the repository's `AGENTS.md` and permissions. Green mocked tests do not prove the real behavior works; ensure deterministic tests cover the actual behavior and root cause, and state clearly what remains unverified.

## Finish and report

- When the requested finish includes a PR, use `file-pr` to file or update it, then `babysit-pr` rather than stopping at creation. Use `leaving-pr-comments` for replies. Merge or close the original PR only when authorized.
- Report what you inherited, what you changed, how you verified it, how contributor credit was preserved, and any remaining decision.
