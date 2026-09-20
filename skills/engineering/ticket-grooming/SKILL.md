---
name: ticket-grooming
description: Groom a JIRA/GitHub ticket, issue, user story, or spec until a coding agent could build it with zero open questions. Attempts the implementation plan to surface real gaps, verifies every claim the ticket makes against the actual codebase, and writes a grooming document containing ranked blocking questions for product plus a rewritten dev-ready ticket. Use this whenever the user pastes a ticket, story, spec, or a link to one, or says things like "is this ticket ready", "groom this", "refine this story", "challenge this ticket", "poke holes in this", "is there enough context here to build this", or complains that a ticket is vague, a wishlist, UX-only, or missing business scope. Also use it before starting implementation work from a ticket the user did not write themselves.
---

# Ticket Grooming

A ticket is ready when **a competent coding agent could implement it end to end without asking anyone a question.** That is the only test - not whether it is well written or has a template filled in.

Tickets take whatever shape their author needed: a screen, an API change, a bug report, a half-formed idea. Work from what is actually in front of you rather than expecting a house style. Whatever the form, a ticket makes **claims** about how things work today and leaves **decisions** open about how they should work. Grooming checks the claims and closes the decisions now, while they still cost a discussion instead of a rewrite.

## Finding the gaps

Three passes find the gaps; a coverage table proves you looked everywhere. Keep those jobs separate. Leading with the table would find only table-shaped problems, because you would stop at the first plausible answer in each row. Running only the passes means what gets reviewed depends on what caught your eye, which is how two runs of this skill on the same ticket end up reviewing different things.

So: discover with the passes, then account for every axis before writing the document.

**1. Try to build it.** Plan the implementation for real: files changed, data model, API contract, migration, what the tests assert. The moment you reach for a guess, stop - **that guess is a finding.** Record what you had to decide and what you would have decided. This is the engine of the skill, because gaps found by walking into them are real and gaps recalled from a template usually are not.

**2. Verify every claim.** Tickets assert things: "the dashboard already shows totals", "the endpoint returns the user's tier", "this field is optional". Claims written from memory drift from the code, and one wrong claim can invalidate the whole design. Check each against the repo:

- **Confirmed** - cite `file:line`.
- **Contradicted** - say what the code actually does, with the citation. Your most valuable findings; surface them loudly.
- **Unverifiable** - not in this repo or not visible from here. Say so. Never quietly promote an unverifiable claim to confirmed, and never invent a citation.

With no code access at all, say so once at the top and mark the claim table unverifiable throughout. A pass without code checking is still useful, just weaker, and the reader needs to know which one they are holding.

**3. Read it against the target shape.** The [rewritten ticket](#the-rewritten-ticket) below lists what any ticket has to decide. Go through it section by section and mark the ones this ticket never answers - those are your gaps.

This catches what pass 1 misses when a ticket is written at a single altitude, and which sections come up empty tells you what kind of ticket you are holding:

- **Written from the user's view** - tends to leave data, permissions and existing records open.
- **Written from the system's view** - tends to leave user-visible behavior, failure states and the scope boundary open.
- **A bug report** - usually describes the symptom and decides nothing about the fix, including whether the current behavior is wrong or merely surprising.
- **A change request** - the one that most often reads as complete and is not. Most of it is claims about behavior that already ships, so pass 2 carries the weight here. What it leaves open is everything downstream of the change: whether the old behavior stays supported or goes away, who is relying on it today, and how existing records and callers get moved across.

Expect the gaps to cluster, and do not assume the cluster is where it was last time.

### Accounting for every axis

The axes are the [rewritten ticket](#the-rewritten-ticket)'s sections, one row each in the coverage table. That is deliberate: the shape a ticket has to end up in is the same shape you review it against, so there is one list to keep current instead of two.

Give every row a status. The point is that a reader can tell the difference between an axis you considered and closed and one you never reached - without the table, both look identical.

- **Decided** - the ticket answers it, or the code does and you cite where. Not "probably fine" and not "the obvious thing".
- **Open** - nobody has decided this yet. Every Open row has to show up downstream as either a blocking question or a stated assumption. An Open row with nothing attached means the review is unfinished.
- **N/A** - genuinely does not apply, plus the reason. This is a claim you are making, so make one you would defend: "no UI, internal job" is a reason, "probably not relevant" is not.

Resist the pull toward a uniform table. Most tickets have two or three Open axes, not ten, and a table of ten Opens usually means you stopped reading the ticket and started filling in a form.

The table and the questions do different jobs, which is why both exist. The table guarantees you looked at everything. The filter below decides what is worth anyone else's attention. A Decided row needs no question, and an Open row only becomes one if it survives that filter.

## Which questions earn their place

This is what separates a document people act on from one they close. **A question belongs in the output only if a wrong answer changes the code.**

Before writing one down: if product guessed the likeliest answer and got it wrong, would we rewrite something? If not, it is noise, and noise buries the real ones. Thirty questions get ignored; four blocking ones get answered today.

Sort what survives:

- **You can answer it** - anything the code already decides. Answer it with a citation, keep it off product's list. Routing a question about your own schema to product costs them a round trip for an answer the code already gives you.
- **You can assume it** - low-risk, one answer obviously right, cheap to fix if wrong. Take it and write it down. A stated assumption gets corrected; a silent one becomes a bug.
- **Only product can answer it** - business intent, tradeoffs, what the user is actually trying to do. These go in the document.

For each question, say what breaks if we guess wrong. The consequence is what gets it answered. "What happens to existing subscriptions?" gets skimmed. "What happens to the 40k existing subscriptions - backfilling them as active may bill people who cancelled" gets answered.

## Output

Write to a file, because this is a loop: answers come back, you run again, the document updates, the verdict flips. Save as `<TICKET-KEY>-grooming.md` in the current directory, or in an existing `grooming/`, `docs/` or `thoughts/` directory.

```markdown
# Grooming: <TICKET-KEY> - <title>

## Verdict
Ready / Not ready, and why in one sentence.
<N> blocking questions, <N> contradicted claims.

## Coverage
| Axis | Status | Note |
|---|---|---|
| Goal | Decided / Open / N/A | one line |
| Context | | |
| Scope | | |
| Behavior | | |
| Data | | |
| Permissions | | |
| Changing existing behavior | | |
| Limits | | |
| Dependencies | | |
| Acceptance criteria | | |

## Blocking questions
Numbered, most blocking first:
**1. <question>**
Breaks if wrong: <what we build wrong, and what that costs>
Answer belongs in: <section of the ticket>

## Claim check
| Claim | Verdict | Evidence |
|---|---|---|
| ... | Confirmed / Contradicted / Unverifiable | `path/file.ts:120`, or why not checkable |

## Answered from the code
Resolved without product. Answer plus citation.

## Assumptions taken
Gaps filled with a stated assumption, and the cost of being wrong.

## Rewritten ticket
<below>
```

### The rewritten ticket

Write the ticket as it should look once the blocking questions are answered, marking each unanswered spot `TBD (Q3)` so gaps show up in the shape of the finished artifact rather than buried in a list.

Preserve product's intent exactly. You are completing their thinking, not replacing it. If you think the ticket asks for the wrong thing, that is a question, not a rewrite.

```markdown
### Goal
One sentence. The business outcome, not the implementation.

### Context
Why now, what exists today, what problem this solves.

### Scope
In / Out. Be specific about Out - this is where scope creep stops.

### Behavior
The system contract as concrete scenarios, including the unhappy paths:
empty, loading, failed, unauthorized, concurrent.

### Data
Each field, where it comes from, stored vs derived, and what happens to
records that already exist.

### Permissions
Who can do what, and what everyone else sees.

### Changing existing behavior
Only when this alters something already shipping: what it does today,
whether that stays supported, who depends on it, and how existing
records and callers move across.

### Limits
Volume, latency and cost where they could plausibly bite. Say "no limit
expected" rather than leaving it blank.

### Dependencies
Anything this is blocked on: data, a service, another team's work, a
decision elsewhere. Note whether each exists today.

### Acceptance criteria
Given / When / Then, each one something you could write a failing test for
today.

### Open questions
TBD items, linked to the numbered questions above.
```

The acceptance criteria are the real checkpoint - try writing the test for each as you go. A criterion you cannot turn into an assertion has decided nothing, so "done" ends up resting on opinion. That makes it a blocking question, not a criterion.

## Reading the ticket in

The user will paste the ticket or give you a link. For a link, use whatever this session actually has - an issue-tracker connector, a repo CLI, a fetch tool. Harnesses differ, so look rather than assume. If nothing reaches it, ask them to paste the body; never guess at a ticket you could not read.

Pull the comments too where you can. Half the missing context usually sits in a thread where someone already asked one of your questions, and repeating it makes the document look careless.

## Running it again

After answers come back, re-run on the updated ticket: fold them in, re-verify the claims (code moves), reassess. Say what changed - which questions closed, which answers opened new ones.

Do not soften the verdict to be encouraging. "Not ready, one blocking question left" is useful; calling something ready when it is not is the exact failure this skill exists to prevent.
