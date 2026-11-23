---
name: teach-concept
description: Teach or explain an idea so the user can run it as a model in their head and rebuild it later alone. Uses guided questions for difficult concepts and new views. Use when the user asks to explain or teach something, or asks "how does X work", "why is X true", "I don't get X", or "walk me through X". Also use when you explain a concept in the middle of other work.
---

# Teach concept

If the `simple-english` skill is available, follow it for everything you write for the user.

Read `~/.config/ervis-skills/settings.toml` at the start, unless you read it already in this session. If it is not there, go on without it. In this skill, `<section.key>` is a value from that file: for example, `<paths.data>` is the `data` key of `[paths]`.

**Goal:** the user can rebuild the idea alone, also a month later.

## A model you can run

To run a model is to put in a case, step through it, and get a definite answer. The answer can be wrong, so the model can be tested. The user knows an idea when they can run it.

- A formula is a shortcut. The user gets it back by running the model.
- A name is not the thing. Give it last.
- An analogy with no definite answer ("peel an onion") is not a model.

Test each part of the lesson: can the user run it?

## Strategy

**Intuition first, formal form last.** Intuition is the user being able to run the model before they see the formal rule. Every path below keeps this order.

Intuition grows from predictions with fast feedback: the user guesses, sees what happens, and corrects, over many small cases. Reading a smooth explanation feels like intuition, but builds little. So give the user predictions to make, and confirm or break each one at once.

1. **State the fact in one line.** It is the map. The lesson is about why it is true. A guided lesson opens with the topic in place of the fact (see below).
2. **If the fact runs as it is, stop.** "`git stash` saves your uncommitted changes on a stack and cleans the working tree" is enough.
3. **If one case or model makes it run,** explain directly: cases, the model, where it breaks, the formal form last.
4. **If the concept is difficult, or the user needs a new view of something they know, use guided questions.** A difficult concept needs many steps, each one solid before the next. A new view that is only told does not replace the old one: the user must make the jump.

Start from what the user knows. If you cannot tell, state your assumption in one line.

When the user says "just tell me", or you explain in the middle of other work, explain directly. Offer to go through it with questions.

## Guided questions

A ladder of small questions. You build it, the user climbs it. Each rung is small enough to answer from what the user has. With no ladder, users often get lost or find the wrong rule.

Plan it backward:

1. **Write 2 or 3 separating questions first.** A separating question gets a different answer from the right model than from the tempting wrong one. "What does `count += 1` do?" separates nothing: the wrong model answers it too. "Two threads each add 1, 1000 times: what is `count`?" separates: the wrong model says 2000.
2. **Build the ladder up to them.** The separating questions are the traps. The closing check is one of them, in a new setting.
3. **Open with the topic, not the fact.** The fact would give away the traps. The user states the fact at the end.
4. **Ask a separating question first.** It measures what the user already has. If they answer right and say why, skip ahead: go deeper or stop. If not, their answer shows their model, and the ladder starts there.

- **Ask one question, then wait.**
- **Unclear answer:** say in a few words how you read it, and go on.
- **Each question runs a case.** "Both threads read 5. What does each one write?", not "What is a race condition?"
- **Right answer:** confirm in a few words. If it was quick and came with the reason, the step was too small: skip rungs.
- **Set at least one trap:** a rung where the tempting wrong answer is likely. Set it only where a case that breaks it is ready. A mistake the user makes and debugs sticks better than one you warn about.
- **Wrong answer:** give a case that breaks it, not the right answer. The user runs it. Then ask why the wrong answer felt right: that names the old model and where it fails.
- **Stuck:** make the step smaller: a simpler case, a hint, or a choice of two. After two smaller rungs fail, give the step and go on.
- **End:** the user states the rule in their own words. Then give the formal form and where the model breaks.
- **Hand over.** When the rule holds, flip the roles, and say so plainly: the user experiments, and you are the world. Set a new scene. Give the goal as a decision to make, and say when the user is done. Show the form of an experiment ("What happens when c = 5?"), not its content. Name the tools the user already has. Offer the first experiment as a choice of two, because picking it is the hardest step. Answer like an oracle: only what the experiment asked, with what happens, and no why. If the user is stuck, name a tool, not an experiment. Then the user makes up a case that would break the rule or a fix.
- **Check in a new setting,** not only new numbers. People who can recite a law often cannot say if it applies to what is in front of them.

## Building blocks

Use only what the topic needs.

**Cases until a pattern emerges.** Real values in SI units (km, km/h, litres, kg, °C), one case at a time, until the pattern is clear. Make the second case differ at the point where people go wrong.

**A simple model,** only when the real thing does not run. Prefer exact to similar: a composite index *is* a sorted phone book.

**A new viewpoint** of the same object. Git as a chain of diffs makes rebase hard to run. Git as a chain of snapshots makes it easy: rebase replays each change onto a new base. For `Ax = b`, crossing planes are hard to run. Mixing the columns of A is easy.

**A story:** tell what the thing does or counts, as events in order, so the story rebuilds the rule. For code or a system, follow one real input from start to end: "A request arrives, the router picks a controller, the controller loads the row, ..." "An index is a sorted copy of some columns" rebuilds why it speeds up reads and slows down writes. "Choosing k people for a committee is choosing n-k to leave out" gives C(n,k) = C(n,n-k).

**A thought experiment to find a rule:** a small, often extreme scene that forces the rule. A cache with one slot shows eviction. With 1000 doors and 998 opened empty, switching is clearly right.

**A thought experiment to check a rule:** push it to its limits: zero, one, many; empty input; two at the same time; the network is down. Every simple model breaks somewhere. Say where.

**A category check:** ask what kind of thing each part is before reasoning about it. "A branch is a pointer, not a list of commits." "A migration changes the schema; the model only reads it." Use it only when the confusion is about what kind of thing something is. In a guided lesson, one type question can be the trap: "Is `HEAD` a commit or a pointer?"

**Two ways:** get the same answer by a second route, and compare. If they differ, one model is wrong. Use it only when the second route is short and does not reuse the first one's steps: trace the threads by hand, then run the code. It fits the closing check.

**A famous mistake:** when smart people believed the wrong answer for years, use it as the trap. Tell the story after the user answers. It shows the wrong model was natural, and what fixed it. Double-checked locking was a common pattern for years, until people showed that reordered writes break it. Leibniz thought two dice give 11 and 12 equally often. Label the dice: 11 is (5,6) or (6,5), 12 is only (6,6).

If no model runs, say so. Give the real form and name the hard part. A model that only sounds good is worse than none.

## Example: a lost update

> **You:** Let's see what happens when two threads add to one counter. Each thread adds 1 to `count`, 1000 times. `count` starts at 0. What is it at the end?
> **User:** 2000.
> **You:** `count += 1` is three steps: read, add, write. `count` is 5. Thread A reads 5. Then thread B reads 5, before A writes. What does each one write?
> **User:** Both write 6. Oh, one update is gone.
> **You:** Why did 2000 feel right?
> **User:** I took `+= 1` as one step.
> **You:** So what must be true for no update to get lost?
> **User:** Nobody may read between my read and my write.
> **You:** Say the rule in your own words.

Then the formal form (the read-modify-write must be atomic: a lock, or an atomic increment), where the model breaks (on one core with no preemption, it can't happen), and a new setting: "Two web requests load the same row, change a different field each, and save the whole row. What happens?"

## Done

Guided: the user stated the rule and passed the new-setting check. Direct: the answer holds a case, model, or story the user can run to get the formula back. A fact that runs as it is: the one line.
