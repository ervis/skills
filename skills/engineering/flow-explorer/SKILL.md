---
name: flow-explorer
description: Traces what feeds a target (upstream) and every place that references it (downstream), directly and transitively, through code and data, up to the entry points (user actions, routes, jobs, CLI commands, events), proves that the list is complete, and writes it to flows.md. A target is a function, a class, a table or column, an endpoint, an event, a config key or flag, or the changed lines of a diff. Use it when the user asks "who calls this", "where is this used", "what reads or writes this column", "what depends on this", "find all the usages", "what are the flows through this", "what are the entry points", "is this the only entry point", "what is the scope of changing X", or "did this PR cover all the callers", and when another skill needs the paths to a target, for example to scope a change, review a PR, explain a flow, or fix a bug.
---

# Flow Explorer

If the `simple-english` skill is available, follow it for everything you write for the user.

Trace what feeds a target (**upstream**) and every place that references it (**downstream**), directly and transitively, through code and data, and prove that the list is complete. Write the result to `flows.md`.

A **flow** is any path by which control or data moves to or from the target: calls, data writes and reads (a column or a field is traced as a data flow), events and queues, scheduled jobs, config and flags, and framework hooks. It is not only an HTTP request or a user journey. Upstream are the target's dependencies, and downstream are its dependents.

This skill maps facts. The caller picks the level of detail and the domain words that explain them.

## Input

- **The target.** A function, a class, a table or column, an endpoint, an event, a config key or flag, or changed lines. For changed lines, each changed symbol and each changed data name is a target. If the target is not clear, ask.
- **The file.** Use the name and the folder that the caller gives, such as `flows-cancel-order.md`. Otherwise write `flows.md` next to the input file. If there is no input file, ask where. Do not overwrite a file that exists: put the target in the name.

## Words

Use the term that fits each kind of place:

| Kind | Upstream | Downstream |
|---|---|---|
| Function or method | callees; the inputs and state it reads | callers; the readers of the state it writes |
| Data: table, column, field, file, cache key | writers (producers) | readers (consumers); derived copies |
| Event or queue message | publishers | subscribers |
| API endpoint | its handler, and what the handler calls | clients |
| Config key or flag | where it is set | where it is read |
| Class or interface | base types | subclasses, overrides, and implementations |

A target usually has more than one kind. A function that writes a column has its callers and the readers of that column downstream, and its callees and the data that it reads upstream. Data is the kind that is easy to forget: trace it each time. If the target touches no data, write that, and how you checked.

An **entry point** is where something outside the code starts a run: a user action, a route, a job or a timer, a CLI command, a message or a webhook from another system, or a public export of a library. Follow downstream until each path reaches an entry point. Follow upstream until a source: an input from outside, or a stored or configured value, and then to the entry point of each writer of that value. A test is not an entry point. A test shows a path, and you can run it as a probe.

## Steps

### 1. Goal

Write the question that the trace answers, such as "is this the only entry point" or "what breaks if this column changes". Take it from the caller. If the caller gives none, write the one that you infer. The question sets the direction (downstream, upstream, or both) and the depth: how far to follow each path, and how far to prove it.

Done when the question, the direction, and the depth are written at the top of the file.

### 2. Probe and follow the evidence

This step does most of the work. Find the target and the data that it touches, and record the commit (`git rev-parse HEAD`). Then run the code and see what fires: put a stack print at the target and start an entry point, run the tests that reach it, break the target on purpose and see what fails. Follow each real path where it leads. Search for the name of each place that a run or a read shows you, in all its forms (an alias, a re-export, the name as a string, another case style), to find its other paths.

Each place that you find is a new target, in the same direction. Follow each path until it reaches its end, or until the depth of the question. Give each path a certainty mark, and write where it stopped.

Undo each temporary change. Never change data in a production or staging environment: read real data, and break things only in a copy.

**Certainty marks.** Take each path as far down this list as is cheap:

1. **cited:** a document, a comment, a ticket, or memory says so.
2. **read:** you read each `path:line` of the path.
3. **walked:** you followed the path step by step, and each step can pass to the next.
4. **ran:** a script, a test, or a query ran the real code or the real data, and reached the target.
5. **reproduced:** you started at the entry point in the running app, and the target ran.

Done when the paths that you follow lead to nothing new.

### 3. Sweep before you stop

The lists are a safety net. Use them only when the trace seems done. Go through each item of both lists, and ask: is it covered already, and does it apply to this target? Run each item that applies and is not covered. Record each skipped item with a short reason, such as "no data touched" or "no queues in this project". Record each other kind or place that you find.

- [references/reference-kinds.md](references/reference-kinds.md): the kinds of reference: called, passed, stored, wrapped, inheritance and interfaces, invoked implicitly, test doubles.
- [references/where-to-look.md](references/where-to-look.md): places to look, and probes, for code and for data.

Anything new goes back to step 2, as a new round.

### 4. Stop

Stop when the last round found nothing new, and the sweep found nothing missing.

Done when the last round and the sweep are recorded, and each path reaches its end or has the place where it stopped.

## The file

Write the file so that it stands alone. Cite only `path:line` that you read at the recorded commit. Never write a place that you did not find.

````markdown
# Flows: <target>

**Target:** <name>, `path:line`
**Data it touches:** <tables, columns, fields, messages, files, or "none, checked by ...">
**Commit:** <sha>
**Question:** <the question, "from the caller" or "inferred">. **Direction and depth:** <...>

## Entry points
| Entry point | Kind | Where | Paths | Best certainty |
|---|---|---|---|---|
| <name> | <route, job, CLI, event, ...> | `path:line` | D1, U2 | ran |

## Downstream
### <term, such as Callers, Readers, or Subclasses>
#### D1: <entry point> -> ... -> <target>
1. `path:line`: <what runs here, the kind of reference, and how it reaches the next step>
2. ...
**Certainty:** <mark>. **Stopped at:** <the next mark, and why you did not reach it>

## Upstream
### <term, such as Callees, Writers, or Where it is set>
#### U1: <target> -> ... -> <source, and the entry point of its writer>
1. `path:line`: ...
**Certainty:** <mark>. **Stopped at:** <...>

**Data at rest:** <what the stored rows show today, such as old values, nulls, or odd shapes, with the query>

<Paths that share all steps after one place: write the shared steps once, and list the entry points that reach that place.>

## Reached by no entry point
<Code that feeds or uses the target, but that no entry point reaches, with what you searched to find one.>

## How completeness was checked
**Rounds**
| Round | Search, run, or probe | Where | Found |
|---|---|---|---|
| 1 | <the pattern, the run, or the probe> | <folders, repositories, databases> | <D1, U2, or "nothing"> |

**Sweep: items run**
| Round | Item | What you did | Found |
|---|---|---|---|
| 1 | <item or kind of a reference> | <the search, the query, or the probe> | <D1, U2, or "nothing"> |

**Sweep: items skipped**
| Item | Reason |
|---|---|
| <item or kind of a reference> | <such as "no data touched", "no queues in this project"> |

**Other kinds or places found:** <each kind that the reference does not list, or "None">

**Last round:** <what it followed and probed, and that it found nothing new, and that the sweep found nothing missing>

## Not checked / unknown
- <what you could not reach, such as another repository, a production log, or a database, and why>
````

Keep "Reached by no entry point" and "Not checked / unknown" even when they are empty, and write "None" with how you checked, so that the reader knows that you looked.

## At the end

Tell the caller where the file is, how many entry points and downstream and upstream paths it has, the paths with the weakest certainty, and each item that is not checked.
