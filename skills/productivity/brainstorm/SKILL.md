---
name: brainstorm
description: Run a structured brainstorm with the user using a proven framework - starbursting, question formulation (QFT), question burst, pre-mortem, assumption mapping, 5 whys, or six thinking hats - picked to fit the situation. Use when the user wants to brainstorm, generate or prioritise questions, scope research, stress-test a plan, find risks or assumptions, get unstuck or reframe a problem, find a root cause, or weigh a decision from every angle, or names any of these frameworks.
---

# Brainstorm

If the `simple-english` skill is available, follow it for everything you write for the user.

TODO skill, 2026-09-27. Not built yet.

## 1. Pick the framework

Match what the user is trying to do to a framework, then read its reference.
Done when the framework is named to the user with one line on why it fits.

| The user wants to | Framework | Reference |
|---|---|---|
| Map everything unknown about a goal before acting | Starbursting | [starbursting](references/starbursting.md) |
| Cut a long list of questions down to the few that matter | QFT | [question-formulation-technique](references/question-formulation-technique.md) |
| Get unstuck, reframe a problem that keeps circling | Question burst | [question-burst](references/question-burst.md) |
| Find how a plan will fail before it starts | Pre-mortem | [pre-mortem](references/pre-mortem.md) |
| Find which beliefs under a plan to test first | Assumption mapping | [assumption-mapping](references/assumption-mapping.md) |
| Find the root cause of a problem or a habit | 5 whys | [five-whys](references/five-whys.md) |
| Weigh a decision from every angle | Six thinking hats | [six-thinking-hats](references/six-thinking-hats.md) |

For scoping research (the most common case: "what questions do we need to
answer?"), chain three: **starbursting** to generate, then **pre-mortem** and
**assumption mapping** to add the questions risk exposes, then **QFT** to
prioritise.

## 2. Run it with the user

Follow the reference's steps. The user brings judgment and context; the agent
brings the structure, the pace, and the facts it can look up itself. Keep the
generating phase free of answers: judging too early is what every one of these
frameworks exists to prevent.

Done when every step in the reference has produced its output.

## 3. Hand back

Give the user the result in the shape the framework produces (a question list,
a ranked table, a cause chain), and offer to save it where the user wants it.

## To research before building

- Whether one router skill triggers as reliably as seven separate ones, given
  the long description.
- How each framework adapts to one agent plus one user, since most were
  designed for groups (see each reference's own research list).
- Whether the research-scoping chain should be its own step rather than a
  paragraph, since it is the main use.
