---
name: qrspi-question
description: First step of the QRSPI workflow. Turn a task into neutral research questions with the clean room method - you know the goal, the researcher must not, and questions.md is the only thing that crosses the wall. Finds the areas of the code that the task affects, asks a fixed set of facets for each one, and tests the questions for goal leaks. After research, grades the answers and writes follow-up questions for weak ones, inside a round budget. Reads task.md from the task directory and writes questions.md for the qrspi-research step. Use to start a QRSPI run, after qrspi-research, or when the user says "qrspi", "start qrspi", "qrspi question", "/qrspi-question", "make the research questions", "follow up on the research", or "turn this task into research questions".
---

# QRSPI Question

## Dependencies

- **`simple-english`** (required). Follow it for everything you write for the user. It is in `skills/productivity/` of this repository. If it is not available, stop and tell the user to install it.
- **`codebase-locator`** (required). The agent for the scan in step 2. It is in the `agents/` directory of this repository. If it is not available, stop and tell the user to install it.

This is the first step of QRSPI: Question, Research, Design, Structure, Plan, Implement.

## The clean room

This step uses the clean room method. Companies used it to copy a product legally: a dirty team studies the original and writes a spec. A clean team that never saw the original builds from the spec only. A reviewer checks that nothing from the original gets into the spec.

In QRSPI:

| Clean room | QRSPI |
|---|---|
| Dirty team | You. You know the goal. |
| The spec | `questions.md`. It is the only thing that crosses the wall. |
| The reviewer | The leak test. |
| Clean team | The researcher. It never sees the goal. |

Why: a researcher who knows the goal finds the facts that support it and misses the others. A researcher who does not know the goal cannot bend the facts. You must know the goal, because only the goal tells you which facts are necessary, and which answers are strong enough.

## Input

The user calls the skill like this: `qrspi-question <task-dir> [max-rounds]`. For example: `qrspi-question ~/wiki/rate-limit`.

- **`<task-dir>`.** The first argument. The directory for all files of this task. If the user does not give one, ask for it.
- **`[max-rounds]`.** Optional. The maximum number of research rounds, including the first one. The default is 3. It comes from experience, not from a rule. Change it if real runs show a better value. This is a safety limit on cost, not a target. Never go past it, and stop earlier when the answers are strong (F3).
- **`<task-dir>/task.md`.** What the user wants, in any form: a few lines, a ticket, or a link to an issue. If it does not exist, tell the user to write it. Do not change it.
- **`<task-dir>/research.md`.** The answers from `qrspi-research`, if a round is done.

## Which round

- **No `research.md`.** Do the first round: steps 1 to 9.
- **`research.md` exists.** Do a follow-up round: see "Follow-up round" below.

# First round

## 1. Find the concepts

Make a list of the concepts that the task names or needs. For "rate limit the public API per plan", the concepts are: public API requests, client identity, plans, shared storage, and how other systems limit rates.

For each concept, also think about its lifecycle and its dependencies. A concept can change state over time, and other things can own it or depend on it. For example, a saved report belongs to a member. When the member is suspended or deleted, something happens to the report. Step 3 asks about these.

If the task is too vague to make this list, stop. Ask the user to make the task clearer. Do not guess.

Done when each concept is a short noun phrase.

## 2. Find the affected areas

For each concept, find where it is in the code. Use `codebase-locator`. Get paths and names only. Do not read the code to learn how it works. That is research.

Each place that you find is an affected area. In this skill, "area" always means an affected area. A concept that is not in the code, for example how other systems do something, is a web area.

Also look at what is next to each area. If the scan finds a related area that no concept named, add it. Mark it as a blind spot.

Done when each concept has at least one area.

## 3. Ask the facets for each area

For each area, write the questions from this checklist. Do not ask only what the goal makes you think of.

For a code area:

| Facet | Question shape |
|---|---|
| Flow | How does control get to it, and where does it go next? |
| Data | What data does it read or write, and where is it stored? |
| Contracts | What calls it, and what does it call? |
| Config | Which settings or environment values change what it does? |
| Lifecycle | What states can it be in? What moves it from one state to the next? What runs at each change, for example callbacks, jobs, events, or emails? |
| Dependencies | Which records own it, and which records depend on it? What happens to it when they change state, for example when they are suspended, deleted, merged, or moved to another plan? |
| Invariants | What must always be true here, and which code makes sure of it? For example: soft delete, audit trails, records that must not change. |
| Limits | Which limits apply, for example sizes, rates, timeouts, or dependencies on other services? |
| Assumptions | What does the code take as true without a check, for example about state, users, or input? |
| Errors | What happens when it fails, and at the edge cases? |
| Tests | How is it tested now? |
| Precedent | Is there a similar feature, and how was it built? |

For a web area:

| Facet | Question shape |
|---|---|
| Options | Which approaches or tools exist? |
| Trade-offs | What do their docs say about the costs and limits of each one? |
| Standards | Which specs or standards apply? |
| Use | Which known systems use which option? |

Skip a facet only when it clearly does not apply to that area. Why all facets: you get the facts that the goal did not make you think of. Also, when each area gets the same facets, the researcher cannot see which one is important to you.

Done when each area has a question for each facet that applies.

## 4. Merge and split

- **Merge** two questions when they send the researcher to the same code.
- **Split** a question when it asks about two things that are not related.

Do not merge or split to get a number. The number of questions is a result, not a target.

Done when no two questions overlap, and each question asks about one thing.

## 5. Write each question neutrally

- **Describe, do not propose.** "How does X work?" is correct. "How should we change X?" is not correct.
- **Ask about all the options.** "What shared storage does the app use?" is correct. "Can we use Redis?" is not correct.
- **Do not assume a fact in the question.** "Where does the app check API keys?" assumes that it does. "How does the app find out who sent a request?" does not.
- **Trace a flow.** Do not ask a yes-or-no question.

Put one tag at the start of each question: `[code]` or `[web]`.

## 6. Test for leaks

This is the reviewer of the clean room. Nothing from the goal can cross the wall.

1. Read only `questions.md`, as the researcher will. Find words that show what we will build or change. Write them again.
2. If you can start a sub-agent, give it only `questions.md`. Ask it to guess the task. The sub-agent does not know the goal, so this test is stronger. If its guess is close, find what told it and write the questions again.

Done when the questions do not show what we will build.

## 7. Check the size

- **More than about 10 areas.** Tell the user. The task can be too large. Offer to split it.
- **Only one area.** Tell the user. QRSPI can be too much for this task.

## 8. Write the files

Write `<task-dir>/questions.md`. This is the spec. It crosses the wall:

```markdown
# Research questions

## Context
<1-2 sentences: which areas to look at. Name areas only. "The request pipeline and shared storage" is correct. "Areas related to request throttling" is not correct.>

## Round 1
1. [code] <question>
2. [web] <question>
```

Write `<task-dir>/question-sources.md`. It stays on your side of the wall. Design reads it to know why each question exists:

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

Research is done for the last round. Now you check if the answers are strong enough, and ask again where they are not.

## F1. Check the budget

Count the rounds in `questions.md`. If the count is equal to `max-rounds`, do not write more questions. Go to F5.

## F2. Grade each answer

Read `research.md`. Give each answer of the last round one grade:

- **Strong.** It has `file:line` or URL evidence that proves the claim, not only mentions it.
- **Weak.** It is thin, only inferred, or has only one source.
- **Contradictory.** It does not agree with another answer.
- **Open.** The researcher could not answer it.

You grade on this side of the wall, because only you know what the task needs. An answer is strong enough when the task can use it to decide how to build.

Also read the "also found" items. An item is important if the task or an invariant can depend on it.

Done when each answer of the last round has a grade.

## F3. Decide if you need another round

Stop the research when both of these are true:

- No answer is weak, contradictory, or open, except answers that the task does not need.
- No important "also found" item is unanswered.

Also stop when the new answers repeat what earlier rounds found. More rounds will not help.

If you stop, go to F5.

## F4. Write the follow-up questions

For each weak, contradictory, or open answer, and for each important "also found" item, write one follow-up question. Use the follow-up type that fits:

| Follow-up type | Question shape |
|---|---|
| Clarify | Which cases does this cover, exactly? |
| Evidence | Which code makes this true? Show where it is enforced, not only where it is mentioned. |
| Assumption | What does the code do when this is not true? |
| Contradiction | Answer A says X and answer B says Y. In which cases does each one apply? |
| Implication | If this is true, what must also be true in the code that uses it? |
| Alternative | Are there other paths in the code that do the same thing? |

Then do steps 4, 5, and 6 on the new questions. For the leak test, test all rounds together. Each round alone can look neutral while the rounds together show the goal.

Add the new questions to `questions.md` under `## Round <n>`. Do not change the earlier rounds. Add them to `question-sources.md`, with the answer that they follow up in the "From" column.

Show the user the grades, what is still open, and the new questions. Ask: run another round, or stop here? If the user stops, go to F5. If the user approves, hand off as in step 9.

## F5. Finish

Tell the user:

- How many rounds ran, and why the research stopped: strong answers, repeated findings, or the budget.
- Each answer that is still weak, contradictory, or open. Design must treat these as open risks.

Write the same list at the end of `question-sources.md` under `## Open`.

Tell the user: "Next: run the Design step with `<task-dir>`."

# Rules

- Research reads `questions.md` only. Never give it `task.md` or `question-sources.md`.
- Do not change a round after approval. Add a new round.
- Never go past `max-rounds`. Report what is still open.
- If a question cannot be asked without showing the goal, tell the user. Do not hide the problem with a vague question.
