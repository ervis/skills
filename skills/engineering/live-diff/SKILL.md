---
name: live-diff
description: Opens a diff that stays open next to an agent while it works, and shows what the agent changes in a git working tree - the uncommitted work, everything since the start of the branch, or two branches or commits. The changed files are grouped by folder, like in a pull request. The user comments on lines, and this skill reads the comments back for the agent. It only reads the repository. It takes a folder or a firstmate task id. Use it when the user says "live diff", "show me the live diff of task X", "watch what the agent changes", "keep a diff open", "let me review while you work", "show me what changed on this branch", "compare these two branches", "review the worktree of task X", or "read my review comments", "I left comments in the diff".
---

# Live Diff

If the `simple-english` skill is available, follow it for everything you write for the user.

The user wants to see what an agent changes while it works, and to give feedback on it. This skill opens a review window for a working tree, tells the user when new changes wait, and hands the comments of the user to the agent.

This skill is a recipe: the bundled script `scripts/live-diff.py` does the work, with `tuicr` as the viewer. [references/viewers.md](references/viewers.md) compares the other viewers, and records what a reload keeps. Read it when the user asks for another viewer, or when `tuicr` is not installed.

- **Input:** a folder (default: the current one) or a firstmate task id, and what to compare.
- **Output:** a window with the diff, or the command that opens it. Later, the review comments as text.
- **Side effects:** none in the watched repository. The script never writes there and takes no git lock, so it cannot disturb an agent that works in it. It keeps a temporary folder while the window is open. `tuicr` keeps the comments in its own data folder.

## Open the window

Run the script from the folder of this skill:

```bash
python3 scripts/live-diff.py <folder or task id> --open
```

Pick what to compare from what the user asks:

| The user wants | Flag |
|---|---|
| Only what changes now: uncommitted work and new files, against `HEAD` | none |
| All the work of the branch, committed or not, since it left the default branch | `--branch` |
| Two branches or commits, as they are | `--refs A..B` |
| What `B` did since it left `A`, like a pull request | `--refs A...B` |

`--branch` finds the start of the branch by itself. If it cannot, or the branch started from another branch, add `--base <branch>`.

An agent that commits while it works empties the default view with each commit. For such an agent, for example a firstmate worker, use `--branch`, unless the user asks for the uncommitted work only.

`--open` opens a new tab in herdr or tmux, or a pane in zellij, and does not take the focus in herdr and tmux. With no multiplexer, or if the tab does not open, the script prints a command. Give that command to the user, to run in a new terminal. Do not run the script without `--open` yourself: it is a full-screen program for a person.

Then tell the user, in two or three lines: where the window is, what it compares, and that `:e` loads new changes.

## Firstmate

"Show me the live diff of task X" is one command:

```bash
python3 scripts/live-diff.py X --open --branch
```

The script reads the worktree of the task from `$FM_HOME/state/X.meta`. `FM_HOME` is `~/c/firstmate` if it is not set.

## What the user does in the window

- **`:e` loads the newest changes.** The script does not reload by itself, because a reload can move the text that the user reads. In a tab of herdr or tmux, the title shows how many files wait, for example `diff X ●3`, one or two seconds after a change.
- **`{` and `}`** go to the previous and next file. **`?`** shows all the keys.
- **`c`** writes a comment on the line. `v` selects more lines first. `:clip` copies all the comments. `:clearc` removes them, when the agent did what they ask.
- **`q`** closes the window. The comments stay.

## Hand the comments to the agent

When the user says that the comments are ready, read them:

```bash
python3 scripts/live-diff.py <folder or task id> --comments
```

Add `--refs A..B` if the window compared two refs. The script prints each comment with its file, its line and its type.

- **You are the agent that made the change:** do what each comment asks. The line number is from when the user wrote the comment, so find the place by the code, not only by the number. Then say what you did for each one.
- **You are firstmate, and a worker made the change:** send the comments to that worker as one instruction, word for word.
- **The agent is in another session:** the user types `:clip` in the window, and pastes the text in the chat of that agent.

Nothing goes to an agent by itself. The user decides when the review is ready.

If there are no comments, check that the user wrote them on the current branch of that folder: the script shows only those.
