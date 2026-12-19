---
name: write-skill
description: Writes a new skill, or rewrites an existing one, on top of the skill-creator process (draft, test prompts and evals, description tuning), and adds this project's rules - a skill states its goal and promise, not its implementation; a skill stands alone and states the capabilities it needs; only a composition skill names other skills - plus simple English, the project's glossary, and the project's rules for skills. A composition skill that uses skill-creator, simple-english, and apply-glossary. Use it when the user says "write a skill", "create a skill for X", "rewrite this skill", "improve this skill", "clean up this skill", or "make this skill follow our rules".
---

# Write Skill

If the `simple-english` skill is available, follow it for everything you write for the user.

Write a new skill, or rewrite an existing one, so that it follows the skill architecture below, uses simple English and the project's glossary, and keeps the project's rules for skills. This is a composition skill: combining other skills is its job, so it names them.

## The skill architecture

1. **A skill is an interface.** It states the goal and the promise: what the agent reaches, and how a reader knows that it is done, such as "every caller of this class is in the document, each with its location". It does not state the implementation. A concrete tool appears only as an optional way to do it, chosen by what the session has: "search with grep, or with the language server when it is installed". A how stays only where the how is the promise, such as an output format or a command that the project requires.
2. **A skill stands alone.** A skill that is not a composition skill names no other skill. When it needs what another skill gives, it states the capability, such as "a way to search the code", and works with whatever gives it.
3. **Only a composition skill names other skills,** because combining them is its job. It says what it takes from each skill, and what to do when one is not available.

The project's own rules win over this list. A line that the project requires in every skill stays, also when it names a skill.

## Input

- **The target.** An existing skill (its folder: the skill file and each file that it loads), or the goal of a new skill. If it is not clear, ask.
- **The project's rules.** The instructions file of the project, such as `AGENTS.md`, and its glossary, such as `GLOSSARY.md`. Read what exists.

## The process: skill-creator, with these layers

Use the `skill-creator` skill for the process of creating and testing a skill: setting the goal, the interview, the draft, the test prompts and evals, the iteration loop, and the tuning of the description. This skill changes that process in four places:

- **Setting the goal: override.** Ask what the skill must reach and how a reader knows that it is done. Do not ask how it does its work: that is implementation (architecture rule 1).
- **The draft: override.** The frontmatter has only the fields that the project allows. Bundled scripts are in the languages that the project allows.
- **Each draft and each revision: add.** Before its test runs, do the layer steps 1 to 6 below, so that the tests run on the text that will ship.
- **The tuned description: add.** Do layer steps 4 and 5 on the new description. Keep the phrases that a user types, as they are.

**When `skill-creator` is not available,** run this short process instead:

1. Write the goal, the promise, and the phrases that a user types to start the skill.
2. Write a draft, then do the layer steps 1 to 6.
3. Write two or three realistic prompts. Run each one with the skill. If the session can start a fresh agent, run each one without the skill too, and compare the results.
4. Revise, do the layer steps again, and run the prompts again, until each result keeps the promise.

## The layer steps

### 1. Read

Read the project's rules, the glossary, and the target in full. For a new skill, write the goal and the promise first.

Done when you can state, in one sentence each, the goal of the skill, its promise, and whether it is a composition skill.

### 2. Turn implementation into goals

Flag each step that says how instead of what: a fixed command, a named tool, a sequence of tool calls. Rewrite each one as its goal and its "done when" line. Keep the tool only as an optional way, chosen by what the session has.

Done when each step states a goal that a reader can verify, and each named tool is optional.

### 3. Remove dependencies between skills

In a skill that is not a composition skill, flag each name of another skill, and each agent or tool that it names as if it is always there. Replace each one with the capability that it gives. In a composition skill, verify that each skill it names exists, and that it says what it takes from that skill.

Done when only a composition skill names other skills, and each name has its reason.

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

- **Changes:** each one, with its location, as `old -> new` or with its reason.
- **Left on purpose:** each flag that you did not fix, with the reason, such as a line that the project requires.
- **Tests:** the prompts that you ran, and how each result kept the promise or not.
- **The skill check:** its result.
