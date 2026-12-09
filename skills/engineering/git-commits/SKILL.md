---
name: git-commits
description: How to use git branches and commits for your own benefit, from the first edit to clean, checked commits on a branch. Makes a savepoint commit after each step that passes its checks, keeps each commit atomic, checks the staged diff for secrets and runs the project's checks before each commit, and writes commit messages that say why. Never commits or pushes to main or master. Also covers branches, worktrees, stash, push, rebase, merge, conflicts, bisect, blame, generated files, and .gitignore. Use it whenever git is used or a code change starts, even when the user does not say "git" - for example "commit", "commit this", "save my work", "make a branch", "split this into commits", "write a commit message", "push", "undo that change", "go back to the last working version", or "find which commit broke it".
---

# Git Commits

If the `simple-english` skill is available, follow it for everything you write for the user.

Use branches and commits for your own benefit, as a safety net during the work, and not only as a record at the end. A commit is a **savepoint**: a known-good state that you can go back to. A branch is a sandbox, where a failed attempt costs nothing. The history is documentation for the reviewer and for the next agent. Agents write code fast, so this discipline keeps each change small, easy to review, and easy to undo.

## When to use

Use this skill for the whole session, from the first edit. Savepoints are a habit, not a single action. If you load the skill only when the user says "commit", the steps before that have no savepoints.

You can also start at any section. The [Rules for the whole session](#rules-for-the-whole-session) apply from any start. If the user only says "commit this", go to [Make a commit](#make-a-commit). If the user asks which commit broke something, go to [Git for debugging](#git-for-debugging).

This skill ends at clean, checked commits on a branch. To open a pull request, use the pull request skill if it is available.

## Rules for the whole session

- **`main`, `master`, and the default branch are protected.** Make every commit and every push on a work branch. If the current branch is a protected branch, make a branch first (see [Branches](#branches)). To find the default branch, run `git symbolic-ref --short refs/remotes/origin/HEAD`. It prints `origin/<default branch>`.
- **Savepoints need no approval.** On a work branch, commit after each step that passes its checks. The user sees all the commits in the summary at the end.
- **The user's changes stay the user's.** At the start, run `git status --short`, and keep the list of the files that are already changed. Those changes belong to the user. Keep them out of savepoints and out of the stash, unless the user agrees.
- **A push needs the user's OK.** A push is outward-facing: other people and CI see it.
- **Add files by name.** Use `git add <path>`, so that each commit has only the files you chose. A broad add such as `git add -A` or `git add .` can catch secrets, build output, or files of the user.
- **The user is the only author.** Write commit messages as if the user wrote them, with no co-author line and no agent attribution.
- **Keep the history of others.** On a shared branch, use `git push --force-with-lease` only with the user's OK. It replaces commits that other people may have.

## Branches

Keep the default branch always ready to deploy. Do the work on a short-lived branch that merges back in 1 to 3 days. A long-lived branch moves away from the default branch each day, and the merge gets harder.

- If the current branch is a work branch, do the work on it.
- If the current branch is protected, make a new branch from it, unless the user gives a different base. The uncommitted changes of the user move to the new branch, and they stay uncommitted.
- Use one branch for one change.
- Name the branch `<type>/<short-description>`, with the types of [Commit messages](#commit-messages). For example: `feat/rate-limit`, `fix/duplicate-tasks`, `chore/update-deps`.
- For work that takes longer than a few days, prefer a feature flag and small merges to a long-lived branch.
- Delete the branch only when the user asks.

## Worktrees

Use a worktree when the work must be isolated: parallel agents, a long task while the user works in the main checkout, or an experiment that you may throw away. If the `git-worktree` skill is available, use it to open and remove the worktree. It finds the location, reuses a worktree that exists, and prepares the dependencies.

## Savepoints

Work in small steps, and make a savepoint after each step that passes:

```
make one step -> run its checks -> pass?  -> commit -> next step
                                  fail?   -> go back to the savepoint -> find the cause
```

Not this: write everything, hope that it works, make one big commit.

To go back to the last savepoint, keep the failed attempt in the stash. It is then available if you need part of it later. Give only the paths that the failed step changed, so that the stash does not take the changes of the user:

```sh
git stash push --include-untracked -m "failed: <what you tried>" -- <path>...
```

If the failed step changed a file that the user also changed, stop and ask the user. The stash cannot split the two changes in one file.

`git reset --hard` deletes the work and you cannot get it back, so use it only when the user tells you to.

With savepoints, a failed step costs only that step. If a run goes in the wrong direction, the last savepoint is a known-good state.

## Atomic commits

Each commit does one logical thing, and the project works after each commit.

```
Good: each commit is complete alone
a1b2c3d feat: add task creation endpoint with validation
d4e5f6a feat: add task creation form
h7i8j9b feat: connect the form to the API and show a loading state

Bad: many things in one commit
x1y2z3c Add task feature, fix sidebar, update deps, refactor utils
```

Keep each kind of change in its own commit:

- formatting apart from behavior,
- refactoring apart from features,
- dependency updates apart from the code that uses them.

A refactor and a feature are two changes. Each is easier to review, undo, and understand alone. A small cleanup, such as one renamed variable, can stay in a feature commit.

If you find an unrelated problem during the work, do not fix it in the same commit. Write it down for the change summary, or fix it in its own commit if the user agrees.

## Change size

Keep each change small enough to review:

| Lines changed | Result |
|---|---|
| about 100 | Easy to review and easy to undo |
| about 300 | Acceptable for one logical change |
| about 1000 | Too large: split it |

To split a large change, cut it into vertical slices that each work end to end, or put the preparatory refactor first, in its own commits.

## Make a commit

Before each commit:

1. **Read the staged diff.** Run `git diff --staged`. Each file and each hunk must belong to this commit. Unstage the parts that do not belong.
2. **Look for secrets.** Run `git diff --staged -i -G'password|secret|api_key|token|private_key' --name-only`. If it lists a file, read the matches in that file. Remove each real secret before the commit, and tell the user.
3. **Run the project's checks.** Find the test, lint, and type check commands in `AGENTS.md`, `CLAUDE.md`, the `README`, the `Makefile`, `package.json`, or the equivalent files. Run the checks that apply to the change. A savepoint needs passing checks. If a check fails, fix the cause before the commit. Do not change a check only to make it pass.
4. **Commit.** Write the message as in [Commit messages](#commit-messages).

If the project has pre-commit hooks, let them run. If a hook fails, fix the cause and make the commit again. Skip a hook with `--no-verify` only when the user tells you to.

When the user asks to split work that is not committed into commits, group the files and the hunks by logical change. Use `git add -p <path>` when one file has parts of two changes. Show the plan of the commits to the user before you commit.

## Commit messages

A message says why the change exists. The diff already shows what changed.

```
<type>: <subject>

<body: why the change exists, and each decision that the diff does not explain>
```

- **Type.** One of these:
  - `feat`: a new feature
  - `fix`: a bug fix
  - `refactor`: a change that does not fix a bug and does not add a feature
  - `test`: new or changed tests
  - `docs`: documentation only
  - `chore`: tools, dependencies, config

  If the history of the repository uses a different style, such as a scope (`feat(setup): ...`), use that style.
- **Subject.** What the change does, in the imperative mood, in less than 70 characters. For example: "add email validation to the registration endpoint".
- **Body.** Optional for a small, clear change. Otherwise 2 to 5 lines: why the change exists, and the decisions that a reader cannot see in the diff.

```
Good:
feat: add email validation to the registration endpoint

Invalid email formats reached the database and broke the welcome mail.
Validation is in the route handler, as in the other auth routes.

Bad:
update auth.ts
```

## Generated files and .gitignore

- Commit a generated file only if the project expects it, for example a lock file (`package-lock.json`, `Gemfile.lock`) or a database migration.
- Keep build output (`dist/`, `build/`), dependencies (`node_modules/`), environment files (`.env`, `.env.local`), keys (`*.pem`), and personal editor config out of the commits.
- Do not edit a file that says it is generated, such as a generated `CHANGELOG.md`. Change its source, or run its generator.
- If the project has no `.gitignore`, or the `.gitignore` does not cover the files above, tell the user and suggest the missing lines.

## Rebase, merge, and conflicts

- To bring the branch up to date, use the method of the project. If the project has no rule, rebase a branch that only you use, and merge into a shared branch.
- If a rebase or a merge stops on a conflict, use the `resolving-merge-conflicts` skill if it is available. If not, resolve each file, run the checks, and continue. If you cannot tell which side is correct, stop and ask the user.

## Git for debugging

To find which commit broke something, or why a line is as it is, read [references/debugging.md](references/debugging.md). It covers `git bisect`, `git log`, `git blame`, and `git log -S`.

## Finish the work

When the work is complete:

1. **Check the history.** Run `git log --oneline <base>..HEAD`. Each commit must do one logical thing and have a message that says why. Savepoints that fixed a mistake in an earlier savepoint of this branch can become one commit, but only on a branch that you did not push, and only with the user's OK.
2. **Run all the checks** of the project one more time, on the final state.
3. **Give a change summary** to the user:

```
CHANGES MADE:
- src/routes/tasks.ts: added validation middleware to the POST endpoint
- src/lib/validation.ts: added TaskCreateSchema

THINGS I DID NOT TOUCH (on purpose):
- src/routes/auth.ts: has a similar validation gap, but it is out of scope

POSSIBLE CONCERNS:
- The schema rejects extra fields. Confirm that this is correct.
```

The "did not touch" list is the most important part. It shows the scope of the change, and it makes wrong assumptions visible early.

4. **Push**, if the user agrees. Then, to open a pull request, use the pull request skill if it is available.

## Common excuses

| Excuse | Reality |
|---|---|
| "I will commit when the feature is complete" | One big commit is hard to review, debug, and undo. Commit each step. |
| "The message is not important" | The message is documentation. The next reader, and the next agent, needs the why. |
| "I will squash everything later" | A squash removes the steps. Make clean steps from the start. |
| "I will split this change later" | A large change is harder to review and to undo. Split it before the work is complete. |
| "It is a small fix, so I can commit it on master" | `main`, `master`, and the default branch are protected. Make a branch. |
| "The checks are slow, I will run them at the end" | A savepoint with failing checks is not a known-good state. |
| "I can use `reset --hard`, I will not need that work" | The stash costs nothing, and the work can come back. |

## Red flags

- A large change that is not committed.
- Commit messages such as "fix", "update", or "misc".
- Formatting changes in the same commit as behavior changes.
- A commit or a push on `main`, `master`, or the default branch.
- A savepoint or a stash that has changes of the user.
- `node_modules/`, `.env`, or build output in a commit.
- A long-lived branch that is far from the default branch.
- A force push to a shared branch.

## Checklist

For each commit:

- [ ] The branch is not `main`, `master`, or the default branch.
- [ ] The commit does one logical thing, and has no changes of the user.
- [ ] The staged diff has only the files and the hunks of this commit.
- [ ] No secrets are in the diff.
- [ ] The checks pass.
- [ ] The message has a type and a subject, and says why.

At the end of the work:

- [ ] Each commit of the branch does one logical thing.
- [ ] All the checks pass on the final state.
- [ ] The user has the change summary, with the "did not touch" list.
- [ ] The push happened only with the user's OK.
