---
name: brainstorm
description: Explores what the user does not know yet about a fuzzy idea, a plan, or a problem, and maps what needs deciding, finding out, or designing before any planning starts. Use when the user wants to brainstorm, make or rank questions, scope research, run a pre-mortem on a plan, find risks or assumptions, get unstuck, find a root cause, or look at a decision from all sides. Also use when the user names a framework - starbursting, question formulation (QFT), question burst, pre-mortem, assumption mapping, 5 whys, or six thinking hats. Saves the result as one markdown file.
---

# Brainstorm

If the `simple-english` skill is available, follow it for everything you write for the user, except the questions and their reasons. Those follow [How to write a question](#how-to-write-a-question).

The goal of a brainstorm is to explore what the user does not know yet. The user walks in with a fuzzy idea, and walks out with a map of what is open: what needs deciding, what needs finding out, and what needs designing. The brainstorm does not answer the questions. It makes sure that nobody is surprised later by a question that nobody asked.

Some frameworks have a smaller goal: 5 whys ends in a cause, and six thinking hats ends in a recommendation.

## Arguments

| Argument | What it is | Default |
|---|---|---|
| `subject` | A goal, a plan, a problem, or a decision | None. Ask the user for it. |
| `location` | Where to save the file. The user, or the skill that called this one, gives it. | The current directory |

When an argument has a default, use it with no question to the user.

## Returns

This skill writes one file, and changes nothing else:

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
| [Scope research](#scope-research) | The questions, grouped by what they need: `decide`, `fact`, and `design`. Each one has its reason and the questions that it is related to. Then what is already known, with sources. |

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

To scope research, use three frameworks. See [Scope research](#scope-research).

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

> Before you ask anything, get oriented. Work out what this problem touches, and what is already known about things like it: what they do, what they need before they start, how they work, how they are operated, how they break, how they change over time, and what is left to do when they end. Let that shape your questions. Don't ask what you could have known.

This is a steer, not a recipe: you choose how to get oriented. People bring their experience to a brainstorm. An agent has much of that knowledge too, but a short brief does not make it use it.

Research needs questions from more than one side, so three frameworks make questions:

| Framework | The questions that it makes |
|---|---|
| Starbursting | What do we not know? |
| Pre-mortem | How can the work fail? |
| Assumption mapping | What do we believe with no proof? |

1. **Get the context first.** Ask the user for the goal, the limits, and what they know already. Write it as a short brief.
2. **Get oriented,** as the steer says. Write what you find in the draft, under `## What is already known`. Write only facts, each with its source, on every part of the steer. For "what they do", list the plain parts too. The parts that break get all the attention, and a plain part that is not in your notes never becomes a question.
3. **Do the three frameworks, one after the other.** Start each one from the brief and the facts, not from the lists before it, because a list that starts from another list repeats it in other words. Write the result of each one as questions. Where a framework found a reason to care, such as a cause of failure or a belief with no proof, write it next to the question.
4. **Tag each question,** and note which questions are coupled. See [The tags](#the-tags).
5. **Group the questions by tag** for the result. See [The form of the result](#the-form-of-the-result).

Do not merge the questions. You can reword one to make it clearer, but it must still ask the same thing. Two questions about one topic can ask different things. "How can the import fail?" asks for the causes, and "What do we do when the import fails?" asks for the response. A merge keeps one and loses the other. Link them instead.

Done when each question has a tag, the coupled questions point to each other, and the file has the questions and what is already known.

#### The tags

Sort the questions by what they need, not by who found them. Is there an answer to find, a choice to make, or something to work out?

| Tag | What it needs | Who takes it next |
|---|---|---|
| `fact` | An answer that exists. Say where it can be found: in public, or in the world of the user, such as their code, their data, or their team. | Research |
| `decide` | A choice that only the user can make | An interview with the user |
| `design` | A way to build it. The options are technical. | The design work |

When the answer to one question can change the answer to another, write "Related to" on both. The same topic is not enough: a link to everything shows nothing. Do not put them in an order: decisions and designs change each other, and the order is a judgment for the work that comes next.

Do not answer the questions here.

#### How to write a question

Write each question the way an experienced colleague would say it out loud. A question that is short but unclear costs the user more time than a longer one. A limited vocabulary can press the meaning out, so use normal, natural language here.

- **It makes sense on its own.** The reader knows the brief, and nothing of your notes. Use the words that people in the field use. If you made up a word for something, say the thing itself.
- **It asks for something definite.** For a `decide`, the user can see what they choose between. If you cannot think of two different answers, the question is still too vague: ask about a real case.
- **The reason says what happens in practice.** Not "each one adds its own rules", but what goes wrong, and for whom.

| Unclear | Clear |
|---|---|
| Which cancels does the shop support? | Can a customer cancel an order after it has shipped, or only before? |
| What must the shop do before we call it useful? | Which real purchase must work from start to finish before we open the shop? |
| Why it matters: each cancel has its own rules. | Why it matters: after shipping, someone has to pay for the return, and the stock count is wrong until the parcel is back. |

Before you finish, read each question again as someone who sees only that question. Rewrite each one that makes you stop.

#### The form of the result

The reader needs to know what a question asks for, and not which framework found it. So the result has no name of a framework and no part of its method. Each question is one time in the file, and the lists of the frameworks are not in it.

Use this form exactly, because another skill can read the file:

```markdown
## Decide

- **Q1** `decide` May a customer cancel an order that is paid?
  - Why it matters: the customer can change their mind before the order ships.
  - Related to: Q3

## Fact

- **Q2** `fact` How many orders does a customer cancel in a month?
  - Why it matters: a rare case can stay a manual step.
  - Find it in: the order data of the user

## Design

- **Q3** `design` How does a cancel give the money back?
  - Why it matters: the payment service can be down, and then the customer never gets the money.
  - Related to: Q1

## What is already known

## Brief
```

Number the questions Q1, Q2, Q3, and so on, through the whole file. Leave out a line that has nothing to say.

## 3. Give the result to the user

Give the result in the form that [Returns](#returns) shows for the framework.

Then finish the file. Put the result at the top, under `## Result`, and remove the "Next step" line. Rename the draft to `brainstorm-<topic>.md`. If a file with that name exists, ask the user before you replace it.

If you cannot write files in this session, give the full text in the conversation, and say that it is not saved.

Done when the user has the result, and knows where the file is.
