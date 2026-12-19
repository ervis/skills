---
name: apply-glossary
description: Applies a project's glossary to an existing skill or document. Replaces a word with the glossary's preferred term only where the word causes real ambiguity with a glossary concept, never for its own sake, and lists the recurring terms that the glossary lacks. Use it when the user says "apply the glossary", "use the glossary terms in X", "fix the terminology", "make this consistent with the glossary", or after the glossary changes.
---

# Apply Glossary

If the `simple-english` skill is available, follow it for everything you write for the user.

Read a skill or a document, and apply the project's glossary where its author missed it. A glossary gives a preferred term for each concept, and often the words that it prefers the term over. It is a guide, not a ban: other words are fine where they cause no ambiguity. So change a word only where a reader could take it for a different concept, or where the target uses two words for one concept. Each change is a judgment of meaning, never a find-and-replace, and never a change of wording for its own sake.

## Input and output

- **The glossary.** The path that the user gives, or the glossary file of the project, if it has one. If there is none, ask for it, and stop.
- **The target.** A skill (its folder: the skill file and each text file that it loads) or a document. If it is not clear, ask.
- **The output.** The target, changed in place, and a report to the user, as under "At the end".
- **Side effects.** This skill changes only the target. It never changes the glossary.

## Steps

### 1. Read

Read the glossary in full, then the target in full. For each entry, keep its term, its meaning, and the words that it prefers the term over.

Done when you can say, for each of those words, which concept it competes with.

### 2. Replace by meaning

Search the target for each word that the glossary prefers a term over, in all its forms: plural, past tense, "-ing", and a different case. For each hit, read its sentence, and ask: does the word carry the glossary concept here, and does it cause real ambiguity? It does when a reader could take it for a different concept, or when the target uses two words for this one concept.

- **Yes:** replace it with the preferred term. Fix the grammar of the sentence, and keep its meaning.
- **No:** leave it. It is an ordinary sense of the word, such as "find out", a different concept, or a clear word that only differs from the glossary.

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
