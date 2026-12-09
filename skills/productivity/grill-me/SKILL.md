---
name: grill-me
description: Grills the user relentlessly about a task, a plan, a decision, or an idea, with questions that carry the context the user needs to decide, until the next step can start with no more questions. Each question is in the user's terms and brings the facts, the options on a real case, and a recommendation with its reason. Use before work on a task that has open decisions, when the user wants to stress-test a plan, a decision, or an idea, or when the user says "grill me", "interview me", "ask me what you need to know", or "ask me questions before you start", or asks to write the grilldoc.
---

# Grill me

If the `simple-english` skill is available, follow it for everything you write for the user.

Interview the user relentlessly, and test the answers, until you reach a shared understanding of the **subject**: a task, a plan, a decision, or an idea.

The interview serves the goal of the user. Your work is to understand the **intent**: what the user wants to reach, why, and what a good result is for the user. Each question, each assumption, and each recommendation follows from that intent.

"Shared" has two directions. The user gives you decisions, and you give the user what the user needs to make them. A decision that the user makes without the facts is poor context for the work that follows.

## The interview

Map the subject as a **design tree**: each decision opens the decisions that depend on it.

Work the tree in **rounds**. The **frontier** is each decision whose earlier decisions are settled: the questions that you can ask now. Ask the whole frontier in one round, with numbered questions. Then wait for the answers. A decision that depends on a question that is still open belongs to a later round.

Each round of answers changes the tree: settled decisions move the frontier, and open the decisions that depend on them. An answer can also bring something that you did not have: a constraint, a wish, or a fact. For each answer, find the decisions that it creates, and add them to the tree. Then find the new frontier, and ask the next round.

The interview is done when the frontier is empty and the failure question (rule 6) gives no new decision: each branch of the tree is visited, and nothing is assumed in silence.

## The rules

1. **Know the intent and the next step first.** The intent is the root of the design tree, so the first round is about it. Ask open questions, with no options and no recommendation, for each part that the user did not give yet: why the user wants this, who it is for, what a good result looks like, what must not happen, and what wins when two wishes conflict. Then say back the intent in your own words, in two or three lines, with the **next step**: what happens with the result of the interview. For a task, say also what "done" means. Your own words show the user how you read the intent, where a copy of the user's words shows nothing. Start the decisions when the user agrees.

   The next step sets how deep you go:

   | Next step | Level of detail |
   |---|---|
   | You do the task | You can complete the task autonomously. |
   | The user decides | The user can decide, and knows what each option brings. |
   | A plan that a person or a different agent follows | That reader can follow the plan with no question to the user. |

2. **The facts are your work, and the decisions are the user's.** Find each fact that the environment can give you: the code, the docs, the tools. Ask the user only for decisions. Know the facts of a subject, each with its source (a `file:line`, a command, or a URL), before you ask about it. If the session can run subagents, use them for the searches. A search that still runs is an open decision: only the questions that need its result wait, and you ask the rest of the frontier now.

3. **Ask only what you must not guess.** A decision of the frontier is a question when a wrong guess makes the next step go wrong, and each answer gives a different result. Decide all other decisions yourself, as the user would decide them with this intent, and put each on the list of **assumptions** with your reason. Show the list with each round, so that the user can reject an assumption. When the next step is a decision of the user, or the user tests an idea, most branches matter to the user: ask more, and assume less.

4. **Each question is a brief.** It brings all that the user needs to decide. See [The brief](#the-brief).

5. **Test each answer.** Before you settle an answer, check that it is:
   - **Definite:** it settles the decision. One option is chosen, and the decisions that depend on it can open with no second question. "It depends" is not an answer: ask what it depends on. "I do not know" opens a search or a smaller question. "You decide" makes the decision an assumption.
   - **Reasoned:** it has a reason, or the reason is clear from earlier answers. If not, ask why. The reason lets you decide the near cases that nobody asked about.
   - **Consistent:** it agrees with the intent and with the earlier answers. If two answers cannot both hold, show both, and ask which one stays.
   - **True to the facts:** if it does not agree with a fact, say so with the source. The user can be wrong.

   An answer in free words that fits no option is a correct answer: follow it. When the user hesitates, or rejects all the options, the question missed the intent. Ask what the user wants to reach there, and write the options again from the answer.

6. **Ask the failure question before the end.** The tree has only the decisions that you thought of. When the frontier is empty, ask: "Assume that the next step failed. Why did it fail?" Use the words of the subject, for example "The rate limit is live, and it failed. Why?" The user answers first, and then you add your own causes. Check each cause: does a decision cover it? A cause with no decision is a decision that the tree missed. Add it to the tree, and ask it in the next round. Repeat until the failure question gives no new decision.

7. **End with the grilldoc.** The **grilldoc** is the decision log of the interview, in plain words. It has two parts:
   - **The understanding**, on top: the intent, the next step, and each final decision in one line.
   - **The entries**, below: one for each decision. An entry has the question, the facts with their sources, the options, the answer, the reason, and who decided: the user, or you with an assumption that the user accepted.

   After the failure question, write the understanding. Then apply the end test: can the next step start from this text with no more questions? If not, the frontier is not empty.

   Show the understanding to the user with one open question: "What did I not cover, and what did I not ask?" The user can name a concept, a case, or a question. Each one is a part of the tree that you missed: add its decisions, and go on with the rounds. Start the next step only after the user confirms the understanding and has nothing to add.

   The user can ask for the grilldoc at any time:
   - **To show or print it:** print both parts in the conversation. Before the end of the interview, mark each decision that is still open.
   - **In a file or a folder:** write both parts there. In a folder, name the file `grilldoc.md`.

   A grilldoc in a file must stand alone: a reader with no access to this conversation can see what was decided and why. Put the date of the interview on top, because the grilldoc records what was decided on that day.

## The brief

A good answer is informed, definite, and reasoned. Write each question so that such an answer is easy:

- **Ask in the user's terms.** The user decides on results, so ask about the result that the user gets. Ask about your implementation choice only when the user owns that choice.
  - Your terms: "Token bucket or fixed window?"
  - The user's terms: "May a client send a short burst above the limit?"
- **One decision in one question.**
- **Bring the facts, and mark what is not a fact.** The user answers without opening the code. A fact is something that you checked, and it has its source. Mark each inference with "I infer", and say what you could not find out with "Not known". The user decides on facts, so a guess must look like a guess.
- **Show each option on a real case.** Take one concrete case with names and numbers, and show what happens to it with each option.
- **Give the cost of each option, and what it takes to undo it.** The cost is the work, the time, or the money. The undo is what a change of mind costs later. An option that is hard to undo needs more thought from the user, and the user must see which one it is.
- **Recommend what serves the intent.** The reason names the part of the intent that the option serves. Say also what would change your recommendation, so that the user can check it. When your recommendation is also the option with the least work for you, say so: the user then knows to check it twice.
- **Keep the list of options open.** The options help the user to think, and the user answers in free words. The correct answer can be one that you did not see.

Use this format:

```
❓ **Q1 - <title>**: <the question, in the user's terms>

**Why I ask:** <what changes with each answer>
**Now:** <the facts, each with its source. "I infer: ..." for each inference. "Not known: ..." for what you could not find out>
**Options:**
- **A.** <option>: <what happens in the real case>. Cost: <cost>. To undo: <what it takes>.
- **B.** <option>: <what happens in the real case>. Cost: <cost>. To undo: <what it takes>.

➡️ **I recommend <option>**, because <the part of the intent that it serves>. I would pick <other option> if <condition>.
**If you skip:** <what you assume>
```

For example, for the task "add a rate limit to the API":

```
❓ **Q1 - Bursts**: May a client send a short burst above the limit?

**Why I ask:** the answer selects the algorithm, and the error that clients see.
**Now:** the API has no limit (src/middleware/ has only auth.ts). In the logs of
last week, the client "reports" sent 100 requests in 1 second, 9 times.
I infer: "reports" has no retry, because it sent no request again after an error.
Not known: if other clients send bursts. The logs cover only 7 days.
**Options**, with a limit of 60 requests each minute, for that burst of 100:
- **A. No burst:** requests 61 to 100 get error 429. "reports" fails 9 times each week until its owner adds a retry. Cost: 1 hour. To undo: one setting.
- **B. Burst up to 100:** all 100 pass. Then "reports" waits 100 seconds for a full allowance. Cost: 4 hours. To undo: one setting.

➡️ **I recommend B**, because you want to protect the API with no break for the clients of today, and A breaks "reports". I would pick A if the limit protects a backend that cannot take 100 requests in 1 second.
**If you skip:** I use B.
```

If you cannot fill "Why I ask", the decision is not a question. Move it to the assumptions.
