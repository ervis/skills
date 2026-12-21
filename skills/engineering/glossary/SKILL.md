---
name: glossary
description: Keeps one word for one thing in a project, with a GLOSSARY.md at the project root - each term with a one-line definition, the words to avoid, and where it is used. Builds the glossary from the code, the docs, and the sessions that the user gives; adds, renames, or retires a term; and checks a text, a diff, or the current session for mixed-up words (two words for one thing, one word for two things, a new concept with no name). Writes only the terms that the user confirms. Use it when the user says "build a glossary", "make a GLOSSARY.md", "what do we call this", "name this thing", "add this term", "rename this term", "from now on we call it X", "are we using the right words", "check the wording against the glossary", "we keep switching words", or "I am mixing up the terms", and when the user or the agent uses different words for the same thing in a session.
---

# Glossary

If the `simple-english` skill is available, follow it for everything you write for the user.

Keep one word for one thing in a project. The words live in `GLOSSARY.md`, at the project root.

When a person uses a different word for the same thing, the agent cannot tell if it is a new thing. It guesses, or the person must explain the word again. The same happens to the person when the agent changes its words. A glossary stops this only if it is short enough to read, and if each word in it is a word that the user chose. So this skill prefers a few strong terms to a full list, and it writes no term that the user did not confirm.

## Input and output

- **The project.** Its root holds `GLOSSARY.md`. A location that the user gives wins.
- **The job.** Build, update, or check. See "Pick the job".
- **The sessions.** Read a transcript of a past session only when the user gives it. It can hold private text, so quote only the words that you need.
- **The output.** Build and update change `GLOSSARY.md`, after the user confirms. Check gives a report, and changes nothing.
- **Side effects.** This skill changes `GLOSSARY.md` only. It renames nothing in the code or the docs. If the user agrees, it also adds one line to the project's instructions file, as under "Keep it visible".

## Words

- A **concept** is a thing, an action, or a state that the project talks about.
- A **term** is the one word, or the short phrase, that the glossary gives to a concept.
- A **candidate** is a term that you propose, and that the user did not confirm yet.
- **Drift** is a use of words that goes against the glossary. It has three kinds:
  - **Synonym:** a different word for a concept that has a term.
  - **Other meaning:** a term, used for a different concept.
  - **Unnamed:** a concept with no term, which the text introduces, or which it calls by more than one word.

## The file

```markdown
# Glossary

The words of this project. Use each one the same way each time.

## Verbs

- **settle**: takes a closed bet, and produces a payout or a loss.
  - Avoid: resolve, pay out
  - Used in: `app/jobs/settle_bets.rb`, `docs/bets.md`

## Nouns

- **pick**: one choice of a player, for one match.
  - Avoid: bet (a different term), selection, tip
  - Used in: `app/models/pick.rb`, the README
```

- **The term.** Write it as the project writes it in a sentence. Put a state with its noun, such as "closed bet", under "Nouns".
- **The definition.** One line that says what the concept is, and what separates it from the nearest other concept. Use the other terms in it. A verb states its contract: what it takes, and what it produces. Other skills name their steps with these verbs, and they rely on that contract.
- **Avoid.** The words that people really use for this concept, or are likely to. Do not fill it from a thesaurus: each word here makes a check stricter. If a word is right for a different concept, and people do mix up the two, say so in brackets. Leave out the line if there is no such word.
- **Used in.** One to three places where a reader sees the term in use. Give a path or the name of a document, with no line numbers, because they go out of date. If the project still uses a different word there, write that word: "`docs/bets.md`, as 'tip'". If the concept is only in a session so far, write "not in the project yet".
- **Order.** Alphabetical in each section.

If the file already has a different form, keep that form. Other skills and people read it. Keep the introduction too, but correct a line that your change makes false, such as "Empty for now".

### CONTEXT.md

A project can also have a `CONTEXT.md`: its domain model, which a domain-modeling skill keeps together with the decision records. That skill works out what the concepts of the business are. This skill keeps the words the same, for each concept of the project, and finds drift.

A term has one home, because two definitions of one word drift apart. So:

- Read `CONTEXT.md` if it exists, and each one that a `CONTEXT-MAP.md` lists. Its terms count as confirmed, and so do its words to avoid. Use them in each job.
- Do not copy its terms into `GLOSSARY.md`, and do not change it. Write one line in the introduction of `GLOSSARY.md` that says where those terms are.
- If the user wants to change one of its terms, say that it lives there. That change belongs to the domain model.
- If the two files disagree, or the project uses one of its terms with a different meaning, show both meanings, and ask which one is right.
- If the map lists more than one context, a word can have a different meaning in each. That is on purpose, and it is not drift.

The same rule holds for each other file of the project that defines terms on purpose, such as a language section in the instructions file. Count those terms as confirmed, and point to them.

## Pick the job

| The user wants | Job |
|---|---|
| A glossary, or more terms from the project | Build |
| To add, name, rename, or retire a known term | Update |
| To know if a text, a diff, or the session uses the right words | Check |

If no row fits, or the request is only the name of this skill: check the current session if `GLOSSARY.md` has terms, and build if it has none. Say which job you picked.

## Build

### 1. Collect

Read `GLOSSARY.md` and `CONTEXT.md` first, if they exist. Then collect the words from each source:

- **The docs:** the README, the instructions file such as `AGENTS.md`, and the other docs. They show the words that people use.
- **The code:** the names of types, modules, functions, commands, tables, and settings, and the text that the program shows. They show the words that are hard to change.
- **The sessions** that the user gives. They show the words that are used now, and the new ones.

In a big project, start from the docs and the top-level names of the code. Then follow the words that come back in more than one place. Record what you did not read.

### 2. Find the mixed-up words

This is the most useful part of a build, because these words cause mistakes now.

- **Two words for one thing.** Look for one case that is the first and not the second, and then for the reverse. If you find neither, they name one concept. If you find one, they are two concepts, also when one word can replace the other in most sentences: each ticket on GitHub is an issue, but not each ticket is.
- **One word for two things.** Read several uses of each important word, from different places. Write the meaning of each use. If one definition does not cover them all, there are two concepts.

Verify each case in the source before you report it. Two words that look the same are often two concepts, and the glossary must then keep them apart.

### 3. Choose the candidates

Propose a candidate only if it is special to this project, and at least one of these is true:

- It is one of the mixed-up words.
- A capable new person would not know it, or would think that it means something else.
- The project cannot be explained without it.

Leave out a word that one module or one document uses alone and explains itself: the reader who needs it is already there. Leave out general words of programming, such as "cache" or "endpoint", unless the project gives them its own meaning. Propose 20 candidates at most in one round, with the mixed-up words included, and say what you left out. Fewer is better: a long list gets no real answer from the user.

For two words for one thing, recommend one. Do not pick a word that already means something else in this project. After that, prefer the word that the users of the project see, then the word in the code, then the word that is used most. For one word for two things, recommend a term for each.

### 4. Ask, then write

Show the user:

1. **The mixed-up words.** For each one: the words, the evidence with its places, the reason for your choice in one sentence, and the entry of each candidate.
2. **The other candidates.**
3. **What you read,** and what you did not read. If you found a mistake in the docs or the code on the way, add it here in one line. This skill does not fix it.

Show each candidate as the full entry that you will write, because the user confirms the definition and the words to avoid too, not only the word. Use one sequence of numbers for all the candidates, one number for each. Then one answer cannot confirm two things.

Ask the user to confirm, change, or refuse by number. Then write the confirmed terms only, and show the path and each entry that differs from what the user saw. Silence on a candidate is not a yes: list it as open.

Two answers need care:

- **The user confirms a term, and its definition uses a term that is not confirmed.** Write the meaning out in place of that term, and say so.
- **The user picks a word that already means something else in the project.** Write it, because the user decides. Tell the user first in your answer what the other meaning is, and where.

If the user is not there to answer, do not change `GLOSSARY.md`. Give the proposal as your result, and say that no term is confirmed.

Done when each candidate is confirmed, changed, refused, or listed as open, and the file holds only the confirmed ones.

## Update

First, find the concept in `GLOSSARY.md` and in `CONTEXT.md`. A "new" term is often a concept that already has one. If it has one, say so, and ask if the user wants to rename it.

- **Add.** Write the entry. Look in the project for the other words that are used for the concept, and put them under "Avoid". If the user has a concept and no word, propose two or three words, recommend one, and show its full entry.
- **Rename.** Change the term, and put the old word under "Avoid", because people will still type it. Change the old word in the other definitions too, and correct the "Used in" line. Then list the places in the code and the docs where the old word still means this concept, without histories and changelogs. If it means something else in other places, say so: a blind replace there makes the text false. Change none of them: that is a separate change, which the user decides.
- **Retire.** If the concept is gone, remove the entry. If a different term now covers the concept, move the word to the "Avoid" line of that term. Before you remove it, tell the user where the project still uses it.

What the user said is confirmed: a new word with its meaning, or a new word for a term that has an entry. Write it, and show the exact change. What you added is not confirmed, such as another word to avoid: propose it, and write it after the user agrees. If the user is not there to answer, it stays a proposal.

Done when the file has the confirmed change, no other entry uses the old word for this concept, and each proposal is listed as open.

## Check

1. **Take the terms** from `GLOSSARY.md` and `CONTEXT.md`. If there are none, say so. You can still report the words that the text itself mixes up, and offer a build.
2. **Read the text for its meaning.** A search for the words to avoid finds only the synonyms that someone already wrote down. A new synonym and an other meaning show only when you ask, for each important word: which concept is this? In a diff, check the added lines: the names, the comments, the docs, and the text that the program shows. Read the lines around them to know the meaning. In a session, check the words of the user and your own words.
3. **Remove what is not drift:**
   - A word to avoid that names a different concept here. "Bet" is wrong for a pick, and right for a bet.
   - A quote, a name from an external tool or library, and an old name in a history or a changelog.
   - A normal English use of the word.
4. **Report** each drift, the ones that can mislead a reader first:

| # | Where | Text | Kind | Use instead |
|---|---|---|---|---|
| 1 | `docs/bets.md:14` | "each tip locks at kickoff" | synonym | **pick** |
| 2 | `settle_bets.rb:8` | "settle the account" | other meaning: here, close an account | **close** (candidate) |
| 3 | the session, user | "the late window" | unnamed: the time after kickoff when a pick can still change | **grace period** (candidate) |

If the correct fix is to delete the word, write "delete". If a word to avoid covers more than one term in this place, name each of them. "Where" is the line in the new version of the file.

An established word of the project that the text uses correctly is not a row, also when it has no term. That is work for a build. If you are not sure that it is the same concept, say so in the row, and say what would decide it. A false alarm costs trust in the next report. If the same drift repeats, use one row, with the number of its uses.

After the table, say what you checked, and how many drifts of each kind you found. If you found none, say that. If the project already has the same drift outside the text, say so in one line, so that the user can decide about all of it. Offer to fix the text, and offer an update for each candidate. Do neither before the user agrees.

Done when you know the concept behind each important word of the text, and each drift is a row in the report.

## Keep it visible

A glossary that nobody sees changes nothing.

- **In the session.** From the moment when a term is confirmed, use it each time, in the chat, the code, and the docs. This is also true when the word came from you. When the user types a different word for it, answer with the term, and do not stop the work to correct the user.
- **In the next sessions.** After a build or an update, look if the project's instructions file, such as `AGENTS.md`, names `GLOSSARY.md`. If not, offer to add one line: "Use the words in `GLOSSARY.md`, each one the same way each time." Add it only if the user agrees.

## At the end

After a build or an update, tell the user what changed in `GLOSSARY.md`, and what is still open: the candidates with no answer, and the places that still use an old word. After a check, the report is the answer.
