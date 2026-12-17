---
name: investigate
description: Turns a goal, a task, or a ticket into the facts that are needed to decide what to build, and writes them to research.md. It breaks the goal into aspects such as actors, actions, concepts, data, and their links, asks questions in rounds, gives the questions to a researcher, and stops when the only gaps left are choices for a person. It finds the blast radius of the change - each place that the change reaches, also the places that the goal does not name. Use it when the user gives a goal, a goal.md, a prompt, or a vague ticket and says "investigate", "research this ticket", "find the facts", "what does this touch", "what is the blast radius", "what else does this change affect", "do we understand this", or "fill the gaps", and before an interview, use cases, or a design for that goal.
---

# Investigate

If the `simple-english` skill is available, follow it for everything you write for the user.

Turn a goal into the facts that are needed to decide what to build, and write them to `research.md`.

A goal or a ticket usually names one place: the place that its author thought of. It does not say how the system works today, some of its claims are wrong, and it does not name the other places that the change reaches. If those facts are not found first, the person who decides becomes the one who must know them, and the developer finds the other places late, in the code. This skill finds the facts first, so that after it the only open questions are choices.

It finds what **is**. It does not decide what **should be**. A choice goes to a list of open questions for a person.

## The loop

1. **Read the goal.** Find its intent first, because the intent decides where to focus (see [The intent, not the words](#the-intent-not-the-words)). Write down what you understand, and break it into aspects (see the checklist).
2. **Find the gaps.** Do you know each fact that the goal needs?
3. **No gap of fact is left:** write `research.md`.
4. **Gaps:** write a round of questions. Give the questions about facts to the researcher. Put the choices on the open list.
5. **Add the answers** to what you understand. An answer can bring a new actor, a new concept, or a new place. Each one can have its own gaps. Go back to 2.

**Keep a picture, not a pile.** Facts alone are pieces. Put them together in a short picture of how it works today: the flow, in the order that things happen, and where the pieces meet. "A timer wakes the worker. The worker takes a screenshot of the dashboard and gives it to one email builder. Reports and alerts share that builder." Update the picture in each round. A new fact either fits it or breaks it, and a fact that breaks it shows a gap. The picture is also what shows the consequences: "so a change to the builder reaches alerts". The dry run walks through this picture, and a pile of facts cannot be walked through.

**Where to focus.** Apply the checklist to what the goal changes, and then to each new place that the radius adds. Nothing else. For a custom email template on scheduled reports, that is first the schedule, the email, and the template. The alerts come in only when an answer shows that they share the email. Dashboards in general never come in. The checklist is there so that you do not forget a side of what matters, not to make you study the whole system.

After each round, append it to `research-draft.md`: the questions, the answers with their sources, and what each answer added. Do not rewrite earlier rounds: when a later answer corrects an earlier one, say so in the new round. The draft is the memory between the rounds, and the record of how the facts were found. At the end, write `research.md` from the draft: only what is true now, sorted by the aspects. Keep the draft next to it.

## Two roles

**Asking the questions.** You do this by default.

**Answering them: the researcher.** By default, give each round to an agent that gets only the questions and their context, if this session can start one. An answer from a reader who does not know the goal is more neutral: it does not look for facts that fit the goal. If no such agent is available, answer them yourself, and look as hard for the facts that go against the goal.

The user can name a skill for either role when calling this skill, for example "investigate this ticket, and use skill X for the research". Then use it for that role. Whatever does a role must keep its contract:

| Role | Takes | Gives |
|---|---|---|
| Asking | The goal, and what is known so far | Questions, each marked "fact" or "choice", each with its context and its reason |
| Researcher | Only the fact questions, with their context | Each answer with its source and its connections, or "not found", and "also found" for related facts |

Each question has two "whys", and they go to different places:

- **The context** says which relation or part of the system the question traces: "We are tracing what depends on the code that builds the report email." It goes to the researcher, so that the answer shows the connections, and not only a bare fact.
- **The reason** says which decision or risk of the goal needs the answer: "It decides if alerts get the template too." It stays in `research-draft.md`. It shows what we want to build, and a researcher who knows that starts to look for the facts that fit it.

**A good question** asks one thing, asks about what is and not what should be, and does not assume its answer. "How does the system build the report email?" is good. "Where is the Jinja template of the email?" assumes that there is one. Prefer an open word to a yes or no: "Does the alert use the same email?" checks one place that you thought of, and "What else uses the same email?" also finds the places that you did not.

## The checklist

How you find the facts is your decision. The checklist names what a capable investigator forgets. The words in brackets are the questions that each aspect most needs.

**A. The aspects**

- **The goal** (*why, how, for whom*): the intent behind it, what is asked, and each claim that it makes about the system today. See [The intent, not the words](#the-intent-not-the-words).
- **Done and out of scope** (*how would we know*): what would show that the goal is met, and what is not part of it. Most of this is a choice for a person, so it usually goes on the open list. The facts here are what can be seen: how a user or a test could tell that it works.
- **Systems** (*where*): the system that the goal is about, and where its border is. Then each system around it: the systems that it calls, the systems that call it, and the services that it runs on, such as a background worker, a mail server, or a chat service. The border comes first, because it decides what is an actor and what is an inner part. One system can be on the two sides: a payment service is called by our system, and it is an actor when it calls back.
- **Actors** (*who*): people by role, other systems, and jobs that run on a timer. Also those that the goal does not name, such as an admin, a recipient outside the company, or a user who is not logged in.
- **Actions** (*before, after*): what each actor can do. For each action that matters, its preconditions (what must be true before it can run), its postconditions (what is true after it, and what the actor gets back), and what it must not change. A refused action has a postcondition too: nothing changed.
- **Entry points** (*which other way*): each way an actor reaches an action: a page, an API, an import or an export, a command line, a job. A rule that only one way checks can be skipped through another way.
- **Concepts** (*what is it called*): the things that the actions touch, their names in the system, and each word with more than one meaning.
- **Data** (*who else*): how the system keeps each concept: where, in what form, and what exists today. Also who else reads or writes it there, and where its copies are, such as logs, caches, and exports. Two places that share no code can share a column, so the hidden links are often here. What is not stored matters too: an email that is built at each send has no old copies to change.
- **Rights** (*who may not*): who may do each action, and what the others get.
- **States** (*when*): the states of each concept, and what moves it from one to the next.
- **Rules and invariants** (*always, never*): what must be true before and after each action, each limit with its number, and which actions could break each invariant.
- **Settings:** config values and feature flags that change what the code does. They are often not in the code path that you read.
- **Qualities:** security, privacy, speed, translation, and accessibility. A goal almost never names them, and they are expensive to add later.
- **Links** (*what else*): what else uses each concept. Look past the calls in the code: the same data read by other code, the same action by other actors, jobs, cascades, other channels, other services, and files that the history shows change together.
- **Precedent** (*where else*): where the system already does something of the same shape. Its solution and its protections apply here too.

**Six sides of each aspect.** You understand an aspect when you know:

- **What** it is.
- **When** it applies, starts, or changes.
- **Why** it is so.
- **How** it works.
- **How much:** its sizes, its limits, and how many exist.
- **What if** something goes wrong with it.

For the schedule: what it is (a timer that sends a dashboard), when it runs (on its cron time), why it exists (owners want the dashboard each Monday), how it sends (through the email code that alerts share), how many exist (40 or 40,000 changes how careful the change must be), and what if the send fails (the run is marked failed, and the owners get an email). The last two sides are where most bugs are, and a goal almost never names them.

**B. The gaps, each round**

A gap is a fact that the build or a decision depends on, and that you cannot state with a source. "I know it" is not a source. If a different answer would not change what is built or decided, it is not a gap.

- **Each aspect and each side** that matters: does it have an answer with a source?
- **Each crossing:** each actor with each action (may it?), each action with each state (what happens?), each concept with each link (what else does the change reach?). The gaps are more often in a crossing than in one aspect.
- **Each statement that you believe:** does it have a source? Claims from the goal and facts from memory are the most often wrong.
- **Each word:** does it have one meaning?
- **Each conflict:** do two statements disagree?
- **A dry run:** walk through the build in your head, step by step. Each place where you must guess is a gap. Do not keep this as a plan. It is a test of what you know.
- **The failure question:** "It was built, and it failed. Why?" Each cause with no answer is a gap.

Sort each gap. A gap about what **is** goes to the researcher. A gap about what **should be** goes on the open list. A fact that only a person knows, such as why the goal exists, goes on the open list too, with the person who can know it.

**C. Where to stop**

- **Follow only what carries the change.** A new place enters the loop only when the change can reach it. If the change is "Support must not see the card number", follow each link that brings a card number to a person, and not the link from an order to its customer. Without this rule, the loop grows to the whole system.
- **Stop** when the last round brought no new actor, concept, or place, and each gap that is left is a choice or a fact that only a person knows.

**Tell the user early** when the size looks wrong. When the radius grows past about 10 places, the goal may be too big for one piece of work: say so, and offer to split it. When the goal is about something that does not exist yet, there are few facts to find: say so, and stop early. Do not fill the file with facts that you could not find.

## The intent, not the words

The words of a goal are one person's attempt to say what they want, often in a hurry and often as a solution. The intent is what they want to reach. Investigate the intent, and treat the words as evidence of it.

The intent decides the scope. "Support must not see card numbers on the order page" names one page. If the intent is to meet a rule on card data, each place that shows a card number to Support is in scope, and the words do not say so. If the intent is a cleaner page, only that page is.

- Find what shows the intent: the linked issues, the discussion, the history of the code, the product that it serves, and who asked. Each is a source.
- Read each word of the goal against what it means in this system. "Export" in the goal can be a scheduled report in the code.
- A goal that names a solution, such as "add a template field", hides the need. Ask what the need is.
- An unknown intent is not a gap for the end. It decides where to focus, so it blocks the start. When no source shows it and the user is in the session, ask the user one short question before the first round. When the user is not there, go on with the intent that you infer, mark it as inferred, put it on the open list for the person who can know it, and mark each place in the radius that depends on it.

## The blast radius

The radius is not a separate step: it is each place that the loop reached through a link that carries the change. Start it from the concepts that the goal changes, not from the code that the goal names, because two places can share a concept and share no code.

## Probes

A probe is a look at the real system: a search of the code, a query of the data, or a small action. It gives a fact about today, and never a promise: what the system does today may be a bug. A probe must not change data in a production or staging environment.

## The file

Write `research.md` where the user says, or next to the input file. If there is no input file, ask where. It must stand alone: a reader with no access to this conversation can use it. A shape that works:

````markdown
# Research: <the goal, in a few words>

## The goal
<the intent: what the author wants to reach, with its source, or "inferred" and why. Then what the goal asks, in your own words.>

## How it works today
<the picture: the flow and where the pieces meet, each step with its source. Mark each part that is inferred and not checked.>

## Claims
| Claim of the goal | True? | Source |

## The aspects
<each aspect that matters, with its facts and their sources>

## Blast radius
| Place | Actor | How the change reaches it | The goal names it? |

Searched and found nothing: <where you looked, and how>

## Open questions
- **Q1:** <the choice, in the words of the domain, with the facts that it depends on>. Who can answer: <the user, product, ...>
````

Change the shape when the goal needs it. Keep "Searched and found nothing" and "Open questions" even when they are empty, and write "None", so that the reader knows that you looked.

## At the end

Tell the user where the file is, how many rounds it took, each claim of the goal that is false, each place in the radius that the goal does not name, and each open question.
