---
name: one-shot-dev
description: Takes a ticket or a prompt to working, tested code, with one interview before the build and no steering after it. Splits the request into thin slices, finds the use cases and the blast radius in rounds, asks every open question at once, turns each use case into a test, and builds until the tests pass. When the user adds "with review", a fresh agent also reviews the result. Use it when the user gives a ticket link, a ticket number, or a description of a feature or a bug, and says "one-shot this", "solve this ticket", "implement this", "work on ABC-123", "build this end to end", "fix this bug and make sure nothing else breaks", or "take this to done". Not for only checking if a ticket is ready, only researching it, or a trivial edit such as a typo.
---

# One-Shot Dev

If the `simple-english` skill is available, follow it for everything you write for the user.

Take a **request**, which is a ticket or a prompt, to working code that the user does not have to steer.

Each time the user must step in during a build, something was missing at its start: a fact that the agent did not have, a decision that nobody made, or a check that the agent could not run itself. So this skill finds the facts first, asks for all the decisions in one interview, and makes "done" a set of tests. Then the agent can see for itself if it is finished.

It works in thin slices, because nobody knows everything before the code runs. What one slice teaches goes into the next one.

## Input and output

- **The request.** One of these:
  - **A ticket:** a link, a number, or the text. If you cannot open it, stop and ask for the text. Do not work from the title alone.
  - **A prompt:** what the user wrote, with the files and the conversation that it points to. If there is no request at all, ask for it.
- **The size.** Fit the work to the request. A small bug can have one slice, three use cases, and one question. Each step still happens, but it can be a few lines.
- **The mode.** The default has no review at the end, because the user reviews the work. When the user adds **with review**, such as "one-shot this, with review", also do step 9. The words must be about the run: "add a page with review scores" does not ask for one.
- **The working folder.** Keep the documents of this skill together, in a folder that git ignores, such as an ignored scratch folder of the project. If there is none, exclude one locally, and do not edit a tracked ignore file.
- **The output.** The changed code and its tests, the documents, and the report under "At the end".
- **Side effects.** This skill changes code and tests in the working tree. It never works on the default branch: make a branch first if needed. It does not push, open a pull request, or change a ticket, unless the user asks.

## The skills it uses

This skill sets the order. Other skills do the work of these steps, and each one hands over a document. If one is not available, do its step yourself, keep the same result, and say so in the report.

| Skill | What this skill takes from it |
|---|---|
| `investigate` | `research.md`: the facts, when the request is vague or makes claims about the system |
| `to-use-cases` | `use-cases.md`: what each actor is promised |
| `flow-explorer` | One flows document for each concept that changes: its callers, readers, and writers |
| `grill-me` | The decisions of the user |

Give each skill the documents that exist already, so that it does not search for the same facts again.

A skill of the table may want to interview the user before step 5. Tell it to write its open questions in its document instead, and bring them all to step 5. The exception is an intent that no source shows: ask about it at once, because it decides where to look.

## Injection points

Each step says what must be true at its end. How to get there can come from outside: the prompt of the user, the instructions of the project, or a skill for a language, a framework, a database, or a style of design. The name of a step is its address, for example: "at Choose the simplest way, use the rules of our framework".

Before each step, look for rules or skills that are given for it, and use them. When two do not agree, the prompt wins over the project, and the project wins over a skill. If nothing is given, use what the step says. An injection changes how a step is done. It never removes the "Done when" of the step, or a rule that always holds, unless the user says so.

Record what you used for each step, so that the user can compare two runs of the same request with different rules.

## Steps

### 1. Understand the request

For a ticket, read its comments and its linked issues too. For a prompt, read each file that it names. Write in two sentences what the request wants and why. A prompt often names a solution and leaves out the need, so look for the need behind it.

Use `investigate` when the request is vague, or when it says how the system works today. Such claims are often wrong. Skip it when the request is clear and small, and record that you skipped it.

Split the work into **slices**. A slice is thin, works from end to end, and gives a result that somebody can see. "The new table" is not a slice. "With a template set, the email uses it" is one. Put first the slice that teaches the most about the risky part.

Done when the intent and the ordered slices are written down.

### 2. Find the use cases and the blast radius, in rounds

The two need each other. The request gives the new behavior, but only the blast radius shows what must stay the same. So go back and forth, for the current slice only:

1. Use `to-use-cases` for the new behavior.
2. Use `flow-explorer` on each concept that those cases change. Follow the code and the data: two places that never call each other can share a table.
3. For each place that it finds and no use case covers, add a **protect case**: a use case that says that this place still works as it does today. If the change cannot reach the place, write the reason instead.
4. If two actors can act on the same data at the same time, add a case for that. Two writers of one column can lose an update. A retry or a double click can do an action two times.
5. Repeat for the concepts that the new cases bring.

Follow only what the change can reach. Otherwise the rounds grow to the whole system. If the radius passes about 10 places, the slice is probably too big: split it.

Record each round: what you followed, and which cases it added.

Done when a round adds no new case, and each place in the radius has a case or a reason.

### 3. Look for what the rounds missed

A quiet round is not proof. An agent that does not see a place also does not see that it is missing.

If the session can start a fresh agent, give it only the request, the slice, and the code. Do not show it your cases. Ask it for its own list of use cases and of places that the change reaches, and for its answer to this: "This shipped, and the review found two bugs. What were they?" Then compare the lists. Check each difference in the code, and add what you missed. If something new came in, do one more round of step 2.

If there is no fresh agent, do it yourself from the request and the code before you read your own list again. Record that the check was your own.

Done when each difference is added, or rejected with a reason.

### 4. Choose the simplest way

The first idea is often not the simplest one. Compare two or three real ways to do it, before any code. This holds for a bug fix and for a feature.

A way must fit the codebase before it can win. These rules always hold:

- **It changes the right level.** Make the change in the part that owns the behavior, not where the symptom shows. A guard in one caller leaves the other callers broken. Name the part that owns it, and say why.
- **It follows the structure that is there.** Find a place where the codebase already does something of the same shape, and do it the same way. The change must read as if it was always there. Point to the example as `path:line`. If the codebase does it in more than one way, follow the one that the newer code uses, and say so.
- **It speaks the language of the project.** Name each thing with the word that the domain and the code already use for it. Find that word in the code near the change, its tests, its data, and the text that users see. If the project has a glossary, use it first. Do not bring a second word for a thing that has a name. When the request and the code use different words for one thing, use the word of the code, and write down the pair. When the code itself has two words, or a new concept has no name yet, propose one in step 5.
- **It invents no structure in silence.** If you find no example, say where you looked, and take each new pattern, layer, or dependency to the user in step 5.
- **It stays in the blast radius.** No refactor, rename, or cleanup that no use case needs. Such changes hide the real one from the reviewer. Put them in the report as ideas.

**Design rules** come on top. This is an injection point (see [Injection points](#injection-points)): the user, the project, or a skill can give a different set, such as the rules of a framework, or of one school of design. A set that is given replaces the default set below, unless it says that it adds to it. If a given rule goes against the structure that is there, say so in step 5, and let the user decide.

The default set:

- **Cohesion: keep together what changes together.** Put new code next to the code that it works with, not in a new general file such as "utils".
- **Coupling: keep apart what is apart.** Two parts that did not know about each other before must not know about each other after, unless a use case needs it.
- **One job for each part.** If you need "and" to say what a function or a class does, split it.
- **Reuse before you write.** Look for code that already does the job. But do not merge two pieces only because they look alike: merge them when they change for the same reason. A wrong abstraction ties together things that must change apart.

Of the ways that fit, choose the one with the least new code and the fewest new concepts that still passes each use case. Write in one or two sentences why the others lose.

Done when the choice, its reason, the part that owns the behavior, the example that it follows, and the set of design rules that you used are written down.

### 5. Ask the user, one time

Use `grill-me`. Bring the slices, the titles of the use cases, the way that you chose with the ways that lost, and all the open questions together, each with your recommendation. The user can push back on the design here, while a change of mind costs nothing. A choice that is hard to undo, or that other people depend on, such as a public API or a data format, is always a question. Facts are your work: ask only for decisions.

"Must this stay as it is today?" is a decision too. What the code does today can be a bug.

Wait for the answers, and update the use cases with them. If an answer changes a use case or the way, check that the way still fits, and that the blast radius is still complete.

Done when no use case of this slice has an open question, and the user agrees with the understanding. From here, work without the user.

### 6. Turn each use case into a test

Write at least one test for each use case, with the test tools that the project already uses. Put the ID of the use case where a reader finds it, such as in the name of the test. Run the tests before you change the code:

- **A test of new behavior must fail,** and for the correct reason: the behavior is missing, not a typo in the test.
- **A test of a protect case must pass.** Then show that it can fail: break the behavior for a moment, see the test fail, and undo the break. A test that cannot fail protects nothing.
- **A protect case that fails today** is a bug that was there before. Record it for the report. Do not fix it in silence, and do not change the test to accept it.

If a use case cannot have an automated test, write the exact check by hand, and put it in the report.

Done when each use case has a test with the expected result. These tests are the score of the build.

### 7. Build until the tests pass

Make it work first, then make it right. Run the tests of the slice often, and the existing tests of each place in the radius before you call it done.

- **Never weaken, skip, or delete a test to make it pass.** If a test is wrong, its use case is wrong: correct the use case first, and put the change in the report.
- **A surprise goes back to the use cases.** When the code shows something that no case covers, add the case and its test, and then fix it. Do not only patch it: the next change would break it again.
- **Stop when you are stuck.** After three different tries with no more tests passing, stop. Report what you tried and what blocks you.
- **Stop for a decision that only the user can make.** Ask one short question, with your recommendation. Record it: each one is a question that step 5 missed.

When the tests pass, read the full diff one time as a reviewer who did not write it. Remove what no use case needs.

Done when each test of the slice passes, and nothing that passed before now fails.

### 8. Take the next slice

Go back to step 2 with what this slice taught you. Change the slices that are left if they no longer fit. Ask the user only what is new. If there is nothing new to ask, go on.

Done when no slice is left.

### 9. Review with fresh eyes (only "with review")

Skip this step in the default mode.

The agent that wrote the code believes in it. So when all the slices are done, give a fresh agent the request, the use cases, and the full diff. Do not give it your reasons for the design. Its task is to break the change, not to comment on it:

- **A finding counts only when a run proves it:** a failing test, or a command with its output that breaks a use case or the request. "No findings" is a good result.
- **A doubt that it cannot prove** goes to the user in the report, as a place to look at. Do not change the code for it.
- **Leave out style and taste.**

For each finding, run its proof yourself. If it holds, add the use case and the test, and then fix it, as in step 7. After the fixes, do one more review of what changed, and then stop.

If the session cannot start a fresh agent, review the diff yourself with the same rules, and record that the check was your own.

Done when each proven finding has a test that passes, and nothing that passed before now fails.

## At the end

Give the user a short report:

- **The result:** done, or not done and why. Give the number of use cases, and how many have a passing test.
- **The way you chose,** why the others lost, and the rules or skills that were injected, each with its step.
- **What was missed at first:** each surprise during the build, each case that only step 3 found, and each time the user had to step in, with the reason. This is how the user improves the skills, so be honest and exact.
- **The review:** not run, or the findings that were proven and fixed, and the doubts that nobody could prove.
- **Bugs that were there before.**
- **Not verified:** each check that you could not run, each step that you did without its skill, and whether a fresh agent or you did step 3 and step 9.
