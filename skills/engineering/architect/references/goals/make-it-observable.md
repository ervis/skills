# Make it observable

Plan how you will see in production that the data stays consistent, that the whole flow runs smoothly, and that the change solves the problem, with a number that shows it. When something goes wrong, the system's telemetry, such as logs, metrics and traces, shows the person who supports it what happened and why.

## Why

Tests show that the change works before the release. Only production shows that it keeps working, and that it was the right change. The person who supports it was often not there when it was designed.

## What to reach

- **The data:** you can tell at any time that it is still consistent, because something looks for the rows that break an invariant.
- **The flow:** you can see the whole of it, from the first request to the last step, and notice when it gets slow or stops.
- **The result:** one number shows that the problem is solved, and you know its value from before the change.
- **The cause:** a person who never saw the design can find out from the telemetry what happened to one request, and why. Private data stays out of it.
- **It fits the place where the change is used.** For a program that runs on the computer of the user, the telemetry is its output, its exit code, and a report that the user can send.

## Example

A new checkout goes live. A daily query looks for paid orders with no payment. A dashboard shows the time and the errors of each step. The result number is the share of customers who finish, which was 61% before.
