<!--
The PR template of the QRSPI PR step.
Replace each comment with its content, and remove the comment.
If a section has no content, write "None".
The reviewer sees only the diff, the commits, and this description. The task directory is hidden. Thus copy the facts that the reviewer needs.
Write for a reader who knows only the code and the domain. Use their words. The words of the task directory, for example slice, test case IDs, plan.md, design.md, or "(from the user)", mean nothing to the reviewer.
Each file:line points to the code at the head of the branch.
The task directory has much more than the reviewer needs. Copy only what helps to read or judge this diff.
Put a long list in <details><summary>...</summary> ... </details>, so the page stays short.
The reviewer can be a person or an agent. A person needs a reading order. An agent needs a spec that it can check. Thus make each claim checkable: give it an ID or a file:line, so a reviewer can say "R2 fails" or "the check at file:line fails".
-->

## Summary

<!-- 2 or 3 bullets: what the work does and why. Take them from "Desired end state" and the decisions of design.md.
If task.md links an issue or a ticket, add a line: "Closes <link>". -->

## What it does

<!-- The rules that the change must meet. This is the spec that the reviewer checks the code against.
One rule for each goal case of test-plan.md, numbered R1, R2, and so on, in Given / When / Then. Use words of the domain, so the reviewer learns the behavior before reading the code. -->

## Decisions

<!-- The decisions of design.md that a reviewer must know. Mark each one "existing" or "new", as design.md does.
Existing: give the file:line of the code that already does it, as the decision in design.md gives it. The reviewer can compare the two.
New: tell why no existing way fits. -->

## How to read the changes

<!-- Guide the reviewer through the diff. A reviewer who reads the files in alphabetical order sees the parts before the whole.

Build the guide from the diff. The code is the truth. The commit messages and plan.md tell what the code must do. Use them as hints, and check each hint against the diff.

Start with one line: the order to read in. Choose the order that makes the change easiest to understand, for example from the entry point along the calls or the data. The commit order is a good order only when the diff follows it.

Group the change by intent: one part for each concept or problem that the change solves, not one part for each file. Put related files that change in the same way on one line, for example "12 locale files: the new error message".

Then write one entry for each part, in that order:

### <N>. <name of the part>
<What the part does, in 1 or 2 sentences.>
- **Start here:** <the entry point of the part, as file:line, and what it does. For example the controller action or the public method.>
- **Connects:** <in one sentence, how the part connects to the code around it: what calls it, what data goes through it, and what it replaces. Take them from "How it works" and "Who depends on it" of design.md.>
- **Then:** <the other important files, in the order that the data or the calls go through them.>
- **Look closely at:** <the places where a bug is most likely or most costly. Take them from "Invariants", "Cascades", "Lifecycle", and "Who depends on it" of design.md, and from the "Touches" of each slice. Write each place as a check with its file:line. For example: "Check that the new transfer keeps the rule that a report always has an owner (`app/models/report.rb:14`).">
- **Skim:** <the files that need little attention, for example generated code, renames, config, fixtures, or tests that follow the test plan.>

If the change alters how components talk to each other, for example calls, events, or jobs, add a Mermaid sequence diagram of the new flow after the entry. If it adds or changes states, add a Mermaid state diagram. GitHub shows both as diagrams. -->

## Tests

<!-- Where the tests are, what they check, and how. For example: request specs for the endpoint, with a real database.
Put the list of test cases of test-plan.md in <details>, one line for each case: its name.
Tell the known gaps from "Known gaps" of test-plan.md. -->

### Existing tests that changed

<!-- The reviewer sees changed tests in the diff and asks why. For each existing test that the diff changes, tell the expected contract change of test-plan.md that explains it.
Find the changed tests in the diff. If a changed test has no expected contract change, do not explain it away. Tell the user. -->

## Facts from people

<!-- The facts of design.md marked "(from the user)". No code shows them, so the reviewer cannot check them in the diff. List each one with the decision that depends on it. The reviewer can confirm them with the right person. -->

## How to check

<!-- Each "By command" check and each "By hand" check of plan.md, as checkboxes. Tick the ones that passed. -->
