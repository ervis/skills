# Correctness first

The design gives the correct result in every case that can happen.

## Why

People build on the result. A wrong result spreads into other data and other decisions, and it costs more to repair each day.

## What to reach

- **The design says what must always be true,** such as "the total equals the sum of the lines", and which part protects it. These are its invariants.
- **You found every case where this design could give a wrong answer, and the design shows how it handles each one.** The cases come from this system: its data, its users, and its history. Keep looking until a new search finds no new case.

## Cases that others missed

These examples show what such a case can look like. The cases of your system are for you to find.

- **At a limit:** a list with no items, or a date on the last day of the month.
- **Far past the usual:** one value that is very long, or a million short ones in a list that was made for ten.
- **In time:** the same request twice, or two people who change the same thing at once.
- **In old data:** a row from before the rule existed.

## Example

A customer clicks "pay" twice. The invariant is "one order has one payment". The design gives each payment attempt a key, and the storage accepts each key once. The second click returns the result of the first one.
