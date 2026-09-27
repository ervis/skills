# Assumption mapping

## What it is

This method comes from the book "Testing Business Ideas" by David Bland and Alexander Osterwalder. Write each belief that the plan needs, as a short "we believe that..." statement. Then place each belief on a grid with two axes:

- How important is the belief for the success of the plan? An important belief is one that sinks the plan if it turns out false.
- How much evidence supports the belief?

Some beliefs are important and have little evidence. These are the leap-of-faith assumptions. Test or research them first.

For engineering work, use Bland's three categories like this: desirability asks whether people (users, or other engineers who must use this) actually want it; viability asks whether it is worth building and keeping, given the maintenance cost; feasibility asks whether the team and the current systems can actually build and run it.

## Steps

1. Write the plan.
2. Write the assumptions in the three categories: desirable, viable, feasible. Write each assumption as a short, testable "we believe that..." statement. Done when each category has assumptions.
3. Before placing anything on the grid, check each item: if you can resolve it right now by reading the code, checking the docs, or running a command, it is a fact, not an assumption. Go check it immediately and drop it from the list. Only beliefs that stay unresolved after that check go on the grid.
4. Put each remaining assumption in a table with columns: assumption, category, importance (high or low), evidence (strong, weak, or none). A markdown table is easier for an agent to produce correctly and easier for the user to scan than a two-axis grid, so use the table, not a drawn grid.
5. Sort the table so the assumptions with high importance and weak or no evidence sort to the top. For each one, write a test or a research question. The test must prove the assumption or show that it is false.

## Using pre-mortem as a source

Each top cause from [pre-mortem](pre-mortem.md) can become an assumption here: rephrase it as "we believe this cause will not happen" or "we believe we have covered this," then place it on the table like any other assumption.
