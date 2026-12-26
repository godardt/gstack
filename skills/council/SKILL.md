---
name: council
description: Get parallel code or design reviews from flagship models across three providers and loop until they agree. Trigger this if the user says "council".
---

# Council

## Before starting

Address outstanding PR comments, open review findings, and known issues first, and run the relevant checks (skip fixing code that is about to be replaced). Only start a council when the user asks for it.

## Delegates

Run three review-only delegates in parallel, one from each of **three different providers**. Read `references/reviewers.md` in the `review-loop` skill's directory (`../review-loop/references/reviewers.md` from this one) for how to choose, launch, brief, follow up with, and close them. Use only that file: the rest of `review-loop`, including its round budget, does not apply here.

Add to each delegate's brief:

- For code reviews or `council N`, give a score out of 10 along with the findings.
- Do not penalize narrow docs or UI-only polish that is directly verified when unit tests do not apply.

For a design review, replace the diff and test instructions with the design to judge.

## Running rounds

- Verify each delegate's findings against the code as results arrive, but do not edit files until all blocking delegates finish the round. Do not wait for a delegate the user marked non-blocking.
- Fix real bugs and root-cause gaps, re-run checks, and send follow-up rounds until every blocking delegate reaches `N/10` or approves.
- Fight scope creep: never add unnecessary abstractions or low-value tests just to chase scores. If review edits start expanding the PR's scope meaningfully, stop and check with the user.
- Close the delegates once the council finishes.

## Reporting

Report all findings, changes made, declined items, and scores in the chat. If a PR is open, edit the PR description (do not post a comment) to place this table directly before the final model attribution line, naming models as `leaving-pr-comments` describes:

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
