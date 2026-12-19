# The skill architecture

This file explains why skills are built the way they are. The short table of kinds and rules is in [skill-kinds.md](skill-kinds.md). Read that file for the exact rules, and this one for the reasons behind them.

## 1. The core idea

A skill says what is done, never how. The how depends on the environment: the language, the database, the tools that are installed. So the how is plugged in from outside.

One capability can have many providers, one for each environment. Nothing depends on a provider directly. A skill that needs a result asks for the capability, and the environment decides which provider does the work.

The result: the same skill works in a project with a language server and in a project with only text search. It works in a Postgres project and in a SQLite project. Only the providers change.

## 2. The parts

```
                 consumer  (a workflow, or any skill)
                     |
                     |  names only the capability
                     v
   modifier ----> capability  <---- profile pins one provider
 (policy, style)     ^
  changes how        |  each provider carries out the capability
                     |
      +--------------+---------------+
      |              |               |
  provider A     provider B     provider C
 (most exact)                   (fallback)
      |              |
      +--- bundle ---+   (the providers for one stack)
```

- **Capability:** the promise and its contract: what is done, the inputs, the outputs, and the guarantees. Its method names no tool.
- **Provider:** does the work of one capability in one environment, with concrete tools.
- **Consumer:** any skill that uses a capability. It does not know which provider serves it.
- **Bundle:** the providers for one stack, loaded together, such as all the providers for one web framework.
- **Profile:** the choices for one environment: which bundles to load, and which provider serves each capability.
- **Workflow:** a fixed chain of capabilities, with the hand-off between each pair.
- **Modifier:** changes how any skill behaves, never what it does. A **policy** changes how decisions are made, such as "ask before each change that cannot be undone". A **style** changes how output is written, such as "short sentences".

## 3. The rules, and why

The exact rules are in [skill-kinds.md](skill-kinds.md). These are the reasons for them.

- **Dependencies point toward capabilities.** A capability is the stable part: its promise does not change when a tool changes. A dependency on a provider breaks the day that tool is missing.
- **Capabilities and modifiers name nothing.** A capability that names a tool fails in each environment without that tool. A modifier that names a skill stops being general.
- **The environment test.** Ask of each sentence: would it change with a different language, database, or tool? If yes, the sentence is a provider's job. This one question finds most of the how that hides in a capability.
- **Skills hand off through documents.** One skill writes its result to a document, and the next skill reads that document. The document is the contract between them. Each skill can change how it works inside, and a different provider can produce the document, as long as the document keeps its form.
- **Providers live inside their capability by default.** A provider is usually small and serves one capability, so it sits next to it as a reference file. It moves into its own skill only when several capabilities share it, or when it grows big.

The constraints below build on these rules, and add the ones that keep the parts swappable and the results trustworthy.

## 4. Constraints

Every skill keeps these constraints. They make the parts swappable, and the results trustworthy.

**Structure**

1. **Everything is pluggable and swappable, except concretions.** Only providers, bundles, and profiles hold concrete tools or names.
2. **Do one thing, and do it well.** A capability has one promise. If its description needs "and", it is two capabilities.
3. **Dependencies point toward capabilities, with no cycles.** Not even a cycle through a workflow.
4. **Add without editing.** A new provider plugs in without a change to its capability. If the capability must change, the seam is in the wrong place.

**Contracts**

5. **Skills talk only through documents.** A skill never reads the internal files of another skill, and never relies on its wording.
6. **Contracts change carefully.** A change to the form of a document only adds to it, or the form gets a new version.
7. **Inputs and outputs first.** Each capability states at its top what it takes and what it produces.
8. **Each provider keeps the whole promise, or declares what it cannot do.** The part that it cannot do shows as lower certainty. Then providers swap without surprises.

**Behaviour**

9. **Degrade honestly, never silently.** Fall back with lower certainty, or stop and name what is missing.
10. **Each result shows where it came from:** its provider, its evidence, and its certainty.
11. **Side effects are declared and undone.** A skill states whether it changes anything. A probe reverts each temporary break. The project stays as the skill found it.
12. **The same environment gives the same binding.** The priority order is fixed, and the binding is recorded.
13. **The user's instruction overrides everything.** A provider or a policy that the prompt names beats profiles, opt-ins, and defaults.
14. **Modifiers are independent of the work.** Removing a modifier changes how a skill works, never what it does.

**Shipping**

15. **Self-contained.** A skill carries everything that it needs in its own folder. Anything outside it is a declared input.

## 5. Binding: how a provider is chosen

Binding connects a capability to a provider. There are four sources, in this order of priority:

1. **The user names it.** A provider that the prompt names wins over everything else (constraint 13).
2. **A profile pins it.** When the environment has a profile, its choice wins.
3. **Providers opt in from signals.** Each provider carries an **applies when** line: concrete signals that the agent can verify in the project or the session. Examples:
   - The `Gemfile` lists `rails` -> the Rails provider applies.
   - `config/database.yml` uses the `postgresql` adapter -> the Postgres provider applies.
   - The project has `.rb` files, and a Ruby language server is installed -> the Ruby language-server provider applies.
   - `Gemfile.lock` has `minitest` -> the Minitest provider applies.
4. **The fallback.** One provider applies always, such as text search with grep. It is the least exact, and it is there so that the capability always works.

When several providers opt in for the same capability:

1. The user's choice wins, then the profile's choice.
2. Then the more specific provider: a Minitest provider over a general test runner.
3. Then the more exact provider: a language server over text search.

The agent records which providers opted in, and the signal that made each one apply. The output document shows the provider next to each result. A reader then knows how exact each result is: a reference that a language server reported is more certain than a match of text search.

## 6. An example from end to end

A project uses Rails, Postgres, and Minitest. The user asks: "What breaks if we rename the `status` column of the `orders` table?"

1. **The request.** A skill that scopes changes is the consumer. It needs every flow that reaches the column, so it asks for the capability "explore the flows of a target", with the target `orders.status` and the question "what breaks if it is renamed".
2. **Binding.** The user names no provider, and there is no profile, so the agent verifies the signals of each provider:
   - `Gemfile` lists `rails` -> the Rails provider applies, for routes, background jobs, and model callbacks.
   - `config/database.yml` uses `postgresql` -> the Postgres catalog provider applies, for views and constraints on the column.
   - `.rb` files and an installed Ruby language server -> the language-server provider applies, for references to the model's methods.
   - `Gemfile.lock` has `minitest` -> the Minitest provider applies, to see which tests reach the column.
   - Text search applies always, as the fallback, for the column name in strings, SQL, and other languages.
   The agent records each provider and its signal.
3. **The exploration.** The providers do the searches and the probes:
   - The Postgres catalog shows a view that reads the column, and a check constraint on it.
   - The language server shows each caller of the model's `status` methods.
   - The Rails provider shows a route that updates an order, and a nightly job that filters orders by status.
   - Text search shows the field `status` in the JSON that an API returns, and in the frontend that reads it.
   - The Minitest provider runs the tests with coverage, and shows which tests reach the column.
4. **The output document.** The document lists each entry point (the route, the nightly job, the report that reads the view) and each path to the column, with the location of each step, a certainty mark, and the provider that reported it. Its completeness section lists each search and probe, and the providers that opted in.
5. **The hand-off.** The consumer reads the document, and writes the scope of the change: the view, the constraint, the job, the API field, and the frontend all change with the rename. A different skill can read the same document later, for example to write the use cases of each entry point. Neither skill knows which providers made the document, and neither needs to know.

## 7. What it buys

- **Swap tools without editing skills.** A new language server, database, or test tool needs a new provider, not a change to each skill that uses it.
- **Free composition.** Workflows chain capabilities through documents. A new workflow needs no change to the capabilities it uses.
- **Honest certainty.** Each result says which provider made it, so a reader can tell a result that a language server verified from a match of text search.
