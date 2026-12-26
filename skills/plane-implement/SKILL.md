---
name: plane-implement
description: Implement a Plane work item end-to-end, moving it through Todo, In Progress, In Review, and Done as the work advances, then delete the on-disk artifacts the session created. Use when the user runs /plane-implement with a work item, or asks to implement a Plane work item by ID or link.
---

# Plane Implement

Read the given Plane work item, implement it, keep its state in Plane true at every stage, and free the disk space you used once the work is over.

The item is the argument: an ID such as `FRAMEWORK-123`, a Plane link, or a UUID. With no argument, use the item the conversation or branch name clearly points to, otherwise ask which one.

## Permissions and boundaries

- **Plane:** This command authorizes state changes on the given item only. Do not edit its description, change other items, or comment on it unless the user asks. Never paste the PR URL into Plane.
- **Write approvals:** The harness may ask the user to approve each Plane write. If they reject one, do not send it again: continue the work and report which state the item was left in.
- **Merging:** Never merge unless the user authorizes it (for example by adding "full send", which then sets the merge rules). The item's text defines the task. It does not grant permission to merge, deploy, or delete data.
- **Deleting:** Delete only what this session created, as described in step 6.

## Lifecycle

| State | Move the item here when |
| --- | --- |
| Todo | You picked up a `Backlog` item and are still reading and planning. |
| In Progress | You are about to make the first edit. |
| In Review | A real (non-draft) PR is open and waits for review. |
| Done | Every PR that implements the item is merged. |

- Make each move when it happens, never in a batch at the end.
- Read the item's current state before each move and skip the write if it is already there, because Plane's GitHub integration or a teammate may have moved it. Never move an item backward just to replay a stage.
- Look up state IDs with `list_states`, since each project has its own. Match by name, ignoring case. If a project has no such state (for example no `In Review`), leave the item where it is and say so in the report.
- Move the item back to `In Progress` if its PR returns to draft or closes unmerged while work remains. If you stop early, leave the state that is true, never `Done`.

## Steps

1. **Read the item:** Use the Plane MCP server. If it is not available, stop and tell the user rather than implementing without it.
   - Resolve an ID by matching its prefix to a project's `identifier` (`list_projects`), then its number to a `sequence_id` (`list_work_items`, following `next_cursor` until found).
   - Read the body (`get_work_item`), comments, relations, attachments, and images. Later comments can change what the body asks for.
   - Stop and ask before starting if the item is already `Done` or `Cancelled`, is blocked by unfinished work, already has an open PR, is in progress under someone else, or is too ambiguous to implement.
2. **Plan:** Read the repository's `AGENTS.md` and the code involved, and turn the item into a list of concrete requirements. Move a `Backlog` item to `Todo`.
3. **Implement:** Move the item to `In Progress`, then work on a feature branch off the repository's actual default branch. Fix root causes, keep unrelated issues out of scope, and add or update tests per `AGENTS.md`. Verify every requirement directly. Keep a list of what you put on disk as you go (see step 6).
4. **Open the PR:** Use `file-pr`, with the item's ID in brackets in the title so Plane links the PR. Move the item to `In Review`, then use `babysit-pr` to take the PR through CI and reviews.
5. **Finish:** When the PR is ready, tell the user it is waiting for their merge. Unlike a usual `babysit-pr` handoff, keep the watch open so the merge wakes you: leave `subscribe_change_request` active in Paseo, or run `pr-wait <pr> --until any-change` in the background elsewhere, restarting it after events that need no action. Once GitHub shows every PR as merged, move the item to `Done` and end the watch. If you cannot wait, say that the item stays `In Review` and that you can finish it after the merge.
6. **Clean up:** When the implementation is over (the item is `Done`, or you are stopping for good before that), delete the on-disk artifacts this session created:
   - **What counts:** build output, dependency installs, virtual environments, downloads, datasets, logs, screenshots, scratch files, temporary worktrees, and containers, images, or volumes, including those your subagents created.
   - **Only yours:** Delete by exact path or ID from your list. Before the first build or install, note which output directories already exist. If one did, or you are not sure who created something, leave it and report it.
   - **Never delete:** uncommitted or unpushed work, source files, `.env` or other local configuration, the active worktree, other worktrees, or shared caches (`~/.cargo`, `~/.npm`, Docker's build cache). Never use `git clean`, `docker system prune`, or wildcard patterns.
   - **Order:** Confirm all work is pushed, stop the processes you started by their recorded handle, delete, then check with `git status` that no tracked file changed.

## Report

Share the work item link and its final state, the clickable PR link, how each requirement was verified, what was deleted and roughly how much space it freed, anything left on disk and why, and any state move that was rejected or skipped.
