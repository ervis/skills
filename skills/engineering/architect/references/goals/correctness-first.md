# Correctness first

The design gives the correct result in every case that can happen.

## Why

People build on the result. A wrong result spreads into other data and other decisions, and it costs more to repair each day.

## How to apply it

- Write what must always be true, such as "the total equals the sum of the lines". These are the invariants of the design.
- List the normal cases, then look for the edge and extreme cases. Check at least the kinds below, and then look for the cases that only this system has:
  - **Edge cases** sit at a limit: empty, zero, exactly one, the first, the last, exactly at the maximum.
  - **Extreme cases** go far past the usual, in the size of one item or in the number of items: one very long value, or a million short ones. Also a very high load, or a very long time.
  - **Timing cases** come from the order of events: repeated, late, out of order, two at the same time.
- Say what the design does in each case.
- Where it fits the system, let the structure protect an invariant, such as a unique constraint in the database. The invariant then holds for every caller.

## How to check it

- Each invariant names the part that protects it.
- Each case has a defined result.
- The design handles data that exists already, not only new data.

## Example

A customer clicks "pay" twice. The invariant is "one order has one payment". The design gives each payment attempt a key, and the storage accepts each key once. The second click returns the result of the first one.
