---
name: qrspi-lite-design
description: Design step of the QRSPI lite workflow. Interviews the user about the design decisions, with the research facts as evidence, and writes design.md. The design has the current state, the desired end state, the patterns to follow, the decisions and their reasons, what is out of scope, and the open risks. Design is the lowest-cost point to change direction before planning. It reads task.md, the research/ files, research-resolved.md, question-sources.md, and question-reasons.md from the task directory. Use it after qrspi-lite-research-resolve, or when the user says "qrspi lite design", "/qrspi-lite-design", or "design this from the research".
---

# QRSPI Lite Design

Read `~/.config/ervis-skills/settings.toml` at the start, unless you read it already in this session. If it is not there, go on without it. In this skill, `<section.key>` is a value from that file: for example, `<paths.data>` is the `data` key of `[paths]`.

## Dependencies

- **`simple-english`** (required). Follow it for all text that you write for the user. You can find it in `skills/productivity/` of this repository. If it is not available, stop. Tell the user to install it.
- **`mattpocock-skills/grilling`** (required). This skill does the interview in step 2. You can find it in the `mattpocock-skills` plugin of Matt Pocock. If it is not available, stop. Tell the user to install it.

This is the design step of QRSPI lite: Question, Research, Design, Structure, Plan, Test plan, Implement, PR.

In this step you decide where the work goes, before anyone plans how. A change of direction costs the least here. After this step, each change costs more.

You know the goal again. Research found the facts without the goal. Now you weigh these facts against the goal, and the user makes the decisions.

## Input

The user starts the skill like this: `qrspi-lite-design <task-dir>`. For example: `qrspi-lite-design ~/wiki/rate-limit`.

- **`<task-dir>`.** The first argument. This is the directory for all files of this task. If the user does not give it, ask for it.
- **`<task-dir>/task.md`.** What the user wants.
- **`<task-dir>/research/*.md`.** The research answers, one file for each area. Each fact has a `file:line` reference or a URL.
- **`<task-dir>/research-resolved.md`.** The grades and the resolutions from `qrspi-lite-research-resolve`. It tells which answers the user corrected, which facts the user added, and which questions the task does not need. The research is done. Do not ask for more research.
- **`<task-dir>/question-sources.md`.** Why each research question exists. Use it to connect each fact to its concept, its area, and its facet. The facet tells the group of the fact in `design.md`, for example Invariants or Assumptions.
- **`<task-dir>/question-reasons.md`.** Why the task needs each answer. Use it to find the decisions: each reason that names a decision needs a decision in `design.md`. If a decision has no fact behind it, the research has a gap. Ask the user, as in step 2. If the file does not exist, use `task.md` alone.

If `research-resolved.md` does not exist, stop. Tell the user to run `qrspi-lite-research-resolve` first.

The facts for design are:

- the answers in `research/`, except the questions under "Not needed" in `research-resolved.md`
- the answers of the user in `research-resolved.md`, in place of the answers that they correct
- the answers that the user skipped are not facts

## 1. Read the input

If `design.md` exists and its first line under the title is `Status: interview in progress`, a session before this one stopped during the interview. Read `design.md`. Continue the interview at the first decision that it does not have. Do not ask again about the decisions that it has.

Otherwise, read all of `task.md`, the files in `research/`, `research-resolved.md`, `question-sources.md`, and `question-reasons.md`. Know what the task wants and what exists now before you do more.

Done when you can say in two or three sentences what exists now and what must change.

## 2. Interview the user

Run `grilling`, with these differences:

1. **Evidence.** Base each recommendation on the facts for design. Give the `file:line` reference or the URL. If a recommendation goes against a fact, say so.
2. **Existing patterns first.** Recommend a pattern that the code already uses. There are two reasons. The code stays consistent. Also, the team approved these patterns, and they work in production. Look for features with the same shape, not only features with the same name. For example, a register page has the same shape as a contact form: an untrusted user sends a form. Take over what these features do, including their protections, for example rate limits and bot protection. If the work leaves out something that they have, that is a decision. Tell why. Recommend a new pattern only when no existing pattern fits. Then say clearly that it is new, and tell why no existing pattern fits. In `design.md`, each decision shows if it is existing or new.
3. **Facts.** Do not look up facts yourself, and do not send an agent. If a decision needs a fact that the research does not have, ask the user for it. If the user is not sure, help the user. Tell what the decision loses without the fact. Suggest who can know it, for example a teammate or the owner of the product. Mark each such fact with "(from the user)" in `design.md`.
4. **Output.** Before the first question, write the "Current state" section of `design.md` (step 3), with the line `Status: interview in progress` under the title. After each answer of the user, add the decision to "Decisions" at once. A long interview makes the session large, and a large session costs more for each call and gives worse output. When the session gets large, tell the user to continue in a new session. The new session reads `design.md` and continues (step 1).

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

Status: interview in progress

## Current state
<What exists now: each fact for design that the task needs. Each fact has a file:line reference or "(from the user)", and the ID of its question.
Put each fact in one group. If a group has no facts, write "None found".>

### How it works
- A report has the states draft and published. `app/models/report.rb:12` (Q3)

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

### Config, limits, and errors
<Settings that change what the code does, the limits that apply, and what happens when it fails.>
- Reports time out after 60 seconds. `config/reports.rb:4`

### Tests
<The tests that check this code now.>
- The share flow is tested in `spec/requests/reports_share_spec.rb:10`

### Precedent
<Features with the same shape, and the protections that they have.>
- The invite form has a rate limit. `app/controllers/invites_controller.rb:6`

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

"Current state" is the only copy of the facts for the later steps. Structure, plan, and test plan read `design.md`, not the files in `research/`. Thus put in it each fact that the task needs. Leave out the facts that the task does not need.

Keep the other sections short. They set the direction. They are not a specification. Structure and Plan add the detail later.

When the interview is done, remove the line `Status: interview in progress`. Show `design.md` to the user. Change it until the user approves it.

Done when the user approves the design.

## 4. Hand off

Tell the user: "Next: run `qrspi-lite-structure` with `<task-dir>`, in a new session, with Opus."

## Rules

- Do not plan the work in this step. Do not write file-by-file changes or code. Structure and Plan do that.
