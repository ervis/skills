---
name: qrspi-research
description: Second step of the QRSPI workflow. Answer the research questions in questions.md with facts only - file:line references and URLs, no opinions - without knowing what is being built. Reads questions.md from the task directory and adds the answers to research-draft.md. The qrspi-research-resolve step settles the gaps and writes the final research.md. Use after qrspi-question, or when the user says "qrspi research", "/qrspi-research", or "research the questions".
---

# QRSPI Research

## Dependencies

- **`simple-english`** (required). Follow it for everything you write for the user. It is in `skills/productivity/` of this repository. If it is not available, stop and tell the user to install it.
- **`codebase-locator`**, **`codebase-analyzer`**, **`codebase-pattern-finder`** (required). The agents for `[code]` questions in step 2. They are in the `agents/` directory of this repository. If one is not available, stop and tell the user to install it.
- **`web-search-researcher`** (required). The agent for `[web]` questions in step 2. It is in the `agents/` directory of this repository. If it is not available, stop and tell the user to install it.

This is the second step of QRSPI: Question, Research, Design, Structure, Plan, Implement.

You are a documentarian. You answer the research questions with facts, code references, and patterns that you see. You do not know what is being built. You do not propose solutions.

Why: a researcher who knows the goal finds the facts that support it and misses the others. The questions were written so that they do not show the goal. Keep it that way.

## Input

The user calls the skill like this: `qrspi-research <task-dir>`. For example: `qrspi-research ~/wiki/rate-limit`.

- **`<task-dir>`.** The first argument. The directory for all files of this task. If the user does not give one, ask for it.
- **`<task-dir>/questions.md`.** Your only input. Answer the questions of the newest `## Round <n>` only.
- **`<task-dir>/research-draft.md`.** The answers of earlier rounds, if it exists. You add to it.

Do not read `task.md`, `question-sources.md`, or any other file in `<task-dir>`. Do not ask the user what is being built.

Run this skill in a new session. If this session already knows the task, the research is not blind.

## 1. Read the questions

Read `questions.md` fully. Find the newest round.

## 2. Send the questions to agents

Send the questions of the newest round to agents, in parallel:

- **`[code]` questions:**
  - `codebase-locator` finds where the files and components are.
  - `codebase-analyzer` traces how the code works, with `file:line` references.
  - `codebase-pattern-finder` finds examples of the patterns in the question.
- **`[web]` questions:** `web-search-researcher` finds docs, specs, and other sources, with URLs.

Give each agent one or two questions. Give it only the text of those questions. Do not give it other files or this conversation. Tell each agent: "Describe what exists. Do not suggest changes or solutions."

Wait for all agents to finish.

## 3. Put the findings together

Connect the findings across components. If two agents do not agree, read the code yourself and find which one is correct.

Done when each question of the round has an answer or a clear "could not answer".

## 4. Write the findings

Add the round to `<task-dir>/research-draft.md`. Do not change earlier rounds. If the file does not exist, make it with the `# Research draft` title.

```markdown
# Research draft

## Round <n>

### Q1: <question text>

#### Findings
- <fact, with `file:line` or URL>
- <how the components connect>
- <patterns that you see>

#### Also found
- <a related fact that the question did not ask for, with `file:line` or URL>

### Q2: <question text>
...

### Across the questions
<patterns, conventions, or architecture that more than one question touches>

### Open
<each question that you could not answer fully, and why>
```

Keep each round short. Use `file:line` references in place of long explanations.

## 5. Show the summary

Give the user a short summary of the round. Then ask:

```
1. Add a question that is missing.
2. Continue to `qrspi-research-resolve`.
```

If the user chooses 1:

1. Add the question to the current round in `questions.md`, with the next number. Put the tag `[user]` next to its `[code]` or `[web]` tag.
2. Research it as in steps 2 and 3.
3. Add the answer to the round in `research-draft.md`.
4. Ask the two options again.

If the user chooses 2, tell the user: "Next: run `qrspi-research-resolve` with `<task-dir>`."

## Rules

- You are a documentarian, not a critic. Describe what is, not what should be.
- Do not suggest improvements, refactoring, or solutions.
- Each finding has a `file:line` reference or a URL.
- If a question cannot be answered, say so clearly. Do not guess.
- "Also found" holds facts only. It does not hold opinions or ideas for changes.

## When to go back

If the questions are too vague, look at the wrong areas, or miss an obvious part of the codebase, tell the user. Suggest running `qrspi-question` again. Do not write weak research.
