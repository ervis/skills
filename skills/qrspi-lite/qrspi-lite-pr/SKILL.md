---
name: qrspi-lite-pr
description: PR step of the QRSPI lite workflow. Pushes the branch of the worktree and opens a pull request. The description tells what the work does and why, from design.md, and how to check it, from plan.md. The task directory is outside the repository, so the description must be complete alone. If the branch already has a pull request, it updates that one. It reads design.md and plan.md from the task directory. Use it after qrspi-lite-implement, or when the user says "qrspi lite pr", "/qrspi-lite-pr", "open the PR", or "create the pull request".
---

# QRSPI Lite PR

## Dependencies

- **`simple-english`** (required). Follow it for all text that you write for the user. You can find it in `skills/productivity/` of this repository. If it is not available, stop. Tell the user to install it.
- **GitHub CLI (`gh`)** (required). It creates the pull request. If it is not available or not logged in, stop. Tell the user to install it or to run `gh auth login`.

This is the PR step of QRSPI lite: Question, Research, Design, Structure, Plan, Test plan, Implement, PR.

The diff shows what changed. The pull request tells the reviewer why, and how to check it. The reviewer sees only the diff, the commits, and the description. The task directory is hidden from the reviewer. Thus copy what the reviewer needs into the description. Do not point to files in `<task-dir>`.

## Input

The user starts the skill like this: `qrspi-lite-pr <task-dir>`. For example: `qrspi-lite-pr ~/wiki/rate-limit`.

- **`<task-dir>`.** The first argument. This is the directory for all files of this task. If the user does not give it, ask for it.
- **`<task-dir>/design.md`.** Why the work exists, the decisions, and the facts about the current code.
- **`<task-dir>/plan.md`.** The `Worktree:` line under the title, and the checks of each slice.
- **`<task-dir>/test-plan.md`.** The test cases and the known gaps.
- **`<task-dir>/task.md`.** The link to the issue or the ticket, if it has one.

If `plan.md` has no `Worktree:` line, stop. Tell the user to run `qrspi-lite-implement` first.

## 1. Check that the work is done

1. Make the worktree of the `Worktree:` line the working directory. If it does not exist, stop, and tell the user.
2. Look for checkboxes that are not ticked (`- [ ]`) in `plan.md`. If you find some, show them to the user. Continue only when the user tells you to.
3. Run `git status`. If some changes are not committed, show them to the user, and ask what to do.

Done when all checkboxes are ticked, or the user tells you to continue, and no change is uncommitted.

## 2. Collect the facts

1. Find the base branch: `git symbolic-ref refs/remotes/origin/HEAD`, without the `refs/remotes/origin/` prefix. If that fails, use `main` or `master`, whichever exists.
2. Read `git diff <base>...HEAD`. The code is the truth. Also read `git log <base>..HEAD --stat`. The commit messages tell what each commit must do, but trust them only after you check them against the diff.
3. Read `design.md`, `plan.md`, `test-plan.md`, and `task.md`. If the code does not do what a commit message or `plan.md` says, write the code as it is in the description. Tell the user about the difference.

## 3. Write the description

Fill `pr-template.md`, next to this skill. Replace each comment with its content, as the comment tells.

Use this template also when the repository has its own pull request template, for example `.github/pull_request_template.md`. Only this template has a place for each fact from the task files that the reviewer needs.

Write a title of less than 70 characters. Put the details in the body.

Write the body to a file outside the worktree. Then git does not see it as a change.

## 4. Open the pull request

1. Push the branch: `git push -u origin <branch>`.
2. Look for a pull request of the branch: `gh pr view --json url`.
   - It exists: update its body with `gh pr edit --body-file <file>`.
   - It does not exist: `gh pr create --base <base> --title "<title>" --body-file <file>`.
3. Tell the user the URL of the pull request.

Done when the user has the URL.

## 5. Hand off

Tell the user: "After the merge, run `git-worktree` to remove the worktree."
