#!/usr/bin/env python3
"""Turn a diagram description (JSON) into an Excalidraw drawing and an SVG preview.

    python3 -I draw.py <drawing.json> [--out <file.excalidraw>] [--open]
    python3 -I draw.py --find [folder]

The description says what is in the drawing. This script does the layout, so no one has to work out
coordinates. references/diagrams.md has the form of the description. Python 3.9 or later, no packages.
"""

import argparse
import json
import random
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path

INK, BLUE, RED, GREY = "#1e1e1e", "#1971c2", "#c2255c", "#868e96"
FILL = {"person": "#ebfbee", "code": "#f3f0ff", "data": "#fff9db", "other": "#ffffff"}
MEANING = {"person": "a person", "code": "our code or agent", "data": "data", "other": "anything else"}
TEXT_KINDS = {"point": RED, "note": BLUE}
ARROWS = {"flow": INK, "loop": BLUE, "point": RED}
CHAR, LINE = 0.55, 1.25  # the size of a character in the Excalidraw code font, as a share of the font size
LANE = 46


class Problem(Exception):
    """The description cannot be drawn. The message says what to change."""


def text_size(text, size):
    lines = str(text).split("\n")
    return max(map(len, lines)) * size * CHAR, len(lines) * size * LINE


class Sheet:
    """Shapes with absolute positions, before they become Excalidraw or SVG."""

    def __init__(self):
        self.shapes = []

    def box(self, x, y, w, h, text="", kind="other", check=False, point=False, size=20, groups=(), heading=None, level=0):
        shape = {"t": "box", "x": x, "y": y, "w": w, "h": h, "text": str(text), "kind": kind, "check": check, "point": point,
                 "size": size, "groups": list(groups), "heading": heading, "level": level}
        self.shapes.append(shape)
        if heading is not None:
            self.text(x + 18, y + 11, heading, 18, groups=groups)
        return shape

    def text(self, x, y, text, size=20, color=INK, groups=()):
        w, h = text_size(text, size)
        shape = {"t": "text", "x": x, "y": y, "w": w, "h": h, "text": str(text), "size": size, "color": color, "groups": list(groups)}
        self.shapes.append(shape)
        return shape

    def line(self, points, color=INK, arrow=False, curve=False, dashed=False, width=2, ends=(None, None)):
        self.shapes.append({"t": "line", "points": [tuple(p) for p in points], "color": color, "arrow": arrow, "curve": curve,
                            "dashed": dashed, "width": width, "ends": ends})

    def bounds(self):
        xs, ys = [], []
        for s in self.shapes:
            if s["t"] == "line":
                xs += [p[0] for p in s["points"]]
                ys += [p[1] for p in s["points"]]
            else:
                xs += [s["x"], s["x"] + s["w"]]
                ys += [s["y"], s["y"] + s["h"]]
        return (min(xs), min(ys), max(xs), max(ys)) if xs else (0, 0, 0, 0)

    def add(self, other, dx, dy, prefix=""):
        for s in other.shapes:
            if s["t"] == "line":
                s["points"] = [(x + dx, y + dy) for x, y in s["points"]]
            else:
                s["x"] += dx
                s["y"] += dy
                s["groups"] = [prefix + g for g in s["groups"]]
            self.shapes.append(s)


def need(spec, key, where):
    if key not in spec or spec[key] in (None, "", []):
        raise Problem(f"{where}: \"{key}\" is missing")
    return spec[key]


def kind_of(node, where, also=()):
    kind = node.get("kind", "other")
    if kind not in FILL and kind not in also:
        raise Problem(f"{where}: unknown kind \"{kind}\". Use one of: {', '.join([*FILL, *also])}")
    return kind


# ---- boxes: groups, inner boxes, and arrows between them ----

class Boxes:
    def __init__(self, spec, where):
        self.where, self.arrows = where, spec.get("arrows", [])
        self.top = spec.get("align", "top") != "center"
        self.names, self.count = {}, 0
        self.columns = [{"children": c, "column": True} for c in need(spec, "columns", where)]
        for i, column in enumerate(self.columns):
            if not isinstance(column["children"], list) or not column["children"]:
                raise Problem(f"{where}: column {i + 1} must be a list with at least one box")
            column["path"] = (i,)
            self.prepare(column, (i,), 0)
        for a in self.arrows:
            a["a"], a["b"] = (self.find(need(a, end, f"{where}, arrow"), a) for end in ("from", "to"))
            if a.get("kind", "flow") not in ARROWS:
                raise Problem(f"{where}: unknown arrow kind \"{a['kind']}\". Use one of: {', '.join(ARROWS)}")
            if a["a"] is a["b"]:
                raise Problem(f"{where}: the arrow at \"{a['from']}\" points to its own box")

    def prepare(self, node, path, level):
        for i, child in enumerate(node["children"]):
            if isinstance(child, str):
                child = node["children"][i] = {"text": child}
            need(child, "text", f"{self.where}, a box")
            kind_of(child, f"{self.where}, box \"{child['text']}\"", TEXT_KINDS)
            child.update(path=(*path, i), level=level, up=node)
            for name in {child.get("id"), child["text"]} - {None}:
                self.names.setdefault(name, []).append(child)
            if child.get("children"):
                self.prepare(child, child["path"], level + 1)

    def find(self, name, arrow):
        found = self.names.get(name, [])
        if len(found) != 1:
            why = "no box has that text or id" if not found else "several boxes have that text, so give them an \"id\""
            raise Problem(f"{self.where}: arrow {arrow['from']!r} to {arrow['to']!r}: {name!r}: {why}")
        return found[0]

    @staticmethod
    def inside(node, group):
        return node["path"][:len(group["path"])] == group["path"]

    def between(self, one, two):
        return [a for a in self.arrows if (self.inside(a["a"], one) and self.inside(a["b"], two))
                or (self.inside(a["b"], one) and self.inside(a["a"], two))]

    def label(self, arrows):
        sizes = [text_size(a["text"], 16) for a in arrows if a.get("text")]
        return max((s[0] for s in sizes), default=0), max((s[1] for s in sizes), default=0)

    def around(self, node):
        """The arrows that go around the right side of a stack: back up, or past a box."""
        kids = node["children"]
        return [a for i, one in enumerate(kids) for j, two in enumerate(kids) if i < j for a in self.between(one, two)
                if j > i + 1 or self.inside(a["a"], two)]

    def measure(self, node):
        if not node.get("children"):
            size = 20
            w, h = text_size(node["text"], size)
            plain = node.get("kind") in TEXT_KINDS
            node["w"], node["h"] = (w, h) if plain else (max(w + 36, 110), h + 24)
            return
        kids = node["children"]
        for child in kids:
            self.measure(child)
        node["gaps"] = []
        row = node.get("row", False)
        for one, two in zip(kids, kids[1:]):
            arrows = self.between(one, two)
            w, h = self.label(arrows)
            if row:
                node["gaps"].append(max(64, w + 48) if arrows else 18)
            else:
                node["gaps"].append(max(46, h + 26) if arrows else 30 if node.get("column") else 12)
        pad = 0 if node.get("column") else 18
        if row:
            tall = max(c["h"] for c in kids)
            for c in kids:
                self.stretch(c, c["w"], tall)
            w, h, node["lane"] = sum(c["w"] for c in kids) + sum(node["gaps"]), tall, 0
        else:
            w = max(c["w"] for c in kids)
            if pad:
                w = max(w, text_size(node["text"], 18)[0])
            for c in kids:
                self.stretch(c, w, c["h"])
            around = self.around(node)
            node["lane"] = LANE + self.label(around)[0] + 26 * (len(around) - 1) if around else 0
            h = sum(c["h"] for c in kids) + sum(node["gaps"])
        node["w"], node["h"] = w + node["lane"] + 2 * pad, h + (pad + 42 if pad else 0)

    def stretch(self, node, w, h):
        """Make boxes in one stack equally wide. The inner boxes of a group follow it."""
        if node.get("kind") in TEXT_KINDS:
            return
        extra = w - node["w"]
        node["w"], node["h"] = w, h
        if node.get("children") and extra > 0:
            if node.get("row"):
                for c in node["children"]:
                    self.stretch(c, c["w"] + extra / len(node["children"]), c["h"])
            else:
                for c in node["children"]:
                    self.stretch(c, w - node["lane"] - 36, c["h"])

    def place(self, node, x, y):
        node["x"], node["y"] = x, y
        if not node.get("children"):
            return
        if not node.get("column"):
            x, y = x + 18, y + 42
        for child, gap in zip(node["children"], [*node["gaps"], 0]):
            self.place(child, x, y)
            x, y = (x + child["w"] + gap, y) if node.get("row") else (x, y + child["h"] + gap)

    def every(self, node=None):
        for child in (node or {"children": self.columns})["children"]:
            if not child.get("column"):
                yield child
            if child.get("children"):
                yield from self.every(child)

    def paint(self, sheet, node, groups=()):
        kind = node.get("kind", "other")
        if kind in TEXT_KINDS:
            node["shape"] = sheet.text(node["x"], node["y"], node["text"], 20, TEXT_KINDS[kind], groups)
            return
        if node.get("children"):
            self.count += 1
            groups = (f"g{self.count}", *groups)
        node["shape"] = sheet.box(node["x"], node["y"], node["w"], node["h"], "" if node.get("children") else node["text"], kind,
                                  node.get("check", False), node.get("point", False), groups=groups, level=node["level"],
                                  heading=node["text"] if node.get("children") else None)
        for child in node.get("children", []):
            self.paint(sheet, child, groups)

    def crosses(self, points, a, b):
        for node in self.every():
            if self.inside(a, node) or self.inside(b, node):
                continue
            if any(hits(p, q, (node["x"], node["y"], node["w"], node["h"])) for p, q in zip(points, points[1:])):
                return True
        return False

    def draw(self):
        sheet = Sheet()
        for column in self.columns:
            self.measure(column)
        tall, x, self.gutter = max(c["h"] for c in self.columns), 0, []
        for i, column in enumerate(self.columns):
            self.place(column, x, 0 if self.top else (tall - column["h"]) / 2)
            if i + 1 < len(self.columns):
                arrows = self.between(column, self.columns[i + 1])
                gap = max(90, self.label(arrows)[0] + 60)
                self.gutter.append(x + column["w"] + gap / 2)
                x += column["w"] + gap
        for column in self.columns:
            for node in column["children"]:
                self.paint(sheet, node)
        self.used, self.right, self.bottom, self.turns = {}, {}, tall, 0
        for a in self.arrows:
            self.route(sheet, a)
        return sheet

    def level_y(self, a, b):
        """One height for a straight arrow between two boxes side by side, apart from the arrows that are there."""
        low, high = max(a["y"], b["y"]), min(a["y"] + a["h"], b["y"] + b["h"])
        if high - low < 16:
            return None
        small = min(a, b, key=lambda n: n["h"])
        middle = min(max(small["y"] + small["h"] / 2, low + 8), high - 8)
        taken = self.used.setdefault(frozenset((a["path"][0], b["path"][0])), [])
        for step in (0, 56, -56, 28, -28, 14, -14):
            y = middle + step
            if low + 6 <= y <= high - 6 and all(abs(y - t) > 13 for t in taken):
                taken.append(y)
                return y
        return middle

    def route(self, sheet, arrow):
        a, b, color = arrow["a"], arrow["b"], ARROWS[arrow.get("kind", "flow")]
        ends = (a["shape"], b["shape"])
        text = arrow.get("text", "")
        tw, th = text_size(text, 16)

        def finish(points, at, curve=False):
            sheet.line(points, color, True, curve, arrow.get("check", False), ends=ends)
            if text:
                sheet.text(at[0], at[1], text, 16, color)

        if a["x"] < b["x"] + b["w"] and b["x"] < a["x"] + a["w"]:  # one above the other
            if self.inside(a, b) or self.inside(b, a):
                raise Problem(f"{self.where}: the arrow {arrow['from']!r} to {arrow['to']!r} joins a box and its own group")
            x = (max(a["x"], b["x"]) + min(a["x"] + a["w"], b["x"] + b["w"])) / 2
            if b["y"] >= a["y"] + a["h"]:
                points = [(x, a["y"] + a["h"] + 5), (x, b["y"] - 5)]
                if not self.crosses(points, a, b):
                    return finish(points, (x + 12, (points[0][1] + points[1][1] - th) / 2))
            owner = a["up"]
            while not self.inside(b, owner):
                owner = owner["up"]
            turn = self.right[owner["path"]] = self.right.get(owner["path"], -1) + 1
            edge = max(n["x"] + n["w"] for n in owner["children"]) + 30 + 26 * turn
            # In at the upper part of the side, out at the lower part, so that two arrows do not look like one.
            ya, yb = a["y"] + a["h"] * .72 - 5 * turn, b["y"] + b["h"] * .28 + 5 * turn
            points = [(a["x"] + a["w"] + 5, ya), (edge, (ya + yb) / 2), (b["x"] + b["w"] + 5, yb)]
            return finish(points, (edge + 10, (ya + yb - th) / 2), True)

        right = b["x"] > a["x"]
        xa, xb = (a["x"] + a["w"] + 5, b["x"] - 5) if right else (a["x"] - 5, b["x"] + b["w"] + 5)
        ca, cb = a["path"][0], b["path"][0]
        middle = (xa + xb) / 2 if ca == cb else self.gutter[min(ca, cb)] if abs(ca - cb) == 1 else (xa + xb) / 2
        y = self.level_y(a, b)
        ya, yb = (y, y) if y is not None else (a["y"] + a["h"] / 2, b["y"] + b["h"] / 2)
        points = [(xa, ya), (xb, yb)]
        if not self.crosses(points, a, b):
            at = ya + (yb - ya) * (middle - xa) / (xb - xa)
            rise = abs((yb - ya) / (xb - xa)) * tw / 2
            return finish(points, (middle - tw / 2, at - th - 5 - rise))
        ya, yb = a["y"] + a["h"] / 2, b["y"] + b["h"] / 2
        self.turns += 1
        shift = 9 * (self.turns % 5 - 2)
        if abs(ca - cb) == 1:
            points = [(xa, ya), (middle + shift, ya), (middle + shift, yb), (xb, yb)]
            if not self.crosses(points, a, b):
                return finish(points, (middle + shift + 8, (ya + yb - th) / 2))
        # No free way between the boxes: go below all of them.
        out, back = (self.gutter[ca], self.gutter[cb - 1]) if right else (self.gutter[ca - 1], self.gutter[cb])
        self.bottom += 34 + th
        ya, yb = (n["y"] + n["h"] - 9 for n in (a, b))  # low on the side, away from the arrows that go straight
        points = [(xa, ya), (out + shift, ya), (out + shift, self.bottom), (back + shift, self.bottom), (back + shift, yb), (xb, yb)]
        finish(points, ((out + back - tw) / 2, self.bottom - th - 4))


def hits(p, q, rect):
    """Does the line from p to q pass through the inside of the box?"""
    x, y, w, h = rect
    x0, x1, y0, y1 = x + 2, x + w - 2, y + 2, y + h - 2
    dx, dy, low, high = q[0] - p[0], q[1] - p[1], 0.0, 1.0
    for d, start, near, far in ((dx, p[0], x0, x1), (dy, p[1], y0, y1)):
        if abs(d) < 1e-9:
            if start <= near or start >= far:
                return False
            continue
        t0, t1 = sorted(((near - start) / d, (far - start) / d))
        low, high = max(low, t0), min(high, t1)
    return low < high


# ---- sequence: who talks to whom, in order ----

def sequence(spec, where):
    sheet, parts, steps = Sheet(), need(spec, "parts", where), need(spec, "steps", where)
    parts = [{"text": p} if isinstance(p, str) else p for p in parts]
    names = {}
    for i, p in enumerate(parts):
        kind_of(p, f"{where}, part \"{need(p, 'text', where + ', a part')}\"")
        for name in {p["text"], p.get("id", p["text"])}:
            if name in names:
                raise Problem(f"{where}: two parts are called \"{name}\"")
            names[name] = i
    half = [max(text_size(p["text"], 20)[0] + 36, 120) / 2 for p in parts]
    gaps = [max(170, half[i] + half[i + 1] + 30) for i in range(len(parts) - 1)]
    rows = []
    for n, s in enumerate(steps, 1):
        ends = []
        for end in ("from", "to"):
            name = need(s, end, f"{where}, step {n}")
            if name not in names:
                raise Problem(f"{where}, step {n}: no part is called \"{name}\"")
            ends.append(names[name])
        label = f"{n}. {need(s, 'text', f'{where}, step {n}')}"
        w, h = text_size(label, 16)
        a, b = ends
        first = min(a, b)
        if a != b or a < len(gaps):
            gaps[first] = max(gaps[first], w + (90 if a == b else 70))
        rows.append((s, a, b, label, w, h))
    xs = [half[0]]
    for gap in gaps:
        xs.append(xs[-1] + gap)
    head = max(text_size(p["text"], 20)[1] for p in parts) + 22
    loops = [w for _, a, b, _, w, _ in rows if a == b == len(parts) - 1]
    beside = [text_size(w["text"], 18)[0] for w in spec.get("waits", []) if w.get("text") and names.get(w.get("part")) == len(parts) - 1 > 0]
    notes = xs[-1] + max([half[-1], *(w + 60 for w in loops), *(w + 30 for w in beside)]) + 40
    y, ys, note_end = head + 14, [], 0
    drawn = []
    for s, a, b, label, w, h in rows:
        note_h = text_size(s.get("note", ""), 18)[1] if s.get("note") else 0
        y += h + 26 + 44 * float(s.get("gap", 0))
        if note_h:
            y = max(y, note_end + 12 + note_h / 2)
            note_end = y + note_h / 2
        ys.append(y)
        drawn.append((s, a, b, label, w, h, y, note_h))
    end = y + 36
    for x, p, r in zip(xs, parts, half):
        stop = next((y for s, a, b, _, _, _, y, _ in drawn if s.get("stops") and names[p["text"]] == b), None)
        sheet.line([(x, head + 4), (x, end if stop is None else stop + 14)], GREY, dashed=True, width=1)
        if stop is not None:
            for lean in (9, -9):
                sheet.line([(x - lean, stop + 14 - 9), (x + lean, stop + 14 + 9)], RED)
        sheet.box(x - r, 0, 2 * r, head, p["text"], p.get("kind", "other"), p.get("check", False), p.get("point", False))
    for s, a, b, label, w, h, y, note_h in drawn:
        color, unsure = RED if s.get("point") else INK, s.get("check", False)
        if a == b:
            sheet.line([(xs[a] + 4, y - 16), (xs[a] + 40, y - 6), (xs[a] + 6, y + 6)], color, True, True, unsure)
            sheet.text(xs[a] + 48, y - 6 - h / 2, label, 16, color)
        else:
            way, first = (1 if b > a else -1), min(a, b)
            sheet.line([(xs[a] + 4 * way, y), (xs[b] - 5 * way, y)], color, True, dashed=unsure)
            sheet.text((xs[first] + xs[first + 1] - w) / 2, y - h - 4, label, 16, color)
        if note_h:
            sheet.text(notes, y - note_h / 2, s["note"], 18, RED if s.get("point") else BLUE)
    for wait in spec.get("waits", []):
        name, one, two = need(wait, "part", f"{where}, wait"), need(wait, "from", f"{where}, wait"), need(wait, "to", f"{where}, wait")
        if name not in names or not 1 <= one < two <= len(ys):
            raise Problem(f"{where}: a wait needs a part that exists, and two step numbers from 1 to {len(ys)}")
        color = RED if wait.get("point", True) else BLUE
        i, text = names[name], wait.get("text")
        last = i == len(parts) - 1 > 0
        x = xs[i] + (12 if last else -12)
        sheet.line([(x, ys[one - 1]), (x, ys[two - 1])], color, width=4)
        if text:
            w, h = text_size(text, 18)
            middle = (ys[one - 1] + ys[two - 1] - h) / 2
            if last or i == 0:
                sheet.text(x + 14 if last else x - 14 - w, middle, text, 18, color)
            else:  # no free place beside the bar of a part in the middle
                sheet.text(0, end + 10, f"{parts[i]['text']}: {text}", 18, color)
                end += h + 8
    return sheet


# ---- calls: what runs inside what ----

def calls(spec, where):
    sheet, roots, notes = Sheet(), need(spec, "calls", where), []

    def leaves(node, depth):
        kind_of(node, f"{where}, call \"{need(node, 'text', where + ', a call')}\"")
        node["depth"] = depth
        node["n"] = sum(leaves(c, depth + 1) for c in node.get("children", [])) or 1
        node["need"] = max([(text_size(node["text"], 18)[0] + 26) / node["n"], *(c["need"] for c in node.get("children", []))])
        node["tall"] = max([text_size(node["text"], 18)[1] + 22, *(c["tall"] for c in node.get("children", []))])
        return node["n"]

    total = sum(leaves(r, 0) for r in roots)
    unit, tall = max(56, *(r["need"] for r in roots)), max(r["tall"] for r in roots)

    def bars(node, start):
        y = node["depth"] * (tall + 8)
        sheet.box(start * unit, y, node["n"] * unit - 6, tall, node["text"], node.get("kind", "code"), node.get("check", False),
                  node.get("point", False), 18)
        if node.get("note"):
            notes.append((y, node))
        for child in node.get("children", []):
            bars(child, start)
            start += child["n"]

    start = 0
    for root in roots:
        root.setdefault("kind", "code")
        bars(root, start)
        start += root["n"]
    low = 0
    for y, node in sorted(notes, key=lambda n: n[0]):
        shape = sheet.text(total * unit + 30, max(low, y + 10), node["note"], 18, RED if node.get("point") else BLUE)
        low = shape["y"] + shape["h"] + 10
    return sheet


# ---- paths: the normal way, and each place where it can stop ----

def paths(spec, where):
    sheet, steps = Sheet(), need(spec, "steps", where)
    for n, s in enumerate(steps, 1):
        need(s, "text", f"{where}, step {n}")
        kind_of(s, f"{where}, step {n}")
    end = spec.get("end")
    end = {"text": end} if isinstance(end, str) else end
    boxes = steps + ([end] if end else [])
    w = max(max(text_size(s["text"], 20)[0] for s in boxes) + 40, 200)
    left = max([text_size(s["exit"], 16)[0] for s in steps if s.get("exit")], default=0) + 70
    y, last, exits = 0, None, []
    for s in boxes:
        texts = [text_size(s["text"], 20)[1] + 26]
        if s.get("exit"):
            texts.append(2 * text_size(s["exit"], 16)[1] + 12)
        if s.get("note"):
            texts.append(text_size(s["note"], 18)[1])
        h, point = max(texts), s.get("point", False)
        shape = sheet.box(left, y, w, h, s["text"], s.get("kind", "other"), s.get("check", False), point)
        if last:
            sheet.line([(left + w / 2, last["y"] + last["h"] + 5), (left + w / 2, y - 5)], arrow=True, ends=(last, shape))
        if s.get("exit"):
            tw, th = text_size(s["exit"], 16)
            sheet.line([(left - 5, y + h / 2), (8, y + h / 2)], RED if point else GREY, True)
            sheet.text(left - 14 - tw, y + h / 2 - th - 4, s["exit"], 16, RED if point else INK)
            exits.append(y + h / 2)
        if s.get("note"):
            sheet.text(left + w + 28, y + (h - text_size(s["note"], 18)[1]) / 2, s["note"], 18, RED if point else BLUE)
        last, y = shape, y + h + 40
    if exits:
        low = exits[-1] + 50
        sheet.line([(0, exits[0] - 20), (0, low)], GREY)
        if spec.get("exits_to"):
            tw = text_size(spec["exits_to"], 16)[0]
            sheet.text(min(-10, left - 20 - tw), low + 6, spec["exits_to"], 16)
    return sheet


def compare(spec, where):
    sheet, x = Sheet(), 0
    sides = need(spec, "sides", where)
    for i, side in enumerate(sides, 1):
        part = body(side, f"{where}, side {i}")
        x0, y0, x1, _ = part.bounds()
        heading = need(side, "heading", f"{where}, side {i}")
        sheet.text(x, 0, heading, 24)
        sheet.add(part, x - x0, 56 - y0, f"s{i}-")
        x += max(x1 - x0, text_size(heading, 24)[0]) + 110
    return sheet


KINDS = {"boxes": lambda s, w: Boxes(s, w).draw(), "sequence": sequence, "calls": calls, "paths": paths, "compare": compare}


def body(spec, where):
    kind = need(spec, "type", where)
    if kind not in KINDS:
        raise Problem(f"{where}: unknown type \"{kind}\". Use one of: {', '.join(KINDS)}")
    return KINDS[kind](spec, where)


def one_sheet(spec, where):
    """The drawing with its title and its legend, with the top left corner at 0, 0."""
    part, sheet = body(spec, where), Sheet()
    warnings = check(part, where)
    x0, y0, x1, y1 = part.bounds()
    title = need(spec, "title", where)
    tw, th = text_size(title, 34)
    width = max(x1 - x0, tw)
    sheet.text((width - tw) / 2, 0, title, 34)
    sheet.add(part, (width - (x1 - x0)) / 2 - x0, th + 40 - y0)
    y, x = th + 40 + y1 - y0 + 44, 0
    boxes = [s for s in part.shapes if s["t"] == "box"]
    meaning = {**MEANING, **spec.get("legend", {})}
    entries = [(k, False, meaning[k]) for k in FILL if (k != "other" or k in spec.get("legend", {})) and any(b["kind"] == k for b in boxes)]
    if any(b["check"] for b in boxes) or any(s["t"] == "line" and s["dashed"] and s["arrow"] for s in part.shapes):
        entries.append(("other", True, meaning.get("check", "extra, or not checked")))
    for kind, dotted, text in entries:
        w = text_size(text, 14)[0] + 20
        sheet.box(x, y, w, 28, text, kind, dotted, size=14)
        x += w + 10
    if spec.get("caption"):
        sheet.text(0, y + (40 if entries else 0), spec["caption"], 16, "#495057")
    return sheet, warnings


def check(sheet, where):
    """What a reader would trip over. The layout avoids most of it, but not all."""
    out = []
    boxes = [s for s in sheet.shapes if s["t"] == "box"]
    solid = [b for b in boxes if b["heading"] is None]
    texts = [s for s in sheet.shapes if s["t"] == "text"]

    def overlap(a, b):
        return min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"]) > 3 and min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"]) > 3

    for i, t in enumerate(texts):
        for other in [*texts[i + 1:], *solid]:
            if overlap(t, other):
                out.append(f"the text {t['text']!r} covers {other['text']!r}")
    for line in sheet.shapes:
        if line["t"] != "line" or not line["arrow"]:
            continue
        for b in solid:
            if not any(b is e for e in line["ends"]) and any(
                    hits(p, q, (b["x"], b["y"], b["w"], b["h"])) for p, q in zip(line["points"], line["points"][1:])):
                out.append(f"an arrow crosses the box {b['text']!r}")
    arrows = [s for s in sheet.shapes if s["t"] == "line" and s["arrow"]]
    for one in arrows:
        for two in arrows:
            (x0, y0), (x1, y1) = one["points"][-1], two["points"][0]
            if abs(x0 - x1) < 8 and abs(y0 - y1) < 6 and one["ends"][1] and one["ends"][1] is two["ends"][0]:
                out.append(f"an arrow ends where another one starts, at the box {one['ends'][1]['text'] or one['ends'][1]['heading']!r}")
    if len(solid) > 30:
        out.append(f"{len(solid)} boxes are many for one sheet: move the inside of a group to its own sheet")
    if any(b["level"] > 2 for b in boxes):
        out.append("more than three levels of boxes are hard to read: move the inside of a group to its own sheet")
    marked = any(b["point"] for b in boxes) or any(s.get("color") == RED for s in sheet.shapes)
    if not marked:
        out.append("nothing is marked as the point to look at (\"point\": true, or the kind \"point\")")
    x0, _, x1, _ = sheet.bounds()
    if x1 - x0 > 2200:
        out.append("the sheet is very wide: use fewer columns, or shorter texts")
    return [f"{where}: {o}" for o in dict.fromkeys(out)]


# ---- writers ----

def excalidraw(shapes):
    elements, ids = [], {}

    def element(kind, x, y, w, h, **extra):
        n = len(elements) + 1
        e = {"id": f"e{n}", "type": kind, "x": x, "y": y, "width": w, "height": h, "angle": 0, "strokeColor": INK,
             "backgroundColor": "transparent", "fillStyle": "solid", "strokeWidth": 2, "strokeStyle": "solid", "roughness": 1,
             "opacity": 100, "groupIds": [], "frameId": None, "roundness": None, "seed": n * 7919, "version": 1,
             "versionNonce": n * 104729, "isDeleted": False, "boundElements": [], "updated": 1, "link": None, "locked": False}
        e.update(extra)
        elements.append(e)
        return e

    def write(x, y, text, size, color, groups, box=None):
        w, h = text_size(text, size)
        if box:
            x, y = box["x"] + (box["width"] - w) / 2, box["y"] + (box["height"] - h) / 2
        e = element("text", x, y, w, h, strokeColor=color, groupIds=groups, text=text, originalText=text, fontSize=size, fontFamily=8,
                    textAlign="center" if box else "left", verticalAlign="middle" if box else "top",
                    containerId=box["id"] if box else None, lineHeight=LINE, autoResize=True)
        if box:
            box["boundElements"].append({"id": e["id"], "type": "text"})

    for s in shapes:
        if s["t"] == "text":
            write(s["x"], s["y"], s["text"], s["size"], s["color"], s["groups"])
        elif s["t"] == "box":
            box = element("rectangle", s["x"], s["y"], s["w"], s["h"], groupIds=s["groups"], roundness={"type": 3},
                          strokeColor=RED if s["point"] else INK, strokeStyle="dotted" if s["check"] else "solid",
                          strokeWidth=1 if s["heading"] is not None and not s["point"] else 2, backgroundColor=fill(s))
            ids[id(s)] = box
            if s["text"]:
                write(0, 0, s["text"], s["size"], INK, s["groups"], box)
    for s in shapes:
        if s["t"] != "line":
            continue
        x, y = s["points"][0]
        points = [[px - x, py - y] for px, py in s["points"]]
        w, h = (max(p[i] for p in points) - min(p[i] for p in points) for i in (0, 1))
        e = element("arrow" if s["arrow"] else "line", x, y, w, h, strokeColor=s["color"], strokeWidth=s["width"],
                    strokeStyle="dashed" if s["dashed"] else "solid", points=points, lastCommittedPoint=None, startBinding=None,
                    endBinding=None, startArrowhead=None, endArrowhead="arrow" if s["arrow"] else None,
                    roundness={"type": 2} if s["curve"] else None)
        for end, key in zip(s["ends"], ("startBinding", "endBinding")):
            box = ids.get(id(end))
            if box:
                e[key] = {"elementId": box["id"], "focus": 0, "gap": 5}
                box["boundElements"].append({"id": e["id"], "type": "arrow"})
    return {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": elements,
            "appState": {"viewBackgroundColor": "#ffffff", "gridSize": None}, "files": {}}


def fill(s):
    if s["heading"] is not None and s["kind"] == "other":
        return "#ffffff" if s["level"] == 0 else "#f8f9fa"
    return FILL[s["kind"]]


def svg(sheet):
    """A preview for a browser. Excalidraw draws the real thing."""
    rnd = random.Random(7)
    x0, y0, x1, y1 = sheet.bounds()
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0 - 30:.0f} {y0 - 30:.0f} {x1 - x0 + 60:.0f} {y1 - y0 + 60:.0f}" '
           f'font-family="\'Comic Shanns\',Excalifont,\'Comic Neue\',\'Comic Sans MS\',cursive">'
           f'<rect x="{x0 - 30:.0f}" y="{y0 - 30:.0f}" width="100%" height="100%" fill="#fff"/>']

    def words(x, y, text, size, color, anchor="start"):
        for i, row in enumerate(text.split("\n")):
            out.append(f'<text x="{x:.1f}" y="{y + (i + .82) * size * LINE:.1f}" font-size="{size}" fill="{color}" '
                       f'text-anchor="{anchor}">{escape(row)}</text>')

    def wobble(v, by=1.1):
        return v + rnd.uniform(-by, by)

    for s in sheet.shapes:
        if s["t"] == "box":
            x, y, w, h, r = s["x"], s["y"], s["w"], s["h"], min(10, s["h"] / 4)
            color, dots = RED if s["point"] else INK, ' stroke-dasharray="2 5"' if s["check"] else ""
            for turn in range(1 if s["check"] else 2):
                a, b, c, d = wobble(x), wobble(y), wobble(x + w), wobble(y + h)
                path = f"M{a + r:.1f} {b:.1f}L{c - r:.1f} {wobble(b):.1f}Q{c:.1f} {b:.1f} {c:.1f} {b + r:.1f}L{wobble(c):.1f} {d - r:.1f}" \
                       f"Q{c:.1f} {d:.1f} {c - r:.1f} {d:.1f}L{a + r:.1f} {wobble(d):.1f}Q{a:.1f} {d:.1f} {a:.1f} {d - r:.1f}L{wobble(a):.1f} {b + r:.1f}Q{a:.1f} {b:.1f} {a + r:.1f} {b:.1f}Z"
                out.append(f'<path d="{path}" fill="{fill(s) if not turn else "none"}" stroke="{color}" stroke-width="1.1"{dots}/>')
            if s["text"]:
                words(x + w / 2, y + (h - text_size(s["text"], s["size"])[1]) / 2, s["text"], s["size"], INK, "middle")
        elif s["t"] == "text":
            words(s["x"], s["y"], s["text"], s["size"], s["color"])
        else:
            p = s["points"]
            if s["curve"] and len(p) == 3:
                cx, cy = (2 * p[1][i] - (p[0][i] + p[2][i]) / 2 for i in (0, 1))
                path, before = f"M{p[0][0]:.1f} {p[0][1]:.1f}Q{cx:.1f} {cy:.1f} {p[2][0]:.1f} {p[2][1]:.1f}", (cx, cy)
            else:
                path, before = "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in p), p[-2]
            dots = ' stroke-dasharray="7 6"' if s["dashed"] else ""
            if s["arrow"]:
                (ex, ey), dx, dy = p[-1], p[-1][0] - before[0], p[-1][1] - before[1]
                size = (dx * dx + dy * dy) ** .5 or 1
                dx, dy = dx / size * 13, dy / size * 13
                path += f"M{ex - dx - dy * .45:.1f} {ey - dy + dx * .45:.1f}L{ex:.1f} {ey:.1f}L{ex - dx + dy * .45:.1f} {ey - dy - dx * .45:.1f}"
            out.append(f'<path d="{path}" fill="none" stroke="{s["color"]}" stroke-width="{s["width"]}"{dots} stroke-linecap="round" stroke-linejoin="round"/>')
    return "\n".join([*out, "</svg>\n"])


# ---- a local Excalidraw ----

EDITORS = (("VS Code", ".vscode", "code"), ("VS Code Insiders", ".vscode-insiders", "code-insiders"), ("Cursor", ".cursor", "cursor"))


def local_viewers(folder):
    """Each Excalidraw on this machine that can open a file in the folder: (name, command)."""
    found = []
    for name, home, command in EDITORS:
        if shutil.which(command) and any((Path.home() / home / "extensions").glob("pomdtr.excalidraw-editor-*")):
            found.append((f"{name}, with its Excalidraw extension", [command]))
    for parent in [folder, *folder.parents]:
        if (parent / ".obsidian/plugins/obsidian-excalidraw-plugin").is_dir():
            found.append((f"Obsidian, with its Excalidraw plugin, in the vault {parent}", None))
            break
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("drawing", nargs="?", help="the description, a JSON file")
    parser.add_argument("--out", help="the .excalidraw file (default: next to the description)")
    parser.add_argument("--open", action="store_true", help="open the drawing in a local Excalidraw, if there is one")
    parser.add_argument("--find", action="store_true", help="only say which local Excalidraw this machine has")
    args = parser.parse_args()
    if args.find:
        found = local_viewers(Path(args.drawing or ".").expanduser().resolve())
        print("\n".join(f"Local: {name}" for name, _ in found) or "Local: none found")
        return 0
    if not args.drawing:
        parser.error("give the description, or --find")
    source = Path(args.drawing).expanduser()
    out = Path(args.out).expanduser() if args.out else source.with_suffix(".excalidraw")
    if out.suffix != ".excalidraw":
        parser.error("--out must end in .excalidraw")
    try:
        spec = json.loads(source.read_text(encoding="utf-8"))
        if not isinstance(spec, dict):
            raise Problem("the description must be an object")
        whole, warnings, y = Sheet(), [], 0
        for i, one in enumerate(spec.get("sheets") or [spec], 1):
            sheet, more = one_sheet(one, f"sheet {i}")
            warnings += more
            whole.add(sheet, 0, y, f"p{i}-")
            y = whole.bounds()[3] + 150
    except (Problem, json.JSONDecodeError, OSError) as e:
        print(f"Cannot draw: {e}", file=sys.stderr)
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(excalidraw(whole.shapes), indent=1, ensure_ascii=False), encoding="utf-8")
    preview = out.with_suffix(".svg")
    preview.write_text(svg(whole), encoding="utf-8")
    print(f"Drawing: {out}\nPreview: {preview}")
    for w in warnings:
        print(f"Look at: {w}")
    found = local_viewers(out.resolve().parent)
    for name, _ in found:
        print(f"Local: {name}")
    if not found:
        print("Local: none found")
    if args.open:
        command = next((c for _, c in found if c), None)
        if command:
            subprocess.run([*command, str(out.resolve())], check=False)
            print(f"Opened with: {command[0]}")
        else:
            print("Not opened: no editor with an Excalidraw extension")
    return 0


if __name__ == "__main__":
    sys.exit(main())
