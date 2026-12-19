---
name: flow-explainer
description: Explains how a target works from a map of its flows (the document that exploring flows writes, such as flows.md), for a stated reader and goal, at the right level of abstraction and in the domain's own words, so that the reader builds a mental model and sees the pattern. It groups the paths into the few flows that matter, names each one with the established term, verifies each fact that it relies on against the code, and keeps the map's certainty and gaps visible. Use it when the user asks "explain how X works", "walk me through this flow", "help me understand this code", "explain flows.md", "give me the mental model", "what is the big picture here", "I'm new to this code", "explain this to a reviewer", or "how does this fit together", and when another skill needs a target explained to a person. To list callers or usages, explore the flows instead.
---

# Flow Explainer

If the `simple-english` skill is available, follow it for everything you write for the user.

Explain how a target works from its flows, for a stated reader, at the right level of abstraction, in the domain's language. A map of flows holds the facts: every path to and from the target. It does not say which paths matter to this reader, or what to call them. This skill makes those two choices, so that the reader can predict what the code does in a case that the explanation did not cover.

## Input and output

- **The map.** The document of the "explore the flows of a target" capability. This skill uses these parts of its form: the target and its location, the version of the code, the question, the entry points, the downstream and upstream paths with a `path:line` for each step, a certainty mark and a provider for each path, and the lists of what is not verified and what no entry point reaches. A map that lacks a part gives less: say what is missing.
- **No map.** If the question is narrow, take "The simple path" below. Otherwise, say that exploring the flows comes first, and offer to do it.
- **The reader and the goal.** From the caller, or inferred in step 1.
- **The output.** The explanation, in the reply. When the caller gives a file, or asks to keep it, write the same text to that file too. Do not overwrite a file that exists.
- **Side effects.** None. This skill reads the map and the code. It may run something that changes nothing in the project, such as a dry run, to check a fact. It removes each scratch file that such a run makes.

## Steps

### 1. Reader and goal

Decide who the reader is and what they will do with the explanation. Take it from the caller. If the caller gives none, infer it from the request. Ask only when two readings would give very different explanations.

The goal sets the level of abstraction:

| Goal | What the reader needs |
|---|---|
| Onboarding | The big picture: what the target is for, its few main flows, the domain terms. Few `path:line`. |
| Change | The flows that the change touches, the places where it can go wrong, and what else moves with it. Then what this means for the change. |
| Debugging | The path of the case that fails, one step at a time, with the data at each step and the places where it can go wrong. Then where to look first. |
| Review | The paths that the change touches, the paths that it may miss, and how certain each one is. |

Done when you can state the reader and the goal in one line.

### 2. Check that the map fits

Verify that the map's target and question cover what the reader asks. A map made for a different question can miss the paths that matter: say what it does not cover. Compare the map's version with the code now. If the code changed since then, the checks in step 5 matter more: say so.

Done when you know what the map covers for this goal, and what it does not.

### 3. Choose the flows that matter

Group the paths into the few flows that matter for the goal, usually two to five. Paths that share all steps after one place are one flow with several ways in. Leave out the paths that do not help this reader, and say in one line what you left out and that the map has it. A reader holds a few flows in mind. A complete list is the map's job.

Done when each flow is chosen for the goal, and what you left out is stated.

### 4. Name each flow and concept

Naming compresses: a good name lets the reader hold a whole flow as one idea. Use the established term for each flow and concept. Look for it in this order: the names in the code, the project's glossary or domain notes, the domain's standard words, and the names of well-known patterns (such as "outbox", "fan-out", or "two-phase write"). Give each term once, with a one-line gloss, and then use it the same way each time.

Coin a short name only when no established term exists, and say that you coined it. Prefer simple, precise words. A vague verb such as "handles", "processes", or "manages" hides what the code does: say what it reads, writes, sends, or decides.

Done when each flow and each concept has one name, with its gloss.

### 5. Verify the facts that you rely on

The map can be wrong or old. Before you rely on a fact, read its `path:line` in the code now, and confirm it. When a fact fails, say so, and use what the code shows, marked as checked by you, or leave the fact out. When you check a gap that the map lists, it is no longer a gap: give what you found, marked as checked by you.

Keep the map's certainty visible, in a light form, such as "(probed)" after a claim, or one line about the weakest paths. Keep each gap from the map that matters for this goal. A reader who cannot see the gaps trusts the explanation more than the evidence allows.

Never add a fact that is not in the map without checking it in the code. Mark each one that you add, such as "added: read at `path:line`". When you meet a path that the map does not have, such as another caller, say that the map missed it.

Done when each fact in the explanation is checked or carries its mark from the map, and each relevant gap is stated.

### 6. Build the mental model

A reader builds a model from the whole to the parts. So start with the big picture: in a few sentences, what the target is for, in domain terms, and the shape of its flows, such as "three ways in, one place where state changes, two readers". Then take one flow at a time: what starts it, the steps that matter, what changes in the data, and where it ends, by its name from step 4. Then give the pattern: the rule or the invariant that ties the flows together, so that the reader can predict a case that you did not cover. Then, for a change, a bug, or a review, say what this means for that task, marked as your inference. End with the gaps and the weak certainty that matter for the goal.

This is an order, not a template. Do not turn it into fixed headings. A short answer is a few paragraphs, and a longer one uses headings only where they help this reader find their way. Match the length to what the reader asked for: "just the mental model" fits in one screen, and a debugging trace is as long as the path. Cut each detail that does not help the reader predict what the code does.

Add a small diagram only when it shows what prose cannot show well, such as branches, many ways into one place, or a cycle.

Done when the reader could answer, from the explanation alone: what starts each flow, what it changes, where it can go wrong, and what is not known.

## The simple path

A narrow question needs no full map, for example how one function reaches one other place. A question is narrow when the answer needs only a few paths, and you can read each one in full. When there is no map and the question is narrow, explore only the paths that the question needs, and explain them in the same pass. Then do steps 1, 3, 4, and 6 on what you found. Say at the top that it is the simple path: explored and explained in one pass, with no check that the list of paths is complete. Say how you know the facts, such as "read at `path:line`", as lightly as the goal allows: for onboarding, one line about what you read is enough. If the question turns out to be wide, such as "what calls this" with many callers, stop, and say that exploring the flows comes first.

## At the end

The explanation is the reply. After it, add one line with the reader and goal that you used ("inferred" if you inferred them), the map that you used (or "simple path"), and each fact of the map that failed its check.
