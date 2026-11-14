---
name: qrspi-research-resolve
description: Step of the QRSPI workflow between research and design. Grades each research answer in research-draft.md. If some answers are weak, contradictory, or open, it interviews the user, who answers or skips each one. If no answer has a gap, it does not interrupt the user. It then writes the final research.md for the design step. After this step, the research is done. Use it after qrspi-research, or when the user says "qrspi research resolve", "/qrspi-research-resolve", "resolve the research", or "settle the research gaps".
---

# QRSPI Research Resolve

Read `~/.config/ervis-skills/settings.toml` at the start, unless you read it already in this session. If it is not there, go on without it. In this skill, `<section.key>` is a value from that file: for example, `<paths.data>` is the `data` key of `[paths]`.

## Dependencies

- **`simple-english`** (required). Follow it for all text that you write for the user. You can find it in `skills/productivity/` of this repository. If it is not available, stop. Tell the user to install it.
- **`mattpocock-skills/grilling`** (required). This skill does the interview in step 2. You can find it in the `mattpocock-skills` plugin of Matt Pocock. If it is not available, stop. Tell the user to install it.

This step is between research and design in QRSPI: Question, Research, Design, Structure, Plan, Test plan, Implement, PR.

Research writes its answers blind to `research-draft.md`. Some answers are strong. Others are weak, do not agree, or are missing. In this step you find these gaps. The user answers or skips each gap. Then you write `research.md`, the final facts that design uses. After this step, the research is done. There are no more research questions.

You know the goal. Only the goal tells you which answers are strong enough for the task. Thus the grading happens here, on the side of the wall that knows the goal.

## Input

The user starts the skill like this: `qrspi-research-resolve <task-dir>`. For example: `qrspi-research-resolve ~/wiki/rate-limit`.

- **`<task-dir>`.** The first argument. This is the directory for all files of this task. If the user does not give it, ask for it.
- **`<task-dir>/task.md`.** What the user wants.
- **`<task-dir>/questions.md`.** The research questions.
- **`<task-dir>/question-sources.md`.** The concept, area, and facet of each question.
- **`<task-dir>/question-reasons.md`.** Why the task needs each answer. If it does not exist, use `task.md` alone.
- **`<task-dir>/research-draft.md`.** The answers from `qrspi-research`.

If `research-draft.md` does not exist, stop. Tell the user to run `qrspi-research` first.

## 1. Grade each answer

Read all input files. Give one grade to each answer:

- **Strong.** It has `file:line` or URL evidence. The evidence proves the claim. It does not only mention the claim.
- **Weak.** It is thin, only inferred, or has only one source.
- **Contradictory.** It does not agree with another answer.
- **Open.** The researcher could not answer it.

An answer is strong enough when the task can use it to decide how to build. Grade each answer against its reason in `question-reasons.md`: does the answer give what the reason needs? An answer with the reason "Coverage" has a gap only if the task or an invariant depends on it. An answer that the task does not need has no gap, whatever its grade.

The tag `[user]` shows a question that the user added during research. Such a question did not go through the leak test. If its words showed the goal, its answer can lean toward the goal. Grade it with more care.

Also read the "Also found" items. An item is important if the task or an invariant can depend on it. Treat each important item as an open answer.

Done when each answer and each important item has a grade.

## 2. Interview the user

Ask the user only when it is necessary. If no answer is weak, contradictory, or open, and no important "Also found" item exists, do not interview the user. Go to step 3.

Otherwise, run `grilling` on these items: each weak, contradictory, or open answer, and each important "Also found" item. For each item, show what research found, with its `file:line` references or URLs. Then the user resolves the item in one of two ways:

1. **Answer.** The user gives the correct fact.
2. **Skip.** The user decides that the task does not need this fact.

Recommend one of the two, and tell why. Sometimes the user is not sure. Then help the user decide. Tell what the task loses without the fact. Suggest who can know it, for example a teammate or the owner of the product. Each item must end with an answer or a skip, because design needs a clear set of facts.

Do not look up facts yourself, and do not send an agent. The user resolves the items. Where `grilling` and this skill do not agree, this skill wins.

Done when each item has an answer or a skip.

## 3. Write the final research

Write `<task-dir>/research.md`. Take the facts from `research-draft.md` and from the user. Do not change `research-draft.md`.

```markdown
# Research

## Q1: <question text>
- <fact, with `file:line` or URL>
- <fact from the user> (from the user)

## Q2: <question text>
...

## Also found
- <important related fact, with `file:line` or URL>
```

Keep only facts that the evidence proves or that the user gave. Mark each fact that the user gave with "(from the user)". Do not include the items that the user skipped.

Tell the user:

- The number of gaps, and how the user resolved each one.

Tell the user: "Next: run `qrspi-design` with `<task-dir>`."

## Rules

- Do not research in this step. The user resolves the gaps.
- After this step, the research is done. Do not send new questions to research.
- Never give research `task.md`, `question-sources.md`, `question-reasons.md`, or `research.md`.
- The user resolves each gap with an answer or a skip. You recommend, then you wait for the user.
