---
name: brainstorm
description: Run a structured brainstorm with the user, and save the result as one markdown file - tagged questions, risks, assumptions to test, root causes, or a decision, by the framework. Pick the framework that fits the situation - starbursting, question formulation (QFT), question burst, pre-mortem, assumption mapping, 5 whys, or six thinking hats. Use when the user wants to brainstorm, make or rank questions, scope research, test a plan, find risks or assumptions, get unstuck, find a root cause, or look at a decision from all sides. Also use when the user names one of these frameworks.
---

# Brainstorm

If the `simple-english` skill is available, follow it for everything you write for the user.

The goal of a brainstorm is to explore what the user does not know yet. The user walks in with a fuzzy idea, and walks out with a map of what is open: what needs deciding, what needs finding out, and what needs designing. The brainstorm does not answer the questions. It makes sure that nobody is surprised later by a question that nobody asked.

Some frameworks have a smaller goal: 5 whys ends in a cause, and six thinking hats ends in a decision.

## Arguments

| Argument | What it is | Default |
|---|---|---|
| `subject` | A goal, a plan, a problem, or a decision | None. Ask the user for it. |
| `location` | Where to save the file. The user, or the skill that called this one, gives it. | The current directory |
| `research` | `shared`: you do the research one time, and all the agents get it. `independent`: each agent does its own research, and sees nobody else's. The user sets it with "with independent research". | `shared` |

When an argument has a default, use it with no question to the user.

`research` applies only to [Scope research](#scope-research). `shared` costs less, and the user can check the research in the file. `independent` costs more, and keeps the angles apart, because agents that start from the same notes can end at the same questions.

## Returns

This skill writes one file, and changes nothing else:

| File | When | What it holds |
|---|---|---|
| `brainstorm-<topic>-draft-<yy-mm-dd>.md` | From the first step, until the brainstorm is done | The output of each step so far, and the next step |
| `brainstorm-<topic>.md` | At the end. The draft gets this name. | The result at the top, then the output of each step |

The result depends on the framework:

| Framework | The result |
|---|---|
| Starbursting, QFT | The three best questions, each with its reason, and what they are for |
| Question burst | The questions that show the problem in a new way, and one or two next steps |
| Pre-mortem | The causes of failure, ranked, with an action or a question for each top cause |
| Assumption mapping | A table of assumptions, with a test or a question for each important one that has little evidence |
| 5 whys | A chain or a tree of causes, with a fix for each root cause |
| Six thinking hats | The output of each hat, and the decision or what is still unknown |
| [Scope research](#scope-research) | The full list of questions, each with a tag (`fact`, `decide`, or `design`) and the questions that it is related to, and what is already known, with sources |

The result is not a scope, a design, or a plan. It is the input for them.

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

To scope research, use four frameworks. See [Scope research](#scope-research).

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

### Scope research

> Before you ask anything, get oriented. Work out what this problem touches, and what is already known there: the usual designs, and the usual ways they fail. Let that shape your questions. Don't ask what you could have known.

This is a steer, not a recipe: whoever does the research chooses how to get oriented. People bring their experience to a brainstorm. An agent has much of that knowledge too, but a short brief does not make it use it.

Research needs questions from more than one side, so three frameworks make questions, and QFT improves them:

| Framework | The questions that it makes |
|---|---|
| Starbursting | What do we not know? |
| Pre-mortem | How can the work fail? |
| Assumption mapping | What do we believe with no proof? |

1. **Get the context first.** Ask the user for the goal, the limits, and what they know already. Write it as a short brief. The agents of the next step cannot ask the user.
2. **Get oriented,** as the steer says. The `research` argument decides who does it:
   - `shared`: you do it one time, before the agents start. Write what you find in the draft, under `## What is already known`. Write only facts, each with its source: the tools that exist, the usual designs, and how they fail. Leave out questions and opinions, because they would pull all the agents to the same angle.
   - `independent`: each agent does it alone. It returns its facts with its questions, and you put them under `## What is already known` after all the agents finish.
3. **Run each of the three frameworks in its own fresh agent,** at the same time if the session can. An agent that sees an earlier list repeats it in other words. A fresh agent thinks from the start. Give each one only the brief, the reference of its framework, and the steer above, word for word. With `shared`, add the section "What is already known". Ask it to do the steps alone, to stop before a step that hands off to a different framework, and to return its result as questions.
4. **Merge the lists.** Join the questions that ask the same thing, and write next to each question which frameworks found it. A question that two frameworks found is often important. Save the merged list in the draft.
5. **Improve the list with QFT.** Use the merged list as its list of questions. Start at the step that marks the questions, and stop before the step that chooses the best three. A fixed number cuts questions that matter.
6. **Tag each question,** and note which questions are coupled. See [The tags](#the-tags). Keep the full list.

If the session cannot start fresh agents, do the three frameworks one after the other yourself, each from the brief and not from the earlier lists. The research is then always `shared`. Tell the user that you did it this way, because the lists can then repeat each other.

Done when each question has a tag, the coupled questions point to each other, and the file has the full list and what is already known.

#### The tags

Sort the questions by what they need, not by who found them. Is there an answer to find, a choice to make, or something to work out?

| Tag | What it needs | Who takes it next |
|---|---|---|
| `fact` | An answer that exists. Say where it can be found: in public, or in the world of the user, such as their code, their data, or their team. | Research |
| `decide` | A choice that only the user can make | An interview with the user |
| `design` | A way to build it. The options are technical. | The design work |

When the answer to one question changes another, write "Related to" on both. Do not put them in an order: decisions and designs change each other, and the order is a judgment for the work that comes next.

```markdown
- **Q4** `decide` May a customer cancel an order that is paid? Related to: Q9
- **Q9** `design` How does a cancel give the money back? Related to: Q4
```

Do not answer the questions here.

## 3. Give the result to the user

Give the result in the form that [Returns](#returns) shows for the framework.

Then finish the file. Put the result at the top, under `## Result`, and remove the "Next step" line. Rename the draft to `brainstorm-<topic>.md`. If a file with that name exists, ask the user before you replace it.

If you cannot write files in this session, give the full text in the conversation, and say that it is not saved.

Done when the user has the result, and knows where the file is.
