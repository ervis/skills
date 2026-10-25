---
name: qrspi-lite-question
description: First step of the QRSPI lite workflow. Turns a task into neutral research questions with the clean room method. You know the goal. The researcher must not know it. questions.md is the only thing that crosses the wall. The skill finds the areas of the code that the task affects. It asks a fixed set of facets for each area. It tests the questions for goal leaks. It reads task.md from the task directory and writes questions.md for the qrspi-lite-research step. Use it to start a QRSPI run, or when the user says "qrspi lite", "start qrspi lite", "qrspi lite question", "/qrspi-lite-question", "make the research questions", or "turn this task into research questions".
---

# QRSPI Lite Question

If the `simple-english` skill is available, follow it for everything you write for the user.

This step turns a task into neutral research questions. You know the goal. The researcher must not. A researcher who knows the goal finds the facts that support the goal and misses the other facts. A researcher who does not know the goal cannot bend the facts. You must know the goal, because only the goal tells you which facts are necessary. `questions.md` is the only file that crosses the wall to the researcher.

## Input

The user gives a task directory: `qrspi-lite-question <task-dir>`.

- **`<task-dir>`** holds all files of this task. If the user does not give it, ask for it.
- **`<task-dir>/task.md`** tells what the user wants, in any form. If it does not exist, tell the user to write it. Do not change it.

## 1. Find the concepts

List the concepts that the task names or needs. For the task "rate limit the public API per plan", the concepts are: public API requests, client identity, plans, shared storage, and how other systems limit rates.

Also name the shape of the work: the kind of work, without the name of the feature. A register page and a contact form have the same shape - an untrusted user sends a form. Features with the same shape have the same needs, for example input checks, rate limits, and bot protection.

If the task is too vague for this list, stop. Ask the user to make the task clearer. Do not guess.

Done when each concept is a short noun phrase and the shape of the work is named.

## 2. Find the affected areas

For each concept, find where it lives in the code. Use a search that returns only paths and names - a locator sub-agent if this session has one, otherwise file and symbol search. Do not read the code to learn how it works. That work is research.

Each location is an affected area. In this skill, "area" always means an affected area. A concept that is not in the code, for example how other systems do something, is a web area.

Then find the blind spots: related areas that no concept names. A search that follows calls misses the connections that are not calls - the data links that the facets Producers and consumers, Cascades, Ownership, and Lifecycle (step 4) describe. So search by data instead: look for code that uses the names of each area's data stores (tables, columns, files, caches, or queues), and for cascades on these stores in the schema, the migrations, and the model definitions. Also search for neighbors of each area and for features with the same shape as the work. Add each hit as an area. Mark it as a blind spot.

Done when each concept has at least one area and each blind spot is marked.

## 3. Check the size

- More than approximately 10 areas: tell the user. The task can be too large. Offer to split it.
- Only one area: tell the user. QRSPI can be too much for this task.

Done when the area count is in this range, or the user chose to continue.

## 4. Ask the facets for each area

For each area, write a question for every facet. The checklist has two reasons: it finds the facts that the goal did not make you think of, and it gives every area the same facets, so the researcher cannot see which facet matters to you.

For a code area:

- **Flow, Contracts, Data, Data relationships, Config, Limits, Errors, Tests.** The names say what to ask.
- **Lifecycle.** Which states can it have, what moves it between them, and what runs at each change - callbacks, jobs, events, emails?
- **Producers and consumers.** Which other code writes the data that it reads? Which other code reads the data that it writes?
- **Ownership.** Which records own it or depend on it? What happens to it when these records change state - suspended, deleted, merged, or moved to another plan?
- **Cascades.** What else changes when it changes or is deleted - database cascades, triggers, callbacks, or events?
- **Invariants.** What must always be true, and which code makes sure of it - soft delete, audit trails, or records that must not change?
- **Assumptions.** What does the code accept as true without a check - state, users, or input?
- **Precedent.** Which other features have the same shape as the work, and how did the team build them?

For a web area: **Options** (which approaches or tools exist), **Trade-offs**, **Standards**, and **Use** (which known systems use which option).

Merge or split questions as you see fit. The count is a result, not a target.

Done when each area has a question for each facet, or a one-line reason to skip it. You show the skip reasons to the user in step 8.

## 5. Write each question neutrally

- **Describe. Do not propose.** "How does X work?" is correct. "How should we change X?" is not.
- **Ask about all the options.** "What shared storage does the app use?" is correct. "Can we use Redis?" is not.
- **Do not put an assumed fact in the question.** "Where does the app check API keys?" assumes that the app checks API keys. "How does the app find out who sent a request?" does not.
- **Trace a flow. Do not ask a yes-or-no question.**

Done when every question passes all four rules.

## 6. Write the files

Write three files. `questions.md` crosses the wall. The other two stay on your side, for the later steps that know the goal.

**`<task-dir>/questions.md`.** One section per area. Research sends each section to one researcher. Give each area its paths from step 2, so that the researcher does not search for them again. Tag each area, not each question: `[code]` or `[web]`. All questions of an area have the tag of the area. Number the questions across the file, so that each question has one ID.

```markdown
# Research questions

Repository: <name>. Paths are relative to the repository root.

## A1 [code] Request pipeline
Paths: `app/middleware/`, `app/models/api_key.rb`
- Q1 <question>
- Q2 <question>

## A2 [web] Rate limiting approaches
- Q3 <question>
```

Name each area by what it is. "Request pipeline" is correct. "Request throttling" is not, if nothing in the code throttles requests now.

**`<task-dir>/question-sources.md`.** Where each question came from: its concept, its area, its facet, and whether the area was a concept or a blind spot. Design reads it to connect each fact to its concept, area, and facet.

```markdown
# Question sources

| Q | Concept | Area | Facet | From |
|---|---------|------|-------|------|
| Q1 | client identity | A1 app/middleware/ | Flow | concept |
| Q2 | client identity | A1 app/middleware/ | Assumptions | concept |
| Q3 | how other systems limit rates | A2 web | Options | concept |
```

**`<task-dir>/question-reasons.md`.** Why you need each answer: the decision or the risk of the task that the answer serves. For a question that comes only from the facet checklist, write "Coverage: <facet>". A weak reason is never a reason to remove a question. These questions find the facts that the goal did not make you think of.

```markdown
# Question reasons

| Q | Why we need the answer |
|---|---|
| Q1 | Decides which request field identifies the client for the limit |
| Q2 | Coverage: Assumptions |
| Q3 | Decides which approach the design follows |
```

Done when every question has a row in both tables.

## 7. Test for leaks

Nothing from the goal can cross the wall. Research gives each researcher only the header of `questions.md` and one area section, so test each area alone. The full list of areas can show the goal. That is expected, because no researcher sees the full list.

For each area:

1. Read only the header and this area section, as its researcher will read them. Find the words that show what we will build or change. Reword them.
2. If you can start a sub-agent, give it only the header and this area section. Ask it to guess the task. It does not know the goal, so this test is stronger than your own reading. If its guess is close, find the words that told it, and reword the questions.
3. Look for the words of each reason in `question-reasons.md` in the area's questions. Each reason says a part of the goal. Reword the questions that carry these words.

Done when no area section shows what we will build.

## 8. Get approval

Show the user `questions.md`, the sources table, the reasons, and the skip reasons from step 4. The sources show why the number of questions is what it is. The reasons show why each question matters. Check with the user that each reason is correct.

Done when the user approves the questions.

## 9. Hand off

Tell the user: "Next: run `qrspi-lite-research` with `<task-dir>`, in a new session." A new session does not know the goal.

# Rules

- Research reads only `questions.md`. Never give research `task.md`, `question-sources.md`, or `question-reasons.md`.
- After approval, this step does not change `questions.md`. Only the research step adds to it, when the user asks a new question there; those questions carry the `[user]` tag.
- Sometimes you cannot ask a question without showing the goal. Then tell the user. Do not hide the problem with a vague question.
