---
name: git-worktree
description: Opens a git worktree for a branch, so the work happens in a separate checkout and the main checkout stays free. It reuses the worktree if the branch already has one. The default location is ~/wt/<repo>/<branch>. It also removes a worktree when the user asks. Other skills use it to isolate their work, for example qrspi-implement. Use it when the user says "worktree", "work in a worktree", "use a separate checkout", "isolate this work", or "remove the worktree".
---

# Git Worktree

If the `simple-english` skill is available, follow it for everything you write for the user.

Read `~/.config/ervis-skills/settings.toml` at the start, unless you read it already in this session. If it is not there, go on without it. In this skill, `<section.key>` is a value from that file: for example, `<paths.data>` is the `data` key of `[paths]`.

A worktree is a second checkout of the same repository, on its own branch. The work in the worktree does not touch the main checkout. Thus the user can continue to work in the main checkout, and many tasks can run at the same time.

Make the worktree with `git worktree` itself. Then it is always in the location of this skill, and the same on each harness.

## Input

- **Branch.** The branch for the work. The user or the calling skill gives it. If no one gives it, make a short name from the task, for example `rate-limit`.
- **Location.** Optional. The default is `~/wt/<repo>/<branch>`. `<repo>` is the directory name of the main checkout. In `<branch>`, replace each `/` with `-`. For example, the branch `feat/rate-limit` of the repository `shop` goes to `~/wt/shop/feat-rate-limit`.
- **Base.** Optional. The commit where a new branch starts. The default is `HEAD` of the current checkout, because the earlier work looked at that code.

## Open a worktree

1. Find the main checkout. The first entry of `git worktree list --porcelain` is the main checkout. Get `<repo>` from its directory name.
2. Look for a worktree of the branch in `git worktree list --porcelain`. If one exists, use it. Go to step 5.
3. Look at the location. If it exists and is not a worktree of this repository, stop. Tell the user, and ask for a different location.
4. Make the worktree:
   - The branch exists: `git worktree add <location> <branch>`
   - The branch does not exist: `git worktree add -b <branch> <location> <base>`

   If git refuses, stop, and show the error to the user. A common cause: a different worktree has the branch checked out.
5. Make the worktree the working directory for all the work that follows. Use absolute paths.
6. Prepare the worktree. It has only the tracked files. Dependencies, build output, and local config files such as `.env` are missing. Run the setup commands of the project. Find them in `AGENTS.md`, `CLAUDE.md`, the `README`, the `Makefile`, `package.json`, or the equivalent files. If a check later fails because a local file is missing, copy that file from the main checkout. Tell the user each file that you copied.
7. Tell the user the path, the branch, and the base.

Done when the working directory is the worktree and the setup commands pass.

## Remove a worktree

Remove a worktree only when the user asks.

1. Run `git worktree remove <location>`. Git refuses when the worktree has changes that are not committed. Then show the changes to the user, and ask what to do. Use `--force` only when the user tells you to.
2. Keep the branch. Delete it only when the user asks. The branch has the commits of the work.
