---
name: qrspi-lite-research-resolve
description: Step of the QRSPI lite workflow between research and design. Grades each research answer in the research/ files. If some answers are weak, contradictory, or open, it interviews the user, who answers or skips each one. If no answer has a gap, it does not interrupt the user. It writes research-resolved.md with the grades and the resolutions only. It does not copy the facts. After this step, the research is done. Use it after qrspi-lite-research, or when the user says "qrspi lite research resolve", "/qrspi-lite-research-resolve", "resolve the research", or "settle the research gaps".
---

# QRSPI Lite Research Resolve

Read `~/.config/ervis-skills/settings.toml` at the start, unless you read it already in this session. If it is not there, go on without it. In this skill, `<section.key>` is a value from that file: for example, `<paths.data>` is the `data` key of `[paths]`.

## Dependencies

- **`simple-english`** (required). Follow it for all text that you write for the user. You can find it in `skills/productivity/` of this repository. If it is not available, stop. Tell the user to install it.
- **`mattpocock-skills/grilling`** (required). This skill does the interview in step 2. You can find it in the `mattpocock-skills` plugin of Matt Pocock. If it is not available, stop. Tell the user to install it.

This step is between research and design in QRSPI lite: Question, Research, Design, Structure, Plan, Test plan, Implement, PR.

Research writes its answers blind, one file for each area in `research/`. Some answers are strong. Others are weak, do not agree, or are missing. In this step you find these gaps. The user answers or skips each gap. After this step, the research is done. There are no more research questions.

You know the goal. Only the goal tells you which answers are strong enough for the task. Thus the grading happens here, on the side of the wall that knows the goal.

## Input

The user starts the skill like this: `qrspi-lite-research-resolve <task-dir>`. For example: `qrspi-lite-research-resolve ~/wiki/rate-limit`.

- **`<task-dir>`.** The first argument. This is the directory for all files of this task. If the user does not give it, ask for it.
- **`<task-dir>/task.md`.** What the user wants.
- **`<task-dir>/questions.md`.** The research questions, by area.
- **`<task-dir>/question-sources.md`.** The concept, area, and facet of each question.
- **`<task-dir>/question-reasons.md`.** Why the task needs each answer. If it does not exist, use `task.md` alone.
- **`<task-dir>/research/*.md`.** The answers, one file for each area.

If `research/` does not exist, stop. Tell the user to run `qrspi-lite-research` first.

## 1. Grade each answer

Read all input files. Give one grade to each answer:

- **Strong.** It has `file:line` or URL evidence. The evidence proves the claim. It does not only mention the claim.
- **Weak.** It is thin, only inferred, or has only one source.
- **Contradictory.** It does not agree with another answer, in the same area or in a different area. Each researcher saw one area only, so two researchers can describe the same code in different ways.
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

## 3. Write the resolutions

Write `<task-dir>/research-resolved.md`. Do not copy the facts from `research/`. Design reads them there. Do not change the files in `research/`.

```markdown
# Research resolved

## Resolutions
| Item | Grade | Resolution |
|---|---|---|
| Q4 | weak | Answer: <the fact from the user> (from the user) |
| Q9 | contradictory, with Q17 | Answer: <which is correct, and the fact> (from the user) |
| Q12 | open | Skip: the task does not need it |
| A3 Also found: <item> | important | Answer: <the fact> (from the user) |

## Not needed
<The questions that the task does not need, whatever their grade: Q2, Q7. Design does not use their answers.>
```

Each answer with the grade "strong" that is not in "Not needed" is a fact for design, as `research/` has it.

Tell the user the number of gaps, and how the user resolved each one.

Tell the user: "Next: run `qrspi-lite-design` with `<task-dir>`, in a new session, with Opus."

## Rules

- Do not research in this step. The user resolves the gaps.
- After this step, the research is done. Do not send new questions to research.
- Never give research `task.md`, `question-sources.md`, `question-reasons.md`, or `research-resolved.md`.
