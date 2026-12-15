---
name: to-use-cases
description: Finds the use cases of a goal or a ticket and writes them to use-cases.md, in the language of the domain - who uses the system, and what each one is promised in each situation. Use it when the user says "to use cases", "find the use cases", "write the use cases", or "who uses this and how", and before test cases or acceptance criteria are written for a ticket.
---

# To Use Cases

If the `simple-english` skill is available, follow it for everything you write for the user.

Find the use cases of a goal or a ticket, and write them to `use-cases.md`.

A ticket usually says what changes. It does not say all that the system promises. A reader of the ticket finds the main use easily. What the reader forgets is almost always the same: the actor that nobody named, the other states of a thing, the refusals, and the uses outside the ticket that the change touches. This skill exists so that these are not forgotten.

This skill has one job. It writes no tests, no design, and no code. It does not decide what to build. When the input does not say what must happen, write a question. Do not guess the answer.

How you find things is your decision. This skill gives you the form of the result and a checklist of what you must not forget.

## Input

- **The goal.** A ticket, a goal in the conversation, or files that the user names. Read what you are given. If there is no goal at all, ask for it.
- **The system, if it exists.** The code, the data, and a running system help you to check what you write. Use what this session can reach.
- **The location of the file.** The user can give it. If not, write `use-cases.md` next to the input file. If there is no input file, ask where to write it.

## A use case

A use case is one thing that an actor wants from the system, in one situation. It is a promise: in this situation, the system does this.

Write each use case with five labels, in the sequence of time:

```markdown
### Cancel an order

**UC-3.1: A customer cancels a paid order**
- **Who:** a customer
- **Given:** the customer made the order. The order is paid, and not shipped.
- **When:** the customer cancels it
- **Then:** the order is cancelled. The customer gets the full amount back, and an email.
- **Stays the same:** the other orders of the customer
- **Example:** Ana cancels her order O1 of 40 EUR. O1 shows as cancelled, and Ana gets 40 EUR back.

**UC-3.2: A customer cannot cancel a shipped order**
- **Who:** a customer
- **Given:** the customer made the order. The order is paid, and shipped.
- **When:** the customer cancels it
- **Then:** the customer gets the error "already shipped"
- **Stays the same:** the order stays shipped, and no money moves

**UC-3.3: A customer cannot cancel the order of a different customer**
- **Who:** a customer
- **Given:** a different customer made the order. The order is paid, and not shipped.
- **When:** the customer cancels it
- **Then:** the cancel is refused
- **Stays the same:** the order stays paid

**UC-3.4: A customer cancels, and the payment service does not answer**
- **Who:** a customer
- **Given:** the customer made the order. The order is paid, and not shipped. The payment service does not answer.
- **When:** the customer cancels it
- **Then:** (open, Q2)
```

Why each label is there:

| Label | What it holds | Why |
|---|---|---|
| **Who** | The kind of actor, and no more | A use with no actor is an inner part of the system. Nobody was promised anything. |
| **Given** | The full state before the action (the precondition) | The reader must build this state to test the use. |
| **When** | What the actor does | It is the one action of the use case. |
| **Then** | What is true after the action, and what the actor gets | It is the promise. The actor must be able to see it. |
| **Stays the same** | What the action must not change | Code that does the correct thing and also changes a different thing has a bug. So has code that gives an error and does the action anyway. |

The rules of the form:

- **One situation, one use case.** If "Who" or "Given" is different, it is a new use case. Do not put a list of other cases under a use case. The reader reads in the sequence of time, and a condition after the result breaks that sequence.
- **One thing is different.** The use cases of one action start from the usual one, and each of the others changes one thing in "Given". UC-3.1 and UC-3.3 differ in one sentence, so the reader sees at once what makes the difference. Combine two changes only when the combination has its own result.
- **"Given" says why the actor can do the action, or why not.** It is easy to assume in silence that the actor is able and allowed. "The customer who made the order" hides a condition in the name of the actor. Write "a customer" in "Who", and "the customer made the order" in "Given". The answer of a system that our system calls is part of "Given" too.
- **Group the use cases by action.** Give each one an ID with the number of the action first, such as UC-3.2. A later step can then point to it.
- **The title is the promise in one sentence.** A reader of only the titles sees what the system does and what it refuses.
- **Add an example where it helps.** The labels are general. An example has exact names and values that a person can run by hand.
- **Leave out a label that has nothing true to say.** "Stays the same: nothing" on each use case is noise.
- For an action that only reads, "Then" is what the actor gets back.

### The language of the domain

Write each use case in the natural language of the domain. Use no route, no name of a page, no name of a class, and no name of a table.

The reader is a person or an agent who knows the system. That reader works out how to test the use case, in the way that fits the system:

| The system | By hand | Automated |
|---|---|---|
| A web application | A manual test | A browser test |
| An API | A request with an API tool | An integration test |
| A class or a module | A script in a console | A test of its public methods |

The use case is the same in each row. It stays true when a route or a page changes.

- Write "the customer cancels the order". Do not write "clicks the Cancel button" or "sends `POST /orders/7/cancel`".
- Write "the order shows as cancelled". Do not write "the response is 200" or "the row has the status cancelled".
- Do not explain how to log in or where a page is. The reader knows the system.

Natural language is vague, and a word can hide a condition. "A customer" is not any person: it is a person who is valid to make an order. Define each such word one time, in the list of words of the file: "A customer: a person with an active account, who is logged in." A use case can then use the word, and it is exact.

The test of a use case: two persons who know the system run it by hand in the same way, and they agree if it passed.

## The checklist

Go through each line before you write the file. Each line names something that a capable reader forgets. Come back to the first lines at the end, because the later lines find new actors and new states.

**The system and what is around it**

1. **The system, and where its border is.** The border comes first, because it decides who is an actor. If the system is the order API, the frontend is an actor. If the system is the full shop, the frontend is an inner part.
2. **Each actor.** An actor is a user, a client, or another system. A user is a person, by role. A client is code that calls the system. Another system includes a job that runs by the clock. Look also for the actors that the ticket does not name: an admin, a user who is not logged in, the system that reads the result.
3. **Each system that our system calls, and each of its answers that matters.** Include "no answer" and "the same answer two times". One system can be on the two sides: a payment service is called by our system, and it is an actor when it calls back.

**For each use**

4. **The five labels,** with one use case for each situation.
5. **The other states.** If an order can be placed, paid, shipped, or delivered, what happens to the action in each state?
6. **What goes wrong.** Bad input, a limit, a refusal. For a limit, give the number and say what happens above it.
7. **Who may not do it,** and what that actor gets.

**Across the uses**

8. **The uses outside the ticket that the change touches.** Probe the code and the data for them. A ticket says "Support does not see the card number". The export of orders promises "an export has all the fields of the order". The two conflict when a Support user makes an export, and the ticket does not say so.
9. **What is always or never true** (the invariants). "A delivered order never changes." List each action that can break it.
10. **The words.** The words that have more than one meaning, and the words that hide a condition. For each noun in "Who" and "Given", ask: what must be true for it to count as this? And what happens when that is not true? The second question often finds a use case.
11. **What is out of scope.**

**Honesty**

12. **Each hole is an open question.** Do not fill a hole with a guess.
13. **Each statement that is assumed or open has a mark.** See the next section.

## Assumptions and facts

Each statement that you write starts as an assumption. It is a fact only after you checked it. Trust what you find, and verify it.

A new fact often brings a new assumption. You find that an order has a state "refund is waiting". You now assume that a customer can cancel an order in that state. Nobody said that. It feels like a fact because it came from a fact, and that is the danger. Keep a list of your assumptions while you work.

Sort each one by its kind:

- **What is true** is a fact. Check it yourself, with a probe.
- **What must be true** is a decision. It goes to the user as an open question.

A probe is a look at the real system to see what is true, with no expected result decided before. A probe can search the code, query the data, or do one small action on the running system. How you probe is your decision. There is one limit: a probe must not change data in a production or staging environment.

A probe gives a fact about today. It never gives a promise. If you write the result of a probe as the "Then" of a use case, you record what the code does today, correct or not. So put the fact into the question: "Today, a cancel of an order that is not paid cancels it, and no money moves. Is that what must happen?" The user decides.

Before you write the file, each assumption has one of these ends:

- You checked it. It is a fact, and it has no mark.
- It is a decision. It is an open question, and the line has the mark `(open, Q2)`.
- You could not check it. The line has the mark `(assumed)`, and the list of assumptions says why.

A line with no mark is from the input, or you checked it. Mark only the exceptions. A mark on each line is noise, and the reader stops seeing it.

## The file

Write `use-cases.md` so that it stands alone. A reader with no access to this conversation must be able to use it.

````markdown
# Use cases: <the goal, in a few words>

## The system
<What the system is, and where its border is.>

**Actors**
- <actor>: <a user, a client, or another system. What it wants from the system.>

**Systems that it calls**
- <system>: <what our system asks it, and the answers that matter.>

## Words
- **<word>:** <its one meaning here, with the conditions that it hides.>

## Use cases

| ID | Use case | Open |
|---|---|---|
| UC-1.1 | <title> | <Q2, or nothing> |

### <Action 1>

**UC-1.1: <the promise in one sentence>**
- **Who:** ...
- **Given:** ...
- **When:** ...
- **Then:** ...
- **Stays the same:** ...
- **Example:** ...

## Always and never
- <what is always or never true>. Actions that can break it: <actions>.

## Out of scope
- <what this goal does not include>

## Open questions
- **Q1:** <the question, with the fact that you found>. Use cases: <IDs>.

## Assumptions
- <the assumption>. Not checked because <reason>. Use cases: <IDs>.

## Findings
- <a fact that goes against a promise of the input, with how you found it. You do not decide which one is wrong.>
````

Leave out a section that is empty, apart from "Open questions" and "Assumptions". For those two, write "None", so that the reader knows that you looked.

## Interview the user

The open questions are decisions, and only the user can make them. Interview the user about them. Do not leave them for a later step, because a later step builds on the use cases.

In the interview:

- Ask one decision in one question, in the words of the domain.
- Bring the fact that you found, so that the user does not need to open the code: "Today, a cancel of an order that is not paid cancels it, and no money moves."
- Show what each answer means for a real case, and say which answer you recommend, with the reason.

After each answer, update the use cases that the question names. An answer often opens new use cases, and new questions. Go through the checklist again for them.

If the user is not there to answer, or stops the interview, write the file with the questions that are left. Mark each use case that depends on one.

## At the end

Tell the user where the file is, how many use cases it has, and each question that is still open.

Done when each line of the checklist has its result in the file, and each statement is a fact, an open question, or a marked assumption.
