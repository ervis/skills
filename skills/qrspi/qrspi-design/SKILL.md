---
name: qrspi-design
description: Design step of the QRSPI workflow. Interviews the user about the design decisions, with the research facts as evidence, and writes design.md. The design has the current state, the desired end state, the patterns to follow, the decisions and their reasons, what is out of scope, and the open risks. Design is the lowest-cost point to change direction before planning. It reads task.md, research.md, question-sources.md, and question-reasons.md from the task directory. Use it after qrspi-research-resolve, or when the user says "qrspi design", "/qrspi-design", or "design this from the research".
---

# QRSPI Design

Read `~/.config/ervis-skills/settings.toml` at the start, unless you read it already in this session. If it is not there, go on without it. In this skill, `<section.key>` is a value from that file: for example, `<paths.data>` is the `data` key of `[paths]`.

## Dependencies

- **`simple-english`** (required). Follow it for all text that you write for the user. You can find it in `skills/productivity/` of this repository. If it is not available, stop. Tell the user to install it.
- **`mattpocock-skills/grilling`** (required). This skill does the interview in step 2. You can find it in the `mattpocock-skills` plugin of Matt Pocock. If it is not available, stop. Tell the user to install it.

This is the design step of QRSPI: Question, Research, Design, Structure, Plan, Test plan, Implement, PR.

In this step you decide where the work goes, before anyone plans how. A change of direction costs the least here. After this step, each change costs more.

You know the goal again. Research found the facts without the goal. Now you weigh these facts against the goal, and the user makes the decisions.

## Input

The user starts the skill like this: `qrspi-design <task-dir>`. For example: `qrspi-design ~/wiki/rate-limit`.

- **`<task-dir>`.** The first argument. This is the directory for all files of this task. If the user does not give it, ask for it.
- **`<task-dir>/task.md`.** What the user wants.
- **`<task-dir>/research.md`.** The final research facts from `qrspi-research-resolve`. Each fact has a `file:line` reference or a URL, or a note that the user gave it. The research is done. Do not ask for more research.
- **`<task-dir>/question-sources.md`.** Why each research question exists. Use it to connect each fact to its concept, its area, and its facet. The facet tells the group of the fact in `design.md`, for example Invariants or Assumptions.
- **`<task-dir>/question-reasons.md`.** Why the task needs each answer. Use it to find the decisions: each reason that names a decision needs a decision in `design.md`. If a decision has no fact behind it, the research has a gap. Ask the user, as in step 2. If the file does not exist, use `task.md` alone.

If `research.md` does not exist, stop. Tell the user to run `qrspi-research-resolve` first.

## 1. Read the input

Read all of `task.md`, `research.md`, `question-sources.md`, and `question-reasons.md`. Know what the task wants and what exists now before you do more.

Done when you can say in two or three sentences what exists now and what must change.

## 2. Interview the user

Run `grilling`, with these differences:

1. **Evidence.** Base each recommendation on the facts in `research.md`. Give the `file:line` reference or the URL. If a recommendation goes against a fact, say so.
2. **Existing patterns first.** Recommend a pattern that the code already uses. There are two reasons. The code stays consistent. Also, the team approved these patterns, and they work in production. Look for features with the same shape, not only features with the same name. For example, a register page has the same shape as a contact form: an untrusted user sends a form. Take over what these features do, including their protections, for example rate limits and bot protection. If the work leaves out something that they have, that is a decision. Tell why. Recommend a new pattern only when no existing pattern fits. Then say clearly that it is new, and tell why no existing pattern fits. In `design.md`, each decision shows if it is existing or new.
3. **Facts.** Do not look up facts yourself, and do not send an agent. If a decision needs a fact that `research.md` does not have, ask the user for it. If the user is not sure, help the user. Tell what the decision loses without the fact. Suggest who can know it, for example a teammate or the owner of the product. Mark each such fact with "(from the user)" in `design.md`.
4. **Output.** Write `design.md` (step 3).

Where `grilling` and this skill do not agree, this skill wins.

Ask about the decisions that need human judgment, for example:

- Which of the patterns in the code does the work follow? Which patterns must it not follow?
- Which approach does the work take, when research shows more than one?
- What must be true when the work is done, and how do we check it?
- What is out of scope?

For each option, show what it is, where the code already uses it (`file:line`), and its cost.

Done when each decision has an answer from the user.

## 3. Write the design

Write `<task-dir>/design.md`:

```markdown
# Design

## Current state
<What exists now, from research.md. Each fact has a file:line reference.
Put each fact in one group. If a group has no facts, write "None found".>

### How it works
- A report has the states draft and published. `app/models/report.rb:12`

### Invariants
<Rules that the code enforces. The work must keep them, or change them on purpose.>
- A report always has an owner. `app/models/report.rb:14`

### Assumptions
<What the code takes as true without a check. If the work depends on one, it is a risk.>
- The code assumes that a member has one account. `app/models/member.rb:8`

### Cascades
<Changes here that cause changes somewhere else.>
- Reports are destroyed with the member. `app/models/member.rb:20`

### Who depends on it
<Callers, consumers of the same data, and owners. When the work changes something, this list shows what else can break.>
- The dashboard reads the reports table. `app/dashboards/reports_widget.rb:30`

### Lifecycle
<The states and the moves between them. New code must handle each state.>
- A report moves from draft to published when the owner shares it. `app/models/report.rb:40`

## Desired end state
<What we build, and how we check that it is correct.>

## Patterns to follow
<Code patterns that the work must follow, with file:line references.
Also the patterns that research found and that the work must not follow, and why.
Mark each new pattern with "(new)", and tell why no existing pattern fits.>

## Decisions
<Mark each decision "existing" or "new".
Existing: the codebase already does this. Give the file:line reference of the place that does it.
New: the codebase does not do this yet. Tell why no existing way fits.>
1. **<decision>** (existing): <the choice> - <why>. Done the same way in <file:line>.
2. **<decision>** (new): <the choice> - <why>. No existing way fits, because <reason>.

## Not doing
<What is out of scope. This stops the scope from growing in later steps.>

## Open risks
<What is not certain and can show during the work.>
```

Keep it short. It is a document that sets the direction. It is not a specification. Structure and Plan add the detail later.

Show `design.md` to the user. Change it until the user approves it.

Done when the user approves the design.

## 4. Hand off

Tell the user: "Next: run `qrspi-structure` with `<task-dir>`."

## Rules

- The user makes the decisions. You recommend, then you wait for the answer.
- Prefer the patterns that the code already uses. Do not invent a pattern when an existing one fits.
- Do not write `design.md` before the interview in step 2 is done.
- Do not research in this step. Research happens only in `qrspi-research`.
- Each pattern and each current-state fact has a `file:line` reference.
- Do not plan the work in this step. Do not write file-by-file changes or code. Structure and Plan do that.
