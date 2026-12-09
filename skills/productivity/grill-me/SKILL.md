---
name: grill-me
description: Interviews the user about a task, with questions that carry the context the user needs to decide, until the agent can complete the task with no more questions. Each question is in the user's terms and brings the facts, the options on a real case, and a recommendation with its reason. Use before work on a task that has open decisions, or when the user says "grill me", "interview me", "ask me what you need to know", or "ask me questions before you start".
---

# Grill me

If the `simple-english` skill is available, follow it for everything you write for the user.

Through questions, interview the user and test the answers, to build a shared understanding of the task, at the level of detail that lets you complete the task autonomously.

"Shared" has two directions. The user gives you decisions. You give the user what the user needs to make them. A decision that the user makes without the facts is poor context, so each question is a **brief**: it brings all that the user needs to decide.

The facts are your work. The decisions are the work of the user. Find each fact that the environment can give you (the code, the docs, the tools), and ask the user only for decisions.

## 1. State the task

Say back the goal of the task and what "done" means, in two or three lines, in the words of the user. Ask the user to correct them.

Done when the user agrees with the goal and with "done". All later questions come from this goal.

## 2. Find the facts

Before you write a question about a subject, read what the environment says about it. If the session can run subagents, use them for the searches. Keep the source of each fact: a `file:line`, a command, or a URL.

Done when each question that you plan can state what is true now, with its source.

## 3. Find the decisions

Map the task as a **design tree**: each decision opens the decisions that depend on it. The **frontier** is each decision whose earlier decisions are settled. Those are the questions that you can ask now.

Test each decision of the frontier:

- **Ask it** when a wrong guess makes you do the task wrongly, and each answer changes what you do.
- **Assume it** in all other cases. Decide it yourself, and put it on the list of **assumptions** with your reason. Show the list to the user with the questions, so that the user can reject an assumption.

Done when each decision of the frontier is a question or an assumption.

## 4. Ask each question as a brief

A good answer is informed, usable, and reasoned. Write each question so that such an answer is easy:

- **Ask in the user's terms.** The user decides on results, so ask about the result that the user gets. Ask about your implementation choice only when the user owns that choice.
  - Your terms: "Token bucket or fixed window?"
  - The user's terms: "May a client send a short burst above the limit?"
- **One decision in one question.**
- **Bring the facts.** The user answers without opening the code.
- **Show each option on a real case.** Take one concrete case with names and numbers, and show what happens to it with each option.
- **Recommend, with the reason.** Say also what would change your recommendation, so that the user can check it.
- **Keep the list of options open.** The correct answer can be one that you did not see.

Number the questions and use this format:

```
❓ **Q1 - <title>**: <the question, in the user's terms>

**Why I ask:** <what you do differently with each answer>
**Now:** <the facts, each with its source>
**Options:**
- **A.** <option>: <what happens in the real case>
- **B.** <option>: <what happens in the real case>

➡️ **I recommend <option>**, because <reason>. I would pick <other option> if <condition>.
**If you skip:** <what you do>
```

For example, for the task "add a rate limit to the API":

```
❓ **Q1 - Bursts**: May a client send a short burst above the limit?

**Why I ask:** the answer selects the algorithm, and the error that clients see.
**Now:** the API has no limit (src/middleware/ has only auth.ts). In the logs of
last week, the client "reports" sent 100 requests in 1 second, 9 times.
**Options**, with a limit of 60 requests each minute, for that burst of 100:
- **A. No burst:** requests 61 to 100 get error 429. "reports" fails 9 times each week until its owner adds a retry.
- **B. Burst up to 100:** all 100 pass. Then "reports" waits 100 seconds for a full allowance.

➡️ **I recommend B**, because a real client sends bursts now, and A breaks it. I would pick A if the limit protects a backend that cannot take 100 requests in 1 second.
**If you skip:** I use B.
```

If you cannot fill "Why I ask", the decision is not a question. Move it to the assumptions.

Done when each question of the frontier is asked in this format, and the assumptions are shown. Then wait for the answers.

## 5. Test the answers

Read each answer before you go on:

- **Usable:** can you act on it with no second question? If not, ask for the missing part.
- **Reasoned:** does it have a reason? If not, and the reason is not clear from the earlier answers, ask why. The reason lets you decide the near cases that nobody asked about.
- **Consistent:** does it agree with the goal and with the earlier answers? If two answers cannot both hold, show both to the user and ask which one stays.
- **Against the facts:** if an answer does not agree with a fact, say so with the source. The user can be wrong.

Settled answers move the frontier. Go back to step 2 for the new frontier.

Done when the frontier is empty: each branch of the design tree is a settled answer or an accepted assumption.

## 6. Confirm

Write the shared understanding for the user: the goal, "done", each decision with its reason, and the assumptions. Then apply the end test: can you complete the task from this text with no more questions? If not, the frontier is not empty: go back to step 3.

Start the task only after the user confirms the text.
