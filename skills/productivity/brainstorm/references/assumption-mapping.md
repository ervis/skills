# Assumption mapping

## What it is

This method comes from the book "Testing Business Ideas" by David Bland and Alexander Osterwalder. Write each belief that the plan needs, and sort the beliefs by two things:

- How important is the belief? An important belief is one that sinks the plan if it is false.
- How much evidence supports it?

Test or research first the beliefs that are important and have little evidence.

Three categories help you to find them. For engineering work, they mean:

- **Desirable:** do people want it? The people are users, or other engineers who must use it.
- **Viable:** is it worth building and keeping, given the maintenance cost?
- **Feasible:** can the team and the current systems build it and run it?

## Steps

1. Write the plan. If there is no plan yet, use the goal and what the user said about it. Do not invent a plan: beliefs about an invented plan are not the beliefs of the user.
2. Write the assumptions in the three categories. Write each one as a short statement that you can test: "we believe that...". Done when you looked at each category.
3. Check each one. If you can settle it now, by reading the code or the docs, or by running a command, it is a fact and not an assumption. Settle it, and take it off the list.
4. Put the rest in a table with the columns assumption, category, importance (high or low), and evidence (strong, weak, or none). Sort it, so that high importance with weak or no evidence is at the top.
5. For each assumption at the top, write a test or a question. The test must be able to show that the assumption is false.
