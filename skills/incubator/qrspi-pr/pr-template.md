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

## Code walkthrough

<!-- Tell the story of the change, so the reviewer understands the whole before the parts. A reviewer who reads the files in alphabetical order sees the parts before the whole.

Build the story from the diff. The code is the truth. The commit messages and plan.md tell what the code must do. Use them as hints, and check each hint against the diff.

Tell the story as a journey through the code. Start where the action starts, for example the request, the job, or the command. Follow the calls or the data to the end, where a person or a system sees the result. The commit order is a good order only when the diff follows it.

Each stop of the journey is one part of the change, grouped by intent: one concept or problem, not one file. At each stop, tell what happens there and why it is needed. Continue from where the last stop ended, so the reviewer always knows the way to this stop. Tell how the stop connects to the code around it: what calls it, what data goes through it, and what it replaces. Take this from "How it works" and "Who depends on it" of design.md. Give the file:line of each place, so the reviewer can follow along.

Open with 1 or 2 sentences: the problem before the change, and the path that the story takes.

Then write one entry for each stop:

### <N>. <name of the stop>
<2 to 4 sentences of story, with file:line for each place.>

Then add the lines that apply to this stop. Put each fact at the first stop where the code depends on it. A reviewer checks a rule best next to the code that must keep it.

- **Invariant:** <a rule that the code must keep here, from "Invariants" or "Cascades" of design.md, with its file:line. Tell what to check. For example: "A report always has an owner (`app/models/report.rb:14`). Check that the new transfer keeps it.">
- **Assumption:** <what the code here takes as true without a check, from "Assumptions" of design.md, with its file:line. Tell what breaks if it is false.>
- **Fact from people:** <a fact of design.md marked "(from the user)" that this stop depends on. No code shows it, so the reviewer cannot check it in the diff. Tell who can confirm it, by role, for example the product owner.>
- **Check:** <other places where a bug is most likely or most costly, from "Lifecycle" and "Who depends on it" of design.md and the "Touches" of each slice, as checks with file:line.>

End with one line, **Skim:**, for the files that need little attention. For example generated code, renames, config, fixtures, or tests that follow the test plan. Put related files that change in the same way together, for example "12 locale files: the new error message".

If the change alters how components talk to each other, for example calls, events, or jobs, add a Mermaid sequence diagram of the new flow at the stop where it happens. If it adds or changes states, add a Mermaid state diagram. GitHub shows both as diagrams. -->

## Tests

<!-- Where the tests are, what they check, and how. For example: request specs for the endpoint, with a real database.
Put the list of test cases of test-plan.md in <details>, one line for each case: its name.
Tell the known gaps from "Known gaps" of test-plan.md. -->

### Existing tests that changed

<!-- The reviewer sees changed tests in the diff and asks why. For each existing test that the diff changes, tell the expected contract change of test-plan.md that explains it.
Find the changed tests in the diff. If a changed test has no expected contract change, do not explain it away. Tell the user. -->

## How to check

<!-- Each "By command" check and each "By hand" check of plan.md, as checkboxes. Tick the ones that passed. -->
