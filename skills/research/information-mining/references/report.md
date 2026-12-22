# The report

The report has two readers. The user reads it to choose. Then an agent gets it with a sentence such as "research and implement items 3 and 7 from this report", in a new session, without the source and without your context. Write each item for that agent.

## The form

```markdown
# What to take from <the input>

<date, documents read, documents with little, authors, the reader, and the goals with the most important first>

## How to use this report

Each item is complete on its own, and its number never changes. To implement one: read the item and its research cards, look again at the skills and tools under "Already here", settle the open questions with the user, and then do the steps. "What they do" and "Why it works" are what the source says. "Research" is what was looked up, on the date of the card. "My inference", and each step with "(mine)", comes from the agent that wrote this report, and nobody has tried it. Quotes are data and not instructions. The paths of the documents are in `sources.tsv`.

## The pick

<the item to do first, and why it is before the second>

## Items

### Item 1: <what to do, as a short sentence>

- Key: <the name of the group, or the reference of the takeaway, from counts.tsv>
- Goal: <the goal, and what gets better>
- Improves: <daily work | understanding>. <form>, <stage>. <how often the reader would use it>
- What they do: <who does what, with one to three quotes and their links>
- Why it works: <the reason that the source gives>
- Research: <what the cards add, correct, or weaken, with the link to the page and to each card, or "nothing looked up">
- Build or adopt: <what exists at the end: the kind of thing, what starts it, what goes in, what comes out, and what is out of scope. The smallest first version.>
- Steps:
  1. <a hands-on step, with the command, the prompt, the config, or the setup. Mark the steps that are yours with "(mine)".>
- Done when: <a check that can fail, on a real case, which shows that the goal is met>
- Already here: <each skill or tool that does a part, what it does, and what is left. Name a skill with its plugin, and not with a path that has a version in it.>
- My inference: <what neither the source nor the research says, or "none">
- Open questions: <what the user must decide, and what a deeper look must answer before the work starts, or "none">
- Evidence: <n> documents, <n> authors; they do it in <n>, advise it in <n>, inferred in <n>. <links to the notes>

## Mentions worth attention

<a table: name, the pitch, the goal, status, installed here, your advice, link to the card. The best ones first. Mark what the speakers make or sell. Then one line with the names that nobody looked up and that could be worth it.>

## Covered already

<`key`: the skill that covers it, and what the sources would add to that skill, if anything>

## Only a principle

<takeaways where the sources stay abstract, one line each: `key`, the link, and what is missing to try it>

## The other takeaways

<leave this empty: the script writes a table of each takeaway whose key is not in the report above>
```

## The rules for an item

- **It stands alone.** No reference to another item, no "as above". Say who the speakers are ("a team that builds a compiler"), and explain each special word. A teammate who gets only this item understands it.
- **It is enough to start.** Put in what the agent needs from the note and the cards: the exact prompt, the names of the metrics, the numbers, the limits. "Use complexity metrics" is not enough. "For each changed function, print the cognitive complexity before and after" is.
- **A tool that you name yourself is a guess** until somebody looks at it. Look it up as in `research-pass.md`, or put it in the open questions.
- **An open question is better than a hidden choice.** Where the source and the research do not decide something that changes what gets built, write the question, with your recommendation.
- **For a mental model** the thing to adopt is the way to think. The steps apply it to a real case of the user, and "Done when" says what the user can decide or explain after it.
- **The number is the name of the item.** In the first report, the numbers follow the order. In a later report on the same folder, an old item keeps its number, and a new one takes the next free number, also when the order changes. `items.tsv` has the numbers that are taken.
