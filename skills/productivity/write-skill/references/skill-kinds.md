# Skill kinds

The whole model of skill kinds, in one place. Read it when you classify a skill.

## The kinds

| Kind | What it is | What it may name |
|---|---|---|
| **Capability** | A promise and its contract: what is done, the inputs and outputs, the guarantees, and a method that names no tool. True in every environment. Depends on nothing. | Nothing |
| **Provider** | Carries out one capability in one environment, with concrete tools and steps. | Only the capability that it provides |
| **Bundle** | A package of providers and their settings for one stack, loaded together. | Its providers, and the capabilities that they provide |
| **Profile** | The chosen bundles and provider choices for one environment. It pins which provider serves each capability. | Bundles, providers, and capabilities |
| **Workflow** | A fixed chain of capabilities, with the hand-offs between them. | Capabilities, and concrete skills |
| **Modifier** | Changes how any skill behaves, never what it does. A **policy** sets how decisions are made. A **style** sets how output is written. | Nothing |

Three more terms describe how the kinds connect:

- **Consumer:** any skill that uses a capability, without knowing which provider serves it. A consumer names the capability, never a provider.
- **Composition:** the umbrella word for workflows and profiles. They are the only kinds that name concrete skills, because combining skills is their job.
- **Binding:** connecting a capability to a provider. A profile binds ahead of time. Without a profile, the agent binds at run time: it picks the most exact provider that is available, and records which one it used.

## The dependency direction

- Dependencies point only toward capabilities.
- Nothing depends on a provider, except a bundle or a profile.
- Capabilities and modifiers name nothing. Consumers name capabilities only.
- A capability can have several providers, ranked most exact first. A less exact one is a **fallback**.

## The environment test

For each sentence of a skill, ask: would it change if the project used a different language, database, or tool? If yes, the sentence belongs in a provider, not in the capability.

## Where providers live

By default, a provider is a reference file inside the capability skill, with one file or one section for each environment or tool, ranked most exact first. A provider becomes its own skill only when several capabilities share it, or when it is big.

## Examples

- **Capability:** "Search for references to a symbol." Input: a symbol. Output: each location that references it, with how exact the search was. Method: search each form of the name, then the places that a name search misses.
- **Provider:** "Search for references with a language server." A fallback provider: "Search for references with text search", which also reaches the name in strings, and misses names built at run time.
- **Consumer:** a skill that explores the flows of a target uses "search for references", and does not know whether a language server or text search serves it.
- **Bundle:** the providers for one web framework: how to search its routes, its background jobs, and its ORM callbacks, with their settings.
- **Profile:** for one project, the bundle of its web framework, and the language server as the provider of "search for references".
- **Workflow:** "write a skill": draft, then test, then apply simple English, then apply the project's glossary. Each step hands its result to the next.
- **Composition:** the workflow and the profile above.
- **Modifier, policy:** "Ask before each change that cannot be undone."
- **Modifier, style:** "Write in short sentences, in the active voice."
- **Binding:** a profile pins the language server for "search for references". In a session with no profile and no language server, the agent binds text search at run time, and records "text search" next to each result.
