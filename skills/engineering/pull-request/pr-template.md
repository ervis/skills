<!--
The PR template of the pull-request skill.
Replace each comment with its content, and remove the comment.
A section marked "(optional)" is left out, with its heading, when it has no content. Every other section is always there.

The reader:
- The reviewer sees only the diff, the commits, and this description. Your notes and this conversation are hidden. Thus copy the facts that the reviewer needs.
- Write for a reader who knows only the code and the domain. Use their words. The words of your own notes and plans mean nothing to the reviewer.
- The reviewer can be a person or an agent. A person needs a reading order. An agent needs a spec that it can check. Thus make each claim checkable: give it an ID or a code link, so a reviewer can say "R2 fails" or "the invariant at this link fails".

Code links:
- Each reference to code is a permalink to the head commit, with the path and the line as its text: [`app/models/report.rb:14`](https://github.com/<owner>/<repo>/blob/<head sha>/app/models/report.rb#L14). Other forges have the same kind of link.
- A permalink does not change when the branch gets new commits. A bare path:line does.

Size:
- Fit the description to the diff. A small diff gets Why, What changes, its rules, and 1 or 2 stops.
- Use at most 7 stops. Each stop has at most 4 sentences of story and 4 lines under it.
- Copy only what helps to read or judge this diff. Put a long list in <details><summary>...</summary> ... </details>.
-->

## Why

<!-- The problem, or what was missing, before the change, and what the work is meant to achieve. 2 to 4 lines, in words of the domain.
If the work has an issue or a ticket, add a line: "Closes <link>". -->

## What changes

<!-- The behaviour before and after the change, in plain words, in 2 to 4 lines. A human reads this first. The rules below are the precise version.

End with one line:
**Risk:** <low, medium, or high>: <where the change could break, with the numbers of the walkthrough stops that need the most attention.> -->

## Not in this PR (optional)

<!-- What the work leaves out on purpose, and similar problems that it does not fix, each with the reason in a few words. A reviewer then knows that a gap was chosen, and does not report it. -->

## Rules

<!-- The rules that the change must meet. This is the spec that the reviewer checks the code against.
Write one rule for each behaviour that the change adds or changes, and one for each other behaviour that a client of the change depends on. Number them R1, R2, and so on. Write each one in Given / When / Then, in words of the domain.
Give each rule the test that proves it: "Tested by: <code link>". A rule without a test says "Not tested", and the reason. -->

## Decisions (optional)

<!-- Only the decisions that cover the whole change. Put each other decision at the stop of the walkthrough where the code makes it.
Mark each decision "existing" or "new".
Existing: give a code link to the code that already does it. The reviewer can compare the two.
New: tell why no existing way fits. -->

## Code walkthrough

<!-- Tell the story of the change, so the reviewer understands the whole before the parts. A reviewer who reads the files in alphabetical order sees the parts before the whole.

Build the story from the diff. The code is the truth. The commit messages tell what the code must do. Use them as hints, and check each hint against the diff.

Tell the story as a journey through the code. Start where the action starts, for example the request, the job, or the command. Follow the calls or the data to the end, where a person or a system sees the result. The commit order is a good order only when the diff follows it.

Each stop of the journey is one part of the change, grouped by intent: one concept or problem, not one file. At each stop, tell what happens there and why it is needed. Continue from where the last stop ended, so the reviewer always knows the way to this stop. Tell how the stop connects to the code around it: what calls it, what data goes through it, and what it replaces. Give a code link for each place.

Open with 1 or 2 sentences: the path that the story takes. The problem is already in "Why".

Then write one entry for each stop:

### <N>. <name of the stop>
<At most 4 sentences of story, with a code link for each place.>

Then add the lines that apply to this stop. Put each fact at the first stop where the code depends on it. A reviewer checks a rule best next to the code that must keep it.

- **Decision:** <a decision that the code makes here, marked "existing" with a code link to the same pattern, or "new" with the reason.>
- **Invariant:** <a rule that the code must keep here, with a code link. Tell what to check. For example: "A report always has an owner ([`app/models/report.rb:14`](...)). Check that the new transfer keeps it.">
- **Assumption:** <what the code here takes as true without a check, with a code link. Tell what breaks if it is false.>
- **Fact from people:** <a fact that this stop depends on and that no code shows, from the issue or the user. The reviewer cannot check it in the diff. Tell who can confirm it, by role, for example the product owner.>
- **Check:** <a place where a bug is likely or costly that is not an invariant or an assumption. For example a caller of the changed code, a change of state, security, or performance. Give a code link, and tell what to check.>

End with one line, **Skim:**, for the files that need little attention. For example generated code, renames, config, fixtures, or tests that follow the rules. Put related files that change in the same way together, for example "12 locale files: the new error message".

If the change alters how components talk to each other, for example calls, events, or jobs, add a Mermaid sequence diagram of the new flow at the stop where it happens. If it adds or changes states, add a Mermaid state diagram. GitHub shows both as diagrams. -->

## Tests

<!-- How the tests run, for example request specs with a real database, and what the tests replace, for example an outside HTTP service.
Tell the known gaps: behaviour of the change that no test covers. -->

### Existing tests that changed (optional)

<!-- The reviewer sees changed tests in the diff and asks why. For each existing test that the diff changes, give a code link and the change of the contract that explains it. -->

## Rollout

<!-- What must happen for the change to go live, and how to undo it. For example: the order of the deploy, migrations, feature flags, config or secrets, backward compatibility with old clients or old data, and the steps to roll back.
Write "Merge is enough. Revert to undo." when that is all. -->

## How to check

<!-- The commands that you ran and the checks by hand, as checkboxes. Tick the ones that passed.
If the change alters a UI, add a screenshot before and after the change. -->
