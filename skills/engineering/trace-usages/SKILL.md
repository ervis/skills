---
name: trace-usages
description: Traces every usage of a target - a function, a class, a table or column, an endpoint, a config key, an event, or the changed lines of a diff - through the code and through the data it writes or reads, up to the entry points that reach it (user actions, routes, jobs, CLI commands, events), proves that the list is complete, and writes it to usages.md. Use it when the user asks "who calls this", "where is this used", "what reads this column", "find all the usages", "what are the entry points", "is this the only entry point", "what is the scope of changing X", or "did this PR cover all the callers", and when another skill needs the paths to a target, for example to scope a change, review a PR, explain a flow, or fix a bug.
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

## Two kinds of usage

Each trace has both:

- **Code usages:** the code that calls the target or wires it.
- **Data usages:** the code and the systems that write or read the data that the target touches, also derived copies, downstream consumers, and rows already stored.

A function that writes a column has code usages through its callers, and data usages through each reader of that column. Data usages are the ones that are easy to forget. If the target touches no data, write that, and how you checked.

[references/where-to-look.md](references/where-to-look.md) has places to look and probes for each kind. They are suggestions: pick the ones that fit the target.

## Steps

### 1. Orient

Read only enough to find where the target is, the data that it touches, and the nearest entry point that reaches it. Record the commit (`git rev-parse HEAD`).

Done when you have the `path:line` of the target, its data or "touches no data", and one path to it, or you know that reading does not show one.

### 2. Probe

Learn by running the code: put a stack print at the target and start an entry point, run the tests that reach it, break it on purpose and see what fails. Undo each temporary change. Never change data in a production or staging environment: read real data, and break things only in a copy.

Done when a run reaches the target and you have its stack, or you recorded why nothing can run in this session.

### 3. Trace

Work in **rounds**. In each round:

1. **Search** for the name of each target, each caller, and each data name that you found so far, and for their other forms: an alias, a re-export, the name as a string, the name in another case style.
2. **Look where a name search stops.** Pick the places from the reference that fit, for code and for data.
3. **Probe.** A probe can confirm a path, and it can show a path that the search missed.

Each caller and each reader that you find is a new target for the next round. Follow each path up until it reaches an entry point, or until it stops. Give each path a certainty mark, and write where it stopped.

**Certainty marks.** Take each path as far down this list as is cheap:

1. **cited:** a document, a comment, a ticket, or memory says so.
2. **read:** you read each `path:line` of the path.
3. **walked:** you followed the path step by step, and each step can pass to the next.
4. **ran:** a script, a test, or a query ran the real code or the real data, and reached the target.
5. **reproduced:** you started at the entry point in the running app, and the target ran.

### 4. Stop

Stop when a full round of searches and probes finds no new path, no new data usage, and no new entry point. A probe that shows a missed path makes the round not empty: search for that path, and run another round.

Done when that last round is recorded, and each path ends at an entry point or has the place where it stopped.

## The file

Write the file so that it stands alone. Cite only `path:line` that you read at the recorded commit. Never write a caller that you did not find.

````markdown
# Usages: <target>

**Target:** <name>, `path:line`
**Data it touches:** <tables, columns, fields, messages, files, or "none, checked by ...">
**Commit:** <sha>
**Question:** <the question of the caller, or "none given">

## Entry points
| Entry point | Kind | Where | Paths | Best certainty |
|---|---|---|---|---|
| <name> | <route, job, CLI, event, ...> | `path:line` | C1, D2 | ran |

## Code usages
### C1: <entry point> -> <target>
1. `path:line`: <what runs here, and how it reaches the next step>
2. ...
**Certainty:** <mark>. **Stopped at:** <the next mark, and why you did not reach it>

<Paths that share all steps after one caller: write the shared steps once, and list the entry points that reach that caller.>

## Data usages
### D1: <data> <- <writer> / -> <reader>
1. `path:line`: <how it writes or reads the data, or what it derives from it>
2. ... up to the entry point of that writer or reader
**Certainty:** <mark>. **Stopped at:** <...>

**Data at rest:** <what the stored rows show today, such as old values, nulls, or odd shapes, with the query>

## Reached by no entry point
<Code that calls the target or uses its data, but that no entry point reaches, with what you searched to find one.>

## How completeness was checked
| Round | Search or probe | Where | Found |
|---|---|---|---|
| 1 | <the pattern, the query, or the probe> | <folders, repositories, databases> | <C1, D2, or "nothing"> |

**Last round:** <what it searched and probed, and that it found nothing new>

## Not checked / unknown
- <what you could not reach, such as another repository, a production log, or a database, and why>
````

Keep "Data usages", "Reached by no entry point", and "Not checked / unknown" even when they are empty, and write "None" with how you checked, so that the reader knows that you looked.

## At the end

Tell the caller where the file is, how many entry points, code usages, and data usages it has, the paths with the weakest certainty, and each item that is not checked.
