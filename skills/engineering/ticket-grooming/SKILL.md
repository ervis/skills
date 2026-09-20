---
name: ticket-grooming
description: Groom a JIRA/GitHub ticket, issue, user story, or spec until a coding agent could build it with zero open questions. Attempts the implementation plan to surface real gaps, verifies every claim the ticket makes against the actual codebase, and writes a grooming document containing ranked blocking questions for product plus a rewritten dev-ready ticket. Use this whenever the user pastes a ticket, story, spec, or a link to one, or says things like "is this ticket ready", "groom this", "refine this story", "challenge this ticket", "poke holes in this", "is there enough context here to build this", or complains that a ticket is vague, a wishlist, UX-only, or missing business scope. Also use it before starting implementation work from a ticket the user did not write themselves.
---

# Ticket Grooming

A ticket is ready when **a competent coding agent could implement it end to end without asking anyone a question.** That is the only test - not whether it is well written or has a template filled in.

Tickets take whatever shape their author needed: a screen, an API change, a bug report, a half-formed idea. Work from what is in front of you rather than expecting a house style.

## What only the ticket can answer

An implementing agent has the repository. It can read the schema, the endpoints, the call sites and the current behavior, and it should - a ticket owes it none of that.

What the code can never supply is everything that exists only in someone's head. That is what a ticket is for, and it is the entire subject of a grooming pass. Work only these eleven. Anything outside them, go and look it up instead of asking.

Who holds each answer matters as much as what it is. The person who wrote the ticket knows the business and usually not the codebase, so they can tell you what should happen and why, but not which module it lands in. A ready ticket is therefore not something they hand you finished - it is their answers plus the technical resolution you derive from the code. Keep those two contributions distinct all the way through, because mixing them is what produces a grooming document its own reader cannot act on.

| Required answer | Why the code cannot supply it |
|---|---|
| **Intent** - the outcome wanted, and why now | Code shows what the system does, never what it is for |
| **Definitions** - what the ticket's business terms mean, and which source is authoritative where several could serve | A field named `tier` does not tell you whether it means what this ticket means by tier |
| **Behavior** - what should happen, including branches that do not exist yet: empty, error, unauthorized, concurrent, partial | Code gives you current behavior. The delta is the ticket |
| **Boundary** - what is deliberately out | Absence of code is not a decision; there is nothing to read this off |
| **Authority** - who should be allowed, and what everyone else gets | Code tells you who currently can, which may be the thing being fixed |
| **Existing behavior** - which current behavior is load-bearing, and whether it stays supported | Code proves behavior exists. Only a person knows whether anyone relies on it, or it is a bug nobody reported |
| **Constraints** - expected volume, acceptable latency, cost ceiling, privacy and retention rules | Measuring the system gives you what is, not what is required |
| **Existing data** - what already-stored records should mean under the new rules, and whether they are changed to match | Code shows the records and the shape they are in. Whether an old row is now wrong, merely old, or fine as it stands is a business call |
| **Dependencies** - work, data or services this needs that do not exist yet | Code cannot show you what has not been built |
| **Acceptance** - what the business will accept as done, in terms you could write a failing test for | Passing tests tell you the code does what it does, not whether it does the right thing |
| **Referents** - which one, wherever the ticket says "the X" and the codebase holds several | The answer is in the code, but not uniquely. Someone has to point |

Two of these carry more weight than they look.

**Intent** is the only one that helps with questions nobody asked. You will never close every gap - tickets meet reality and reality raises something new. An agent that understands why the work is wanted picks what the author would have picked; one that does not picks whatever is easier to build. So Intent matters most exactly when the ticket looks complete.

**Referents** is the cheapest and the most often skipped. A ticket saying "the settings page" where three exist sends the work to the wrong code before a line is written.

## Finding the gaps

Three passes find the gaps; the coverage table proves you looked everywhere. Keep those jobs separate. Leading with the table finds only table-shaped problems, because you stop at the first plausible answer in each row. Running only the passes means what gets reviewed depends on what caught your eye, which is how two runs of this skill on one ticket review different things.

Discover with the passes, then account for all eleven before writing the document.

**1. Try to build it.** Plan the implementation for real: files changed, data model, API contract, migration, what the tests assert. The moment you reach for a guess, stop - **that guess is a finding.** Record what you had to decide and what you would have decided. This is the engine of the skill, because gaps found by walking into them are real and gaps recalled from a template usually are not.

**2. Verify every claim, and go after the assumptions.** Tickets assert things: "the dashboard already shows totals", "the endpoint returns the user's tier", "this field is optional". Claims written from memory drift from the code, and one wrong claim can invalidate a whole design. Check each against the repo:

- **Confirmed** - cite `file:line`.
- **Contradicted** - say what the code actually does, with the citation. Your most valuable findings; surface them loudly.
- **Unverifiable** - not in this repo, or not visible from here. Say so. Never quietly promote an unverifiable claim to confirmed, and never invent a citation.

With no code access at all, say so once at the top and mark the claim table unverifiable throughout. A pass without code checking is still useful, just weaker, and the reader needs to know which one they are holding.

Then look for what the ticket assumed rather than asserted. A claim is stated, so someone can check it; an assumption is load-bearing and invisible, which is exactly why nobody does. "Add a column to the export" assumes the export is generated somewhere that has that data in scope. "Let admins reassign ownership" assumes ownership is single-valued. Go at the strong ones - the ones where the ticket collapses if they are wrong - rather than cataloguing every premise. An assumption that survives checking costs you a line; one that does not is usually the whole ticket.

**3. Read the ticket against the eleven.** Go through the required answers and mark the ones this ticket never supplies. Which ones come up empty tells you what kind of ticket you are holding:

- **Written from the user's view** - tends to leave Definitions, Authority and Existing behavior open.
- **Written from the system's view** - tends to leave Intent, Behavior at the edges, and Boundary open.
- **A bug report** - describes the symptom and usually decides nothing about the fix, starting with whether the current behavior is wrong or merely surprising.
- **A change request** - most often reads as complete and is not. Most of it is claims about shipped behavior, so pass 2 carries the weight, and what it leaves open sits downstream of the change: Existing behavior and Dependencies.

Expect the gaps to cluster, and do not assume the cluster is where it was last time.

## What the change does to the system

The three passes ask whether the ticket carries what only it can carry. That is not the same question as what this change does to the code it lands in, and the second question is where the expensive surprises live. Three probes, once you can locate the work.

**Find the precedent first, because it decides what kind of work this is.**

Match on the properties that generate the hard problems, not on what the feature is called. A contact-us form has nothing in common with a newsletter signup as a feature, but both are unauthenticated public write endpoints, and that property is what pulls in rate limiting, spam handling, input sanitisation and abuse logging. If the codebase has already shipped one, all of that is solved, reviewed and running in production - and none of it appears in the ticket.

So ask what this change actually is underneath. Some properties that carry weight, because each one drags a set of concerns behind it:

- reachable without authentication, or crossing a tenant boundary
- writes rather than reads, or accepts content a user supplies
- sends something outbound - mail, webhook, push - which makes it an abuse vector
- runs long or runs async, so it can be retried, duplicated or abandoned partway
- touches personal data, money, or anything with a retention rule
- unbounded input: bulk upload, pagination over an unknown row count
- changes the meaning of rows already stored, or needs them rewritten to match

A ticket usually carries several. Check each one separately, because that is the resolution the answer comes at.

**Where a property has precedent, it is your design.** Those decisions were made, reviewed and shipped. Most of what looks like an open question is already answered, and asking again wastes everyone's time. Cite the precedent and follow it. Where the ticket wants to diverge, the divergence itself is the question - usually either a real requirement nobody stated, or an accident.

**Where a property is new to this codebase, say so, because it changes the verdict.** The unknowns are not in the ticket, they are in the code, and no amount of answering questions will surface them. Name what a spike has to find out and what would make the approach fail.

Most tickets come back mixed: precedent for three properties, nothing for the fourth. That is the useful answer, and it is far more actionable than a verdict on the whole ticket - it says build these, spike that, and it tells you where the estimate is soft. The verdict follows the weakest property, not the average.

**Check what the change does to the invariants.** Every abstraction guarantees something today - what is always true, what has to hold before a call, what the caller may rely on afterwards. Work out which of those the change touches, then sort each into: preserved, deliberately broken, or broken by accident. Only the third is a defect, and the ticket will almost never tell you which is which, because the author was thinking about the feature rather than the guarantee. A consistency break that turns out to be intended is worth stating in the ticket anyway - the next person to read the code will otherwise file it as a bug.

**Cross the lifecycles.** Walk the subject's own lifecycle - created, changed, disabled, deleted, restored - and then walk the lifecycle of everything it associates with, and cross the two. Include the records already sitting in the database, which are the ones that went through those transitions before the new rules existed and are therefore the least likely to satisfy them. This is the probe that generates rather than recalls, which is why it finds what a checklist cannot: what happens to a dashboard shared with a team when its owner is deactivated, to an in-flight export when its source is deleted, to a schedule whose recipient loses access. The ticket describes the steady state. The bugs are in the transitions, and most of them are in the transitions of the *other* thing.

Findings here do not get new rows in the coverage table. They land as questions under the required answers they belong to - a broken invariant is usually an Intent or Boundary question, a lifecycle hole is usually Behavior or Existing behavior. The table stays at eleven.

### Accounting for all eleven

Give every required answer a status, so a reader can tell the difference between one you considered and closed and one you never reached. Without the table those look identical.

- **Answered** - the ticket supplies it. Quote or point to where.
- **Open** - nobody has decided. Every Open has to appear downstream as a blocking question or a stated assumption; an Open with nothing attached means the review is unfinished.
- **N/A** - genuinely does not apply, plus the reason. This is a claim you are making, so make one you would defend: "no UI, internal job" is a reason, "probably not relevant" is not.

Resist the pull toward a uniform table. Most tickets leave two or three open, not eleven, and eleven Opens usually means you stopped reading the ticket and started filling in a form.

The table and the questions do different jobs. The table guarantees you looked at everything; the filter below decides what is worth anyone else's attention. An Answered row needs no question, and an Open row only becomes one if it survives the filter.

## Which questions earn their place

This is what separates a document people act on from one they close. **A question belongs in the output only if a wrong answer changes the code.**

Before writing one down: if the author guessed the likeliest answer and got it wrong, would we rewrite something? If not, it is noise, and noise buries the real ones. Thirty questions get ignored; four blocking ones get answered today.

Then sort what survives:

- **You can assume it** - low-risk, one answer obviously right, cheap to fix if wrong. Take it and write it down. A stated assumption gets corrected; a silent one becomes a bug.
- **It has to be asked** - everything else.

There is no third pile for questions the code could answer, because the eleven never generate one. If you find yourself about to ask about the current schema or how an existing endpoint behaves, that is not a required answer - go and read it.

### Ask it in their language

Every question has to be answerable by someone who knows the business and not the codebase. That is who writes tickets, and a question they cannot parse gets no answer, a guessed answer, or a meeting.

So before each question, check what it actually requires. "Should `email_template` be nullable on `report_schedule`?" requires knowing the schema. The business decision underneath it is "should a report with no custom template keep sending exactly what it sends today?" - same fork in the code, askable by anyone. Find that version, or answer it yourself.

This is a test of the question, not of the reader. If you cannot restate it without naming a table, a class or a file, it is usually a decision you should be making, and you are asking because it feels safer to. Make the call, write it under assumptions, and say what it would cost to be wrong.

For each question, say what breaks if we guess wrong. The consequence is what gets it answered. "What happens to existing subscriptions?" gets skimmed. "What happens to the 40k existing subscriptions - backfilling them as active may bill people who cancelled" gets answered.

## Output

Write to a file, because this is a loop: answers come back, you run again, the document updates, the verdict flips. Save as `<TICKET-KEY>-grooming.md` in the current directory, or in an existing `grooming/`, `docs/` or `thoughts/` directory.

```markdown
# Grooming: <TICKET-KEY> - <title>

## Verdict
Ready / Ready for a spike / Not ready, and why in one sentence.
<N> blocking questions, <N> contradicted claims.
Precedent: <properties with a prior example> settled; <properties without> need a spike.

## Coverage
| Required answer | Status | Note |
|---|---|---|
| Intent | Answered / Open / N/A | one line |
| Definitions | | |
| Behavior | | |
| Boundary | | |
| Authority | | |
| Existing behavior | | |
| Existing data | | |
| Constraints | | |
| Dependencies | | |
| Acceptance | | |
| Referents | | |

## Blocking questions
Numbered, most blocking first:
**1. <question>**
Breaks if wrong: <what we build wrong, and what that costs>
Answer belongs in: <which required answer it closes>

## Claim check
| Claim or assumption | Verdict | Evidence |
|---|---|---|
| ... | Confirmed / Contradicted / Unverifiable | `path/file.ts:120`, or why not checkable |

## Impact
What the change does to the system, from the probes:
- **Precedent** - per property. What each one is, the prior example that settles it and what that settles, or what a spike would have to find out.
- **Invariants** - what it touches, each marked preserved, broken on purpose, or broken by accident.
- **Lifecycles** - transitions of the subject and its associations that nobody has decided.
- **Stored records** - what already exists that the new rules would judge differently.

## Answered from the code
Things the ticket left vague that the repo settles. Answer plus citation.

## Assumptions taken
Gaps filled with a stated assumption, and the cost of being wrong.

## Rewritten ticket
<below>
```

### The rewritten ticket

Write the ticket as it should look once the blocking questions are answered, marking each unanswered spot `TBD (Q3)` so gaps show in the shape of the finished artifact rather than buried in a list.

It has two halves, and the split is the point.

**What the business decided** carries the required answers, written so the ticket's author can read every line and confirm or correct it. No table names, no class names, no file paths. This half is theirs, and they have to be able to own it.

**How that resolves in the code** carries your translation of it: which components change, what the current behavior is, which decisions the code already forces. Cite `file:line` throughout. This half is yours, and it is what makes the ticket buildable without a second round of questions. It is also disposable - if it turns out to be wrong, the business half still stands.

Keeping them apart means the author reviews only what they can judge, and the implementer gets the groundwork without having to redo it. Merged, the author skims past a paragraph of schema and silently stops reviewing.

Referents spans both: the business half names which user-facing thing is meant, and the code half resolves that to the actual module.

Preserve the author's intent exactly. You are completing their thinking, not replacing it. If you think the ticket asks for the wrong thing, that is a question, not a rewrite.

```markdown
## What the business decided
<no table, class or file names anywhere in this half>

### Intent
The outcome wanted and why now. Not the implementation.

### Definitions
Each business term the ticket relies on, and which system is the
authority for anything displayed or computed.

### Behavior
The contract as concrete scenarios, including nothing-to-show, failure,
not-allowed and two-people-at-once.

### Boundary
Explicitly out of scope. Be specific - this is where scope creep stops.

### Authority
Who can do what, and what everyone else sees.

### Existing behavior
Only when this alters something already shipping: what happens today,
whether that keeps working, and who is relying on it.

### Existing data
What the records already stored should mean once this ships: still
correct, wrong and needing correction, or correct but incomplete. If
they change, say what they become and whether anyone is told.

### Constraints
Expected volume, acceptable wait, cost, privacy and retention. Say
"none expected" rather than leaving it blank.

### Dependencies
What this is blocked on, and whether each exists today.

### Acceptance
Given / When / Then, each one something you could write a failing test
for today, and each one the business would accept as proof.

## How that resolves in the code
<your translation, cited - the author does not need to review this>

### Components
What changes, what is new, with `file:line` for each.

### Current behavior
What the code does today at each of those points, cited.

### Migration
How stored records get from where they are to what the business half
says they should be: what runs, roughly how many rows, whether it can
be reversed, and what reads those rows in the meantime. "No migration
needed" is an answer, and worth stating so nobody re-derives it.

### Decisions the code forces
Where the codebase leaves only one sane option, and why. These are
decisions, not questions - they need no answer from anyone.

## Open questions
TBD items, linked to the numbered questions above.
```

A worked pair sits in `references/`: [`example-ticket-before.md`](./references/example-ticket-before.md) as a product owner would write it, and [`example-ticket-after.md`](./references/example-ticket-after.md) once groomed, with the code half verified against a real repository. Read them when the split between the halves is unclear, or to calibrate how much belongs in each.

Acceptance is the real checkpoint - try writing the test for each as you go. A criterion you cannot turn into an assertion has decided nothing, so "done" ends up resting on opinion. That makes it a blocking question, not a criterion.

## Reading the ticket in

The user will paste the ticket or give you a link. For a link, use whatever this session actually has - an issue-tracker connector, a repo CLI, a fetch tool. Harnesses differ, so look rather than assume. If nothing reaches it, ask them to paste the body; never guess at a ticket you could not read.

Pull the comments too where you can. Half the missing context usually sits in a thread where someone already asked one of your questions, and repeating it makes the document look careless.

## Running it again

After answers come back, re-run on the updated ticket: fold them in, re-verify the claims (code moves), reassess. Say what changed - which questions closed, which answers opened new ones.

Do not soften the verdict to be encouraging. "Not ready, one blocking question left" is useful; calling something ready when it is not is the exact failure this skill exists to prevent.

The same applies to the spike verdict, which is the easier one to fudge because the ticket can look finished. A ticket with every question answered, whose riskiest property this codebase has never shipped, is still a ticket whose unknowns have not been found yet. Say that, and say which property it is.
