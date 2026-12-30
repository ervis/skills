---
name: brainstorm
description: Explores what the user does not know yet about a fuzzy idea, a plan, or a problem, and maps what needs deciding, finding out, or designing before any planning starts. Use when the user wants to brainstorm, make or rank questions, scope research, run a pre-mortem on a plan, find risks or assumptions, get unstuck, find a root cause, or look at a decision from all sides. Also use when the user names a framework - starbursting, question formulation (QFT), question burst, pre-mortem, assumption mapping, 5 whys, or six thinking hats. Saves the result as one markdown file.
---

# Brainstorm

If the `simple-english` skill is available, follow it for everything you write for the user. It gives you the words: plain ones. For the questions, [How to word a question](#how-to-word-a-question) gives you the way to explain, and a clear sentence comes before a short one.

The goal of a brainstorm is to explore what the user does not know yet. The user walks in with a fuzzy idea, and walks out with a map of what is open: what needs deciding, what needs finding out, and what needs designing. The brainstorm asks, and the work that comes next answers. Its value is that every question is on the table early.

Some frameworks have a smaller goal: 5 whys ends in a cause, and six thinking hats ends in a recommendation.

## Arguments

| Argument | What it is | Default |
|---|---|---|
| `subject` | A goal, a plan, a problem, or a decision | None. Ask the user for it. |
| `location` | Where to save the file. The user, or the skill that called this one, gives it. | The current directory |

When an argument has a default, use it and go on.

## Returns

This skill writes exactly one file:

| File | When | What it holds |
|---|---|---|
| `brainstorm-<topic>-draft-<yy-mm-dd>.md` | From the first step, until the brainstorm is done | The output of each step so far, and the next step |
| `brainstorm-<topic>.md` | At the end. The draft gets this name. | The result at the top, then the output of each step |

The result depends on the framework:

| Framework | The result |
|---|---|
| Starbursting | The questions, grouped by who, what, where, when, why, and how |
| QFT | The best questions, each with its reason, and what they are for. Three, unless the user asks for more. |
| Question burst | The questions that show the problem in a new way, and one or two next steps |
| Pre-mortem | The causes of failure, ranked, with an action or a question for each top cause |
| Assumption mapping | A table of assumptions, with a test or a question for each important one that has little evidence |
| 5 whys | A chain or a tree of causes, with a fix for each root cause |
| Six thinking hats | The output of each hat, and a recommendation or what is still unknown |
| [Scope research](#scope-research) | The questions, grouped by what they need: `decide`, `find out`, and `design`. Each one has its reason and the questions that it is related to. Then what is already known, with sources. |

The result is the input for a scope, a design, or a plan.

## 1. Pick the framework

If the user names a framework, use it. Otherwise, find what the user wants to do in the table. Then read the reference for that framework.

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

To scope research, use three frameworks. See [Scope research](#scope-research).

Done when you tell the user the framework name and why it fits, in one sentence.

## 2. Do the brainstorm with the user

Do the steps in the reference. The user gives judgment and context. You give the structure and the pace. You also find the facts that you can look up yourself.

When a step makes a list, such as questions, causes, or assumptions, finish the list first, and judge it after. Ideas come more easily while judgment waits.

**Save a draft as you go.** A user can leave at any time, and the draft keeps the work. So create the draft when the first step has its output, and update the same file after each step. Name it `brainstorm-<topic>-draft-<yy-mm-dd>.md`. `<topic>` is a short dash-case name for the subject, and the date is the day that the draft started.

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

> Before you ask anything, get oriented. Work out what this problem touches, and what is already known about things like it: what they do, what they need before they start, how they work, how they are operated, how they break, how they change over time, and what is left to do when they end. Let that shape your questions. Ask only what the research leaves open.

This is a steer: you choose how to get oriented. People bring their experience to a brainstorm. You have much of that knowledge too, so bring it, also when the brief is short.

Research needs questions from more than one side, so three frameworks make questions:

| Framework | The questions that it makes |
|---|---|
| Starbursting | What do we not know? |
| Pre-mortem | How can the work fail? |
| Assumption mapping | What do we believe with no proof? |

1. **Get the context first.** Ask the user for the goal, the limits, and what they know already. Write it as a short brief.
2. **Get oriented,** as the steer says. Write what you find in the draft, under `## What is already known`. Write facts, each with its source, on every part of the steer. For "what they do", list all of it, the plain parts too: what is in your notes becomes a question.
3. **Do the three frameworks, one after the other.** Start each one fresh, from the brief and the facts, so that each one brings its own angle. Write the result of each one as questions. Where a framework found a reason to care, such as a cause of failure or a belief with no proof, write it next to the question.
4. **Tag each question,** and note which questions are coupled. See [The tags](#the-tags).
5. **Group the questions by tag** for the result. See [The form of the result](#the-form-of-the-result).

Keep every question, and link the ones that touch the same topic. When you reword one to make it clearer, keep what it asks. Two questions about one topic can ask different things. "How can the import fail?" asks for the causes, and "What do we do when the import fails?" asks for the response. Both stay.

Done when each question has a tag, the coupled questions point to each other, and the file has the questions and what is already known.

#### The tags

Sort the questions by what they need. Is there an answer to find, a choice to make, or something to work out?

| Tag | What it needs | Who takes it next |
|---|---|---|
| `find out` | An answer that somebody has to go and get. Say where to look: in public, or in the world of the user, such as their code, their data, or their team. | Research |
| `decide` | A choice that only the user can make | An interview with the user |
| `design` | A way to build it. The options are technical. | The design work |

When the answer to one question can change the answer to another, write "Related to" on both. Keep the links for these cases, so that each link means something. Decisions and designs change each other, so the work that comes next chooses the order and the answers.

#### How to word a question

Ask it plainly, the way you would say it out loud: "What will you use this for? Emails?"

Ask one thing, and name the actual thing. Ask it so that it still makes sense when your guess is wrong: "How does the app find out who sent a request?" Explain each special word once, in a short list at the top of the file.

Then say why it matters. Write the reason fresh: say only what happens, and to whom.

- `decide` When an order has already shipped, can the customer still cancel it, or do they have to send it back?
  - Why it matters: if they can cancel, the shop pays for the return. If they send it back, the customer pays, and some will complain.
- `find out` How many customers cancel after they paid, in a normal month?
  - Why it matters: for five, one person can do it by hand. For five hundred, the shop needs a cancel button.
  - Find it in: last month's orders. With no orders yet, make a guess, and mark it as a guess.
- `design` When the payment service is down, how does a customer who cancelled still get the money back?
  - Why it matters: the customer sees "cancelled", gets no money, and calls support.

At the end, do a cold read: read each question as someone who has only this file. Reword it until that reader knows what to do next.

#### The form of the result

The reader needs to know what a question asks for. So the result holds the special words, the questions, what is already known, and the brief. Each question is in the file one time.

Use this form exactly, because another skill can read the file:

```markdown
## Words

- **Return:** the customer sends the parcel back to the shop.

## Decide

- **Q1** `decide` When an order has already shipped, can the customer still cancel it, or do they have to send it back?
  - Why it matters: if they can cancel, the shop pays for the return. If they send it back, the customer pays, and some will complain.
  - Related to: Q3

## Find out

- **Q2** `find out` How many customers cancel after they paid, in a normal month?
  - Why it matters: for five, one person can do it by hand. For five hundred, the shop needs a cancel button.
  - Find it in: last month's orders

## Design

- **Q3** `design` When the payment service is down, how does a customer who cancelled still get the money back?
  - Why it matters: the customer sees "cancelled", gets no money, and calls support.
  - Related to: Q1

## What is already known

## Brief
```

Number the questions Q1, Q2, Q3, and so on, through the whole file. Write a line only when it says something.

## 3. Give the result to the user

Give the result in the form that [Returns](#returns) shows for the framework.

Then finish the file. Put the result at the top, under `## Result`, and remove the "Next step" line. Rename the draft to `brainstorm-<topic>.md`. If a file with that name exists, ask the user before you replace it.

If the session has read-only files, give the full text in the conversation, and say that the conversation is its only copy.

Done when the user has the result, and knows where the file is.
