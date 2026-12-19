---
name: trace-usages
description: Traces what feeds a target (upstream) and every place that references it (downstream), directly and transitively, through code and data, up to the entry points (user actions, routes, jobs, CLI commands, events), proves that the list is complete, and writes it to usages.md. A target is a function, a class, a table or column, an endpoint, an event, a config key or flag, or the changed lines of a diff. Use it when the user asks "who calls this", "where is this used", "what reads or writes this column", "what depends on this", "find all the usages", "what are the entry points", "is this the only entry point", "what is the scope of changing X", or "did this PR cover all the callers", and when another skill needs the paths to a target, for example to scope a change, review a PR, explain a flow, or fix a bug.
---

# Trace Usages

If the `simple-english` skill is available, follow it for everything you write for the user.

Trace what feeds a target (**upstream**) and every place that references it (**downstream**), directly and transitively, through code and data, and prove that the list is complete. Write the result to `usages.md`.

This skill maps facts. The caller picks the level of detail and the domain words that explain them.

## Input

- **The target.** A function, a class, a table or column, an endpoint, an event, a config key or flag, or changed lines. For changed lines, each changed symbol and each changed data name is a target. If the target is not clear, ask.
- **The question,** if the caller gives one, such as "is this the only entry point". It decides how far to prove each path.
- **The file.** Use the name and the folder that the caller gives, such as `usages-cancel-order.md`. Otherwise write `usages.md` next to the input file. If there is no input file, ask where. Do not overwrite a file that exists: put the target in the name.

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

Two references list what to check. Go through every item in each: run each one that applies to the target, and record each one that you skip, with a short reason.

- [references/where-to-look.md](references/where-to-look.md): where to look, and the probes, for code and for data.
- [references/reference-kinds.md](references/reference-kinds.md): the kinds of reference to enumerate: called, passed, stored, wrapped, inheritance and interfaces, invoked implicitly, test doubles. Record each other kind that you find.

## Steps

### 1. Orient

Read only enough to find where the target is, the data that it touches, and the nearest entry point that reaches it. Record the commit (`git rev-parse HEAD`).

Done when you have the `path:line` of the target, its data or "touches no data", and one path to it, or you know that reading does not show one.

### 2. Probe

Learn by running the code: put a stack print at the target and start an entry point, run the tests that reach it, break it on purpose and see what fails. Undo each temporary change. Never change data in a production or staging environment: read real data, and break things only in a copy.

Done when a run reaches the target and you have its stack, or you recorded why nothing can run in this session.

### 3. Trace

Work in **rounds**. In each round:

1. **Search** for the name of the target and of each place that you found so far, and for their other forms: an alias, a re-export, the name as a string, the name in another case style.
2. **Go through the two references,** for the target and for each new place. Take every item and every kind, for code and for data, and decide if it applies. Run the items that apply. Record each skipped item with a short reason, such as "no data touched" or "no queues in this project".
3. **Probe.** A probe can confirm a path, and it can show a path that the search missed.

Each place that you find is a new target for the next round, in the same direction. Follow each path until it reaches its end, or until it stops. Give each path a certainty mark, and write where it stopped.

**Certainty marks.** Take each path as far down this list as is cheap:

1. **cited:** a document, a comment, a ticket, or memory says so.
2. **read:** you read each `path:line` of the path.
3. **walked:** you followed the path step by step, and each step can pass to the next.
4. **ran:** a script, a test, or a query ran the real code or the real data, and reached the target.
5. **reproduced:** you started at the entry point in the running app, and the target ran.

### 4. Stop

Stop when a full round of searches and probes finds no new path and no new entry point, upstream or downstream. A probe that shows a missed path makes the round not empty: search for that path, and run another round.

Done when that last round is recorded, each item and kind of the two references is run or skipped with a reason, and each path reaches its end or has the place where it stopped.

## The file

Write the file so that it stands alone. Cite only `path:line` that you read at the recorded commit. Never write a place that you did not find.

````markdown
# Usages: <target>

**Target:** <name>, `path:line`
**Data it touches:** <tables, columns, fields, messages, files, or "none, checked by ...">
**Commit:** <sha>
**Question:** <the question of the caller, or "none given">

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
**Searches**
| Round | Search | Where | Found |
|---|---|---|---|
| 1 | <the pattern> | <folders, repositories> | <D1, U2, or "nothing"> |

**Reference items run**
| Round | Item | What you did | Found |
|---|---|---|---|
| 1 | <item or kind of a reference> | <the search, the query, or the probe> | <D1, U2, or "nothing"> |

**Reference items skipped**
| Item | Reason |
|---|---|
| <item or kind of a reference> | <such as "no data touched", "no queues in this project"> |

**Other kinds of reference found:** <each kind that the reference does not list, or "None">

**Last round:** <what it searched and probed, and that it found nothing new>

## Not checked / unknown
- <what you could not reach, such as another repository, a production log, or a database, and why>
````

Keep "Reached by no entry point" and "Not checked / unknown" even when they are empty, and write "None" with how you checked, so that the reader knows that you looked.

## At the end

Tell the caller where the file is, how many entry points and downstream and upstream paths it has, the paths with the weakest certainty, and each item that is not checked.
