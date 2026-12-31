# Know what you give up

When there is more than one way to design the change, look at every option that makes a different trade-off. Drop the ones that break a goal, and say why in one line. Compare the rest by what each one costs, choose one, and explain the choice.

## Why

Each design gives something up. When the design says what, the person responsible can agree or disagree with the real choice. A cost that nobody named is paid later, as a surprise.

## How to apply it

- Look for options that differ in what they give up. Two versions of the same idea are one option.
- Include the smallest change to what exists today.
- Drop each option that breaks a goal, with the goal that it breaks.
- Compare the rest by cost: the work to build, the work to run, and how hard it is to change later. Complexity is a cost here, so [Keep it simple](../goals/keep-it-simple.md) decides at this point, and drops no option before it.
- Choose one. Say what it gives up, and what would make a different option the right one.

## How to check it

- Each option is one that a reasonable person could choose.
- The choice names its own cost, and not only its benefits.
- The reader can tell which new fact would change the choice.

## Example

A report can read live data or a nightly copy. Live data is always fresh, and makes the main database slower. The copy is up to one day old, and keeps the database fast. The readers look at last month, so the design takes the copy, and gives up fresh data. If someone needs the numbers of today, live data becomes the right choice.
