---
name: git-worktree
description: Gets a git worktree for a branch from the treehouse pool, so the work happens in a separate checkout and the main checkout stays free. It finds and reuses the worktree if the branch already has one, also from an earlier session. It gives the worktree back to the pool when the user asks. Other skills use it to isolate their work, for example qrspi-implement. Use it when the user says "worktree", "work in a worktree", "use a separate checkout", "isolate this work", "continue on branch X", "return the worktree", or "remove the worktree".
---

# Git Worktree

If the `simple-english` skill is available, follow it for everything you write for the user.

A worktree is a second checkout of the same repository, on its own branch. The work in the worktree does not touch the main checkout. Thus the user can continue to work in the main checkout, and many tasks can run at the same time.

Get the worktree from [treehouse](https://github.com/kunchenguid/treehouse). Treehouse keeps a pool of worktrees, called slots, for each repository. A slot is not tied to a branch: each task puts its branch in a slot, and when the task gives the slot back, treehouse resets it for the next task. The slot keeps its installed dependencies and build output, so the next task starts fast. A **lease** marks a slot as taken until it is returned, so no other agent gets it.

One agent works on one branch at a time. Git enforces this: a branch can be checked out in only one worktree. Thus the branch identifies the worktree, and you do not need to remember a path or a lease ID. Treehouse records each lease on disk, so any session that knows the branch can find the worktree again.

## Requirements

Treehouse version 3 or later. Run `treehouse --version`. If the command is not found, tell the user to install treehouse from https://github.com/kunchenguid/treehouse#install, and stop. If the version is earlier than 3, tell the user to run `treehouse update`, and stop. Do not install or update it yourself: it is a tool of the user.

## Input

- **Branch.** The branch for the work. The user or the calling skill gives it. If no one gives it, make a short name from the task, for example `rate-limit`.
- **Base.** Optional. The branch where a new branch starts. The default is the default branch of the repository, which treehouse finds.

`<repo>` is the directory name of the main checkout: the first entry of `git worktree list --porcelain`. `<holder>` is `<repo>_<branch>`, for example `shop_rate-limit`. Treehouse shows the holder in `treehouse status`, so the user sees which task has each slot. Any session can make the same holder again from the branch.

## Open a worktree

Run all commands from the main checkout or from a worktree of the same repository.

1. Find the worktree of the branch, if one exists:
   - `treehouse status --json` lists the slots of the pool. A slot with `"lease_holder": "<holder>"` or `"branch": "<branch>"` is the worktree. If its `lease_id` is empty, lease it: `treehouse lease <name> --lease-holder <holder>`, where `<name>` is the `name` of the slot.
   - Otherwise, look in `git worktree list --porcelain` for a worktree with the branch. It was made outside treehouse. Use it as it is.

   If you found a worktree, go to step 3.
2. Get a slot from the pool, with a lease:
   - The branch does not exist: `treehouse get --lease --json --lease-holder <holder> --branch <branch>`. Add `--base <base>` if a base is given.
   - The branch exists: `treehouse get --lease --json --lease-holder <holder>`. Then run `git -C <path> switch <branch>`.

   `<path>` is the `path` in the JSON output. If treehouse or git refuses, stop, and show the error to the user. If `git switch` refuses, return the slot (see below), so that it does not stay leased with no work in it.
3. Make the worktree the working directory for all the work that follows. Use absolute paths.
4. Prepare the worktree. A new slot has only the tracked files, and the gitignored files that the `.worktreeinclude` file of the repository selects. A reused slot also keeps its dependencies and build output. Run the setup commands of the project. Find them in `AGENTS.md`, `CLAUDE.md`, the `README`, the `Makefile`, `package.json`, or the equivalent files. If a check later fails because a local file is missing, copy that file from the main checkout. Tell the user each file that you copied.
5. Tell the user the path, the branch, and the base.

Done when the working directory is the worktree, its slot has a lease (or it is a worktree from outside treehouse), and the setup commands pass.

## Return a worktree

Return a worktree to the pool only when the user asks. The return resets the slot. The branch and its commits stay in the repository.

1. Find the worktree as in step 1 above.
2. Run `treehouse return <path> --if-lease-holder <holder> </dev/null`. `--if-lease-holder` makes sure that you return only your own lease. The input from `/dev/null` matters: treehouse asks before it discards uncommitted changes, and with no input it refuses (exit code 3) and changes nothing. Without it, the command can wait for an answer that never comes.
3. If it refuses, show the user the message and the uncommitted changes, and ask what to do. Use `--force` only when the user tells you to.
4. Keep the branch. Delete it only when the user asks.

A worktree from outside treehouse has no slot. Remove it with `git worktree remove <path>`, which refuses when the worktree has uncommitted changes.

To remove a slot from the pool completely, and not only return it, tell the user to run `treehouse destroy <path>`. It is a dry run until the user adds `--yes`.
