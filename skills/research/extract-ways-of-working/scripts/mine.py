#!/usr/bin/env python3
"""The bookkeeping of the extract-ways-of-working skill: what to read, what exists, what holds.

  mine.py plan <doc or folder>... --out DIR   list the documents, and which still need a note
  mine.py skills --out DIR [--root DIR]...    list the skills on this machine
  mine.py check --out DIR [ID]...             check the notes against their documents, and the cards
  mine.py collect --out DIR                   write index.md, takeaways.tsv and mentions.tsv from the notes
  mine.py count --out DIR                     count the sources behind each group of takeaways
  mine.py report --out DIR                    check report.md, keep the item numbers, list the takeaways left over

It reads the documents and writes only in DIR. It needs Python 3.9 and no packages.
"""

import argparse
import bisect
import csv
import html
import json
import os
import re
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

TEXT = {".md", ".markdown", ".mdx", ".txt", ".rst", ".adoc", ".org", ".html", ".htm", ".vtt", ".srt"}
GENERIC = {"transcript", "readme", "index"}
SKIP_DIRS = {"node_modules", "vendor", "__pycache__"}
UNFINISHED = {"draft", "drafts", "deprecated", "in-progress"}
SOURCE_FIELDS = ["id", "status", "batch", "words", "author", "title", "url", "path"]
SKILL_FIELDS = ["name", "description", "source", "path"]
TAKEAWAY_FIELDS = ["ref", "improves", "goal", "form", "stage", "basis", "detail", "fit", "overlap", "what they do", "action"]
MENTION_FIELDS = ["mention", "kind", "stage", "documents", "installed", "card", "for", "seen in"]
FORMS, BASES = {"skill", "factory", "practice", "tool", "model"}, {"does", "advises", "inferred"}
ITEM_FIELDS = ("key", "goal", "improves", "what they do", "why it works", "research", "build or adopt", "done when",
               "already here", "my inference", "open questions", "evidence")
LEFT_OVER = "## The other takeaways"
CARD_FACTS = ("what it is", "what it does", "how to try it", "status and maturity")
IMPROVES, DETAILS = {"daily", "understanding"}, {"concrete", "abstract"}
STAGES = {"design", "coding", "review", "testing", "release", "operations", "all"}
FITS, OVERLAPS, VERDICTS = {"high", "medium", "low"}, {"none", "partial", "covered"}, {"rich", "some", "little"}

MARKER = re.compile(r"^[\[(]?((?:\d{1,2}:)?\d{1,2}:\d{2})(?:[.,]\d+)?[\])]?(?=\s|$)")
REF = re.compile(r"\[((?:\d{1,2}:)?\d{1,2}:\d{2}|L\d+)\]\(<?([^)>]*)>?\)")
WORD = re.compile(r"[^\W_]+")


def one_line(text, limit=None):
    text = " ".join(str(text).split())
    return text if limit is None or len(text) <= limit else text[: limit - 1].rstrip() + "…"


def seconds(stamp):
    total = 0
    for part in stamp.split(":"):
        total = total * 60 + int(part)
    return total


def read_tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def write_tsv(path, fields, rows):
    lines = ["\t".join(fields)] + ["\t".join(one_line(r[k]) for k in fields) for r in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def need(path, command):
    if not path.exists():
        sys.exit(f"{path} is missing: run `{command}` first")
    return path


# --- documents ---------------------------------------------------------------


class Document:
    """The words of a document, each with its line and the last timestamp before it."""

    def __init__(self, path):
        self.lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
        is_html = Path(path).suffix.lower() in {".html", ".htm"}
        self.words, self.where = [], []
        stamp, self.stamps = None, []
        for number, line in enumerate(self.lines, 1):
            marker = MARKER.match(line)
            if marker:
                stamp = seconds(marker.group(1))
                self.stamps.append(stamp)
                line = line[marker.end():]
            if is_html:
                line = html.unescape(re.sub(r"<[^>]+>", " ", line))
            for word in words_of(line):
                self.words.append(word)
                self.where.append((number, stamp))
        self.stamps.sort()
        self.positions = defaultdict(list)
        for i, word in enumerate(self.words):
            self.positions[word].append(i)

    def find(self, text):
        """Each (line, timestamp) where the words of text start, in order and unbroken."""
        wanted = words_of(text)
        if not wanted:
            return []
        n = len(wanted)
        return [self.where[i] for i in self.positions.get(wanted[0], []) if self.words[i : i + n] == wanted]

    def matches(self, ref, place):
        line, stamp = place
        if ref.startswith("L"):
            return abs(int(ref[1:]) - line) <= 3
        if stamp is None:
            return False
        at = bisect.bisect_right(self.stamps, seconds(ref)) - 1
        return at >= 0 and self.stamps[at] == stamp


def words_of(text):
    text = re.sub(r"['’`]", "", text.lower())
    return WORD.findall(text)


def place_name(place):
    line, stamp = place
    if stamp is None:
        return f"L{line}"
    return f"{stamp // 3600:02}:{stamp // 60 % 60:02}:{stamp % 60:02}"


def header(path):
    """Title, author and URL, from the first lines of a document."""
    head = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()[:40]
    found = {"title": "", "author": "", "url": ""}
    for line in head:
        m = re.match(r"^\W*(title|author|channel|by|url|source|link)\s*:\W*?\s*[\"']?(\S.*?)[\"']?\s*$", line, re.I)
        if m:
            key = {"channel": "author", "by": "author", "source": "url", "link": "url"}.get(m.group(1).lower(), m.group(1).lower())
            if key != "url" or m.group(2).startswith("http"):
                found[key] = found[key] or m.group(2)
        elif line.startswith("# ") and not found["title"]:
            found["title"] = line[2:]
    return found


def documents(inputs):
    """(path, name) of each text document, and a count of the files left out."""
    found, skipped = [], Counter()
    for given in inputs:
        root = Path(given).expanduser().resolve()
        if root.is_file():
            generic = root.stem.lower() in GENERIC
            found.append((root, root.parent.name if generic else root.stem))
        elif root.is_dir():
            for folder, dirs, files in os.walk(root):
                dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in SKIP_DIRS)
                for file in sorted(files):
                    path = Path(folder, file)
                    if path.suffix.lower() not in TEXT:
                        skipped[path.suffix or path.name] += 1
                        continue
                    parts = list(path.relative_to(root).with_suffix("").parts)
                    if len(parts) > 1 and parts[-1].lower() in GENERIC:
                        parts.pop()
                    found.append((path, "__".join(parts)))
        else:
            sys.exit(f"no such file or folder: {root}")
    return list(dict(found).items()), skipped


def plan(args):
    out = Path(args.out).expanduser().resolve()
    notes = out / "notes"
    notes.mkdir(parents=True, exist_ok=True)
    found, skipped = documents(args.inputs)
    found = [(p, n) for p, n in found if out not in p.parents]
    rows, used = [], set()
    for path, name in found:
        base = re.sub(r"[^\w.-]+", "-", name) or "document"
        ident, n = base, 2
        while ident in used:
            ident, n = f"{base}-{n}", n + 1
        used.add(ident)
        note, info = notes / f"{ident}.md", header(path)
        fresh = note.exists() and note.stat().st_mtime >= path.stat().st_mtime
        rows.append({
            "id": ident, "status": "done" if fresh else "pending", "batch": "-",
            "words": len(path.read_text(encoding="utf-8", errors="replace").split()),
            "author": info["author"], "title": info["title"] or ident, "url": info["url"], "path": path,
        })
    sizes = []  # the words in each batch
    for row in rows:
        if row["status"] == "pending":
            free = (i for i, size in enumerate(sizes) if size + row["words"] <= args.batch_words)
            i = next(free, len(sizes))
            if i == len(sizes):
                sizes.append(0)
            sizes[i] += row["words"]
            row["batch"] = i + 1
    write_tsv(out / "sources.tsv", SOURCE_FIELDS, rows)
    pending = [r for r in rows if r["status"] == "pending"]
    print(f"{len(rows)} documents, {len(pending)} need a note: {sum(r['words'] for r in pending):,} words in {len(sizes)} batches")
    if skipped:
        print("left out: " + ", ".join(f"{n} x {ext}" for ext, n in skipped.most_common()))
    for r in rows:
        print(f"{r['status']:7} batch {r['batch']:>3} {r['words']:>7,}  {r['id']}  {one_line(r['title'], 80)}")


# --- skills ------------------------------------------------------------------


def frontmatter(path):
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    fields, key = {}, None
    if lines[:1] != ["---"]:
        return fields
    for line in lines[1:]:
        if line == "---":
            break
        m = re.match(r"^([\w-]+):\s*(.*)$", line)
        if m:
            key = m.group(1)
            fields[key] = "" if m.group(2) in {">", "|", ">-", "|-"} else m.group(2).strip("\"'")
        elif key:
            fields[key] += " " + line.strip()
    return fields


def skill_roots(extra):
    home = Path.home()
    roots = [("user", home / d) for d in (".claude/skills", ".agents/skills", ".codex/skills")]
    registry = home / ".claude/plugins/installed_plugins.json"
    if registry.exists():
        for name, installs in json.loads(registry.read_text(encoding="utf-8")).get("plugins", {}).items():
            roots += [("plugin " + name.split("@")[0], Path(i["installPath"])) for i in installs if i.get("installPath")]
    roots += [("project", Path.cwd() / d) for d in ("skills", ".claude/skills", ".agents/skills")]
    return roots + [("given", Path(r).expanduser().resolve()) for r in extra]


def skills(args):
    out = Path(args.out).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    target, rows, counts = out / "skills.tsv", {}, Counter()
    for source, root in skill_roots(args.root):
        if source == "given" and not root.is_dir():
            sys.exit(f"no such folder: {root}")
        for folder, dirs, files in os.walk(root, followlinks=True):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and d != ".git")
            if "SKILL.md" not in files:
                continue
            dirs[:] = []
            path = Path(folder, "SKILL.md")
            fields = frontmatter(path)
            name = fields.get("name") or path.parent.name
            unfinished = UNFINISHED & set(path.relative_to(root).parts)
            label = source + (" (unfinished)" if unfinished else "")
            counts[label] += 1
            if name not in rows:
                rows[name] = {"name": name, "source": label, "path": path,
                              "description": one_line(fields.get("description") or "(no description)", 300)}
            elif label not in rows[name]["source"].split(", "):
                rows[name]["source"] += ", " + label
    if target.exists():  # the agent adds the skills that only its session lists
        for row in read_tsv(target):
            if row["source"] == "session":
                rows.setdefault(row["name"], row)
    write_tsv(target, SKILL_FIELDS, [rows[k] for k in sorted(rows)])
    print(f"{len(rows)} skills in {target}")
    print("found: " + (", ".join(f"{n} {label}" for label, n in counts.items()) or "none"))


# --- notes -------------------------------------------------------------------


def parse_note(path):
    """The fields, the mentions and the takeaways of a note, as written."""
    note = {"fields": {}, "short": [], "mentions": [], "takeaways": []}
    target, section = note["fields"], ""
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("### "):
            takeaway = {"slug": line[4:].strip(), "fields": {}, "quotes": []}
            note["takeaways"].append(takeaway)
            target = takeaway["fields"]
        elif line.startswith("## "):
            section, target = line[3:].strip().lower(), {}
        elif line.startswith(">") and section.startswith("takeaways") and note["takeaways"]:
            note["takeaways"][-1]["quotes"].append(line[1:].strip())
        elif section.startswith("in short") and line.startswith("- "):
            note["short"].append(line[2:])
        elif section.startswith("mentions") and line.startswith("- "):
            note["mentions"].append(line[2:])
        else:
            m = re.match(r"^- ([A-Z][\w ]*):\s*(.*)$", line)
            if m:
                target[m.group(1).lower()] = m.group(2)
    return note


def parse_mention(entry):
    """A line `**name** (right name) | kind | stage | `command` | for what [ref](link)`, or None."""
    parts, ref = [p.strip() for p in entry.split(" | ", 4)], REF.search(entry)
    name = re.match(r"\*\*(.+?)\*\*\s*(?:\((.+)\))?", parts[0])
    if len(parts) < 5 or not name or not ref:
        return None
    right = name.group(2) if not re.match(r"unclear", name.group(2) or "unclear", re.I) else name.group(1)
    return {"heard": name.group(1), "name": right, "kind": parts[1], "stage": parts[2],
            "command": parts[3].strip("`"), "for": parts[4][: parts[4].rfind("[" + ref.group(1))].strip(), "ref": ref}


def choice(fields, key):
    m = re.match(r"\W*(\w+)", fields.get(key, ""))
    return m.group(1).lower() if m else ""


def check_place(document, text, ref, link, url, what):
    """The problems of one quoted text with its reference."""
    problems, start = [], None
    for piece in re.split(r"\.\.\.|…|\[[^\]]*\]", text):
        if not words_of(piece):
            continue
        places = document.find(piece)
        if not places:
            return [f'{what}: not in the document: "{one_line(piece, 90)}"']
        if start is None:
            start = places
    if start is None:
        return [f"{what}: empty"]
    if not any(document.matches(ref, place) for place in start):
        problems.append(f"{what}: reference {ref} is wrong, the words are at {', '.join(place_name(p) for p in start[:4])}")
    t = re.search(r"[?&#]t=(\d+)", link)
    if t and ":" in ref and int(t.group(1)) != seconds(ref):
        problems.append(f"{what}: the link opens at {t.group(1)} s, but {ref} is {seconds(ref)} s")
    if ":" in ref and url and not link.startswith(url):
        problems.append(f"{what}: the link does not open {url}")
    return problems


def check_note(path, source, known):
    note, document, problems = parse_note(path), Document(source["path"]), []
    if choice(note["fields"], "verdict") not in VERDICTS:
        problems.append("Verdict must be rich, some or little")
    if not note["fields"].get("about"):
        problems.append("About is missing")
    if not note["short"]:
        problems.append("In short is missing")
    for point in note["short"]:
        ref = REF.search(point)
        if not ref or (":" in ref.group(1) and seconds(ref.group(1)) not in document.stamps):
            problems.append(f'In short: needs the [reference](link) of a paragraph: "{one_line(point, 60)}"')
    for entry in note["mentions"]:
        mention = parse_mention(entry)
        if not mention:
            if not entry.lower().startswith("none"):
                problems.append(f'Mentions: needs **name** | kind | stage | `command` or - | what for [reference](link): "{one_line(entry, 60)}"')
            continue
        if mention["stage"] not in STAGES:
            problems.append(f"Mention {mention['name']}: the stage must be one of {', '.join(sorted(STAGES))}")
        ref = mention["ref"]
        problems += check_place(document, mention["heard"], ref.group(1), ref.group(2), source["url"], f"Mention {mention['heard']}")
    for takeaway in note["takeaways"]:
        slug, fields = takeaway["slug"], takeaway["fields"]
        if not re.fullmatch(r"[a-z0-9-]+", slug):
            problems.append(f"{slug}: the heading must be a short name in lower case with hyphens")
        for key, allowed in (("improves", IMPROVES), ("form", FORMS), ("stage", STAGES), ("basis", BASES), ("detail", DETAILS),
                             ("fit", FITS), ("overlap", OVERLAPS)):
            if choice(fields, key) not in allowed:
                problems.append(f"{slug}: {key.capitalize()} must start with one of {', '.join(sorted(allowed))}")
        for key in ("goal", "what they do", "why it works", "my inference", "action"):
            if not fields.get(key):
                problems.append(f"{slug}: {key.capitalize()} is missing")
        names = re.findall(r"`([^`]+)`", fields.get("overlap", ""))
        problems += [f"{slug}: Overlap names `{n}`, which is not in skills.tsv" for n in names if n not in known]
        if choice(fields, "overlap") in {"partial", "covered"} and not names:
            problems.append(f"{slug}: Overlap must name the skill in backticks")
        if not takeaway["quotes"]:
            problems.append(f"{slug}: no quote")
        for quote in takeaway["quotes"]:
            text, ref = re.match(r"[\"“](.+)[\"”]", quote), REF.search(quote)
            if not (text and ref):
                problems.append(f'{slug}: a quote needs "words" and a [reference](link): {one_line(quote, 60)}')
            elif len(words_of(text.group(1))) < 5:
                problems.append(f"{slug}: a quote of fewer than 5 words proves little: {one_line(quote, 60)}")
            else:
                problems += check_place(document, text.group(1), ref.group(1), ref.group(2), source["url"], slug)
    slugs = Counter(w["slug"] for w in note["takeaways"])
    problems += [f"{s}: used for {n} takeaways" for s, n in slugs.items() if n > 1]
    return note, problems


def check_card(path):
    """A card says what it found and where, or that it found nothing."""
    text = path.read_text(encoding="utf-8")
    fields = {m.group(1).lower(): m.group(2) for m in re.finditer(r"^- ([A-Z][\w ]*):[ \t]*(.*)$", text, re.M)}
    problems = [f"the section {h} is missing" for h in ("## The source said", "## The research found", "## My inference", "## A deeper look must answer")
                if h not in text.splitlines()]
    identified = choice(fields, "identified")
    if identified not in {"sure", "likely", "no"}:
        problems.append("Identified must start with sure, likely or no")
    if identified != "no" and not fields.get("pitch"):
        problems.append("Pitch is missing")
    for key in CARD_FACTS if identified != "no" else ():
        value = fields.get(key, "")
        if not re.search(r"\]\(<?https?://", value) and "not found" not in value.lower():
            problems.append(f'{key.capitalize()} needs a [link](https://...) to where it was found, or "not found"')
    return problems


def load(out):
    sources = {r["id"]: r for r in read_tsv(need(out / "sources.tsv", "plan"))}
    return sources, [i for i in sources if (out / "notes" / f"{i}.md").exists()]


def check(args):
    out = Path(args.out).expanduser().resolve()
    sources, written = load(out)
    known = {r["name"] for r in read_tsv(need(out / "skills.tsv", "skills"))}
    failed = 0
    for ident in args.ids or written:
        if ident not in sources:
            sys.exit(f"no document with the id {ident} in sources.tsv")
        if ident not in written:
            print(f"FAIL {ident}: no note")
            failed += 1
            continue
        note, problems = check_note(out / "notes" / f"{ident}.md", sources[ident], known)
        failed += bool(problems)
        print(f"{'FAIL' if problems else 'ok  '} {ident}: {len(note['takeaways'])} takeaways, {sum(len(w['quotes']) for w in note['takeaways'])} quotes, {len(note['mentions'])} mentions")
        for problem in problems:
            print(f"     - {problem}")
    for card in [] if args.ids else sorted((out / "cards").glob("*.md")):
        problems = check_card(card)
        failed += bool(problems)
        print(f"{'FAIL' if problems else 'ok  '} cards/{card.name}")
        for problem in problems:
            print(f"     - {problem}")
    if not args.ids:
        print(f"{len(written)} of {len(sources)} documents have a note")
    sys.exit(1 if failed else 0)


# --- merge -------------------------------------------------------------------


def installed(command):
    """Only what a look at PATH can prove. The agent checks the rest."""
    if command in {"", "-"}:
        return "no command to look for"
    path = shutil.which(command)
    return f"yes, {path}" if path else f"no `{command}` on PATH"


def collect(args):
    out = Path(args.out).expanduser().resolve()
    sources, written = load(out)
    index = ["# Index of the documents", "", "| Document | Verdict | Takeaways | About |", "|---|---|---|---|"]
    takeaways, mentions = [], {}
    for ident, source in sources.items():
        title = source["title"].replace("|", "\\|")
        if ident not in written:
            index.append(f"| {title} | no note yet | | |")
            continue
        note = parse_note(out / "notes" / f"{ident}.md")
        about = one_line(note["fields"].get("about", "")).replace("|", "\\|")
        index.append(f"| [{title}](<notes/{ident}.md>) | {choice(note['fields'], 'verdict')} | {len(note['takeaways'])} | {about} |")
        for takeaway in note["takeaways"]:
            f = takeaway["fields"]
            takeaways.append({"ref": f"{ident}#{takeaway['slug']}", **{k: choice(f, k) for k in ("improves", "form", "stage", "basis", "detail", "fit")},
                         "goal": one_line(f.get("goal", ""), 60),
                         "overlap": " ".join([choice(f, "overlap"), *re.findall(r"`[^`]+`", f.get("overlap", ""))]), "what they do": one_line(f.get("what they do", ""), 140),
                         "action": one_line(f.get("action", ""), 140)})
        for mention in filter(None, map(parse_mention, note["mentions"])):
            row = mentions.setdefault("-".join(words_of(mention["name"])), {
                "mention": mention["name"], "kind": mention["kind"], "stage": mention["stage"], "seen in": [], "command": "-", "for": mention["for"]})
            if ident not in row["seen in"]:
                row["seen in"].append(ident)
            if row["command"] in {"", "-"}:
                row["command"] = mention["command"]
    for key, row in mentions.items():
        row["card"] = f"cards/{key}.md" if (out / "cards" / f"{key}.md").exists() else f"none yet, {key}"
    rows = [{**t, "documents": len(t["seen in"]), "seen in": " ".join(t["seen in"]), "installed": installed(t["command"]),
             "for": one_line(t["for"], 160)} for t in mentions.values()]
    (out / "index.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    write_tsv(out / "takeaways.tsv", TAKEAWAY_FIELDS, takeaways)
    write_tsv(out / "mentions.tsv", MENTION_FIELDS, sorted(rows, key=lambda r: (-r["documents"], r["mention"].lower())))
    print(f"{len(takeaways)} takeaways and {len(rows)} mentions from {len(written)} of {len(sources)} documents, in {out}")


def count(args):
    out = Path(args.out).expanduser().resolve()
    takeaways = {r["ref"]: r for r in read_tsv(need(out / "takeaways.tsv", "collect"))}
    sources, _ = load(out)
    grouped = out / "groups.txt"  # no file: no two takeaways are the same
    lines = grouped.read_text(encoding="utf-8").splitlines() if grouped.exists() else []
    groups, member_of, problems = {}, {}, []
    for number, line in enumerate(lines, 1):
        if not line.strip() or line.startswith("#"):
            continue
        name, _, refs = line.partition("=")
        name, refs = name.strip(), refs.split()
        if name in groups:
            problems.append(f"line {number}: the group {name} is there twice")
        groups[name] = refs
        for ref in refs:
            if ref not in takeaways:
                problems.append(f"line {number}: no takeaway {ref} in takeaways.tsv")
            elif ref in member_of:
                problems.append(f"line {number}: {ref} is also in {member_of[ref]}")
            member_of[ref] = name
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    alone = [ref for ref in takeaways if ref not in member_of]
    groups.update({ref: [ref] for ref in alone})
    rows = []
    for name, refs in groups.items():
        idents = {r.split("#")[0] for r in refs}
        members = [takeaways[r] for r in refs]
        rows.append({
            "takeaway": name, "documents": len(idents),
            "authors": len({sources[i]["author"] or i for i in idents}),
            **{b: sum(m["basis"] == b for m in members) for b in ("does", "advises", "inferred")},
            "concrete": sum(m["detail"] == "concrete" for m in members),
            "fit": ", ".join(f"{n} {f}" for f, n in Counter(m["fit"] for m in members).most_common()),
            "overlap": ", ".join(sorted({n for m in members for n in re.findall(r"`([^`]+)`", m["overlap"])})) or "-",
        })
    rows.sort(key=lambda r: -r["documents"])
    fields = ["takeaway", "documents", "authors", "does", "advises", "inferred", "concrete", "fit", "overlap"]
    write_tsv(out / "counts.tsv", fields, rows)
    print((out / "counts.tsv").read_text(encoding="utf-8"), end="")
    print(f"\n{len(takeaways)} takeaways in {len(rows)} groups; {len(alone)} are in no group and count alone")


def left_over(out, text, counts):
    """A table of each takeaway that the report does not name by its key, so that nothing disappears."""
    takeaways = {r["ref"]: r for r in read_tsv(need(out / "takeaways.tsv", "collect"))}
    groups = out / "groups.txt"
    members = dict(re.findall(r"^([^#=\n]+?)\s*=\s*(.+)$", groups.read_text(encoding="utf-8"), re.M)) if groups.exists() else {}
    rows = []
    for row in counts:
        key = row["takeaway"]
        if re.search(rf"(?<![\w#-]){re.escape(key)}(?![\w-])", text):
            continue
        refs = members.get(key, key).split()
        t = takeaways[refs[0]]
        links = " ".join(f"[{i}](<notes/{i}.md>)" for i in dict.fromkeys(r.split("#")[0] for r in refs))
        cells = [key, t["goal"], f"{t['form']}, {t['stage']}", row["documents"], t["fit"], t["detail"], t["overlap"], t["what they do"]]
        rows.append((sorted(FITS, key=("high", "medium", "low").index).index(t["fit"]),
                     "| " + " | ".join(c.replace("|", "\\|") for c in cells) + f" | {links} |"))
    head = "| Key | Goal | Form, stage | Documents | Fit | Detail | Overlap | What they do | Notes |\n" + "|---" * 9 + "|\n"
    return len(rows), head + "\n".join(line for _, line in sorted(rows, key=lambda r: r[0])) + "\n"


def report(args):
    out = Path(args.out).expanduser().resolve()
    counts = read_tsv(need(out / "counts.tsv", "count"))
    keys = {r["takeaway"] for r in counts}
    text = need(out / "report.md", "write the report").read_text(encoding="utf-8")
    kept = out / "items.tsv"  # each number that was given once, so that "item 3" never changes its meaning
    number_of = {r["key"]: r["item"] for r in read_tsv(kept)} if kept.exists() else {}
    sources, _ = load(out)
    documents = {}
    problems, seen = [], {}
    for block in re.split(r"^(?=### Item )", text, flags=re.M)[1:]:
        block = re.split(r"^## ", block, flags=re.M)[0]
        heading = re.match(r"### Item (\d+): \S", block)
        if not heading:
            problems.append(f'the heading must be "### Item <number>: <what to do>": {one_line(block.splitlines()[0], 60)}')
            continue
        number = heading.group(1)
        fields = {m.group(1).lower(): m.group(2) for m in re.finditer(r"^- \*{0,2}([A-Z][\w ]*):\*{0,2}[ \t]*(.*)$", block, re.M)}
        problems += [f"item {number}: {k.capitalize()} is missing" for k in ITEM_FIELDS if not fields.get(k)]
        if not re.search(r"^\s*1\. \S", block, re.M):
            problems.append(f"item {number}: no numbered steps")
        if not REF.search(fields.get("what they do", "")):
            problems.append(f"item {number}: What they do has no reference to the source")
        for quote, ref, link in re.findall(r'"([^"]+)"[^"\[]*\[((?:\d{1,2}:)?\d{1,2}:\d{2}|L\d+)\]\(<?([^)>]+)', block):
            source = next((s for s in sources.values() if link.startswith((s["url"] or s["path"], s["path"]))), None)
            if not source:
                problems.append(f"item {number}: no document for the link {link}")
                continue
            document = documents.setdefault(source["id"], Document(source["path"]))
            problems += check_place(document, quote, ref, link, source["url"], f"item {number}")
        for link in re.findall(r"\]\(<?((?:notes|cards)/[^)>#]+)", block):
            if not (out / link).exists():
                problems.append(f"item {number}: {link} does not exist")
        key = fields.get("key", "").strip("` ")
        if key and key not in keys:
            problems.append(f"item {number}: the key {key} is not in counts.tsv")
        if number in seen:
            problems.append(f"item {number}: the number is there twice")
        elif number_of.get(key, number) != number:
            problems.append(f"item {number}: {key} is item {number_of[key]} since an earlier report, keep that number")
        elif key not in number_of and number in number_of.values():
            problems.append(f"item {number}: the number belongs to an item of an earlier report, take the next free one")
        seen[number] = key
    if not seen:
        problems.append("no items")
    if text.count(LEFT_OVER) != 1:
        problems.append(f'the last section must be "{LEFT_OVER}"; the script fills it')
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    text = text[: text.index(LEFT_OVER)]
    left, table = left_over(out, text, counts)
    (out / "report.md").write_text(f"{text}{LEFT_OVER}\n\n{table}", encoding="utf-8")
    print(f"ok: {len(seen)} items; {left} takeaways are in no other section, and are in the last table")
    number_of.update({key: number for number, key in seen.items()})
    write_tsv(kept, ["item", "key"], [{"item": n, "key": k} for k, n in sorted(number_of.items(), key=lambda x: int(x[1]))])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, run in (("plan", plan), ("skills", skills), ("check", check), ("collect", collect), ("count", count),
                      ("report", report)):
        command = commands.add_parser(name)
        command.add_argument("--out", required=True, help="the folder of the run")
        command.set_defaults(run=run)
        if name == "plan":
            command.add_argument("inputs", nargs="+")
            command.add_argument("--batch-words", type=int, default=25_000)
        elif name == "skills":
            command.add_argument("--root", action="append", default=[], help="one more folder with skills")
        elif name == "check":
            command.add_argument("ids", nargs="*", help="only these documents; use -- before an id that starts with -")
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
