# Be sure when a mistake is expensive

When a change is risky to run, hard to undo, or needs extra coordination, prove it first under conditions like the real ones, and ask the person responsible for the code before you make it.

## Why

Most choices are cheap to change later, so decide them fast. A few are not: the shape of stored data, a contract that others use, a deletion, or a long operation on a busy system. Spend your care there.

## What to reach

- **You found each choice that is expensive to get wrong,** and the design says what makes it expensive. The rest you decide fast.
- **Each one has a proof that could show you wrong,** with the size, the load, and the kinds of data of the real system.
- **Each one has a way back,** or the design says plainly that there is none. When a version exists that is easier to undo, you considered it.
- **The person responsible can decide.** The question is under **Open**, with your recommendation and what the proof has to show.

## Example

A change rewrites a table with 200 million rows. On a small test table it takes a second. The design first runs it on a full copy under load, measures the time and the locks, and sets the limit at which it stops. The person responsible sees the numbers, and then decides.
