---
name: trace-usages
description: Traces every usage of a target in the code - a function, a class, a table or column, an endpoint, a config key, an event, or the changed lines of a diff - up to the entry points that reach it (user actions, routes, jobs, CLI commands, events), proves that the list is complete, and writes it to usages.md. Use it when the user asks "who calls this", "where is this used", "find all the usages", "what are the entry points", "is this the only entry point", "what is the scope of changing X", or "did this PR cover all the callers", and when another skill needs the paths to a target, for example to scope a change, review a PR, explain a flow, or fix a bug.
---

# Trace Usages

If the `simple-english` skill is available, follow it for everything you write for the user.

Start from a target. Find each **path** from an **entry point** to it, show that no path is missing, and write the result to `usages.md`.

This skill maps facts. The caller picks the level of detail and the domain words that explain them.

## Input

- **The target.** A function, a class, a table or column, an endpoint, a config key or flag, an event, or changed lines. For changed lines, each changed symbol and each changed data name is a target. If the target is not clear, ask.
- **The question,** if the caller gives one, such as "is this the only entry point". It decides how far to prove each path.
- **The file.** Use the name and the folder that the caller gives, such as `usages-cancel-order.md`. Otherwise write `usages.md` next to the input file. If there is no input file, ask where. Do not overwrite a file that exists: put the target in the name.

An **entry point** is where something outside the code starts a run: a user action, a route, a job or a timer, a CLI command, a message or a webhook from another system, or a public export of a library. A test is not an entry point. A test shows a path, and you can run it as a probe.

## Steps

### 1. Orient

Read only enough to find where the target is and the nearest entry point that reaches it. Record the commit (`git rev-parse HEAD`).

Done when you have the `path:line` of the target and one path to it, or you know that reading does not show one.

### 2. Probe

Learn by running the code. Run a test that reaches the target. Put a log, a breakpoint, or a stack print at the target, and see what fires. Make a small temporary change, and see what breaks. Each run shows real callers that a search can miss. Undo each temporary change. A probe must not change data in a production or staging environment.

Done when a run reaches the target and you have its stack, or you recorded why nothing can run in this session.

### 3. Trace

Work in **rounds**. Each round does three things:

1. **Search for breadth.** Search for the name of each target and each caller that you found, and for its other forms: an alias, a re-export, the name as a string, the name in another case style.
2. **Go through the checklist** below. It names the paths that a search for a name does not find.
3. **Prove with running code** where the question needs it and where it is cheap.

Each caller that you find is a new target for the next round. Follow each path up until it reaches an entry point, or until it stops. Give each path a certainty mark, and write where it stopped.

**The checklist: where a search for a name stops**

- **Dynamic dispatch and reflection:** names built from strings, calls by reflection, dependency injection, interfaces with more than one implementation, overrides in subclasses, generated methods.
- **Events and queues:** publishers and subscribers, background jobs, webhooks, callbacks on save or delete.
- **Config and flag wiring:** route files, containers, feature flags, environment variables, and settings that choose which code runs.
- **Serialized data:** fields of API JSON, DB tables and columns, files, cache keys, and wire formats. Search for the data name. Code that shares a column shares no symbol.
- **Other languages or repositories** that read or write the same data: a frontend, SQL, scripts, other services, reports.
- **Framework and library callbacks:** lifecycle hooks, middleware, ORM callbacks. Read the library source at the version that the project pins.
- **Timing and teardown:** startup, shutdown, retries, scheduled runs, and code that runs when an async task ends.

For each line, record what you searched and what you found. "Nothing" is a result.

**Certainty marks.** Take each path as far down this list as is cheap:

1. **cited:** a document, a comment, a ticket, or memory says so.
2. **read:** you read each `path:line` of the path.
3. **walked:** you followed the path step by step, and each step can pass to the next.
4. **ran:** a script or a test ran the real code from the path into the target.
5. **reproduced:** you started at the entry point in the running app, and the target ran.

### 4. Stop

Stop when a full round of search, checklist, and probe finds no new path and no new entry point.

Done when that round is recorded, and each path ends at an entry point or has the place where it stopped.

## The file

Write the file so that it stands alone. Cite only `path:line` that you read at the recorded commit. Never write a caller that you did not find.

````markdown
# Usages: <target>

**Target:** <name>, `path:line`
**Commit:** <sha>
**Question:** <the question of the caller, or "none given">

## Entry points
| Entry point | Kind | Where | Paths | Best certainty |
|---|---|---|---|---|
| <name> | <route, job, CLI, event, ...> | `path:line` | P1, P3 | ran |

## Paths
### P1: <entry point> -> <target>
1. `path:line`: <what runs here, and how it reaches the next step>
2. ...
**Certainty:** <mark>. **Stopped at:** <the next mark, and why you did not reach it>

<Paths that share all steps after one caller: write the shared steps once, and list the entry points that reach that caller.>

## Reached by no entry point
<Code that calls the target, but that no entry point reaches, with what you searched to find one.>

## How completeness was checked
**Searches**
| Search | Where | Found |
|---|---|---|
| <the pattern> | <folders, repositories> | <P1, P2, or "nothing"> |

**Checklist**
| Line | What you did | Found |
|---|---|---|

**Probes**
| Probe | Result |
|---|---|

**Last round:** <what it searched and probed, and that it found nothing new>

## Not checked / unknown
- <what you could not reach, such as another repository or a production config, and why>
````

Keep "Reached by no entry point" and "Not checked / unknown" even when they are empty, and write "None", so that the reader knows that you looked.

## At the end

Tell the caller where the file is, how many entry points and paths it has, the paths with the weakest certainty, and each item that is not checked.
