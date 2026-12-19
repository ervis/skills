---
name: apply-glossary
description: Applies a project's glossary to an existing skill or document. Replaces each word that the glossary says not to use with its chosen term, but only where the word carries that meaning, and lists the recurring terms that the glossary lacks. Use it when the user says "apply the glossary", "use the glossary terms in X", "fix the terminology", "make this consistent with the glossary", or after the glossary changes.
---

# Apply Glossary

If the `simple-english` skill is available, follow it for everything you write for the user.

Read a skill or a document, and apply the project's glossary where its author missed it. A glossary gives one term for each concept, and lists the words not to use for that concept. The same word can also have an ordinary sense that the glossary does not touch. So each replacement is a judgment of meaning, never a find-and-replace.

## Input

- **The glossary.** `GLOSSARY.md` at the root of the project, or the path that the user gives. If there is none, ask for it, and stop.
- **The target.** A skill (its folder: the skill file and each text file that it loads) or a document. If it is not clear, ask.

## Steps

### 1. Read

Read the glossary in full, then the target in full. For each entry, keep its term, its meaning, and its "do not use" words.

Done when you can say, for each "do not use" word, which concept it must not carry.

### 2. Replace by meaning

Search the target for each "do not use" word, in all its forms: plural, past tense, "-ing", and a different case. For each hit, read its sentence, and ask: does the word carry the concept of the glossary entry here?

- **Yes:** replace it with the chosen term. Fix the grammar of the sentence, and keep its meaning.
- **No:** leave it. It is an ordinary sense of the word, such as "find out", or a different concept.

Leave these alone in every case: quotes of what people say or type, code and commands, names of files, tools, and skills, and the frontmatter `name`. When you cannot decide, leave the word, and record it as a question.

Keep everything else of the target as it is: its meaning, its structure, and its style.

Done when each hit is replaced, left with a reason, or recorded as a question.

### 3. Collect candidates

Record each term that recurs in the target and that the glossary lacks, and each pair of words that the target uses for one concept. Give each one its locations and a meaning in one line. Do not edit the glossary: its owner decides.

Done when each recurring concept of the target is in the glossary or in the list of candidates.

## At the end

Tell the user:

- **Changes:** each one as `old -> new`, with its location.
- **Left on purpose:** each hit that a reader may expect to change, with the reason.
- **Questions:** each hit that you could not decide.
- **Candidates:** each term for the glossary, with its locations and its meaning.
