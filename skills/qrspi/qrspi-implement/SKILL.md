---
name: qrspi-implement
description: Implement step of the QRSPI workflow. Does the work of plan.md one slice at a time. For each slice, it writes the code and the tests. It writes the tests from the test cases of test-plan.md. A slice is done when its checks and its tests pass. After each slice, it ticks the checkboxes in plan.md and makes one commit. The checkboxes show the progress. Thus, a new session can continue where the last one stopped. It reads plan.md and test-plan.md from the task directory. Use it after qrspi-test-plan, or when the user says "qrspi implement", "/qrspi-implement", "implement the plan", or "continue the implementation".
---

# QRSPI Implement

Read `~/.config/ervis-skills/settings.toml` at the start, unless you read it already in this session. If it is not there, go on without it. In this skill, `<section.key>` is a value from that file: for example, `<paths.data>` is the `data` key of `[paths]`.

## Dependencies

- **`simple-english`** (required). Follow it for all text that you write for the user. You can find it in `skills/productivity/` of this repository. If it is not available, stop. Tell the user to install it.
- **`git-worktree`** (required). This skill opens the worktree in step 1. You can find it in `skills/engineering/` of this repository. If it is not available, stop. Tell the user to install it.

This is the implement step of QRSPI: Question, Research, Design, Structure, Plan, Test plan, Implement, PR.

You do the work of the plan, one slice at a time. `plan.md` tells how to change the code. `test-plan.md` has the black-box test cases. You write the code and the tests. The work is done when each test case of `test-plan.md` has a test, and all tests pass.

The checkboxes in `plan.md` show what is done. If the session stops, the next session reads them and continues.

## Input

The user starts the skill like this: `qrspi-implement <task-dir>`. For example: `qrspi-implement ~/wiki/rate-limit`.

- **`<task-dir>`.** The first argument. This is the directory for all files of this task. If the user does not give it, ask for it.
- **`<task-dir>/plan.md`.** Your working document for the code.
- **`<task-dir>/test-plan.md`.** The test cases for each slice. It also lists the expected contract changes.

If `plan.md` does not exist, stop. Tell the user to run `qrspi-plan` first.

If `test-plan.md` does not exist, stop. Tell the user to run `qrspi-test-plan` first.

## 1. Open the worktree

Do the work in a git worktree, not in the main checkout. Thus the main checkout stays free for the user, and one `git worktree remove` removes all the work.

If the first line under the title of `plan.md` is `Worktree: <path> (branch <branch>)`, a session before this one opened the worktree. Run `git-worktree` with that branch and that path. It reuses the worktree.

Otherwise, run `git-worktree`. The branch is the name of `<task-dir>`, for example `rate-limit` for `~/wiki/rate-limit`, unless the user gives a different branch. The location is the location that the user gives, or the default of `git-worktree`. Then add the line `Worktree: <path> (branch <branch>)` under the title of `plan.md`.

Done when the working directory is the worktree, and `plan.md` has the `Worktree:` line.

## 2. Find where to start

Read all of `plan.md` and `test-plan.md`. Find the first slice that has a checkbox that is not ticked (`- [ ]`). Start there.

The ticked checkboxes (`- [x]`) show work that is done. Trust this work, unless something looks wrong.

## 3. Do one slice

1. Read each file that the slice changes, before you change it. Know the code that you change.
2. Make the changes of the slice. Follow the intent of the plan. If the code is a little different from what the plan expects, adapt to it.
3. Keep each invariant of the slice, and check each dependent, as the plan tells.
4. Write a test for the goal case and for each case of the slice in `test-plan.md`. Use the test style of the project. Test only through the interface that each case names. Replace a dependency only where `test-plan.md` tells you to.

You can write the tests first or the code first. You choose the order.

The tests are your work, the same as the code. You can give the tests to a different agent, the tester. In a team, a tester and a developer do this work. Give the tester only `test-plan.md` and the number of the slice. The tester does not need `plan.md`.

Do only the changes of the plan. Do not refactor, clean up, or improve other code, even if that code is not clean. If you see something that must be fixed, tell the user after the slice.

Use sub-agents only for a specific problem, for example to find the cause of an error in code that you do not know.

## 4. Handle a problem in the plan

Sometimes the code is very different from what the plan expects. For example, a dependency is missing, an API is wrong, or the plan has a wrong fact. Then stop, and tell the user:

```
Problem in slice <N>:
Expected: <what the plan says>
Found: <what the code has>
Effect: <what this means for the plan>

How must I continue?
```

Write the answer of the user in `plan.md`, in the slice, and mark it with "(from the user)". Then continue.

## 5. Check the slice

1. Run the "By command" checks of the slice. If a check fails, use "Find the cause of a failing test" below. Then run the check again.
2. When a check passes, tick its checkbox in `plan.md`: `- [ ]` becomes `- [x]`.
3. Run the tests for the goal case and the cases of the slice.

Done when each "By command" check of the slice passes. The tests for the goal case and the cases of the slice must also pass.

### Find the cause of a failing test

`test-plan.md` lists the expected contract changes for each public interface. Compare each failing test with this list:

- **The failure agrees with a change on the list.** The failure is expected. Change the test to the new contract.
- **The failure agrees with no change on the list.** The failure is probably a bug. Fix the code. Do not change the test. If you change a test only to make it pass, you hide a broken contract.
- **You are not sure.** Stop and ask the user.
- **The code needs a contract change that is not on the list.** Stop and ask the user. The design missed this change.

## 6. Commit the slice

Make one commit for the slice, after its "By command" checks pass. One commit for each slice lets the user undo one slice alone.

The reviewer sees only the diff, the commits, and the PR description. The task directory is hidden. Thus write the message for a reader who knows only the code and the domain:

- **Subject.** What the change does, in the imperative mood, in less than 70 characters. For example: "Limit API requests per plan".
- **Body.** Why the change exists, and each decision that the diff does not explain. Use 2 to 5 lines. Take them from the slice in `plan.md`.

Use the words of the code and the domain. The words of the task directory, for example slice, `plan.md`, or `TC-1.1`, mean nothing to the reviewer.

## 7. Ask for the checks by hand

Ask the user only when it is necessary. If the slice has no "By hand" checks, go to the next slice.

Otherwise, tell the user:

```
Slice <N> is done.

Checks by command that passed:
- [x] <each check>

Please check by hand:
- [ ] <each check by hand from the plan>

Tell me when this is done. Then I start slice <N+1>.
```

Tick a "By hand" checkbox only when the user confirms it. If the user told you to do more slices without a stop, continue, and collect the checks by hand for the end.

## 8. Continue

Do steps 3 to 7 for each slice, in the order of the plan.

When all slices are done, tell the user the path and the branch of the worktree. Then tell the user: "Next: run `qrspi-pr` with `<task-dir>`, in a new session, with Sonnet."

## Rules

- One slice at a time. Do not skip ahead.
- Read the code before you change it.
- The checkboxes in `plan.md` are the record of progress. Tick them when a check passes.
- Tick a "By hand" checkbox only when the user confirms it.
- A slice is done when its checks pass, and the tests for its goal case and its cases pass.
- Change an existing test only for a contract change on the list in `test-plan.md`.
- If the plan is wrong, stop and ask. Do not change the plan in silence.
- Do only the changes of the plan. Tell the user about other problems after the slice.
- One commit for each slice, after its checks pass.
