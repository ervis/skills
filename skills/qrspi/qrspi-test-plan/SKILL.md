---
name: qrspi-test-plan
description: Test plan step of the QRSPI workflow. Writes the black-box test cases for each slice of structure.md, in plain words. Each slice gets one goal case. Each public interface gets a case for each rule, in Given / When / Then. The cases guard the scope and the design, so the agent can change the inner code freely. The implement step writes the code and the tests from them. It reads structure.md, design.md, and research.md from the task directory. It does not read plan.md. It writes test-plan.md. Use it after qrspi-plan, or when the user says "qrspi test plan", "/qrspi-test-plan", "write the test plan", "write the test cases", or "plan the tests".
---

# QRSPI Test Plan

Read `~/.config/ervis-skills/settings.toml` at the start, unless you read it already in this session. If it is not there, go on without it. In this skill, `<section.key>` is a value from that file: for example, `<paths.data>` is the `data` key of `[paths]`.

## Dependencies

- **`simple-english`** (required). Follow it for all text that you write for the user. You can find it in `skills/productivity/` of this repository. If it is not available, stop. Tell the user to install it.

This is the test plan step of QRSPI: Question, Research, Design, Structure, Plan, Test plan, Implement, PR.

The test plan is a contract. Its test cases record the scope and the design. The implement step writes the code and the tests. When the code changes, the tests show if the scope or the design broke.

An agent can rewrite inner code quickly and at low cost. Thus, the plan has only black-box test cases for public interfaces. It has no test cases for inner code. The implement step decides about tests for inner code.

The test cases also teach. A reader of the test cases must learn what the feature does. A reader must also learn how to use each public interface.

## Input

The user starts the skill like this: `qrspi-test-plan <task-dir>`. For example: `qrspi-test-plan ~/wiki/rate-limit`.

- **`<task-dir>`.** The first argument. This is the directory for all files of this task. If the user does not give it, ask for it.
- **`<task-dir>/structure.md`.** The approved slices.
- **`<task-dir>/design.md`.** The approved design: current state, patterns, and decisions.
- **`<task-dir>/research.md`.** The research facts, with `file:line` references.

If `structure.md` does not exist, stop. Tell the user to run `qrspi-structure` first.

Do not read `plan.md`, even if it exists. The plan tells how the code works. A test case from the plan checks how the code works. It also copies the mistakes of the plan. A test case from the design and the slices checks what must be true. Thus, it is an independent check of the code.

## 1. Read the input

Read all of `structure.md`, `design.md`, and `research.md`.

Do not search the code for new facts. Research is done.

Done when you know each slice and each design decision. You must also know the clients of the code that the work changes.

## 2. Find the public interfaces

A public interface is a contract with a client. A client is a person, a system, or code that uses the interface:

- An end user or an outside system. It uses HTTP, a UI, a job, or a CLI.
- A different module. It imports our classes or our methods. We cannot change this API without care.
- A future client. `design.md` makes the interface for clients on purpose.

The contract has two parts. Write test cases for the two parts.

- **Behavior.** What the interface does. For example: rules, errors, and side effects such as an email.
- **Data.** What the interface gives to clients or keeps for clients. For example: response fields, arguments, return values, event payloads, tables that a different module reads, and email content.

Code without a client is inner code. Do not write test cases for it. The agent can change it freely.

For each public interface, write this data:

- **Level.** Write `top` for the outermost entry point of a feature. Write `interface` for a public interface below it.
- **Clients.** Write each client of the interface. Get them from `research.md` and `design.md`.
- **Contract.** Write its behavior and its data in plain words.
- **Expected contract change.** Write the change that `design.md` makes on purpose. For a new interface, write "none". For a change to inner code only, write "none". Step 6 tells more.

Done when each public interface of the slices has a level, clients, a contract, and an expected change.

## 3. Find the outermost layer of each slice

The size of the box is different for each request. For each slice, find the outermost layer that the change touches. That layer is the box.

A black-box test case has two sides. The two sides must be on the outermost layer.

- **Input side.** This is where the actor starts the action. For example, a user shares a report with `POST /reports/:id/shares`. The user does not call a mailer.
- **Output side.** This is where a person outside the system sees the result. For example, the email that the member gets. "The mailer was called" is not an output. "A job is in the queue" is not an output. These are inner parts.

Some changes touch only a job. Then the job is the box. Some changes touch only a method that a different module calls. Then that method is the box.

## 4. Write the test cases

Put the test cases on two levels:

- **Top level.** Write one goal case for each slice. The slice is done when the test for its goal case passes. Also write the cases that show the connections. For example: "A rule fails. The response is 422."
- **Interface level.** Write all other cases here. Put each rule on the lowest public interface. There, tests are fast and exact.

Each test case is a black-box case for its own interface.

Write a case for each rule and each decision of a slice. For each public interface, look for these cases:

- the usual path
- each rule that fails
- each limit value
- a duplicate action
- each permission
- empty input
- each change of state
- each data field of the contract

Each case has these parts:

- **Name.** Use words of the business domain. The name tells the intent. For example: "A non-owner cannot share".
- **Interface.** Write the interface and its level.
- **Guards.** Write the rule or the decision that the case guards. Copy its text from `design.md` or `structure.md`.
- **Given / When / Then.** Write **Then** as a list of exact checks. Each check must be visible on the output side of the box. Logs and calls to inner parts are not outputs.

Write the top level as business rules. Use words of the business domain. A person who does not write code must understand it.

Write the interface level as examples of use for a developer of a client module. Tell what to call, what to send, and what comes back.

Write the test cases in plain words. Do not write test code. The implement step writes the tests.

## 5. Make the test cases repeatable

A test must give the same result each time.

Each **Given** makes only the data for its case:

- Cases do not share setup.
- The order of the cases is not important.
- The database is clean at the start of each case.

A small **Given** also teaches. Each line of setup shows a fact that is important for the rule.

A real database is correct in tests.

Some values change from one run to the next. Write each source of change, and tell how the tests must control it:

- **Time.** A rule can use the time. Then the **Given** sets a fixed date.
- **Background jobs.** The test runs the jobs. Then it checks the result on the output side.
- **Generated values.** For example: IDs, tokens, and the order of results. Do not check them. Check them only if they are part of the contract.
- **Outside services.** Use the rules for replacements below.
- **Two actions at the same time.** Tell if this is in scope. If it is in scope, tell how to test it. If it is not in scope, write it in **Known gaps**.

Do not use mocks, if possible. Use the real code in the box. With a mock, a test can pass when the real code fails.

Replace a dependency only for one of these reasons:

- We cannot control its behavior. For example, an outside HTTP service.
- A real dependency is too slow or too expensive for a test.

Replace a dependency only on the outer edge of the system. Do not replace a part in the box.

Each replacement must have a contract test, if possible. A contract test makes sure that the replacement and the real service agree. For example:

- The test runs the same checks on the test system of the real service.
- The test is a contract that the client writes, for example with Pact.

A contract test is not always possible. Then tell why. Also tell the source of truth for the replacement. For example: the API documents, or a recorded real response.

## 6. Write the expected contract changes

Some work changes a contract on purpose. Then some existing tests must fail. The implement step must know which failures are expected. All other failures are probably bugs.

For each public interface, get the planned change from `design.md`. Write two things in plain words:

- what changes
- which existing tests can fail because of it

For a change to inner code only, write "none". Then no existing test can fail.

Do not search the code for the existing tests. The implement step compares each real failure with this list.

## 7. Record a problem in the previous steps

Exact checks can show a problem that the previous steps did not find. For example:

- The design does not tell what occurs in a case.
- A slice has no clear goal case.
- A case cannot pass with the design as it is.

If you find a problem, stop. Do not solve it. Do not change `design.md` or `structure.md`.

Write the problem in the **Findings** section of `test-plan.md`:

- what you found
- the case that shows it
- the file that it affects: `design.md` or `structure.md`

Tell the user about the problem. The user solves it and updates the previous steps. Then the user starts this skill again.

## 8. Write the test plan

Write `<task-dir>/test-plan.md`.

The file must be complete alone. The implement step must be able to write all the tests from this file only. Thus, copy the rule text and the contracts into the file. Do not refer to other files for them.

For a full example, read `references/example-test-plan.md`.

````markdown
# Test plan

## Approach
<1-2 sentences: what the work gives, from design.md.>

## Public interfaces

### <interface, for example POST /reports/:id/shares>
**Level**: top | interface
**Clients**: <who uses it>
**Contract**: <behavior and data, in plain words>
**Expected contract change**: <what changes on purpose, and which existing tests can fail> | none

## Outside dependencies
| Dependency | How tests control it | Contract test or source of truth |
|---|---|---|
| <dependency> | <real, or replaced on the edge> | <contract test, or source and reason> |

## Known gaps
<What the test cases do not cover, and why. "None" if there are no gaps.>

## Slice 1: <name from structure.md>
<What the slice gives, copied from structure.md.>

### Goal case
**Interface**: <interface> (top)
**Given** <the state before the action>
**When** <the action>
**Then**:
- <exact check>

### Cases
#### TC-1.1 <intent, in words of the business domain>
**Interface**: <interface> (<level>)
**Guards**: "<rule or decision, copied>"
**Given** ...
**When** ...
**Then**:
- <exact check>

## Slice 2: <name>
...

## Findings
<Problems for the user to solve in the previous steps. "None" if there are no problems.>
````

Show `test-plan.md` to the user. The user can add, change, or remove cases. Change the file until the user approves it.

Done when the user approves the test plan and **Findings** is "None".

## 9. Hand off

Tell the user: "Next: run `qrspi-implement` with `<task-dir>`."

## Rules

- Write only black-box test cases for public interfaces. Do not write test cases for inner code.
- Do not read `plan.md`.
- Write one goal case for each slice, on the top level.
- Put the cases for each rule on the lowest public interface.
- Each case guards a rule or a decision. Copy its text.
- Write **Then** as a list of exact checks on the output side of the box.
- Do not use mocks, if possible. Replace only on the outer edge. Use a contract test, if possible.
- Make `test-plan.md` complete alone.
- Write test cases, not tests. The implement step writes the code and the tests.
- Do not do research. Do not change the previous files. Write a problem in **Findings**, and stop.
