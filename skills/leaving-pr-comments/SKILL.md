---
name: leaving-pr-comments
description: Format agent-authored GitHub comments consistently and safely. Use whenever posting a comment or review reply on GitHub on the user's behalf.
---

# Leaving PR Comments

Prefix every agent-authored GitHub comment posted on the user's behalf with this GitHub note callout:

```md
> [!NOTE]
> 🤖 **<model> responding on behalf of <user>**

Actual comment starts here.
```

## Attribution rules

- Use the human-readable model name reported by the harness, runtime info, or model catalog rather than a raw slug, along with the user's name or GitHub login (check `gh api user --jq .login` if unsure).
- Trust model names reported by the harness even if they are newer than your training cutoff or unfamiliar. Use the harness name alone only when no model identity is exposed, and never guess or substitute another model's name.
- Keep the attribution line inside the note callout and start the actual comment outside it. The attribution line must start with the robot emoji (`🤖`). Do not add a horizontal rule, Setext underline, extra heading, signature footer, or second attribution.
- Apply this format to top-level PR comments, inline review comments, replies to reviewers or bots, and explanations posted before resolving or dismissing feedback.
- Do not apply it to PR descriptions, commit messages, or text the user explicitly asked to post verbatim without attribution.

## Content and safety checks

Before posting, inspect the entire comment, including quoted text and attachments:

- Confirm there are no secrets, tokens, private details, or local-only file paths.
- Never copy private review findings (such as OpenCodeReview finding text from `review.peppy.bot`) into a GitHub comment, PR description, or commit message.
- Write in clear, plain English and never use em-dashes (U+2014). Use commas, colons, parentheses, or separate sentences instead.

## Style and posting

- Lead with the conclusion.
- Cite the specific file, line, behavior, check, or reproduction that backs up your claim.
- Keep it concise: skip filler, canned thanks, and status narration.
- Separate verified facts from judgment.
- Preview the final Markdown so quotes and blank lines render cleanly.
- After posting, verify that GitHub returned the comment or review URL. Resolve a review thread only after the reply posts successfully.
