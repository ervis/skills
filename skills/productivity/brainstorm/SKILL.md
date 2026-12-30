---
name: brainstorm
description: Run a structured brainstorm with the user. Pick the framework that fits the situation - starbursting, question formulation (QFT), question burst, pre-mortem, assumption mapping, 5 whys, or six thinking hats. Use when the user wants to brainstorm, make or rank questions, scope research, test a plan, find risks or assumptions, get unstuck, find a root cause, or look at a decision from all sides. Also use when the user names one of these frameworks.
---

# Brainstorm

If the `simple-english` skill is available, follow it for everything you write for the user.

Run a structured brainstorm with the user, with the framework that fits what the user wants.

## Input and output

- **The subject.** A goal, a plan, a problem, or a decision. If the user gives none, ask for it.
- **The location.** Where to save the file. Use the location that the user, or the skill that called this one, gives. If there is none, use the current directory, and do not ask.
- **The output.** One markdown file with the result. This skill changes nothing else.

## 1. Pick the framework

If the user names a framework, use it. If not, find what the user wants to do in the table. Then read the reference for that framework.

| The user wants to | Framework | Reference |
|---|---|---|
| Find all the unknowns about a goal before work starts | Starbursting | [starbursting](references/starbursting.md) |
| Make a long list of questions shorter and keep the best | QFT | [question-formulation-technique](references/question-formulation-technique.md) |
| Get unstuck, or see a problem in a new way | Question burst | [question-burst](references/question-burst.md) |
| Find how a plan can fail before it starts | Pre-mortem | [pre-mortem](references/pre-mortem.md) |
| Find which beliefs in a plan to test first | Assumption mapping | [assumption-mapping](references/assumption-mapping.md) |
| Find the root cause of a problem or a habit | 5 whys | [five-whys](references/five-whys.md) |
| Look at a decision from all sides | Six thinking hats | [six-thinking-hats](references/six-thinking-hats.md) |

If two frameworks fit, pick one, and name the other as a possible next step. If none fits, ask the user what the result must help them do, then pick again.

To scope research, use four frameworks in this sequence. They all add to one list of questions:

1. Starbursting makes the first list of questions.
2. Pre-mortem adds questions about how the work can fail.
3. Assumption mapping adds questions about beliefs that have no proof.
4. QFT ranks the questions and keeps the most important.

QFT comes last here, also when a reference says to use it earlier, because it must rank the full list. After each framework, ask the user if they want to continue. If the user stops early, go to QFT with the list that you have.

Done when you tell the user the framework name and why it fits, in one sentence.

## 2. Do the brainstorm with the user

Do the steps in the reference. The user gives judgment and context. You give the structure and the pace. You also find the facts that you can look up yourself.

When a step makes a list, such as questions, causes, or assumptions, finish the list before you judge it or answer it. Early judgment stops ideas, and the frameworks exist to prevent that.

**Save a draft as you go.** A user can leave at any time, and you get no turn to save after that. So create the draft when the first step has its output, and update the same file after each step. Name it `brainstorm-<topic>-draft-<yy-mm-dd>.md`. `<topic>` is a short dash-case name for the subject, and the date is the day that the draft started.

```markdown
# Brainstorm: <subject>

- **Framework:** <name>, because <why it fits>
- **Next step:** <the step to do next>

## <Step name>
<the output of the step>
```

If the location already has a draft for the subject, ask the user if you continue it. To continue, start at its "Next step".

Done when each step in the reference has its output, and the draft holds all of them.

## 3. Give the result to the user

Give the result in the form that the framework makes. This can be a list of questions, a ranked table, or a chain of causes.

Then finish the file. Put the result at the top, under `## Result`, and remove the "Next step" line. Rename the draft to `brainstorm-<topic>.md`. If a file with that name exists, ask the user before you replace it.

If you cannot write files in this session, give the full text in the conversation, and say that it is not saved.

Done when the user has the result, and knows where the file is.
