# Be sure when a mistake is expensive

When a change is risky to run, hard to undo, or needs extra coordination, prove it first under conditions like the real ones, and ask the person responsible for the code before you make it.

## Why

Most choices are cheap to change later, so decide them fast. A few are not: the shape of stored data, a contract that others use, a deletion, or a long operation on a busy system. Spend your care there.

## How to apply it

- Go through the design, and mark each choice that is expensive to get wrong.
- Say what makes it expensive, and how to undo it. If it cannot be undone, say so.
- Plan a proof with a real size, a real load, and real kinds of data, before the real run.
- Look for a version that is easier to undo, such as a switch, or a copy that you keep for a time.
- Write the question for the person responsible, with your recommendation and what the proof has to show.

## How to check it

- Each expensive choice is marked, with its proof and its way back.
- Each one is under **Open**, for the person responsible.
- The proof uses conditions that can show the problem.

## Example

A change rewrites a table with 200 million rows. On a small test table it takes a second. The design first runs it on a full copy under load, measures the time and the locks, and sets the limit at which it stops. The person responsible sees the numbers, and then decides.
