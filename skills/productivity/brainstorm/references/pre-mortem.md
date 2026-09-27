# Pre-mortem

## What it is

Gary Klein published this method in Harvard Business Review in 2007 ("Performing a Project Premortem"). Think that it is some months in the future and the plan failed badly. Each person writes the reasons for the failure. Klein's point: making the team assume failure is a fact, not just a risk, makes people name problems they would otherwise soften or stay quiet about, because a dissenter now looks observant instead of disloyal.

When the failure is a fact and not only a possibility, people name risks that they otherwise make smaller. Each cause becomes a risk to control or a question to research.

## Steps

1. Write the plan. Write what success is.
2. Say that the plan failed. Write as many different causes as possible. Use categories that fit software and agent work: technical (bugs, integration, performance, data loss), scope (unclear or changing requirements), adoption (people do not use or trust the result), maintenance (nobody keeps it working after launch), and agent-specific (the skill does not trigger, the agent misreads the task, the agent uses the wrong tool, the instructions are ambiguous). Done when each category has causes.
3. For each cause, check it is specific: it must name a concrete mechanism and a sign you would notice, not a general trait. "Bad communication" is not specific. "The reference file assumes a group of five, so a solo agent skips the red-hat step" is specific. If a cause is generic, ask why it would happen one more time, the way [5 whys](five-whys.md) does, until it names something concrete.
4. Rank the causes by how likely they are and how much damage they do.
5. For each cause at the top, write one of these:
   - An action that controls the risk.
   - A question that you must answer before the work starts.

## Feeding the output onward

Turn any top cause you cannot control outright into a belief statement, such as "we believe the skill will trigger correctly without a worked example," and hand it to [assumption mapping](assumption-mapping.md) to place on the grid. Turn any cause that still needs a fact to resolve into a line in the research brief that [QFT](question-formulation-technique.md) produces.
