# The description

One JSON file. The script reads it and does the layout. Read "Common parts", and then the section of the type that you picked.

- [Common parts](#common-parts)
- [boxes](#boxes): the big picture, inner boxes, and the map
- [sequence](#sequence): who talks to whom, in order
- [calls](#calls): what runs inside what
- [paths](#paths): each place where it can stop
- [compare](#compare): two designs, side by side

## Common parts

One sheet is an object with `title` and `type`. For more sheets in one file, use `{"sheets": [ {...}, {...} ]}`. They stand one below the other.

| Field | Where | Meaning |
|---|---|---|
| `title` | sheet | The question that the sheet answers. |
| `caption` | sheet | One line at the bottom, such as "the names are an invented example". |
| `legend` | sheet | Other words for a colour. `other` is in the legend only when you give it a word: `{"person": "you", "code": "the agent", "check": "only with review"}`. |
| `text` | each box or step | Two to five words. `\n` starts a new line. |
| `kind` | each box | `person` (green), `code` (purple), `data` (yellow), `other` (white). |
| `check` | each box, step of a sequence, or arrow | `true` makes the line dotted or dashed. It means extra, optional, or not checked. If one sheet needs only one of these, say which in the `legend`. |
| `point` | each box or step | `true` marks it in red: the point to look at. |

## boxes

Columns from left to right. Each column is a list of boxes from top to bottom. A box is a text, or an object. A box with `children` is a group, and its text is its name.

```json
{
  "title": "How does the review loop end?",
  "type": "boxes",
  "legend": {"person": "you", "code": "the agent"},
  "columns": [
    [{"text": "YOU: a ticket", "kind": "person"}],
    [{"text": "build", "children": [
      {"text": "write the test", "kind": "code"},
      {"text": "make it pass", "kind": "code"},
      {"text": "read the diff", "kind": "code"}
    ]}],
    [{"text": "review", "children": [
      {"text": "a fresh agent", "kind": "code", "check": true},
      {"text": "findings", "kind": "data", "point": true}
    ]},
    {"text": "a finding counts only\nwhen a run proves it", "kind": "point"}]
  ],
  "arrows": [
    {"from": "YOU: a ticket", "to": "build"},
    {"from": "read the diff", "to": "write the test", "kind": "loop", "text": "LOOP #1\nnext test"},
    {"from": "build", "to": "review"},
    {"from": "review", "to": "build", "kind": "loop", "text": "LOOP #2\nuntil no finding"}
  ]
}
```

- `row: true` on a group puts its children side by side.
- `from` and `to` take the text of a box or its `id`. Give an `id` when two boxes have the same text. An arrow can go to a group or to a box inside one.
- The `kind` of an arrow is `flow` (the default), `loop` (blue), or `point` (red).
- A box of the kind `point` (red) or `note` (blue) is a text with no border. Put it in the column next to what it explains.
- `align: "center"` on the sheet centres the columns. It fits a map. Without it, the columns start at the top.

**For the big picture,** put the phases in the columns, in the order of time. **For the map,** put what leads to the target in the left column, the target in the middle, and what depends on it in the right column, and group each side by how it touches the target, such as "who calls it" and "who reads what it writes". Documents that describe the target go on the left, and its tests go on the right. Name in the `caption` what a reader could expect here but the change does not touch.

An arrow goes straight if it can. Otherwise it goes around the boxes, or below all of them. If it still crosses a box, change the order of the boxes, or point the arrow at the group.

## sequence

```json
{
  "title": "Why does an add get lost?",
  "type": "sequence",
  "parts": [{"text": "Thread A", "kind": "code"}, {"text": "count = 5", "kind": "data"}, {"text": "Thread B", "kind": "code"}],
  "steps": [
    {"from": "Thread A", "to": "count = 5", "text": "read"},
    {"from": "count = 5", "to": "Thread A", "text": "gets 5"},
    {"from": "Thread B", "to": "count = 5", "text": "read"},
    {"from": "count = 5", "to": "Thread B", "text": "gets the old 5", "point": true, "note": "too late already:\nB missed what\nA will write"},
    {"from": "Thread A", "to": "count = 5", "text": "write 6"},
    {"from": "Thread B", "to": "count = 5", "text": "write 6 again"}
  ]
}
```

- The script numbers the steps. Use the numbers in your reply.
- `note` on a step puts a text on the right, at the height of the step.
- A step from a part to itself is work inside that part. With `"stops": true`, the line of that part ends there with a red cross, such as a server that dies.
- `gap: 2` on a step leaves empty space before it, for something slow. The height is not a real time.
- `waits` on the sheet draws a bar beside a part: `{"part": "User", "from": 1, "to": 4, "text": "the user waits"}`. The numbers are steps. The text is beside the bar for the first and the last part, and below the drawing for the others. The bar is red. Use `"point": false` for blue when the wait is not the point of the sheet, but a cost next to it.
- More than about 12 steps, or 6 parts: split it.

## calls

```json
{
  "title": "Where did the cancel fail?",
  "type": "calls",
  "calls": [{"text": "POST cancel", "children": [
    {"text": "lock order", "kind": "data"},
    {"text": "refund", "point": true, "children": [
      {"text": "POST /refunds: timed out", "kind": "other", "point": true, "note": "the cause:\nstart reading here"}
    ]}
  ]}]
}
```

- A bar lies under the call that made it. Left to right is the order of the calls.
- The default `kind` is `code`.
- The width is not time. Say so in the `caption` if a reader could think it is. With real start times and durations, make a flame graph instead.

## paths

```json
{
  "title": "What can stop a cancel?",
  "type": "paths",
  "steps": [
    {"text": "signed in?", "kind": "code", "exit": "401 sign in first"},
    {"text": "refund the money", "kind": "code", "exit": "502 payment failed", "note": "check for a refund\nbefore a retry"},
    {"text": "save as cancelled", "kind": "data", "exit": "500 refunded, not saved", "point": true, "note": "money and order\nnow disagree"}
  ],
  "end": {"text": "200 cancelled", "kind": "person"},
  "exits_to": "one error reply"
}
```

- `exit` is how the run leaves at this step. A step with no exit cannot fail, so check that this is true.
- `note` says what the step is for, or what an exit leaves behind.

## compare

```json
{
  "title": "Send the email now, or through a queue?",
  "type": "compare",
  "sides": [
    {"heading": "in the request", "type": "sequence", "parts": ["..."], "steps": ["..."]},
    {"heading": "through a queue", "type": "sequence", "parts": ["..."], "steps": ["..."]}
  ]
}
```

- Each side is a sheet of another type, with a `heading` in place of the `title`.
- Use the same type and the same names on both sides, so that only the real difference is different.
- Mark the same measure in red on both sides, such as the wait of the user. Red says "look here", not "bad", so the words must say which side wins, such as "LOST" and "NOT LOST". Also show in blue what the better one costs.
- When the same step comes at another height on each side, `gap` moves it down.
