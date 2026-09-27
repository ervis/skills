---
name: qrspi-question
description: First step of the QRSPI workflow. Turns a task into neutral research questions with the clean room method. You know the goal. The researcher must not know it. questions.md is the only thing that crosses the wall. The skill finds the areas of the code that the task affects. It asks a fixed set of facets for each area. It tests the questions for goal leaks. After research, it grades the answers and writes follow-up questions for weak answers, inside a round budget. It reads task.md from the task directory and writes questions.md for the qrspi-research step. Use it to start a QRSPI run, after qrspi-research, or when the user says "qrspi", "start qrspi", "qrspi question", "/qrspi-question", "make the research questions", "follow up on the research", or "turn this task into research questions".
---

# QRSPI Question

## Dependencies

- **`simple-english`** (required). Follow it for all text that you write for the user. You can find it in `skills/productivity/` of this repository. If it is not available, stop. Tell the user to install it.
- **`codebase-locator`** (required). This agent does the scan in step 2. You can find it in the `agents/` directory of this repository. If it is not available, stop. Tell the user to install it.

This is the first step of QRSPI: Question, Research, Design, Structure, Plan, Implement.

## The clean room

This step uses the clean room method. Companies used this method to copy a product legally. A dirty team studies the original product and writes a spec. A clean team never sees the original product. The clean team builds only from the spec. A reviewer makes sure that the spec contains nothing from the original product.

In QRSPI:

| Clean room | QRSPI |
|---|---|
| Dirty team | You. You know the goal. |
| The spec | `questions.md`. It is the only thing that crosses the wall. |
| The reviewer | The leak test. |
| Clean team | The researcher. It never sees the goal. |

Why: a researcher who knows the goal finds the facts that support the goal. That researcher misses the other facts. A researcher who does not know the goal cannot bend the facts. You must know the goal. Only the goal tells you which facts are necessary. Only the goal tells you which answers are strong enough.

## Input

The user starts the skill like this: `qrspi-question <task-dir> [max-rounds]`. For example: `qrspi-question ~/wiki/rate-limit`.

- **`<task-dir>`.** The first argument. This is the directory for all files of this task. If the user does not give it, ask for it.
- **`[max-rounds]`.** Optional. This is the maximum number of research rounds. The count includes the first round. The default is 3. This value comes from experience, not from a rule. If real runs show a better value, change it. This value is a safety limit on cost, not a target. Never go past it. If the answers are strong, stop earlier (F3).
- **`<task-dir>/task.md`.** This file tells what the user wants. It can have any form: a few lines, a ticket, or a link to an issue. If it does not exist, tell the user to write it. Do not change it.
- **`<task-dir>/research.md`.** This file has the answers from `qrspi-research`. It exists only after a research round.

## Which round

- **`research.md` does not exist.** Do the first round: steps 1 to 9.
- **`research.md` exists.** Do a follow-up round. See "Follow-up round" below.

# First round

## 1. Find the concepts

Make a list of the concepts that the task names or needs. For example, take the task "rate limit the public API per plan". Its concepts are: public API requests, client identity, plans, shared storage, and how other systems limit rates.

A concept does not stand alone. It connects to other things in many ways. For example:

- **Lifecycle.** It changes state over time.
- **Ownership.** Other records own it or depend on it. For example, a saved report belongs to a member. When the member is suspended or deleted, something happens to the report.
- **Producer and consumer.** It writes data that other code reads, or it reads data that other code writes. For example, the new feature writes to the table of concept A. Concept B reads that table, but no code in A calls B.
- **Cascade.** A change to it causes a change somewhere else. For example, a foreign key with `ON DELETE CASCADE` deletes the rows of B when a row of A is deleted. Triggers, callbacks, and events can also cause cascades.

Some connections, for example producers, consumers, and cascades, are frequently not in the calls between the code. Thus a search that follows calls does not find them. Step 2 finds their code, and step 3 asks about the connections.

If the task is too vague for this list, stop. Ask the user to make the task clearer. Do not guess.

Done when each concept is a short noun phrase.

## 2. Find the affected areas

For each concept, find its location in the code. Use `codebase-locator`. Get only paths and names. Do not read the code to learn how it works. That work is research.

Each location that you find is an affected area. In this skill, "area" always means an affected area. Some concepts are not in the code, for example how other systems do something. Such a concept is a web area.

Then find the blind spots: related areas that no concept names. Use `codebase-locator` to search for:

- **Neighbors.** Code next to each area.
- **Producers and consumers.** Code that uses the names of the data stores of each area. Data stores are, for example, tables, columns, files, caches, or queues.
- **Cascades.** Foreign keys, triggers, callbacks, and event handlers that use the names of these data stores. Look in the schema, the migrations, and the model definitions.

Add each blind spot as an area. Mark it as a blind spot.

Done when each concept has one or more areas.

## 3. Ask the facets for each area

For each area, write the questions from this checklist. Do not ask only the questions that the goal makes you think of.

For a code area:

| Facet | Question shape |
|---|---|
| Flow | How does control get to it? Where does control go next? |
| Contracts | What calls it? What does it call? |
| Data | Which data does it read or write? Where does it keep the data? |
| Data relationships | How does its data relate to other data? For example: foreign keys, associations, join tables, or copies of the same data in other places. |
| Producers and consumers | Which other code writes the data that it reads? Which other code reads the data that it writes? |
| Lifecycle | Which states can it have? What moves it from one state to the next state? What runs at each change, for example callbacks, jobs, events, or emails? |
| Ownership | Which records own it? Which records depend on it? What happens to it when these records change state? For example, the records are suspended, deleted, merged, or moved to another plan. |
| Cascades | What else changes when it changes or is deleted? For example: database cascades, triggers, callbacks, or events. |
| Invariants | What must always be true here? Which code makes sure of it? For example: soft delete, audit trails, or records that must not change. |
| Config | Which settings or environment values change what it does? |
| Limits | Which limits apply? For example: sizes, rates, timeouts, or dependencies on other services. |
| Assumptions | What does the code accept as true without a check? For example: state, users, or input. |
| Errors | What happens when it fails? What happens at the edge cases? |
| Tests | Which tests check it now? |
| Precedent | Is there a similar feature? How did the team build it? |

For a web area:

| Facet | Question shape |
|---|---|
| Options | Which approaches or tools exist? |
| Trade-offs | What do their docs say about the costs and limits of each option? |
| Standards | Which specs or standards apply? |
| Use | Which known systems use which option? |

Skip a facet only when it clearly does not apply to the area. All facets are necessary for two reasons:

- You get the facts that the goal did not make you think of.
- Each area gets the same facets. Thus the researcher cannot see which facet is important to you.

Done when each area has a question for each facet that applies.

## 4. Merge and split

- **Merge** two questions when they send the researcher to the same code.
- **Split** a question when it asks about two things that are not related.

Do not merge or split to get a specific number. The number of questions is a result, not a target.

Done when no two questions overlap and each question asks about one thing.

## 5. Write each question neutrally

- **Describe. Do not propose.** "How does X work?" is correct. "How should we change X?" is not correct.
- **Ask about all the options.** "What shared storage does the app use?" is correct. "Can we use Redis?" is not correct.
- **Do not put an assumed fact in the question.** "Where does the app check API keys?" assumes that the app checks API keys. "How does the app find out who sent a request?" does not assume this.
- **Trace a flow.** Do not ask a yes-or-no question.

Put one tag at the start of each question: `[code]` or `[web]`.

## 6. Test for leaks

This test is the reviewer of the clean room. Nothing from the goal can cross the wall.

1. Read only `questions.md`, as the researcher will read it. Find the words that show what we will build or change. Write these words again.
2. If you can start a sub-agent, give it only `questions.md`. Ask it to guess the task. The sub-agent does not know the goal, thus this test is stronger. If its guess is close, find the words that told it. Then write the questions again.

Done when the questions do not show what we will build.

## 7. Check the size

- **More than approximately 10 areas.** Tell the user. The task can be too large. Offer to split it.
- **Only one area.** Tell the user. QRSPI can be too much for this task.

## 8. Write the files

Write `<task-dir>/questions.md`. This file is the spec. It crosses the wall:

```markdown
# Research questions

## Context
<1-2 sentences: the areas to look at. Name areas only. "The request pipeline and shared storage" is correct. "Areas related to request throttling" is not correct.>

## Round 1
1. [code] <question>
2. [web] <question>
```

Write `<task-dir>/question-sources.md`. This file stays on your side of the wall. Design reads it to know why each question exists:

```markdown
# Question sources

| Q | Round | Concept | Area | Facet | From |
|---|-------|---------|------|-------|------|
| Q1 | 1 | client identity | app/middleware/ | Flow | concept |
| Q2 | 1 | shared storage | config/ | Data | concept |
| Q3 | 1 | request logging | app/logging/ | Contracts | blind spot |
```

Show the user `questions.md` and the sources table. The table shows why the number of questions is what it is. Wait for approval.

Done when the user approves the questions.

## 9. Hand off

Tell the user: "Next: run `qrspi-research` with `<task-dir>`."

# Follow-up round

The research for the last round is done. Now you find out if the answers are strong enough. Where they are not strong enough, you ask again.

## F1. Check the budget

Count the rounds in `questions.md`. If the count is equal to `max-rounds`, do not write more questions. Go to F5.

## F2. Grade each answer

Read `research.md`. Give one grade to each answer of the last round:

- **Strong.** It has `file:line` or URL evidence. The evidence proves the claim. It does not only mention the claim.
- **Weak.** It is thin, only inferred, or has only one source.
- **Contradictory.** It does not agree with another answer.
- **Open.** The researcher could not answer it.

You do the grading on this side of the wall. The reason: only you know what the task needs. An answer is strong enough when the task can use it to decide how to build.

Also read the "also found" items. An item is important if the task or an invariant can depend on it.

Done when each answer of the last round has a grade.

## F3. Decide if you need another round

Stop the research when both of these conditions are true:

- No answer is weak, contradictory, or open. Answers that the task does not need are not included.
- Each important "also found" item has an answer.

Also stop when the new answers repeat the findings of earlier rounds. More rounds will not help.

If you stop, go to F5.

## F4. Write the follow-up questions

Write one follow-up question for each of these:

- Each weak, contradictory, or open answer.
- Each important "also found" item.

Use the follow-up type that fits:

| Follow-up type | Question shape |
|---|---|
| Clarify | Which cases does this cover, exactly? |
| Evidence | Which code makes this true? Show where the code enforces it, not only where the code mentions it. |
| Assumption | What does the code do when this is not true? |
| Contradiction | Answer A says X and answer B says Y. In which cases does each answer apply? |
| Implication | If this is true, what must also be true in the code that uses it? |
| Alternative | Do other paths in the code do the same thing? |

Then do steps 4, 5, and 6 on the new questions. For the leak test, test all rounds together. Each round alone can look neutral, but the rounds together can show the goal.

Add the new questions to `questions.md` under `## Round <n>`. Do not change the earlier rounds. Also add them to `question-sources.md`. In the "From" column, write the answer that each question follows up.

Show the user the grades, the open items, and the new questions. Ask: "Run another round, or stop here?" If the user stops, go to F5. If the user approves, hand off as in step 9.

## F5. Finish

Tell the user:

- How many rounds ran.
- Why the research stopped: strong answers, repeated findings, or the budget.
- Each answer that is still weak, contradictory, or open. Design must treat these answers as open risks.

Write the same list at the end of `question-sources.md`, under `## Open`.

Tell the user: "Next: run the Design step with `<task-dir>`."

# Rules

- Research reads only `questions.md`. Never give research `task.md` or `question-sources.md`.
- Do not change a round after approval. Add a new round.
- Never go past `max-rounds`. Tell the user what is still open.
- Sometimes you cannot ask a question without showing the goal. Then tell the user. Do not hide the problem with a vague question.
