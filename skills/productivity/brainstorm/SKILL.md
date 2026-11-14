---
name: brainstorm
description: Run a structured brainstorm with the user. Pick the framework that fits the situation - starbursting, question formulation (QFT), question burst, pre-mortem, assumption mapping, 5 whys, or six thinking hats. Use when the user wants to brainstorm, make or rank questions, scope research, test a plan, find risks or assumptions, get unstuck, find a root cause, or look at a decision from all sides. Also use when the user names one of these frameworks.
---

# Brainstorm

If the `simple-english` skill is available, follow it for everything you write for the user.

Read `~/.config/ervis-skills/settings.toml` at the start, unless you read it already in this session. If it is not there, go on without it. In this skill, `<section.key>` is a value from that file: for example, `<paths.data>` is the `data` key of `[paths]`.

TODO skill, 2026-09-27. Not built yet.

## 1. Pick the framework

Find what the user wants to do in the table. Then read the reference for that framework.

| The user wants to | Framework | Reference |
|---|---|---|
| Find all the unknowns about a goal before work starts | Starbursting | [starbursting](references/starbursting.md) |
| Make a long list of questions shorter and keep the best | QFT | [question-formulation-technique](references/question-formulation-technique.md) |
| Get unstuck, or see a problem in a new way | Question burst | [question-burst](references/question-burst.md) |
| Find how a plan can fail before it starts | Pre-mortem | [pre-mortem](references/pre-mortem.md) |
| Find which beliefs in a plan to test first | Assumption mapping | [assumption-mapping](references/assumption-mapping.md) |
| Find the root cause of a problem or a habit | 5 whys | [five-whys](references/five-whys.md) |
| Look at a decision from all sides | Six thinking hats | [six-thinking-hats](references/six-thinking-hats.md) |

To scope research, use four frameworks in this sequence:

1. Starbursting makes the first list of questions.
2. Pre-mortem adds questions about how the work can fail.
3. Assumption mapping adds questions about beliefs that have no proof.
4. QFT ranks the questions and keeps the most important.

Done when you tell the user the framework name and why it fits, in one sentence.

## 2. Do the brainstorm with the user

Do the steps in the reference. The user gives judgment and context. You give the structure and the pace. You also find the facts that you can look up yourself.

Keep the first phase for ideas only. Give no answers and no opinions in that phase. Each framework exists to stop early judgment.

Done when each step in the reference has its output.

## 3. Give the result to the user

Give the result in the form that the framework makes. This can be a list of questions, a ranked table, or a chain of causes.

Then save it as a note in the vault, under a `brainstorm` folder. The vault location is in `$AGENT_NOTES_DIR`. If that variable is unset, ask the user for the vault location first. Name the file `brainstorm-<topic>.md`, where `<topic>` is a short dash-case name for what the brainstorm was about.

If the brainstorm did not finish all its steps, name the file `brainstorm-<topic>-draft-<yy-mm-dd>.md` instead, using today's date. Move it to the plain `brainstorm-<topic>.md` name once the brainstorm is done.
