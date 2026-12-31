# Know what you give up

When there is more than one way to design the change, look at every option that makes a different trade-off. Drop the ones that break a goal, and say why in one line. Compare the rest by what each one costs, choose one, and explain the choice.

## Why

Each design gives something up. When the design says what, the person responsible can agree or disagree with the real choice. A cost that nobody named is paid later, as a surprise.

## What to reach

- **You saw the real choices.** Each option gives up something different, and a reasonable person could choose it. The smallest change to what exists today is one of them.
- **The choice names its own cost:** the work to build it, the work to run it, how complex it is, and how hard it is to change later.
- **The reader can disagree with you from the text alone.** It says which new fact would make a different option the right one.

## Example

A report can read live data or a nightly copy. Live data is always fresh, and makes the main database slower. The copy is up to one day old, and keeps the database fast. The readers look at last month, so the design takes the copy, and gives up fresh data. If someone needs the numbers of today, live data becomes the right choice.
