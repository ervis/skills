# The trace file

The file is JSON in the Chrome Trace Event format, which Chrome and Perfetto read, and which several build tools and profilers write. The script reads the common part, and a few extra fields in `args`. The format allows any data in `args`, so other viewers show these fields as plain details.

## The smallest file

```json
{"traceEvents": [
  {"name": "CI run",    "cat": "job",  "ph": "X", "ts": 0,        "dur": 90000000, "pid": 1, "tid": 1},
  {"name": "install",   "cat": "step", "ph": "X", "ts": 0,        "dur": 20000000, "pid": 1, "tid": 1},
  {"name": "run tests", "cat": "step", "ph": "X", "ts": 20000000, "dur": 70000000, "pid": 1, "tid": 1}
]}
```

| Field | Meaning |
|---|---|
| `name` | The text on the bar. Use the same name for the same kind of step, because the table adds up by name. Put what is special to one span in `args.detail`. |
| `cat` | The kind. It gives the colour. Keep it to 8 kinds or fewer: more than 8 turn grey. |
| `ph` | `"X"`: a span with a start and a duration. |
| `ts`, `dur` | Start and duration in **microseconds**. The report counts from the first start. |
| `pid`, `tid` | Process and thread, as numbers. |

A list of events with no object around it is also valid. The script also reads pairs of `"B"` (begin) and `"E"` (end), and the thread names in `"M"` events. It leaves out the rest, such as counters and async events, and says how many.

## Nesting and parallel work

There are two ways. The script uses the second one only when every span has an `args.id`.

1. **By time.** A span inside another one on the same `tid` is its child. Spans on one `tid` must not cross: one lies inside the other, or they do not overlap. So give each piece of parallel work its own `tid`.
2. **By id.** `args.id` is a unique number from 1, and `args.parent` is the id of the parent (0 for none). Parents then work across threads. Still give parallel spans their own `tid`, so that Perfetto also shows them correctly.

## Extra fields in `args`

All are optional. The details panel shows any other field as it is.

| Field | Effect |
|---|---|
| `labels` | An object of text values, such as `{"Job": "test", "File": "a_spec.rb"}`. The user can group the table and colour the graph by each one. Use few labels, and the same ones on each span. |
| `container` | `true` for a span that only holds others, such as a job. Its time is not work, also where no child covers it. |
| `wait` | `true` for a wait, such as a queue. Its time is not work, and it is grey. |
| `detail` | A short text on the bar, such as the command. |
| `input`, `result` | Longer texts for the details panel. Cut them, and leave out secrets. |
| `error` | `true` if it failed. |
| `note` | A remark in the details panel. |
| `layer` | A whole number, 0 by default. Children in a higher layer are drawn below all children in a lower one. |
| `startedBy` | The id of the span that started this one, when that is not its parent. |

## The header

`otherData` next to `traceEvents` can have `title`, `source` (one line on where the data comes from), `startedAt` (Unix time in milliseconds), and `kinds` (the values of `cat` in a fixed order, so that a kind has the same colour in each report).

## Work

The work of a span is its duration without the time that its children cover. Containers and waits have none. The table and the shares use the work, so time counts once in each line of parallel work.
