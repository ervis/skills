---
name: write-skill
description: Writes a new skill, or rewrites an existing one, on top of the skill-creator process (draft, test prompts and evals, description tuning). Classifies the skill as a capability, provider, bundle, workflow, profile, or modifier, and enforces the rules of each kind - capabilities name no tool and depend on nothing, dependencies point only toward capabilities, only compositions name concrete skills - then applies simple English, the project's glossary, and the project's rules for skills. A workflow that uses skill-creator, simple-english, and apply-glossary. Use it when the user says "write a skill", "create a skill for X", "rewrite this skill", "improve this skill", "clean up this skill", or "make this skill follow our rules".
---

# Write Skill

If the `simple-english` skill is available, follow it for everything you write for the user.

Write a new skill, or rewrite an existing one, so that it follows the kinds and rules below, uses simple English and the project's glossary, and keeps the project's rules for skills. This skill is a workflow: a fixed chain of other skills, so it names them.

## The kinds of skill

| Kind | What it is | What it may name |
|---|---|---|
| **Capability** | A promise and its contract: what is done, the inputs and outputs, the guarantees, and a method that names no tool. True in every environment. | Nothing |
| **Provider** | Carries out one capability in one environment, with concrete tools and steps. A capability can have several, ranked most exact first; a less exact one is a fallback. | Only the capability that it provides |
| **Bundle** | A package of providers and their settings for one stack, loaded together. | Its providers |
| **Workflow** | A fixed chain of capabilities, with the hand-offs between them. | Capabilities and concrete skills |
| **Profile** | The chosen bundles and provider choices for one environment. It pins which provider serves each capability. | Bundles, providers, and capabilities |
| **Modifier** | Changes how any skill behaves, never what it does: a policy (how decisions are made) or a style (how output is written). | Nothing |

A **consumer** is any skill that uses a capability. It names the capability, never a provider. Workflows and profiles are **compositions**: the only kinds that name concrete skills. **Binding** connects a capability to a provider: ahead of time by a profile, or at run time by the agent, which picks the most exact provider that is available and records which one it used.

**The rules:**

- Dependencies point only toward capabilities. Nothing depends on a provider except a bundle or a profile.
- Capabilities and modifiers name nothing. Consumers name capabilities only.
- **The environment test,** for each sentence: would it change if the project used a different language, database, or tool? If yes, it belongs in a provider, not in the capability.
- By default, providers are reference files inside the capability skill. A provider becomes its own skill only when several capabilities share it, or when it is big.
- The project's own rules win. A line that the project requires in every skill stays, also when it names a skill.

## Input

- **The target.** An existing skill (its folder: the skill file and each file that it loads), or the goal of a new skill. If it is not clear, ask.
- **The project's rules.** The instructions file of the project, such as `AGENTS.md`, and its glossary, such as `GLOSSARY.md`. Read what exists.

## The process: skill-creator, with these layers

Use the `skill-creator` skill for the process of creating and testing a skill: setting the goal, the interview, the draft, the test prompts and evals, the rounds of revision, and the tuning of the description. This skill changes that process in four places:

- **Setting the goal: override.** Ask for the kind of the skill, its promise, and its contract: the inputs, the outputs, and the guarantees. For a capability, do not ask how it does its work with tools: that belongs in its providers.
- **The draft: override.** The frontmatter has only the fields that the project allows. Bundled scripts are in the languages that the project allows.
- **Each draft and each revision: add.** Before its test runs, do the layer steps 1 to 6 below, so that the tests run on the text that will ship.
- **The tuned description: add.** Do layer steps 4 and 5 on the new description. Keep the phrases that a user types, as they are.

**When `skill-creator` is not available,** run this short process instead:

1. Write the kind, the promise, the contract, and the phrases that a user types to start the skill.
2. Write a draft, then do the layer steps 1 to 6.
3. Write two or three realistic prompts. Run each one with the skill. If the session can start a fresh agent, run each one without the skill too, and compare the results.
4. Revise, do the layer steps again, and run the prompts again, until each result keeps the promise.

## The layer steps

### 1. Read and classify

Read the project's rules, the glossary, and the target in full. Classify the target as one of the six kinds. For a new skill, write its kind, promise, and contract first. A skill that mixes two kinds, such as a capability with tool steps in its method, gets split by step 2.

Done when you can state, in one sentence each, the kind of the skill, its promise, and its contract.

### 2. Separate the capability from its providers

Apply the environment test to each sentence. In a capability, move each sentence that fails into a provider: by default a reference file inside the skill, one for each environment or tool, ranked most exact first, with the fallback last. Leave the capability a method that names no tool, and one line that tells the agent to bind at run time: use the most exact provider that the session has, and record which one it used. In a provider, verify that it names only the capability that it provides.

Done when each sentence of the capability passes the environment test, and each tool is in a provider.

### 3. Fix the dependencies

Verify each name of a skill, a provider, or a tool against the rules of the target's kind. Replace a name that the kind may not carry with the capability that it gives. In a workflow, verify that each skill it names exists, and that it says what it takes from that skill and what to do when that skill is not available.

Done when each name is allowed by the kind, and each name in a workflow has its reason.

### 4. Apply simple English

Use the `simple-english` skill. If it is not available, write short sentences, in the active voice, with one idea in each sentence and simple words.

### 5. Apply the glossary

Use the `apply-glossary` skill on the result. If it is not available, do its job: replace each word that the glossary says not to use with its chosen term, only where the word carries that meaning. Do this step after step 4, so that the simple English does not undo the glossary terms.

### 6. Keep the project's rules

Verify the rules of the project for skills. Common ones:

- The frontmatter has only `name` and `description`, and the `name` is the name of the folder.
- The description says what the skill does and each situation that should start it, with the words that a user types.
- The skill names no tool of one runtime as if it is always there.
- Each line that the project requires in every skill is there.
- The skill file stays under the length limit of the project. Move detail into files that the skill loads when it needs them.

Run the project's skill check, if it has one.

Done when each rule holds, and the skill check passes.

Through all the steps, keep what the skill promises and when it starts. If a fix needs a change to the promise, ask the user.

## At the end

Tell the user:

- **The kind:** the kind of the skill, and each provider that step 2 made.
- **Changes:** each one, with its location, as `old -> new` or with its reason.
- **Left on purpose:** each flag that you did not fix, with the reason, such as a line that the project requires.
- **Tests:** the prompts that you ran, and how each result kept the promise or not.
- **The skill check:** its result.
