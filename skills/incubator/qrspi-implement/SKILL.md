---
name: qrspi-implement
description: Implement step of the QRSPI workflow. Does the work of plan.md one slice at a time. After each slice, it runs the checks, ticks the checkboxes in plan.md, and makes one commit. The checkboxes track the progress, so a new session can continue where the last one stopped. It reads plan.md from the task directory. Use it after qrspi-plan, or when the user says "qrspi implement", "/qrspi-implement", "implement the plan", or "continue the implementation".
---

# QRSPI Implement

## Dependencies

- **`simple-english`** (required). Follow it for all text that you write for the user. You can find it in `skills/productivity/` of this repository. If it is not available, stop. Tell the user to install it.

This is the implement step of QRSPI: Question, Research, Design, Structure, Plan, Implement.

You do the work of the plan, one slice at a time. The checkboxes in `plan.md` show what is done. If the session stops, the next session reads them and continues.

## Input

The user starts the skill like this: `qrspi-implement <task-dir>`. For example: `qrspi-implement ~/wiki/rate-limit`.

- **`<task-dir>`.** The first argument. This is the directory for all files of this task. If the user does not give it, ask for it.
- **`<task-dir>/plan.md`.** Your working document.

If `plan.md` does not exist, stop. Tell the user to run `qrspi-plan` first.

## 1. Find where to start

Read all of `plan.md`. Find the first slice that has a checkbox that is not ticked (`- [ ]`). Start there.

The ticked checkboxes (`- [x]`) show work that is done. Trust this work, unless something looks wrong.

## 2. Do one slice

1. Read each file that the slice changes, before you change it. Know the code that you change.
2. Make the changes of the slice. Follow the intent of the plan. If the code is a little different from what the plan expects, adapt to it.
3. Keep each invariant of the slice, and check each dependent, as the plan tells.

Do only the changes of the plan. Do not refactor, clean up, or improve other code, even if that code is not clean. If you see something that must be fixed, tell the user after the slice.

Use sub-agents only for a specific problem, for example to find the cause of an error in code that you do not know.

## 3. Handle a problem in the plan

Sometimes the code is very different from what the plan expects. For example, a dependency is missing, an API is wrong, or the plan has a wrong fact. Then stop, and tell the user:

```
Problem in slice <N>:
Expected: <what the plan says>
Found: <what the code has>
Effect: <what this means for the plan>

How must I continue?
```

Write the answer of the user in `plan.md`, in the slice, and mark it with "(from the user)". Then continue.

## 4. Check the slice

1. Run the "By command" checks of the slice. If a check fails, fix the cause. Then run the check again.
2. When a check passes, tick its checkbox in `plan.md`: `- [ ]` becomes `- [x]`.

Done when each "By command" check of the slice passes.

## 5. Commit the slice

Make one commit for the slice, after its "By command" checks pass. Use a message like "Slice <N>: <name of the slice>". One commit for each slice lets the user undo one slice alone.

## 6. Ask for the checks by hand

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

## 7. Continue

Do steps 2 to 6 for each slice, in the order of the plan.

When all slices are done, tell the user: "Next: run the PR step with `<task-dir>`."

## Rules

- One slice at a time. Do not skip ahead.
- Read the code before you change it.
- The checkboxes in `plan.md` are the record of progress. Tick them when a check passes.
- Tick a "By hand" checkbox only when the user confirms it.
- If the plan is wrong, stop and ask. Do not change the plan in silence.
- Do only the changes of the plan. Tell the user about other problems after the slice.
- One commit for each slice, after its checks pass.
