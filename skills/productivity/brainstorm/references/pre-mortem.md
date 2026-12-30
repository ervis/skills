# Pre-mortem

## What it is

This method comes from Gary Klein. Imagine that it is some months in the future, and the plan failed badly. Then write the reasons for the failure.

When the failure is a fact and not only a possibility, people name risks that they otherwise make smaller or keep quiet about. Each cause becomes a risk to control or a question to answer.

## Steps

1. Write the plan, and what success is. If there is no plan yet, use the goal.
2. Say that it failed. Write as many different causes as possible. These categories help you to look on more than one side: technical (bugs, integration, performance, data loss), scope (unclear or changing requirements), adoption (people do not use or trust the result), and maintenance (nobody keeps it working after launch). Leave out a category that does not fit, and add one that the subject needs. Done when new causes repeat earlier ones.
3. Make each cause specific. It must name a concrete mechanism, and a sign that you would notice. "Bad communication" is not specific. "The export runs before the import ends, so the report misses the orders of the last hour" is specific. If a cause is general, ask why it would happen, until it names something concrete.
4. Rank the causes by how likely they are and how much damage they do.
5. For each cause at the top, write one of these:
   - An action that controls the risk.
   - A question that you must answer before the work starts.
