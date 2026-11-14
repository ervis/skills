---
name: qrspi-lite-question
description: First step of the QRSPI lite workflow. Turns a task into neutral research questions with the clean room method. You know the goal. The researcher must not know it. questions.md is the only thing that crosses the wall. The skill finds the areas of the code that the task affects. It asks a fixed set of facets for each area. It tests the questions for goal leaks. It reads task.md from the task directory and writes questions.md for the qrspi-lite-research step. Use it to start a QRSPI run, or when the user says "qrspi lite", "start qrspi lite", "qrspi lite question", "/qrspi-lite-question", "make the research questions", or "turn this task into research questions".
---

# QRSPI Lite Question

Read `~/.config/ervis-skills/settings.toml` at the start, unless you read it already in this session. If it is not there, go on without it. In this skill, `<section.key>` is a value from that file: for example, `<paths.data>` is the `data` key of `[paths]`.

## Dependencies

- **`simple-english`** (required). Follow it for all text that you write for the user. You can find it in `skills/productivity/` of this repository. If it is not available, stop. Tell the user to install it.
- **`codebase-locator`** (required). This agent does the scan in step 2. You can find it in the `agents/` directory of this repository. If it is not available, stop. Tell the user to install it.

The locator in step 2 and the guess agent in step 6 only search or guess. They need no judgment. If you can choose the model of a sub-agent, start them with Haiku. It costs less, and the result is the same.

This is the first step of QRSPI lite: Question, Research, Design, Structure, Plan, Test plan, Implement, PR.

## The clean room

This step uses the clean room method. Companies used this method to copy a product legally. A dirty team studies the original product and writes a spec. A clean team never sees the original product. The clean team builds only from the spec. A reviewer makes sure that the spec contains nothing from the original product.

In QRSPI:

| Clean room | QRSPI |
|---|---|
| Dirty team | You. You know the goal. |
| The spec | `questions.md`. It is the only thing that crosses the wall. |
| The reviewer | The leak test. |
| Clean team | The researcher. It never sees the goal. |

Why: a researcher who knows the goal finds the facts that support the goal. That researcher misses the other facts. A researcher who does not know the goal cannot bend the facts. You must know the goal. Only the goal tells you which facts are necessary.

## Input

The user starts the skill like this: `qrspi-lite-question <task-dir>`. For example: `qrspi-lite-question ~/wiki/rate-limit`.

- **`<task-dir>`.** The first argument. This is the directory for all files of this task. If the user does not give it, ask for it.
- **`<task-dir>/task.md`.** This file tells what the user wants. It can have any form: a few lines, a ticket, or a link to an issue. If it does not exist, tell the user to write it. Do not change it.

## 1. Find the concepts

Make a list of the concepts that the task names or needs. For example, take the task "rate limit the public API per plan". Its concepts are: public API requests, client identity, plans, shared storage, and how other systems limit rates.

A concept does not stand alone. It connects to other things in many ways. For example:

- **Lifecycle.** It changes state over time.
- **Ownership.** Other records own it or depend on it. For example, a saved report belongs to a member. When the member is suspended or deleted, something happens to the report.
- **Producer and consumer.** It writes data that other code reads, or it reads data that other code writes. For example, the new feature writes to the table of concept A. Concept B reads that table, but no code in A calls B.
- **Cascade.** A change to it causes a change somewhere else. For example, a foreign key with `ON DELETE CASCADE` deletes the rows of B when a row of A is deleted. Triggers, callbacks, and events can also cause cascades.

Some connections, for example producers, consumers, and cascades, are frequently not in the calls between the code. Thus a search that follows calls does not find them. Step 2 finds their code, and step 3 asks about the connections.

Also name the shape of the work. The shape is the kind of work, without the name of the feature. For example, a register page and a contact form have the same shape: an untrusted user sends a form. Features with the same shape have the same needs, for example input checks, rate limits, and bot protection. Step 2 finds the features that have the same shape.

If the task is too vague for this list, stop. Ask the user to make the task clearer. Do not guess.

Done when each concept is a short noun phrase.

## 2. Find the affected areas

For each concept, find its location in the code. Use `codebase-locator`. Get only paths and names. Do not read the code to learn how it works. That work is research.

Each location that you find is an affected area. In this skill, "area" always means an affected area. Some concepts are not in the code, for example how other systems do something. Such a concept is a web area.

Then find the blind spots: related areas that no concept names. Use `codebase-locator` to search for:

- **Neighbors.** Code next to each area.
- **Same shape.** Other features with the same shape as the work, for example the contact form for a register page.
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
| Precedent | Which other features have the same shape? How did the team build them? Which protections and checks do they have? |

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

Tag each area, not each question: `[code]` or `[web]`. All questions of an area have the tag of the area.

## 6. Test for leaks

This test is the reviewer of the clean room. Nothing from the goal can cross the wall.

Research gives each researcher only one area: the header of `questions.md` and one area section. No researcher sees the full list of areas. Thus test each area alone. The full list of areas can show the goal. That is expected, because no researcher sees it.

For each area:

1. Read only the header and this area section, as its researcher will read them. Find the words that show what we will build or change. Write these words again.
2. If you can start a sub-agent, give it only the header and this area section. Ask it to guess the task. The sub-agent does not know the goal, thus this test is stronger. If its guess is close, find the words that told it. Then write the questions again.

Also use the reasons (step 8). Each reason says a part of the goal. Look for the words of each reason in the questions, and write them again.

Done when no area section shows what we will build.

## 7. Check the size

- **More than approximately 10 areas.** Tell the user. The task can be too large. Offer to split it.
- **Only one area.** Tell the user. QRSPI can be too much for this task.

## 8. Write the files

Write `<task-dir>/questions.md`. This file is the spec. It crosses the wall.

Put the questions of each area in one section. Research sends each section to one researcher. Give each area its paths from step 2, so that the researcher does not search for them again. Number the questions across the file, so that each question has one ID.

```markdown
# Research questions

Repository: <name>. Paths are relative to the repository root.

## A1 [code] <area name>
Paths: `app/middleware/`, `app/models/api_key.rb`
- Q1 <question>
- Q2 <question>

## A2 [web] <area name>
- Q3 <question>
```

Name each area by what it is. "Request pipeline" is correct. "Request throttling" is not correct, if nothing in the code throttles requests now.

Write `<task-dir>/question-sources.md`. This file stays on your side of the wall. Design reads it to know why each question exists:

```markdown
# Question sources

| Q | Concept | Area | Facet | From |
|---|---------|------|-------|------|
| Q1 | client identity | A1 app/middleware/ | Flow | concept |
| Q2 | shared storage | A3 config/ | Data | concept |
| Q3 | request logging | A4 app/logging/ | Contracts | blind spot |
```

Write `<task-dir>/question-reasons.md`. This file also stays on your side of the wall. For each question, it tells why you need the answer: the decision or the risk of the task that the answer serves. The later steps that know the goal use it. Research never sees it.

```markdown
# Question reasons

| Q | Why we need the answer |
|---|---|
| Q1 | Decides which request field identifies the client for the limit |
| Q2 | Decides where the counters are kept, so that all servers share them |
| Q3 | Coverage: Contracts |
```

Some questions come only from the facet checklist, and no decision of the task needs them yet. Write "Coverage: <facet>" for them. A weak reason is never a reason to remove a question. These questions find the facts that the goal did not make you think of.

Show the user `questions.md`, the sources table, and the reasons. The table shows why the number of questions is what it is. The reasons show why each question matters. Check with the user that each reason is correct. Wait for approval.

Done when the user approves the questions.

## 9. Hand off

Tell the user: "Next: run `qrspi-lite-research` with `<task-dir>`, in a new session, with Sonnet." Research only sends out work, so it needs no larger model. A new session does not know the goal.

# Rules

- Research reads only `questions.md`. Never give research `task.md`, `question-sources.md`, or `question-reasons.md`.
- Do not change `questions.md` after approval.
- Sometimes you cannot ask a question without showing the goal. Then tell the user. Do not hide the problem with a vague question.
