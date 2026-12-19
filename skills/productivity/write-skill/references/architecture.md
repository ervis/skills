# The skill architecture

This file explains why skills are built the way they are. The short table of kinds and rules is in [skill-kinds.md](skill-kinds.md). Read that file for the exact rules, and this one for the reasons behind them.

## 1. The core idea

A skill says what is done, never how. The how depends on the environment: the language, the database, the tools that are installed. So the how is plugged in from outside.

One capability can have many providers, one for each environment. Nothing depends on a provider directly. A skill that needs a result asks for the capability, and the environment decides which provider does the work.

The result: the same skill works in a project with a language server and in a project with only text search. It works in a Postgres project and in a SQLite project. Only the providers change.

## 2. The parts

```
                 consumer  (any skill)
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
      |              |               |
      +--- bundle ---+               |
   (providers for one stack)         |
                                     |
   recipe = the capability + the providers that it names
   router = picks the playbook for each task (a shape, not a kind)
```

Three **shapes** describe how a capability or a recipe works, and never change its kind. A **playbook** does one type of task from end to end: a trigger, ordered steps that hand off documents, and a fixed reply. It is also called a workflow. A **loop** repeats its method until a stop condition that the agent can verify, usually an eval. A **router** picks one of several playbooks for a task by its trigger. Shapes combine: a **mode** is a loop over the tasks of a session, with a router and its own modifiers.

- **Capability:** the promise and its contract: what is done, the inputs, the outputs, and the guarantees. Its method names no tool.
- **Recipe:** a capability that also names the providers that carry it out, usually as reference files in its own folder.
- **Provider:** does the work of one capability in one environment, with concrete tools.
- **Consumer:** any skill that uses a capability. It does not know which provider serves it.
- **Bundle:** the providers for one stack, loaded together, such as all the providers for one web framework.
- **Profile:** the choices for one environment: which bundles to load, and which provider serves each capability.
- **Modifier:** changes how any skill behaves, never what it does. A **policy** changes how decisions are made, such as "ask before each change that cannot be undone". A **style** changes how output is written, such as "short sentences".

## 3. The rules, and why

The exact rules are in [skill-kinds.md](skill-kinds.md). These are the reasons for them.

- **Dependencies point toward capabilities.** A capability is the stable part: its promise does not change when a tool changes. A dependency on a provider breaks the day that tool is missing.
- **Capabilities name only capabilities, and modifiers name nothing.** A capability that names a tool fails in each environment without that tool. A modifier that names a skill stops being general. A capability may name other capabilities, because they are the stable part too.
- **The kind follows from what a skill names.** Steps alone do not make a recipe. A chain of capabilities that names no provider stays a capability, and anything can swap its providers. Once it names a provider, it is a recipe, and that provider is fixed until someone edits it.
- **The environment test.** Ask of each sentence: would it change with a different language, database, or tool? If yes, the sentence is a provider's job. This one question finds most of the how that hides in a capability.
- **Skills hand off through documents.** One skill writes its result to a document, and the next skill reads that document. The document is the contract between them. Each skill can change how it works inside, and a different provider can produce the document, as long as the document keeps its form.
- **Providers live inside their capability by default.** A provider is usually small and serves one capability, so it sits next to it as a reference file, and the skill is a recipe. It moves into its own skill, or into a bundle, when several capabilities share it, when it grows big, or when it must be swapped without editing the skill that uses it.
- **A recipe and a bundle answer different questions.** A recipe is built around one promise: where does this work happen? A bundle is built around one stack: what do we need to support this stack? Keep them apart, and each new promise or new stack is one addition.
- **A router routes, and never does the work.** Each playbook keeps its own trigger, steps, and reply, so it works with or without the router. A router is to playbooks what binding is to providers: it picks which one runs. Change the triggers to change where a task goes; change a playbook to change how a task is done.
- **A loop runs to its goal only with guards.** An eval makes the stop condition verifiable, so a playbook or a skill with an eval can repeat until the eval passes. A loop optimizes what its eval checks, so the eval must measure the goal, stay independent of the worker, and never be weakened to pass. A budget and a no-progress stop end a loop whose goal may be out of reach, and it reports "not reached" honestly. A loop over a finite space that stops when a round finds nothing new always ends, and needs no budget; a limit on time or cost belongs to the harness. There are two levels: a **task loop** repeats a playbook until its output passes, and a **skill loop** edits a skill until its test prompts keep the promise.
- **A skill that writes skills classifies its output.** The skill that it writes is one of these kinds, and keeps their rules, as write-skill does for each skill that it writes.

The constraints below build on these rules, and add the ones that keep the parts swappable and the results trustworthy.

## 4. Constraints

Every skill keeps these constraints. They make the parts swappable, and the results trustworthy.

**Structure**

1. **Everything is pluggable and swappable, except concretions.** Only providers, recipes, bundles, and profiles hold concrete tools or names. A recipe holds only the providers of its own capabilities.
2. **Do one thing, and do it well.** A capability has one promise. If its description needs "and", it is two capabilities.
3. **Dependencies point toward capabilities, with no cycles.** Not even a cycle through a chain of capabilities.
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

**Vocabulary**

16. **Name what can change.** Name each step with a verb from the project's glossary, and each actor, abstraction, and document with a noun from it. Each verb in the glossary states its contract: its input and its output. A step named by a glossary verb is an extension point: a profile can bind it to another strategy, and an actor noun to another agent, with no edit to the skill and no word in the prompt. The documents are the fixed contracts that each swap keeps. When the project has no glossary, or a word is not in it yet, name the step with a plain verb, and state its output.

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

## 7. A second example: one step, several providers

A playbook takes a question to a pull request: question, research, design, plan, implement, review, and the pull request. Each step is a capability, and each hands its document to the next. It names no provider, so it is a capability with the playbook shape.

The team wants to compare several code reviewers for Rails projects, to measure which one is more useful.

1. **The capability.** "Review the change" takes a diff, and produces findings in a fixed document form: each finding with its location, its severity, and its evidence. The playbook names only this capability.
2. **The providers.** Each Rails reviewer is a provider of "review the change", in its own skill. Its "applies when" line is: the `Gemfile` lists `rails`. A general reviewer is the fallback.
3. **The bundle.** The Rails reviewers ship together in a Rails bundle, with the other Rails providers.
4. **Binding by hand.** The user says "review with reviewer B". The user's instruction wins.
5. **Binding by an external value.** An experiment setting picks the reviewer for each run. The setting goes into the profile, so the same environment gives the same binding.
6. **The measure.** Each review document names the reviewer that made it, and why it was chosen. Every reviewer writes the same document form. So a later skill can compare the documents of each reviewer on the same diffs.

If the playbook named reviewer B, it would become a recipe. Then a reviewer could change only by an edit of the playbook, and the comparison would need a new version of it for each reviewer. Classifying the skill shows where the seam belongs.

The same reasoning covers models. Each step that a subagent does is a capability, and each model that can do it is a provider. A profile pins the model for each step, so a model changes without an edit of the playbook.

To run several reviewers on the same diff and score them, write a separate capability, such as "compare providers". It is a consumer of "review the change". The playbook does not change.

## 8. What it buys

- **Swap tools without editing skills.** A new language server, database, or test tool needs a new provider, not a change to each skill that uses it.
- **Free composition.** Capabilities chain through documents. A new chain needs no change to the capabilities that it uses.
- **Honest certainty.** Each result says which provider made it, so a reader can tell a result that a language server verified from a match of text search.
