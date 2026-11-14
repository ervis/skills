---
name: qrspi-lite-research
description: Second step of the QRSPI lite workflow. Answers the research questions in questions.md with facts only, one researcher for each area. Each researcher gets only the questions of its own area and writes its answers to research/<area>.md. Each fact has a file:line reference or a URL. The researchers do not know what the team will build. This session only sends out the work. It does not read the code or merge the answers. The qrspi-lite-research-resolve step then settles the gaps. Use it after qrspi-lite-question, or when the user says "qrspi lite research", "/qrspi-lite-research", or "research the questions".
---

# QRSPI Lite Research

Read `~/.config/ervis-skills/settings.toml` at the start, unless you read it already in this session. If it is not there, go on without it. In this skill, `<section.key>` is a value from that file: for example, `<paths.data>` is the `data` key of `[paths]`.

## Dependencies

- **`simple-english`** (required). Follow it for all text that you write for the user. You can find it in `skills/productivity/` of this repository. If it is not available, stop. Tell the user to install it.
- **`qrspi-researcher`** (required). This agent answers the questions of one `[code]` area and writes the answers to a file. You can find it in the `agents/` directory of this repository. If it is not available, stop. Tell the user to install it.
- **`web-search-researcher`** (required). This agent answers the questions of one `[web]` area. You can find it in the `agents/` directory of this repository. If it is not available, stop. Tell the user to install it.

This is the second step of QRSPI lite: Question, Research, Design, Structure, Plan, Test plan, Implement, PR.

You send the research questions to researchers, one researcher for each area. You do not answer the questions yourself. You do not read the answers in full.

Why:

- **Blind research.** A researcher who knows the goal finds the facts that support the goal. That researcher misses the other facts. The `qrspi-lite-question` step tested each area alone for goal leaks. The full list of areas can still show the goal. Thus only researchers who see one area write facts.
- **Cost.** One researcher reads the files of its area once, for all its questions. The main session stays small, because it does not read the code or the answers. Each call of a large session costs more.

## Input

The user starts the skill like this: `qrspi-lite-research <task-dir>`. For example: `qrspi-lite-research ~/wiki/rate-limit`.

- **`<task-dir>`.** The first argument. This is the directory for all files of this task. If the user does not give it, ask for it.
- **`<task-dir>/questions.md`.** This file is your only input.

Do not read `task.md`, `question-sources.md`, `question-reasons.md`, or other files in `<task-dir>`. Do not ask the user what the team will build.

Run this skill in a new session. If the session already knows the task, the research is not blind.

## 1. Read the questions

Read `questions.md`. Find the header (the lines before the first area) and each area section (`## A<n> ...`).

## 2. Send each area to a researcher

Start one researcher for each area. Start them all at the same time:

- **`[code]` area:** `qrspi-researcher`.
- **`[web]` area:** `web-search-researcher`.

Give each researcher only:

- the header of `questions.md`
- its own area section, with its paths and its questions, word for word
- the output file: `<task-dir>/research/<area id>.md`, for example `research/A1.md`
- this line: "Describe what exists. Do not suggest changes or solutions."

Do not give a researcher other areas, other files, or this conversation.

`web-search-researcher` cannot write files. Tell it to reply with the answers in the format of `qrspi-researcher`, with URLs in place of `file:line`. Write its reply to its output file without a change.

Wait until all researchers are done.

## 3. Check the files

Do not read the answers in full. Check only:

- Each area has its file in `research/`.
- Each question of the area has a `## Q<n>` section in the file.
- The "Open" section of each file. Count the open questions.

If a file is missing, or a question has no section, send that area again to a new researcher. Give it the same input.

Do not settle a disagreement between two researchers. Do not read the code. The `qrspi-lite-research-resolve` step grades each answer and settles each gap with the user.

Done when each area has a file, and each question has an answer or an "Open" entry.

## 4. Show the summary

Give the user a short summary: the number of areas, the number of questions, and the number of open questions in each area. Then ask:

```
1. Add a question that is missing.
2. Continue to `qrspi-lite-research-resolve`.
```

If the user chooses 1:

1. Add the question to `questions.md`, in the area that it is about. Give it the next number. Put the tag `[user]` at its start. If no area fits, add a new area.
2. Send only this question to a new researcher, as in step 2, with the header and the section of its area. Its output file is `research/<area id>-Q<n>.md`, for example `research/A1-Q41.md`. A new file does not change the answers of the first researcher.
3. Ask the two options again.

If the user chooses 2, tell the user: "Next: run `qrspi-lite-research-resolve` with `<task-dir>`, in a new session, with Opus."

## Rules

- Only researchers write facts. You do not answer, merge, or change the answers.
- Each researcher sees one area only.
- Each fact has a `file:line` reference or a URL.
