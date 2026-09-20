---
name: ticket-grooming
description: Groom a JIRA/GitHub ticket, issue, user story, or spec until a coding agent could build it with zero open questions. Attempts the implementation plan to surface real gaps, verifies every claim the ticket makes against the actual codebase, and writes a grooming document containing ranked blocking questions for product plus a rewritten dev-ready ticket. Use this whenever the user pastes a ticket, story, spec, or a link to one, or says things like "is this ticket ready", "groom this", "refine this story", "challenge this ticket", "poke holes in this", "is there enough context here to build this", or complains that a ticket is vague, a wishlist, UX-only, or missing business scope. Also use it before starting implementation work from a ticket the user did not write themselves.
---

# Ticket Grooming

A ticket is ready when a competent coding agent could implement it end to end without asking anyone a question. That is the only test, and it is harsher than it sounds: a well-written ticket that leaves one real decision open fails it, and a scrappy one that closes them all passes.

Your job is to find the decisions nobody has made, settle what you can, and ask about what is left.

## What the ticket owes you, and what it does not

You have the repository. The schema, the endpoints, the call sites, the current behavior are all there to be read, and a ticket owes you none of it. Go and look.

What the code cannot tell you is anything that exists only in someone's head: why the work is wanted, what a business term means here, what should happen in a case the system has never faced, what is deliberately out of scope, who ought to be allowed, what the business would accept as proof it works, whether an already-stored record is now wrong or merely old. That is the whole subject of grooming. Everything else, answer yourself.

This one distinction does most of the work. Hold it while you read and the questions sort themselves: if the repo could settle it, settling it is your job, and asking instead is a round trip you chose to spend.

## Finding what is missing

Plan the implementation for real. Not code, a plan good enough to hand someone: what changes, what is new, what the data looks like, what the tests would assert.

The moment you reach for a guess, stop. That guess is the finding. Gaps you walk into are real in a way that gaps recalled from a list are not, which is why this beats reviewing the ticket against a template. Keep going to the end, then look at how many guesses the plan is standing on.

## What to check the ticket against

Four things worth going after. They overlap, and which one pays off varies by ticket, so read them as places to look rather than steps to perform.

Follow the code rather than reading it. Use whatever this session gives you for tracing references, call sites, history and dependencies, because these questions are about how things connect and linear reading answers them slowly and badly. Call sites tell you who actually depends on something, which is most of the invariant and existing-behavior work. History tells you why a constraint is there, and blame on a guard clause usually leads straight to the incident that put it there, which is how you learn whether breaking it is a decision or an accident. Tests are often the clearest statement of a contract the codebase has, and a case with no test around it is itself worth noticing.

When hunting precedent, search for the concern rather than the feature. You are looking for something that shares a property and will share none of its vocabulary, so find whatever does the rate limiting, the sanitising, the tenant scoping, then look at what calls it. That reaches the prior art that a search on the ticket's own nouns never will.

**Claims, and the assumptions underneath them.** Tickets assert how things work today, and assertions written from memory drift from the code. Check them and cite what you find; a contradicted claim often invalidates the design built on it. Then go after what the ticket assumed without saying: "add a column to the export" assumes that data is in scope where the export is built, "let admins reassign ownership" assumes ownership is single-valued. Chase the load-bearing ones, the ones where being wrong collapses the ticket, not every premise.

**Precedent, matched on properties rather than on features.** Precedent means this repository already ships something of the same shape: a decision made, reviewed, merged and left running, with every local constraint nobody wrote down baked into it. A known pattern or a library that could do it carries none of that, so it does not count. Ask what the change is underneath, then go find it. A contact form and a newsletter signup are unrelated features and one problem, an unauthenticated public write endpoint, which is what drags in rate limiting, spam, sanitisation and abuse logging. If one already ships, all of that is solved and none of it needs asking.

Match on the properties that pull concerns behind them: reachable without auth, crossing a tenant boundary, taking user-supplied content, sending something outbound, running long or async, touching money or personal data, unbounded input, rewriting rows already stored. A ticket usually has several and the answer differs between them, so check each. Where one has precedent, follow it and say where it is; where the ticket diverges from it, the divergence is the question; where one is new here, the unknowns are in the code rather than the ticket and answering questions will not surface them, so say it needs a spike and what the spike has to find out. Confirm the precedent solved your actual problem and not one sharing its vocabulary: a hardened check on user-supplied URLs looks like what you need to let someone reference an image in an outbound email, but it guards connections the server makes, and that image is fetched by the recipient's mail client.

**Invariants.** An abstraction guarantees things: what is always true, what must hold before a call, what a caller may rely on after. Work out which of them this change touches, then sort each into preserved, broken on purpose, or broken by accident. Only the last is a defect, and the ticket will rarely distinguish, because the author was thinking about the feature and not the guarantee. A break that turns out to be intended still belongs in the ticket, or the next reader files it as a bug.

**Lifecycles, crossed.** Walk the subject through created, changed, disabled, deleted, restored, then walk everything it associates with through the same, and cross the two. This generates cases rather than recalling them, which is why it finds what no checklist does: the dashboard shared with a team whose owner is deactivated, the export in flight when its source is deleted, the schedule whose recipient lost access. Tickets describe the steady state; the bugs are in the transitions, and usually in the transitions of the other thing. Include the rows already in the database, which went through those transitions before the new rules existed and are the least likely to satisfy them.

## What to do with what you find

Not every gap is worth someone's attention. A question earns its place only if a wrong answer changes the code. If the likeliest guess being wrong would cost nothing, take the guess, write it down as an assumption, and move on; a stated assumption gets corrected, a silent one becomes a bug. Thirty questions get ignored, four get answered today.

Ask what survives in the language of whoever wrote the ticket. They know the business and usually not the codebase, so a question they cannot parse earns a guess or a meeting rather than an answer. "Should this column be nullable" is unanswerable by them; "should a report with no template keep sending exactly what it sends today" is the same fork in the code and anyone can answer it. If you cannot restate a question without naming a table, a class or a file, it is usually a decision you should be making yourself, and you are escalating because that feels safer. Make the call and say what it would cost to be wrong.

Give each question its consequence. "What happens to existing subscriptions" gets skimmed. "What happens to the 40k existing subscriptions, because backfilling them as active may bill people who cancelled" gets answered.

## What to produce

A document, written to a file, because this is a loop: answers come back, you run it again, the verdict moves.

Lead with the verdict and be blunt about it. Ready, needs a spike, or not ready, and why in a sentence. Do not soften it to be encouraging, and be especially careful with the spike case, because a ticket whose questions are all answered can look finished while its riskiest property has never been built here.

Then separate what the business decided from how it resolves in the code, and keep that separation strict. The business half holds the answers only they can give, in language they can confirm or correct, with no table or class or file names anywhere in it. The code half holds your translation, cited, and the author never has to read it. Merged, they skim a paragraph of schema and quietly stop reviewing. Split, each reader gets the half they can judge, and the implementer gets your groundwork instead of redoing it.

Beyond that, shape the document around what you found rather than around a fixed set of headings. A ticket with one blocking question and a clean precedent does not need the same structure as one facing a migration over a table nobody has touched in three years. Say what you checked, including where you looked and found nothing, so a reader can tell the difference between a question you closed and one you never reached.
