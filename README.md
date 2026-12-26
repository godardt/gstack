# gstack

The agent skills I use every day across Claude Code, Codex, and Antigravity. They integrate with [Paseo](https://paseo.sh) MCP tools when available and fall back to native tools and CLI helpers outside Paseo.

## Skills

| Skill | Say | What it does |
| --- | --- | --- |
| `full-send` | "full send" | Takes a standalone change to a merged PR unattended: implements, verifies, files, babysits, and merges once the gate passes. |
| `full-stop` | "full stop" | Same end-to-end flow as `full-send`, but stops when the PR is ready for you to merge and never merges it. |
| `plane-implement` | `/plane-implement <item>` | Implements a Plane work item, moving it through Todo, In Progress, In Review, and Done as the work advances, then deletes the disk artifacts its session created. |
| `council` | "council" | Runs parallel review-only delegates from three different providers in Paseo and loops until they agree. |
| `review-loop` | "review loop" | Reviews a change in a loop with a flagship model from a different Paseo provider until both agents agree. |
| `file-pr` | "file a PR" | Files a concise, problem-first PR with repo conventions, verification details, Plane ID handling, and model attribution. |
| `takeover` | "take over" | Takes over and finishes someone else's PR, branch, or Paseo agent thread while preserving human contributor credit. |
| `babysit-pr` | "babysit" | Monitors a PR through CI, OpenCodeReview, and human or bot reviews, fixing real findings until ready. |
| `modernize` | "modernize" | Rebases an aging PR onto its current base branch and evaluates whether it still belongs. |
| `catch-up` | "catch up" | Gets you back into flow on an older workspace: drops and cleans up obsolete work, or modernizes active work and summarizes where it stands. |
| `leaving-pr-comments` | (automatic) | Formats agent-authored GitHub comments with consistent attribution and safety checks. |

Some skills call others. Install the ones they depend on too:

- `council` uses `review-loop` (for its shared reviewer instructions) and `leaving-pr-comments`.
- `full-send` uses `file-pr`, `babysit-pr`, and `leaving-pr-comments`.
- `full-stop` uses `file-pr`, `babysit-pr`, and `leaving-pr-comments`.
- `plane-implement` uses `file-pr`, `babysit-pr`, and `leaving-pr-comments`.
- `takeover` uses `modernize`, `file-pr`, `babysit-pr`, and `leaving-pr-comments`.
- `catch-up` uses `babysit-pr`, `review-loop`, and `leaving-pr-comments`.
- `file-pr`, `babysit-pr`, and `modernize` use `leaving-pr-comments`.

## Install

```bash
git clone https://github.com/godardt/gstack
cp -R gstack/skills/* ~/.claude/skills/          # Claude Code
cp -R gstack/skills/* ~/.codex/skills/           # Codex
cp -R gstack/skills/* ~/.gemini/config/skills/   # Antigravity
```

Every harness reads the same `SKILL.md`. To start a skill by name, type `/<skill>` in Claude Code and Antigravity or `$<skill>` in Codex.

## Requirements

- An authenticated [GitHub CLI](https://cli.github.com) (`gh`).
- `python3` (3.9+) for `babysit-pr`'s fallback `pr-wait` script outside Paseo.
- Paseo MCP enabled (`daemon.mcp.injectIntoAgents: true`) for cross-provider delegation (`create_agent`, `send_agent_prompt`, `archive_agent`), PR watching (`subscribe_change_request`, `unsubscribe_change_request`), and workspace or agent inspection (`inspect_workspace`, `list_agents`, `get_agent_activity`). Outside Paseo, `babysit-pr` falls back to `scripts/pr-wait`, and cross-model skills require a harness that can invoke another provider's models.
- A [Plane](https://plane.so) MCP server that can read work items and change their state, for `plane-implement`.

## One source for every harness

Each instruction is written once and works in every harness:

- `SKILL.md` is the only description of a skill. It uses only the `name` and `description` frontmatter fields, with no per-harness copies or metadata files such as Codex's optional `agents/openai.yaml`.
- Steps that depend on the harness live in one place, and other skills refer to them: PR watching in `babysit-pr`, running reviewers from other providers in `review-loop/references/reviewers.md`, and model naming in `leaving-pr-comments`.
- Everything else describes the action ("ask the user with the harness's question tool") instead of naming one harness's tool.

The test suite enforces this.

## Customization and testing

Project-specific conventions (default branches, PR title rules, OpenCodeReview, testing requirements, multi-repo merge sets) belong in each repository's `AGENTS.md`, which these skills defer to. Personal defaults, such as preferred council models, can be placed in user-level instructions.

Run the local test suite with:

```bash
python3 -m unittest discover -s tests -v
```

## License

[MIT](LICENSE)
