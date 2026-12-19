# Skill kinds

The short reference of skill kinds and their rules. Read it when you classify a skill. For the reasons behind the rules, an example from end to end, and the [constraints](architecture.md#4-constraints) that every skill keeps, read [architecture.md](architecture.md).

## The kinds

A skill's kind follows from what it names. Classify the skill by its skill file. Its reference files may be providers of its own capabilities.

| Kind | What it is | What it may name |
|---|---|---|
| **Capability** | A promise and its contract: what is done, the inputs and outputs, the guarantees, and a method that names no tool. True in every environment. | Other capabilities only |
| **Recipe** | A capability that also names the providers that carry it out. | Capabilities, and its own providers |
| **Provider** | Carries out one capability in one environment, with concrete tools and steps. | Only the capability that it provides |
| **Bundle** | A package of providers and their settings for one stack, loaded together. It holds no promise of its own. | Its providers, and the capabilities that they provide |
| **Profile** | The chosen bundles and provider choices for one environment. It pins which provider serves each capability. It holds no work of its own. | Bundles, providers, and capabilities |
| **Modifier** | Changes how any skill behaves, never what it does. A **policy** sets how decisions are made. A **style** sets how output is written. | Nothing |
| **Mode** | Stays on for a session, routes each task to a playbook by its trigger, and applies its own policies and style to each one. It has a fallback playbook for a task that no trigger matches. | Playbooks (capabilities and recipes), modifiers, and a profile |

Steps alone do not make a recipe. A capability with steps is still a capability. It becomes a recipe only when it names a concrete provider.

## Shapes

A shape describes how a capability or a recipe works. It is not a kind, and it never changes the kind.

- **Playbook:** does one type of task from end to end. It has a trigger, ordered steps that hand off documents to each other, and a fixed reply at the end. A step can call another capability. Also called a workflow. A multistep skill that takes a question to a pull request is a playbook; so is a bug fix.
- **Loop:** repeats its method until a stop condition holds. The stop condition must be one that the agent can verify, such as "the last round turned up nothing new". A playbook can contain a loop.

A recipe and a bundle both hold providers. A recipe is built around one promise, and its providers serve only its own capabilities. A bundle is built around one stack, and its providers serve capabilities that live elsewhere.

Naming a modifier, or a line that the project requires in every skill, never changes the kind.

More terms describe how the kinds connect:

- **Consumer:** any skill that uses a capability, without knowing which provider serves it. A consumer names the capability, never a provider.
- **Binding:** connecting a capability to a provider. See [Binding](#binding).
- **Routing:** a mode picks the playbook for a task, as binding picks the provider for a capability.
- **Models as providers:** a role that a subagent plays, such as "review this change", is a capability. Each model that can play it is a provider, and a profile can pin one.
- **Skills that write skills:** a skill whose output is another skill classifies that output by these kinds, and writes it to keep their rules.

## The dependency direction

- Dependencies point only toward capabilities, with no cycles.
- Only recipes, bundles, and profiles name a concrete provider.
- Capabilities name only capabilities. Modifiers name nothing.
- A capability can have several providers, ranked most exact first. A less exact one is a **fallback**.
- Skills hand off through documents. The output document of one skill is the input of the next, and the form of the document is the contract between them.

## The environment test

For each sentence of a skill, ask: would it change if the project used a different language, database, or tool? If yes, the sentence belongs in a provider, not in the capability.

## Where providers live

By default, a provider is a reference file inside the skill whose capability it serves, which makes that skill a recipe. Use one file or one section for each environment or tool, ranked most exact first. A provider becomes its own skill, or moves into a bundle, when several capabilities share it, when it is big, or when it must be swapped without editing the skill that uses it.

Each provider has an **applies when** line: concrete signals that the agent can verify in the project or the session, such as a dependency in the package file, a setting in a config file, or an installed tool. The fallback applies always.

## Binding

A provider is chosen from four sources, in this order:

1. The user names it in the prompt.
2. A profile pins it.
3. Providers opt in: each one whose "applies when" signals hold.
4. The fallback.

When several providers opt in for one capability, the user's choice wins, then the profile's choice, then the more specific provider, then the more exact one. The agent records which providers opted in and the signal for each, and the output document shows the provider next to each result.

## Examples

- **Capability:** "Search for references to a symbol." Input: a symbol. Output: each location that references it, with how exact the search was. Method: search each form of the name, then the places that a name search misses.
- **Playbook:** "Write a skill": draft, then test, then apply simple English, then apply the project's glossary. Each step is a capability, and each hands its result to the next.
- **Loop:** "Improve one metric": form a hypothesis, measure before and after, keep the change or revert it, until the target is met.
- **Recipe:** "Explore the flows of a target", with its providers in a reference file: a language server, then text search as the fallback.
- **Provider:** "Search for references with a language server." A fallback provider: "Search for references with text search", which also reaches the name in strings, and misses names built at run time.
- **Consumer:** a skill that scopes a change uses "explore the flows of a target", and does not know which providers serve it.
- **Bundle:** the providers for one web framework: how to search its routes, its background jobs, and its ORM callbacks, with their settings.
- **Profile:** for one project, the bundle of its web framework, and the language server as the provider of "search for references".
- **Modifier, policy:** "Ask before each change that cannot be undone."
- **Modifier, style:** "Write in short sentences, in the active voice."
- **Mode:** a house mode that routes each task to the playbook for a bug fix, a feature, or an investigation, applies its own policies and style, and falls back to a playbook that plans an unusual task.
- **Binding:** a profile pins the language server for "search for references". In a session with no profile and no language server, the agent binds text search at run time, and records "text search" next to each result.
