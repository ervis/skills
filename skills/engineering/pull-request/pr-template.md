<!--
The PR template of the pull-request skill.
Replace each comment with its content, and remove the comment.
A section marked "(optional)" is left out, with its heading, when it has no content.

The reader:
- The reviewer sees only the diff, the commits, and this description. Copy the facts that the reviewer needs.
- Write in the words of the code and the domain. The words of your notes and plans mean nothing to the reviewer.
- The reviewer can be a person or an agent. Each layer below is complete alone, so a reader can stop after any of them:
  1. Where to look (1 minute): Why to Open questions.
  2. Understand (5 minutes): Big picture.
  3. Verify: Journeys to Proof.
  4. Act: Rollout.

Locations:
- Code outside the diff, and each test: a permalink to the head commit, with the path and the line as its text: [`app/models/report.rb:14`](https://github.com/<owner>/<repo>/blob/<head sha>/app/models/report.rb#L14).
- Code inside the diff: `path:line` is enough.

Size:
- Fit the description to the diff. A small change can be Why, What changes, one journey, and Proof.
- Put a long list in <details><summary>...</summary> ... </details>.
-->

## Why

<!-- The problem, or what was missing, before the change: one real case of it. What the work must achieve. 2 to 4 lines. -->

## What changes

<!-- The behaviour before and after, in plain words, in 2 to 4 lines.

End with one line:
**Risk:** <low, medium, or high>: <the journeys whose behaviour changes, and the gaps that matter, by name.> -->

## Gaps (optional)

<!-- What you saw and could not vouch for: a change that no journey covers and that you cannot explain, a journey with no test, a test that belongs to no journey, a need that was not given. State each one. Do not judge it. -->

## Not in this PR (optional)

<!-- What the work leaves out on purpose, and similar problems that it does not fix, each with the reason in a few words. -->

## Open questions (optional)

<!-- Where the author is unsure, and what feedback the author wants. -->

## Big picture

<!-- Where the change fits: the part of the system that it touches, how those parts work together today, and where the change lands. If the change alters calls, events, jobs, or states, add a Mermaid diagram, with the changed parts marked.

Then the idea: how the change works, in 2 to 4 sentences, and the main option that was rejected, with the reason.

Add each rule that the whole change must keep, with a location. -->

## Journeys

### New and changed journeys

<!-- One entry for each journey. A journey is one distinct path through the changed code.
Give each journey a short, unique name of 2 to 5 words, in words of the domain. Use exactly that name, in bold, each time that the description refers to the journey. Use no codes such as J1: a person must not have to look them up.

#### <name of the journey>
Given <...>, when <...>, then <...>.

Flow:
1. <location>: <what happens here, and why it changed.>
2. ...
A step that did not change appears only when it matters to the case.

Also follows this journey: <the other cases, and why they take the same path.>
When a journey splits off from another one: "Same as **<name>** until step <N>", then only the new part.

Tested by: <location>, or "Not tested", and the reason. -->

### Existing journeys affected

<!-- Each existing journey that runs through the changed code.
- **<name of the journey>**: <what changes for it, or why nothing changes>. Tested by: <location>.
Group the safe ones in one line, with the reason. For example: "6 read-only views of `access_grants`: the rename only." -->

## Other changes

<!-- Each change that no journey covers, with its reason. For example: generated code, renames, config, fixtures. Put the files that change in the same way together, for example "12 locale files: the error message of **Transfer outside the team**". -->

## Proof

<!-- What was run, and what it showed: the test output or a link to the CI run, screenshots before and after a UI change, numbers for a change of speed.
For each existing test that the diff changes: its location, and the change of the contract that explains it. -->

## Rollout

<!-- What must happen for the change to go live, and how to undo it: the order of the deploy, migrations, feature flags, config or secrets, old clients or old data.
Write "Merge is enough. Revert to undo." when that is all. -->

## Tickets (optional)

<!-- The tickets of step 2 of the skill, one per line:
- An issue that the PR finishes: `Fixes #<n>`. The forge closes it on the merge.
- An issue that the PR only moves forward: `Updates #<n>`. It stays open.
- An issue of another repository: `Fixes <owner>/<repo>#<n>`.
- A ticket in another tracker: its key and its link, for example `Fixes PROJ-123 <url>`. -->
