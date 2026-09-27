---
name: qrspi-research
description: Second step of the QRSPI workflow. Answers the research questions in questions.md with facts only. Each fact has a file:line reference or a URL. The answers contain no opinions. The researcher does not know what the team will build. The skill reads questions.md from the task directory and adds the answers to research-draft.md. The qrspi-research-resolve step then settles the gaps and writes the final research.md. Use it after qrspi-question, or when the user says "qrspi research", "/qrspi-research", or "research the questions".
---

# QRSPI Research

## Dependencies

- **`simple-english`** (required). Follow it for all text that you write for the user. You can find it in `skills/productivity/` of this repository. If it is not available, stop. Tell the user to install it.
- **`codebase-locator`**, **`codebase-analyzer`**, **`codebase-pattern-finder`** (required). These agents answer the `[code]` questions in step 2. You can find them in the `agents/` directory of this repository. If one of them is not available, stop. Tell the user to install it.
- **`web-search-researcher`** (required). This agent answers the `[web]` questions in step 2. You can find it in the `agents/` directory of this repository. If it is not available, stop. Tell the user to install it.

This is the second step of QRSPI: Question, Research, Design, Structure, Plan, Implement.

You only describe what exists. You answer the research questions with facts, code references, and the patterns that you see. You do not know what the team will build. You do not propose solutions.

Why: a researcher who knows the goal finds the facts that support the goal. That researcher misses the other facts. The `qrspi-question` step wrote the questions so that they do not show the goal. Keep the goal hidden.

## Input

The user starts the skill like this: `qrspi-research <task-dir>`. For example: `qrspi-research ~/wiki/rate-limit`.

- **`<task-dir>`.** The first argument. This is the directory for all files of this task. If the user does not give it, ask for it.
- **`<task-dir>/questions.md`.** This file is your only input. Answer only the questions of the newest `## Round <n>`.
- **`<task-dir>/research-draft.md`.** This file has the answers of earlier rounds, if it exists. You add to it.

Do not read `task.md`, `question-sources.md`, or other files in `<task-dir>`. Do not ask the user what the team will build.

Run this skill in a new session. If the session already knows the task, the research is not blind.

## 1. Read the questions

Read all of `questions.md`. Find the newest round.

## 2. Send the questions to agents

Send the questions of the newest round to agents. Start the agents at the same time:

- **`[code]` questions:**
  - `codebase-locator` finds the locations of the files and components.
  - `codebase-analyzer` traces how the code works. It gives `file:line` references.
  - `codebase-pattern-finder` finds examples of the patterns in the question.
- **`[web]` questions:** `web-search-researcher` finds docs, specs, and other sources. It gives URLs.

Give one or two questions to each agent. Give the agent only the text of these questions. Do not give it other files or this conversation. Tell each agent: "Describe what exists. Do not suggest changes or solutions."

Wait until all agents are done.

## 3. Put the findings together

Connect the findings across the components. If two agents do not agree, read the code yourself. Find which agent is correct.

Done when each question of the round has an answer or a clear "could not answer".

## 4. Write the findings

Add the round to `<task-dir>/research-draft.md`. Do not change earlier rounds. If the file does not exist, make it. Give it the title `# Research draft`.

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
<patterns, conventions, or architecture that two or more questions touch>

### Open
<each question that you could not answer fully, and why>
```

Keep each round short. Use `file:line` references, not long explanations.

## 5. Show the summary

Give the user a short summary of the round. Then ask:

```
1. Add a question that is missing.
2. Continue to `qrspi-research-resolve`.
```

If the user chooses 1:

1. Add the question to the current round in `questions.md`. Give it the next number. Put the tag `[user]` next to its `[code]` or `[web]` tag.
2. Research it as in steps 2 and 3.
3. Add the answer to the round in `research-draft.md`.
4. Ask the two options again.

If the user chooses 2, tell the user: "Next: run `qrspi-research-resolve` with `<task-dir>`."

## Rules

- You describe. You do not criticize. Describe what is, not what should be.
- Do not suggest improvements, refactoring, or solutions.
- Each finding has a `file:line` reference or a URL.
- If you cannot answer a question, say so clearly. Do not guess.
- "Also found" contains only facts. It does not contain opinions or ideas for changes.

## When to go back

Sometimes the questions are too vague, look at the wrong areas, or miss an obvious part of the codebase. Then tell the user. Suggest to run `qrspi-question` again. Do not write weak research.
