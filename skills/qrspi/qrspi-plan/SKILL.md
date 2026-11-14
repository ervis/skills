---
name: qrspi-plan
description: Plan step of the QRSPI workflow. Expands each slice of structure.md into exact changes - file paths, what changes in each file, code snippets for the parts that are not obvious, and checks with checkboxes. The plan is the working document of the implementor. An agent that reads only plan.md must be able to do the work. It reads structure.md, design.md, and research.md from the task directory and writes plan.md. Use it after qrspi-structure, or when the user says "qrspi plan", "/qrspi-plan", or "write the implementation plan".
---

# QRSPI Plan

Read `~/.config/ervis-skills/settings.toml` at the start, unless you read it already in this session. If it is not there, go on without it. In this skill, `<section.key>` is a value from that file: for example, `<paths.data>` is the `data` key of `[paths]`.

## Dependencies

- **`simple-english`** (required). Follow it for all text that you write for the user. You can find it in `skills/productivity/` of this repository. If it is not available, stop. Tell the user to install it.

This is the plan step of QRSPI: Question, Research, Design, Structure, Plan, Test plan, Implement, PR.

The plan is the working document of the implementor. It must contain all that the implementor needs, and nothing more. The user approved the design and the structure. The user only checks parts of the plan.

## Input

The user starts the skill like this: `qrspi-plan <task-dir>`. For example: `qrspi-plan ~/wiki/rate-limit`.

- **`<task-dir>`.** The first argument. This is the directory for all files of this task. If the user does not give it, ask for it.
- **`<task-dir>/structure.md`.** The approved slices.
- **`<task-dir>/design.md`.** The approved design: current state, patterns, and decisions.
- **`<task-dir>/research.md`.** The research facts, with `file:line` references.

If `structure.md` does not exist, stop. Tell the user to run `qrspi-structure` first.

## 1. Read the input

Read all of `structure.md`, `design.md`, and `research.md`.

Also read the files that `structure.md` lists, and the files that `design.md` gives as examples of its patterns. You need them to write exact changes. Do not search the code for new facts. Research is done.

Find the commands that the project uses to build, lint, and test. Look in `AGENTS.md`, `CLAUDE.md`, the `Makefile`, `package.json`, or the equivalent files.

## 2. Expand each slice

Do the slices in the order of `structure.md`. Do not change the order. For each slice, write:

- **Changes.** For each file: the exact path, the action (create, change, or delete), and what changes.
- **Code snippets.** Only for the parts that are not obvious, for example new functions, new types, or migrations. Skip boilerplate. When the change follows an existing pattern, give the `file:line` of the example in the code.
- **Invariants and dependents.** Take them from the "Touches" list of the slice in `structure.md`. For each invariant, tell how the change keeps it. For each dependent, tell what the implementor must check.
- **Checks.** The project commands that must pass, and the checks by hand. Each check has a checkbox (`- [ ]`). The implementor uses the checkboxes to track progress.

Put in the plan only the changes of `design.md` and `structure.md`. Do not add refactoring, cleanup, or improvements to other code, even if that code is not clean.

## 3. Check for common gaps

- **Schema migrations.** If a slice changes the schema, also update the tests that check the schema version.
- **Generated code.** If a slice needs code generation, tell what to do when the generator fails or is not available. For example, add the fields by hand to the generated files.
- **Coverage.** Each file in `structure.md` is in the plan.

## 4. Handle an open question

The plan must not have open questions. If you find one, stop. Ask the user. Write the answer in the plan, and mark it with "(from the user)".

Sometimes a slice cannot be done as `structure.md` says, for example because a file is different from the structure. Do not work around it without a word. Tell the user what you found, and ask how to resolve it. Write the answer in the plan, and mark it with "(from the user)".

## 5. Write the plan

Write `<task-dir>/plan.md`:

````markdown
# Plan

## Overview
<1-2 sentences, from the desired end state in design.md.>

## Slice 1: <name from structure.md>

### Changes

#### 1. <file or group of files>
**File**: `path/to/file.ext`
**Action**: <create / change / delete>
<What changes. Follow the pattern in `path/to/example.ext:40`.>

```language
// the code to add or change, only where it is not obvious
```

#### 2. <next file>
...

### Invariants and dependents
- Invariant: <the invariant> - <how the change keeps it>
- Dependent: <the dependent> - <what to check>

### Checks
#### By command
- [ ] <project lint or test command> passes
- [ ] <a command for this slice>

#### By hand
- [ ] <what to check, and the expected result>

## Slice 2: <name>
...
````

## 6. Show the summary

Give the user a short summary of the plan. Tell each place where the plan does not follow `structure.md`, and why.

Tell the user: "Next: run `qrspi-test-plan` with `<task-dir>`."

## Rules

- The plan is complete. An agent that reads only `plan.md` can do the work.
- Follow the slice order of `structure.md`.
- Follow the existing patterns. Give the `file:line` of the example for each pattern.
- Each check has a checkbox.
- The plan has no open questions.
- Use the commands of the project for the checks.
