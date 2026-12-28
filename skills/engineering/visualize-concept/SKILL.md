---
name: visualize-concept
description: Draws a concept as a hand-drawn Excalidraw diagram that the user can edit, to learn how something works or to architect something. Picks the diagram that answers the question - the big picture with boxes inside boxes, a sequence of requests and responses, nested calls like a flame graph without time, every path with its exits, a map of what touches what, or two designs side by side - and marks the one point to look at. Opens it in a local Excalidraw if the machine has one. Use it when the user says "visualize this", "draw this", "draw me a diagram", "sketch the architecture", "show me the calls", "show the flow", "draw it in Excalidraw", "a sequence diagram of X", "visualize the concept", "I want to see how X works", "draw both designs", or asks for a picture while they learn, design, or review something. For real timings, such as a trace or a session, use a flame graph. For an explanation in words, or a list of callers, use the skills for that. Not for charts of numbers.
---

# Visualize Concept

If the `simple-english` skill is available, follow it for everything you write for the user.

Draw a concept so that one look answers one question. A picture earns its place when it shows what the reader would otherwise have to put together in their head: an order, a nesting, a loop, a place where things go wrong. So each drawing has one question as its title, one layout that fits it, and one point marked in red.

This skill is a recipe. You decide what is in the drawing. The bundled script `scripts/draw.py` does the layout and writes the Excalidraw file, so do not work out coordinates yourself. [references/viewers.md](references/viewers.md) has the ways to open it.

## Input and output

- **The concept.** A topic, code, a design, a document, or what the conversation is about. If it is not clear what to draw, ask.
- **The facts.** A document that exists already, such as a map of flows, `research.md`, or a design doc, is the best source. Otherwise read the code or the source yourself.
- **The output.** Three files with one short name from the concept, such as `cancel-order`: the description (`.json`), the drawing (`.excalidraw`), and a preview for a browser (`.svg`).
- **Where files go.** The folder that the user names, or `<data>/visualize-concept/`. `<data>` is the `data` setting of `~/.ezskills/config/init.md`, or `~/.ezskills/data` if it is not set.
- **Side effects.** Only these files. A new run with the same name replaces the drawing, and with it each change that the user made by hand. So before you draw again, ask if they changed it, or use a new name.

## Steps

### 1. Find the question

Write the question that the drawing answers, in the words of the user. "OAuth" is a topic. "Why does the login send a code first, and not the token?" is a question. If the user gives only a topic, infer the question from what they do: someone who learns wants the mechanism, and someone who designs wants the decision or the risk. Say which one you took.

Done when the question fits in one title.

### 2. Get the facts

Read enough to know each box and each arrow, because a clean picture of a guess is easy to believe. For code, read the place of each step now. For a general concept, use the official documents, and run a small case if that is cheap: a run shows an order that you would guess wrong.

Mark a fact that you could not check with `"check": true`, and say so in the reply. Well-known general knowledge needs no mark, but say in the `caption` that the drawing shows the general pattern and not the code of the user. Also say it there when names or values are invented.

Done when each box and arrow has a source, or is marked.

### 3. Pick the diagram

Each diagram has its own purpose. Take the first row that fits the question:

| The question | Diagram | Type |
|---|---|---|
| Which design is better? What changes? | The same diagram two times, side by side | `compare` |
| Who talks to whom, and in what order? When does this value change? | Requests and responses, with numbered steps | `sequence` |
| What runs inside what? What is repeated? Where did this run fail? | Nested calls, like a flame graph without time | `calls` |
| What can go wrong at each stage? Is this complete? | The normal way down the middle, with an exit for each failure | `paths` |
| What touches this? What breaks if I change it? | A map: what leads to it on the left, what depends on it on the right | `boxes` |
| How does it all fit together? What is inside this part? | The big picture: grouped steps, inner boxes, loops | `boxes` |

For a `compare`, take the type of the two sides from the other rows. If nothing fits, use the big picture. When two questions matter, make two sheets in one file, not one crowded sheet. When the user names a diagram, use that one.

Done when you can say why this diagram answers the question.

### 4. Describe it

Read [references/diagrams.md](references/diagrams.md) for the form of the type that you picked, and write the description. These choices make a drawing easy to read:

- **Group what belongs together.** Operations of one agent, one service, or one phase go in one named box. A group can hold groups, up to three levels.
- **Open a box on its own sheet.** Start with the big picture, with at most about 15 boxes, not counting the groups. When a box holds more, give it its own sheet, with a title that says which box it opens.
- **Colour says who or what:** `person`, `code`, `data`, `other`. Keep the meaning the same on all sheets. The script adds the legend.
- **Red is the point.** Mark the one thing on each sheet that answers the question, and put a few red words next to it that say why. A `compare` has the same point one time on each side. Red in more places marks nothing. If the point is something that is absent, such as a test that nobody wrote, make it a red text and not a box, because a box looks like a thing that exists.
- **Blue is a loop or a side note.** Name each loop with what ends it, such as "until nothing new".
- **Few words.** Two to five words in a box, in the language of the domain. Break a longer text with `\n`. Put a verb on an arrow when its meaning is not obvious.

### 5. Draw and look

```sh
python3 -I <skill dir>/scripts/draw.py <description.json>
```

It needs Python 3.9 or later, and no packages. Each "Look at" line names a problem that a reader would trip over, such as a text that covers another. Fix the description, not the drawing, and run it again. If a line does not apply, leave it, with the reason in the reply.

Then look at the drawing, because the script does not see everything. If this session can view an image but not an SVG, [references/viewers.md](references/viewers.md#an-image-to-look-at) says how to make one. Does the red point answer the title, with no other text? Without a way to look, tell the user that nobody has looked at it yet.

Done when no "Look at" line is left without a reason.

### 6. Open it

Check for a local Excalidraw first. The script prints a "Local" line for each one that it finds, and `--open` opens the drawing in an editor that has the extension. Read [references/viewers.md](references/viewers.md) when the script finds none, when the user prefers another viewer, or when the drawing must open in a notes vault.

### 7. Reply

Keep it short, because the drawing does the work:

1. The answer to the question, in one or two sentences. For "what does it touch", a short list. If the user must decide or fix something, add your recommendation in one line.
2. The path of the drawing, and where it is open or how to open it.
3. What is not checked, or invented.
4. One thing that is worth drawing next, if there is one, such as a box to open or the same picture with the fix.

When the user asks to open a box, make its sheet with the same colours, and add it to the same description.
