# Make it observable

Plan how you will see in production that the data stays consistent, that the whole flow runs smoothly, and that the change solves the problem, with a number that shows it. When something goes wrong, the system's telemetry, such as logs, metrics and traces, shows the person who supports it what happened and why.

## Why

Tests show that the change works before the release. Only production shows that it keeps working, and that it was the right change. The person who supports it was often not there when it was designed.

## How to apply it

- **Data:** write a check that finds rows that break an invariant, and say how often it runs.
- **Flow:** choose the signals that show the whole flow, such as rate, errors, and time, from the first request to the last step.
- **Result:** choose the number that shows that the problem is solved. Note its value before the change.
- **Cause:** make it possible to follow one request through all the parts, for example with one identifier.
- "Production" is wherever the change is really used. For a program that runs on the computer of the user, the telemetry is its output, its exit code, and a report that the user can send.
- Use the tools that the system uses already. Keep private data out of the telemetry.

## How to check it

- Each of data, flow, and result has a signal, and a place where a person sees it.
- For each likely failure, a person can find the cause from the telemetry.
- The result number has a value from before the change, or a plan to measure it.

## Example

A new checkout goes live. A daily query looks for paid orders with no payment. A dashboard shows the time and the errors of each step. The result number is the share of customers who finish, which was 61% before.
