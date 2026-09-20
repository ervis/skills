---
name: ticket-grooming
description: Groom a JIRA/GitHub ticket, issue, user story, or spec until a coding agent could build it with zero open questions. Attempts the implementation plan to surface real gaps, verifies every claim the ticket makes against the actual codebase, and writes a grooming document containing ranked blocking questions for product plus a rewritten dev-ready ticket. Use this whenever the user pastes a ticket, story, spec, or a link to one, or says things like "is this ticket ready", "groom this", "refine this story", "challenge this ticket", "poke holes in this", "is there enough context here to build this", or complains that a ticket is vague, a wishlist, UX-only, or missing business scope. Also use it before starting implementation work from a ticket the user did not write themselves.
---

# Ticket Grooming

## The bar

A ticket is ready when **a competent coding agent could implement it end to end without asking anyone a question.**

That is the only test. Not "is it well written", not "does it have a template filled in". A ticket can be beautifully formatted and still fail, and a three-line ticket can pass if the three lines happen to close every decision.

This bar matters because of where tickets usually come from. Product writes what the user should see. That is a real and useful thing to write, but it describes a surface, not a system. Underneath every UX sentence sits a pile of decisions nobody made: where that number comes from, what happens when it is missing, who is allowed to see it, what happens to the rows that already exist. When those decisions are not in the ticket, they get made silently during implementation by whoever is typing. That is how a ticket turns into a wishlist: it reads as complete, and the real scope only becomes visible after the work has started.

Your job is to drag those decisions into the open **before** the work starts.

## How to find the gaps

Do not run down a checklist. Checklists find checklist-shaped problems and miss the ones that actually hurt. Use these three passes instead, in order.

### Pass 1: try to build it

Plan the implementation for real. Not code - a plan. Which files change, which ones are new, what the data model looks like, what the API contract is, what the migration does, what the tests assert.

The moment you catch yourself reaching for a guess, stop. **That guess is a finding.** Write down what you had to decide and what you would have decided. This is the engine of the whole skill: gaps found by walking into them are real, gaps recalled from a template usually are not.

Keep going until you have a plan you could hand to someone. Then look at how many guesses it rests on.

### Pass 2: verify every claim

Tickets assert things. "The dashboard already shows the totals." "The endpoint returns the user's tier." "This field is optional." "We store this in the orders table."

Every one of those is a claim, and claims written from memory drift from the code. A single wrong claim can invalidate the whole design, so check each one against the repo before you accept it.

Each claim lands in one of three buckets:

- **Confirmed** - found it, cite `file:line`.
- **Contradicted** - the code says something else. Say exactly what it says, with the citation. These are your most valuable findings; surface them loudly.
- **Unverifiable** - not in this repo, or not visible from here. Say so plainly. Never quietly upgrade an unverifiable claim to a confirmed one, and never invent a citation.

If you have no code access at all, say that once at the top of the document and mark the whole claim table unverifiable. A grooming pass without code checking is still useful, just weaker, and the reader needs to know which one they are holding.

### Pass 3: read the UX sentences as system contracts

Go through the ticket's UX language line by line and ask what the system has to actually do behind each one. For anything the user sees, the questions that usually have no answer yet:

- **Provenance** - where does this value come from? Does that source exist today, or is someone expected to build it as part of this?
- **Absence** - what shows when it is empty, still loading, or failed? "Nothing" is a valid answer but it has to be a decision.
- **Permission** - who can see this, who can change it, and what does everyone else get?
- **Persistence** - is this stored or derived? If stored, what happens to rows created before this shipped?
- **Lifecycle** - what happens on edit, on delete, on undo, on two people doing it at once?
- **Boundaries** - what is explicitly out of scope? Absent boundaries are how one ticket quietly becomes three.

These are prompts for your thinking, not questions to paste into the document. Only the ones that turn out to be genuinely open belong in the output.

## Which questions earn their place

This is what separates a grooming document people act on from one they close. **A question belongs in the document only if a wrong answer changes the code.**

Before you write any question down, answer this: if product guessed the most likely answer and was wrong, would we have to rewrite something? If yes, ask it. If no, it is noise, and every noise question makes the real ones harder to see. Thirty questions get ignored. Four blocking ones get answered the same day.

Then sort what survives into three piles:

**You can answer it.** Anything the code already decides - current schema, existing endpoint shape, how the present feature behaves. Answer it yourself with a citation and keep it out of product's list. Asking a product manager what your own database looks like burns your credibility and their time.

**You can assume it.** Low-risk gaps where one answer is obviously right and being wrong is cheap to fix. Take the assumption, write it down explicitly, and move on. Stating an assumption is how it gets corrected if it is wrong; silently making it is how it becomes a bug.

**Only product can answer it.** Business intent, priority, tradeoffs, what the user is really trying to accomplish, what happens in the case nobody thought about. These are the questions that go in the document.

For each one, write the question, then say what breaks if we guess wrong. The consequence is what makes someone answer. "What happens to existing subscriptions?" gets skimmed past. "What happens to the 40k existing subscriptions - if we backfill them as active we may bill people who cancelled" gets answered.

## The output

Write a document to a file. The point of a file rather than a chat reply is that this is a loop: answers come back, you run again, the document updates, and the verdict eventually flips to ready.

Save it as `<TICKET-KEY>-grooming.md` in the current directory, or into an existing `grooming/`, `docs/`, or `thoughts/` directory if the repo already has one. Tell the user the path when you are done.

Use this structure:

```markdown
# Grooming: <TICKET-KEY> - <title>

## Verdict
Ready / Not ready. One sentence on why.
<N> blocking questions, <N> contradicted claims.

## Blocking questions
For each, numbered, most blocking first:
**1. <the question>**
Why it blocks: <what we would build wrong, and what that costs>
Where the answer goes: <which section of the ticket>

## Claim check
| Claim in the ticket | Verdict | Evidence |
|---|---|---|
| ... | Confirmed / Contradicted / Unverifiable | `path/file.ts:120` or why not checkable |

## Answered from the code
Questions that came up and were resolved without product. Answer plus citation.

## Assumptions taken
Gaps filled with a stated assumption, and what it would cost to be wrong.

## Rewritten ticket
<the dev-ready version - see below>
```

### The rewritten ticket

Rewrite the ticket as it should look once the blocking questions are answered. Mark every unanswered spot as `TBD (Q3)` pointing at the question that fills it, so the gaps are visible in the shape of the final artifact rather than buried in a list.

Preserve product's intent exactly. You are restructuring and completing their thinking, not replacing it with yours. If you believe the ticket is asking for the wrong thing, that is a question, not a rewrite.

```markdown
### Goal
One sentence. The business outcome, not the implementation.

### Context
Why now, what exists today, what problem this solves.

### Scope
In: ...
Out: ... (be specific here - this is where scope creep gets stopped)

### Behavior
The system contract, as concrete scenarios. Include the unhappy paths:
empty, loading, failed, unauthorized, concurrent.

### Data
Fields, where each comes from, what is stored vs derived,
and what happens to records that already exist.

### Permissions
Who can do what. What everyone else sees.

### Acceptance criteria
Given / When / Then. Each one must be something you could write a
failing test for today. If you cannot, the criterion is still too vague -
that is a blocking question, not an acceptance criterion.

### Open questions
TBD items, linked to the numbered questions above.
```

The acceptance criteria are the real checkpoint. Try to write the test for each one as you go. A criterion you cannot turn into an assertion has not actually decided anything, and it will be "done" by whoever feels like declaring it done.

## Reading the ticket in

The user will paste the ticket text, or give you a link. If it is a link, use whatever this session actually has for reaching it - an issue-tracker connector, a repo CLI, a fetch tool. Harnesses differ in what they expose, so look at what is available rather than assuming a particular tool exists. If nothing can reach it, just ask them to paste the body. Never guess at the contents of a ticket you could not read.

Also pull in the comments if you can get them. Half the missing context in a ticket is usually sitting in a comment thread where someone already asked one of your questions, and repeating it makes the document look careless.

## Running it again

After product answers, run the pass again on the updated ticket. Fold the answers in, re-verify the claims (the code may have moved), and reassess. Say plainly what changed: which questions closed, which answers opened new ones.

Do not soften the verdict to be encouraging. "Not ready, one blocking question left" is a genuinely useful thing to hear, and calling something ready when it is not is the exact failure this skill exists to prevent.
