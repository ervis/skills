---
name: qrspi-structure
description: Structure step of the QRSPI workflow. Breaks the approved design into vertical slices, where each slice works end to end and has a check. For each slice, it lists the files, the key signatures and types, and the invariants and dependents that it touches. It reads design.md and research.md from the task directory and writes structure.md for the plan step. Use it after qrspi-design, or when the user says "qrspi structure", "/qrspi-structure", or "break the design into slices".
---

# QRSPI Structure

Read `~/.config/ervis-skills/settings.toml` at the start, unless you read it already in this session. If it is not there, go on without it. In this skill, `<section.key>` is a value from that file: for example, `<paths.data>` is the `data` key of `[paths]`.

## Dependencies

- **`simple-english`** (required). Follow it for all text that you write for the user. You can find it in `skills/productivity/` of this repository. If it is not available, stop. Tell the user to install it.

This is the structure step of QRSPI: Question, Research, Design, Structure, Plan, Test plan, Implement, PR.

The design tells where the work goes. In this step you tell how the work gets there, in slices. Each slice works end to end and has a check. You show the signatures, the types, and the slice boundaries. You do not write the implementation. Plan adds that detail.

## Input

The user starts the skill like this: `qrspi-structure <task-dir>`. For example: `qrspi-structure ~/wiki/rate-limit`.

- **`<task-dir>`.** The first argument. This is the directory for all files of this task. If the user does not give it, ask for it.
- **`<task-dir>/design.md`.** The approved design.
- **`<task-dir>/research.md`.** The research facts, with `file:line` references.

If `design.md` does not exist, stop. Tell the user to run `qrspi-design` first.

## 1. Read the input

Read all of `design.md` and `research.md`.

Done when you know each decision in the design, and the invariants and dependents in its current state.

## 2. Make vertical slices

Break the work into vertical slices. Each slice delivers one piece of the work end to end:

- It goes through all layers that it needs, for example database, service, API, and UI.
- You can check it alone, after it is done.
- It has a clear check.

**Vertical** (correct):

> Slice 1: Add the "reticulate" endpoint: migration, store method, API handler, and a basic UI button. Check: the endpoint returns 200, and the button calls it.

**Horizontal** (not correct):

> Slice 1: All database migrations. Slice 2: All service methods. Slice 3: All API endpoints. Slice 4: All UI changes.

Follow the patterns and the decisions in `design.md`. Use the names, signatures, and file locations that the existing code uses. Do not make a new structure when the code already has one.

If a part of the design cannot be sliced vertically, say so in `structure.md`.

## 3. Put the slices in order

Put the slices that others build on first. If a later slice fails, the earlier slices must still have value alone.

## 4. Describe each slice

For each slice, write:

- **Delivers.** What it does end to end, in one or two sentences.
- **Files.** Each file that it creates or changes.
- **Key changes.** New or changed signatures and types. Signatures only, not the code.
- **Touches.** The invariants, cascades, and dependents from the current state of `design.md` that this slice touches. The implementor must keep each invariant, and must check each dependent.
- **Check.** How to see that the slice works: a command, and what to look at by hand.

## 5. Handle a problem in the design

Sometimes you find that the design missed a constraint or used a wrong fact. Do not work around it without a word. Tell the user what you found. Ask the user how to resolve it. Write the answer in `structure.md`, and mark it with "(from the user)".

## 6. Write the structure

Write `<task-dir>/structure.md`:

```markdown
# Structure

## Approach
<1-2 sentences: the approach of design.md, in short.>

## Slice 1: <name>
<What this slice delivers end to end.>

**Files**: `path/to/file.ext`, `path/to/other.ext`
**Key changes**:
- `functionName(param: Type): ReturnType` - new or changed
- `NewType { field: Type }` - new type
**Touches**:
- Invariant: <the invariant> - keep it.
- Dependent: <the dependent> - check it.
**Check**: <command>; <what to look at by hand>

## Slice 2: <name>
...

## Checkpoints
<What must be true after each slice. This helps to continue after a break.>
```

Keep it short. Show what changes, not how. If it gets long, you are writing the plan.

Show `structure.md` to the user. The user can change the order of the slices, split a slice, or ask for more detail. Change it until the user approves it.

Done when the user approves the structure.

## 7. Hand off

Tell the user: "Next: run `qrspi-plan` with `<task-dir>`."

## Rules

- Vertical slices, not horizontal layers. Each slice goes through all the layers that it needs.
- Signatures and types, not the implementation.
- Each slice has a check.
- Each slice lists the invariants and dependents that it touches.
- Follow the patterns and decisions of `design.md`. Do not add decisions that the design did not make.
- Do not research in this step. If a fact is missing, ask the user, as in step 5.
