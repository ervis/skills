---
name: write-skill
description: Writes a new skill, or rewrites an existing one, on top of the skill-creator process (draft, test prompts and evals, description tuning). Classifies the skill as a capability, recipe, provider, bundle, profile, or modifier, names its shape (playbook, loop, or router), and enforces the rules of each kind - capabilities name no tool and name only other capabilities, dependencies point only toward capabilities, only recipes, bundles, and profiles name concrete providers - verifies the skill constraints, then applies simple English, the project's glossary if it has one, and the project's rules for skills. A recipe that uses skill-creator and simple-english. Use it when the user says "write a skill", "create a skill for X", "rewrite this skill", "improve this skill", "clean up this skill", or "make this skill follow our rules".
---

# Write Skill

If the `simple-english` skill is available, follow it for everything you write for the user.

Write a new skill, or rewrite an existing one, so that it follows the kinds, the rules, and the constraints below. It uses simple English and the project's glossary if it has one, and it keeps the project's rules for skills. This skill is a recipe with the playbook shape: ordered steps that name the concrete skills that carry them out, `skill-creator` for the process.

## The kinds of skill

Each skill is one of six kinds: capability, recipe, provider, bundle, profile, or modifier. A capability or a recipe can also have shapes: a playbook (a workflow), a loop, or a router. A mode is a loop with a router and its own modifiers. [references/skill-kinds.md](references/skill-kinds.md) holds the model: each kind, what it may name, the dependency direction, the environment test, where providers live, and an example of each. Load it in layer step 1, when you classify the skill. [references/architecture.md](references/architecture.md) explains why the model is built this way, with an example from end to end. Read it when a choice is not clear from the rules. Its [Constraints](references/architecture.md#4-constraints) section lists the constraints that every skill keeps; layer step 4 verifies them.

The project's own rules win over the model. A line that the project requires in every skill stays, also when it names a skill. The user's instruction wins over both.

## Input and output

- **The target.** An existing skill (its folder: the skill file and each file that it loads), or the goal of a new skill. If it is not clear, ask.
- **The project's rules.** The instructions file of the project, such as `AGENTS.md`, and its glossary, if it has one. Read what exists.
- **The output.** The folder of the target skill, written or changed in place, and a report to the user, as under "At the end".
- **Side effects.** This skill changes only the folder of the target. Test runs write their results outside that folder. Remove them at the end, or tell the user where they are.

## The process: skill-creator, with these layers

Use the `skill-creator` skill for the process of creating and testing a skill: setting the goal, the interview, the draft, the test prompts and evals, the rounds of revision, and the tuning of the description. This skill changes that process in four places:

- **Setting the goal: override.** Ask for the kind of the skill, its promise, and its contract: the inputs, the outputs, and the guarantees. For a capability, do not ask how it does its work with tools: that belongs in its providers.
- **The draft: override.** The frontmatter has only the fields that the project allows. Bundled scripts are in the languages that the project allows.
- **Each draft and each revision: add.** Before its test runs, do the layer steps 1 to 8 below, so that the tests run on the text that will ship.
- **The tuned description: add.** Do layer steps 5 and 6 on the new description. Keep the phrases that a user types, as they are.

**When `skill-creator` is not available,** run this short process instead:

1. Write the kind, the promise, the contract, and the phrases that a user types to start the skill.
2. Write a draft, then do the layer steps 1 to 8.
3. Write two or three realistic prompts. Run each one with the skill. If the session can start a fresh agent, run each one without the skill too, and compare the results.
4. Revise, do the layer steps again, and run the prompts again, until each result keeps the promise.

## The layer steps

### 1. Read and classify

Read the project's rules, the glossary if there is one, and the target in full. Load `references/skill-kinds.md`, and classify the target as one of the six kinds, by what its skill file names, and name its shape, if it has one. Its reference files may be providers of its own capabilities. For a new skill, write its kind, promise, and contract first. A skill that mixes two kinds, such as a capability with tool steps in its method, gets split by step 2.

Done when you can state, in one sentence each, the kind of the skill, its promise, and its contract.

### 2. Separate the capability from its providers

Apply the environment test to each sentence. In a capability, move each sentence that fails into a provider, where the model says providers live, ranked most exact first. Give each provider an "applies when" line of signals that the agent can verify. Leave the capability a method that names no tool, and one line that tells the agent to bind at run time. In a provider, verify that it names only the capability that it provides.

Done when each sentence of the capability passes the environment test, each tool is in a provider, and each provider has an "applies when" line.

### 3. Fix the dependencies

Verify each name of a skill, a provider, or a tool against what the target's kind may name. Replace a name that the kind may not carry with the capability that it gives. Where the target names another skill, verify that it exists, and that the target says what it takes from that skill and what to do when that skill is not available. A capability that names a concrete provider is a recipe: keep it a recipe, or move the provider out to keep the capability swappable.

Done when each name is allowed by the kind, and each named skill has its reason.

### 4. Verify the constraints

Read the [Constraints](references/architecture.md#4-constraints) section, and verify the target against each constraint that applies to its kind. Fix each one that fails. Examples:

- Split a capability whose promise needs "and".
- State the inputs and the outputs at the top.
- State whether the skill changes anything, and how a probe undoes a temporary break.
- Record the provider, the evidence, and the certainty of each result.
- Let a provider or a policy that the user names win over each other source.
- Move a file that the skill needs from outside its folder into it, or declare it as an input.
- In a loop, give each guard that `references/skill-kinds.md` lists, where it applies. In a router, give each route its trigger, and give a fallback.

Done when each constraint holds for the target, or is recorded with its reason under "Left on purpose".

### 5. Apply simple English

Use the `simple-english` skill. If it is not available, write short sentences, in the active voice, with one idea in each sentence and simple words.

### 6. Apply the glossary

Do this step only when the project has a glossary. Replace a word with the glossary's preferred term only where the word causes real ambiguity with a glossary concept. Never change wording for its own sake. Do this step after step 5, so that the simple English does not undo the glossary terms.

### 7. Keep the project's rules

Verify the rules of the project for skills. Common ones:

- The frontmatter has only `name` and `description`, and the `name` is the name of the folder.
- The description says what the skill does and each situation that should start it, with the words that a user types.
- The skill names no tool of one runtime as if it is always there.
- Each line that the project requires in every skill is there.
- The skill file stays under the length limit of the project. Move detail into files that the skill loads when it needs them.

Run the project's skill check, if it has one.

Done when each rule holds, and the skill check passes.

### 8. Do a cold read

Read the skill as a reader who has only its files and the request of the user. Such a reader was away when the skill was written, so everything that the reader needs is in the files. For each instruction, say what this reader does next. Where the reader has to guess, write the missing part into the skill. Replace a name or an idea that comes from the conversation with a common word, or explain it in the files.

If the session can start a fresh agent, let it do the read: give it the folder of the skill and one realistic request, and ask what it would do and where it has to guess.

Done when the reader can act on each instruction from the files alone.

Through all the steps, keep what the skill promises and when it starts. If a fix needs a change to the promise, ask the user.

## At the end

Tell the user:

- **The kind:** the kind of the skill, its shape, and each provider that step 2 made.
- **Changes:** each one, with its location, as `old -> new` or with its reason.
- **Left on purpose:** each flag that you did not fix, with the reason, such as a line that the project requires.
- **Tests:** the prompts that you ran, and how each result kept the promise or not.
- **The skill check:** its result.
