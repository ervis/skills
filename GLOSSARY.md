# Glossary

The common language of the skills in this repository. One concept has one term, so that a reader, a person or an agent, never has to guess whether two words mean the same thing.

- Use the term in the first column for its concept.
- The words in "Do not use" are wrong only when they mean that concept. Their ordinary senses stay correct: "find" is wrong for a search, and correct in "find out".
- A skill that uses a term keeps its own short definition of it, because an installed skill does not ship this file.
- `AGENTS.md` defines the terms for the structure of the repository. Its definitions win.

## Verbs

| Term | Part of speech | Meaning | Do not use |
|---|---|---|---|
| ask | verb | Put one question to the user. | query (the user) |
| describe | verb | State what exists, without a judgment and without a proposal. | critique, document (as a verb) |
| explain | verb | Make a reader understand how or why something works. | walk through |
| explore | verb | Map the part of a system around a target: orient, search, read, probe, and follow, until nothing new turns up. | scout, dig into |
| follow | verb | Move from one link of a path to the next. Also: act on the instructions of a skill or a template. | trace, walk |
| interview | verb | Ask the user a series of questions, until the decisions are made. | grill, quiz, question (as a verb) |
| orient | verb | Do the first, shallow read that shows where the target is, and its nearest entry point. | scan, skim |
| probe | verb | Run something and observe the result: a test, a script, a query of the data, a stack print, or a temporary break. | try, test (as a verb), experiment, query (as a verb) |
| read | verb | Open code or a document at a location, and understand it. | inspect, examine, analyze, look at |
| record | verb | Write a result into the output document. | log, note, capture, write down |
| research | verb | Answer questions of fact, each answer with its source. | look into, dig |
| review | verb | Judge a change or a document against its goal and its standards. | audit |
| search | verb | Look up names or patterns with a tool. | find, look for, locate, query, grep (as a verb) |
| sweep | verb | Do a final pass over a list before you stop, to catch what is not covered yet. | check, review, audit (for this pass) |
| verify | verb | Make a statement a fact, with a source or a probe. | check, confirm, validate, prove |

## Nouns

| Term | Part of speech | Meaning | Do not use |
|---|---|---|---|
| actor | noun | A person, a client, another system, or a timed job that uses the system under study. | user (for this meaning), role |
| assumption | noun | A statement that is used without being verified, and that has a mark that says so. | premise, guess (without a mark) |
| binding | noun | Connecting a capability to a provider: ahead of time by a profile, or at run time by the agent, which picks the most exact provider that is available and records which one it used. | wiring, resolution, dispatch |
| blast radius | noun | Every place that a change reaches, also the places that its request does not name. | impact, reach, radius |
| bucket | noun | A grouping folder under `skills/`. It organizes skills on disk, and never appears in how a skill is addressed. | category, group |
| bundle | noun | A package of providers and their settings for one stack, loaded together. | stack pack, pack, plugin (for this meaning) |
| capability | noun | A promise and its contract: what is done, the inputs and outputs, the guarantees, and a method that names no tool. It is true in every environment, and depends on nothing. | interface (for a skill), port, contract skill |
| check | noun | A test, a type, or an eval that proves a goal and can fail alone. | verification |
| composition | noun | The umbrella word for workflows and profiles: the only kinds of skill that name concrete skills. | orchestration, meta-skill |
| consumer | noun | A skill that uses a capability without knowing which provider serves it. It names capabilities only, never providers. | client (for a skill), caller (for a skill) |
| document | noun | The file that a skill writes as its result. | report, writeup, output, record (as a noun), file (for the result) |
| entry point | noun | Where something outside the code starts a run: a user action, a route, a job or a timer, a CLI command, a message or a webhook from another system, or a public export of a library. A test is not an entry point. | trigger, starting point |
| evidence | noun | What a read or a probe shows. | proof (when it is not a check) |
| fact | noun | A statement that is verified, with its source. | truth, finding (when not verified) |
| flow | noun | Any path by which control or data moves to or from a target: calls, data writes and reads, events and queues, scheduled jobs, config and flags, and framework hooks. Not only a request or a user journey. | usage, pipeline |
| gap | noun | A fact that a decision or the work needs, and that has no source yet. | hole, unknown |
| goal | noun | What the user wants to reach, and why. | intent, aim, objective |
| invariant | noun | A statement about the system that is always true, or never true. | rule (for this meaning), guarantee |
| journey | noun | One distinct path that an actor takes through the system, from an entry point to one outcome. A different branch or a different outcome is a different journey. | user flow, scenario |
| location | noun | A file and a line, written `path:line`. | site, spot |
| modifier | noun | A skill that changes how any skill behaves, never what it does. Two kinds: a policy (how decisions are made) and a style (how output is written). | mode, overlay |
| open question | noun | A decision that only a person can make. | TBD, unknown |
| path | noun | The chain of locations between an entry point, or a source of data, and a target. | chain, route (a route is an HTTP route) |
| place | noun | A part of the system that a path passes or that a change reaches: code, data, or a service. | area, spot |
| precedent | noun | Work of the same shape that the project already ships. | prior art |
| profile | noun | The chosen bundles and provider choices for one environment. It pins which provider serves each capability. | preset, setup (for this meaning) |
| provider | noun | Carries out one capability in one environment, with concrete tools and steps. It names only the capability that it provides. A capability can have several providers, ranked most exact first; a less exact one is a fallback, such as text search as a fallback provider to search for references. | driver, adapter, implementation (for a skill), backend |
| reference | noun | A link from code or data to a target: a call, a value that is passed or stored, a wrapper, inheritance, an implicit registration, or a test double. A `references/` folder of a skill is a different sense: material that the skill loads when it needs it. | usage, use (of code) |
| round | noun | One pass of a loop that repeats until its stop rule holds. | iteration, cycle |
| shape | noun | The kind of a piece of work, without the name of its feature. | pattern (for this meaning) |
| skill | noun | A folder that contains a `SKILL.md` with `name` and `description` frontmatter. The unit of installation and of addressing. | command, plugin, prompt |
| source | noun | Where a statement comes from: a location, a document, a person, or a probe. | citation |
| step | noun | One numbered action of a skill. | phase, stage |
| target | noun | The thing that a skill explores or changes: a function, a class, a table, a column, an endpoint, an event, a config key, or changed lines. | subject (for this meaning), symbol (as the general word) |
| trace | noun | A record of a run that a tool makes, such as a stack trace or an app trace. Reserved for this meaning. | (no verb "trace": use follow or explore) |
| upstream, downstream | noun | Upstream is what feeds a target: its dependencies. Downstream is every place that references it: its dependents. | inbound, outbound |
| user | noun | The person that the agent works for. | operator, human |
| workflow | noun | A fixed chain of capabilities, with the hand-offs between them. | pipeline, chain, flow (for this meaning) |

## Other

| Term | Part of speech | Meaning | Do not use |
|---|---|---|---|
| assumed | adjective, mark | Taken as true without evidence. | presumed, likely |
| cited | certainty mark | A document, a comment, a ticket, or memory says so. | claimed, said |
| done when | phrase | Starts the line that ends a step and states when the step is complete. | exit criteria |
| followed | certainty mark | Each step of a path was followed, and each step can pass to the next. | walked, traced |
| inferred | adjective, mark | Concluded from facts by reasoning, and not verified itself. | implied |
| probed | certainty mark | A probe ran the real code or the real data, and reached the target. | ran, tested |
| read | certainty mark | Each location of the path was read. | seen, looked at |
| reproduced | certainty mark | A run started at the entry point in the running app, and the target ran. | replicated |
