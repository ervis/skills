---
name: qrspi-lite-pr
description: PR step of the QRSPI lite workflow. Pushes the branch of the worktree and opens a pull request, or updates the one that exists. It writes the description to pr.md: the rules that the change must meet with the tests that prove them, a code walkthrough told as a story with the invariants and assumptions at each stop, the rollout, and the checks. Reviewers see only the diff, the commits, and the description, so it is complete alone, and each claim has a permalink that the step checks. It reads design.md, plan.md, test-plan.md, and task.md from the task directory. Use it after qrspi-lite-implement, or when the user says "qrspi lite pr", "/qrspi-lite-pr", "open the PR", or "create the pull request".
---

# QRSPI Lite PR

Read `~/.config/ervis-skills/settings.toml` at the start, unless you read it already in this session. If it is not there, go on without it. In this skill, `<section.key>` is a value from that file: for example, `<paths.data>` is the `data` key of `[paths]`.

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
3. Read `design.md`, `plan.md`, `test-plan.md`, and `task.md`.
4. Find the owner and the name of the repository, and the SHA of `HEAD`. The code links need them.

Stop and ask the user before you continue, in these cases:

- The code does not do what a commit message or `plan.md` says.
- The diff changes an existing test, and `test-plan.md` has no expected contract change that explains it.

Tell the user what you found. The user decides how to fix it. A description must not explain a problem away.

Done when you know the facts, and the user resolved each case above.

## 3. Write the description

Fill `pr-template.md`, next to this skill, and write the result to `<task-dir>/pr.md`. Replace each comment with its content, as the comment tells. The task directory is outside the repository, so git does not see the file, and it keeps a record of the description.

Use this template also when the repository has its own pull request template, for example `.github/pull_request_template.md`. Only this template has a place for each fact from the task files that the reviewer needs.

Write a title of less than 70 characters. Put the details in the body.

## 4. Check the description

A reviewer, and more so an agent reviewer, trusts each link and each claim. Check them before anyone sees them:

1. For each code link, read the file at `HEAD` at that line: `git show HEAD:<path>`. The line must show what the claim says.
2. Each rule R has a test link or "Not tested" with a reason. Each rule appears in at least one stop, or its code is clear from the story.
3. Each changed existing test in the diff is in "Existing tests that changed".
4. No word of the task directory is in the description, for example slice, `plan.md`, or a test case ID.
5. The description keeps the size limits of the template.

Fix each problem, and check again.

Done when each check passes.

## 5. Open the pull request

1. Push the branch: `git push -u origin <branch>`. The code links work after the push.
2. Look for a pull request of the branch: `gh pr view --json number,url`.
   - It exists: update its body with `gh pr edit <number> --body-file <task-dir>/pr.md`. On some repositories, `gh pr edit` fails with an error about Projects (classic). Then use the API: `gh api -X PATCH repos/<owner>/<repo>/pulls/<number> -F body=@<task-dir>/pr.md`.
   - It does not exist: `gh pr create --base <base> --title "<title>" --body-file <task-dir>/pr.md`.
3. Read the body back from GitHub, and compare it with `pr.md`.
4. Tell the user the URL of the pull request.

Done when the body on GitHub is the same as `pr.md`, and the user has the URL.

When the branch gets new commits, run this skill again. It makes new code links for the new `HEAD`.

## 6. Hand off

Tell the user: "After the merge, run `git-worktree` to remove the worktree."
