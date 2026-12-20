---
name: flow-explainer
description: Explains what a target does and how it works, top-down, from a map of its flows (the document that exploring flows writes, such as flows.md): the architecture first, then the use cases in the domain's language, then each path end to end, then what it means for the reader's task. Why it was built this way is out of scope, a separate capability. It writes for a set reader (a senior engineer by default), in the established terms of the domain, so that the reader builds a mental model and sees the pattern. It verifies each fact that it relies on against the code, and keeps the map's certainty and gaps visible. Use it when the user asks "explain how X works", "walk me through this flow", "help me understand this code", "explain flows.md", "give me the mental model", "what is the big picture here", "I'm new to this code", "explain this to a reviewer" or "to a PM", or "how does this fit together", and when another skill needs a target explained to a person. To list callers or usages, explore the flows instead.
---

# Flow Explainer

If the `simple-english` skill is available, follow it for everything you write for the user.

Explain how a target works from its flows, for a set reader, at the right level of abstraction, in the domain's language. A map of flows holds the facts: every path to and from the target. It does not say which paths matter to this reader, or what to call them. This skill makes those two choices, so that the reader can predict what the code does in a case that the explanation did not cover. It explains what the code does and how. Why it was built this way is out of scope: that is a separate capability.

## Input and output

- **The map.** The document of the "explore the flows of a target" capability. This skill uses these parts of its form: the target and its location, the version of the code, the question, the entry points, the downstream and upstream paths with a `path:line` for each step, a certainty mark and a provider for each path, and the lists of what is not verified and what no entry point reaches. A map that lacks a part gives less: say what is missing.
- **No map.** If the question is narrow, take "The simple path" below. Otherwise, say that exploring the flows comes first, and offer to do it.
- **The reader.** The reader that the caller names wins. Otherwise use `<flow-explainer.reader>`: the `reader` setting of `~/.ezskills/config/init.md`, or "senior engineer" if it is not set.
- **The output.** The explanation, in the reply. When the caller gives a file, or asks to keep it, write the same text to that file too. Do not overwrite a file that exists.
- **Side effects.** None. This skill reads the map and the code. It may run something that changes nothing in the project, such as a dry run, to check a fact. It removes each scratch file that such a run makes.

## Before you write

**The reader and the goal.** The reader sets the level of abstraction and the tone. A senior engineer, the default, knows the language, the framework, and the common patterns: skip the basics, and spend the words on what is specific to this codebase. A new team member also needs the project's own terms, and why each part exists. A reviewer needs the paths that a change touches, the paths that it may miss, and how certain each one is. A PM needs the use cases and their promises, and little code. The goal is what the reader will do with the explanation, such as a change, a bug fix, or a review. Infer it from the request. Ask only when two readings would give very different explanations.

**The map fits.** Verify that the map's target and question cover what the reader asks. A map made for a different question can miss the paths that matter: say what it does not cover. Compare the map's version with the code now. If the code changed since then, the checks under "Facts" matter more: say so.

Done when you can state the reader and the goal in one line, and you know what the map covers for them.

## The zoom-in explanation

Write a **zoom-in explanation**: start wide and zoom in one layer at a time, as with the zoom lens of Reigeluth's Elaboration Theory, and tie the views together with use cases, as Kruchten's 4+1 view model does. Each layer is short, and complete on its own, so that the reader can stop at any layer and still hold a true model. This is the reading order, not a template: a short answer is a few paragraphs, and headings appear only where they help this reader. A narrow question may go straight to the one use case that it is about, with one line of context.

### Layer 1: the architecture, breadth-first

The parts and how they connect: what the target is for, in domain terms, the parts that its flows pass through, the data that they keep, the config that changes what they do, and the shape, such as "three ways in, one place where state changes, two readers". Give the rule or the invariant that ties the parts together, so that a reader who stops here can still predict a case that you do not cover. Add one picture when it shows what prose cannot show well, such as branches, many ways into one place, or a cycle.

Done when the reader can name the parts, how they connect, and the rule that ties them.

### Layer 2: the use cases

Each way that the behaviour is triggered, in domain language: who or what triggers it, and what they are promised. Group the map's entry points into the few use cases that matter for the goal, usually two to five. Entry points that share all steps after one place are one use case with several ways in. Leave out what does not help this reader, and say in one line what you left out and that the map has it. A reader holds a few use cases in mind. A complete list is the map's job.

Done when each use case has a name, its trigger, and its promise.

### Layer 3: each use case, depth-first

Walk one use case from end to end along its path, then the next. For each step that matters: the `path:line`, the gates (the checks that stop it or branch it), what changes in the data, and the certainty mark. Give the main path first, then the branches where it fails or stops. End where the path ends. Give the gaps and the weak certainty where they occur.

Done when the reader could answer, for each use case: what starts it, what it changes, where it can stop or go wrong, and what is not known.

### Layer 4: what it means for your task

Only when the goal is a task, such as a change, a bug fix, or a review: what the layers above mean for it, such as what else moves with the change, where to look first for the bug, or which paths the change may miss. Mark it as your inference, and keep it apart from the facts above, so that the reader can tell the two apart.

Done when each point follows from a fact in the layers above, and is marked as inference.

## Rules for every layer

**Names.** Naming compresses: a good name lets the reader hold a whole part or use case as one idea. Use the established term. Look for it in this order: the names in the code, the project's glossary or domain notes, the domain's standard words, and the names of well-known patterns (such as "outbox", "fan-out", or "two-phase write"). Give each term once, with a one-line gloss, and then use it the same way each time. Coin a short name only when no established term exists, and say that you coined it. Prefer simple, precise words. A vague verb such as "handles", "processes", or "manages" hides what the code does: say what it reads, writes, sends, or decides.

**Facts.** The map can be wrong or old. Before you rely on a fact, read its `path:line` in the code now, and confirm it. When a fact fails, say so, and use what the code shows, marked as checked by you, or leave the fact out. When you check a gap that the map lists, it is no longer a gap: give what you found, marked as checked by you. Never add a fact that is not in the map without checking it in the code, and mark each one that you add, such as "added: read at `path:line`". When you meet a path that the map does not have, such as another caller, say that the map missed it.

**Certainty and gaps.** Keep the map's certainty visible, in a light form, such as "(probed)" after a claim, or one line about the weakest paths. Keep each gap from the map that matters for this goal. A reader who cannot see the gaps trusts the explanation more than the evidence allows.

**Length.** Match it to what the reader asked for: "just the mental model" may stop after layer 2, and a debugging trace is as long as the path. Cut each detail that does not help the reader predict what the code does.

## The simple path

A narrow question needs no full map, for example how one function reaches one other place. A question is narrow when the answer needs only a few paths, and you can read each one in full. When there is no map and the question is narrow, explore only the paths that the question needs, and explain them in the same pass, with the layers that the question needs. Say at the top that it is the simple path: explored and explained in one pass, with no check that the list of paths is complete. Say how you know the facts, such as "read at `path:line`", as lightly as the goal allows: for onboarding, one line about what you read is enough. If the question turns out to be wide, such as "what calls this" with many callers, stop, and say that exploring the flows comes first.

## At the end

The explanation is the reply. After it, add one line with the reader and the goal that you used ("inferred" if you inferred the goal), the map that you used (or "simple path"), and each fact of the map that failed its check.
