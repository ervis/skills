#!/usr/bin/env python3
"""Turn a trace file into an interactive flame graph and a text summary.

Usage: trace_to_report.py TRACE.json [--out FILE.html]

Reads the Chrome Trace Event format: complete events ("X"), and begin and end
pairs ("B", "E"). references/trace-format.md has the fields. Writes one HTML
file with no network access (default: next to the trace) and prints a summary.
Uses only the Python standard library.
"""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

TIMED = set("BEX")
KNOWN = {"id", "parent", "labels", "container", "wait", "layer", "detail", "input", "result", "error", "note", "startedBy"}


def read_events(path):
    """Return (complete events, thread names, header, ignored events by type)."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except OSError as error:
        sys.exit("Cannot read the trace: %s" % error)
    except ValueError as error:
        sys.exit("%s is not valid JSON: %s" % (path, error))
    events = data if isinstance(data, list) else data.get("traceEvents") if isinstance(data, dict) else None
    if not isinstance(events, list):
        sys.exit("%s is not a trace: it has no traceEvents list." % path)
    header = data.get("otherData") if isinstance(data, dict) else None
    threads, spans, open_, ignored = {}, [], defaultdict(list), defaultdict(int)
    timed = []
    for event in events:
        phase = event.get("ph") if isinstance(event, dict) else None
        if phase == "M" and event.get("name") == "thread_name":
            threads[event.get("pid"), event.get("tid")] = str((event.get("args") or {}).get("name", ""))
        elif phase == "X" and str(event.get("name")).startswith("Total ") and "avg ms" in (event.get("args") or {}):
            ignored["totals of clang"] += 1  # sums of other spans, not spans: they would count that time again
        elif phase in TIMED and isinstance(event.get("ts"), (int, float)):
            timed.append(event)
        elif phase != "M":
            ignored[str(phase)] += 1
    for event in sorted(timed, key=lambda e: e["ts"]):  # stable, so a pair at one time keeps its order
        stack = open_[event.get("pid"), event.get("tid")]
        if event["ph"] == "X":
            spans.append({**event, "dur": max(0, event.get("dur") or 0)})
        elif event["ph"] == "B":
            stack.append(event)
        elif stack:
            begin = stack.pop()
            spans.append({**begin, "dur": event["ts"] - begin["ts"],
                          "args": {**(begin.get("args") or {}), **(event.get("args") or {})}})
        else:
            ignored["E without B"] += 1
    unclosed = sum(len(stack) for stack in open_.values())
    if unclosed:
        ignored["B without E"] += unclosed
    if not spans:
        sys.exit("%s has no spans with a start and a duration." % path)
    return spans, threads, header if isinstance(header, dict) else {}, dict(ignored)


def normalise(events, threads):
    """Events to spans with a parent and their own time. Times are ms after the first start."""
    zero = min(e["ts"] for e in events)
    spans, by_id = [], {}
    for event in events:
        args = event.get("args") if isinstance(event.get("args"), dict) else {}
        where = event.get("pid"), event.get("tid")
        labels = args.get("labels") if isinstance(args.get("labels"), dict) else {}
        span = {"name": str(event.get("name") or "?"), "kind": str(event.get("cat") or "span"),
                "start": event["ts"] - zero, "dur": event["dur"], "end": event["ts"] - zero + event["dur"],
                "parent": None, "thread": where, "labels": {str(k): str(v) for k, v in labels.items()},
                "more": {k: v for k, v in args.items() if k not in KNOWN}}
        for key in ("container", "wait", "error"):
            span[key] = bool(args.get(key))
        span["layer"] = args["layer"] if isinstance(args.get("layer"), int) else 0
        for key in ("detail", "input", "result", "note"):
            value = args.get(key)
            span[key] = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False) if value else ""
        span["started_by"], span["given_parent"] = args.get("startedBy"), args.get("parent")
        if isinstance(args.get("id"), (int, str)):
            by_id[args["id"]] = len(spans)
        spans.append(span)

    explicit = len(by_id) == len(spans)
    if explicit:
        for index, span in enumerate(spans):
            span["parent"] = by_id.get(span["given_parent"])
            seen, up = {index}, span["parent"]
            while up is not None:
                if up in seen:
                    sys.exit("The parents of span %r make a circle." % span["name"])
                seen.add(up)
                up = spans[up]["parent"]
    else:  # a span belongs to the one that contains it in its thread
        lanes = defaultdict(list)
        for index, span in enumerate(spans):
            lanes[span["thread"]].append(index)
        for lane in lanes.values():
            stack = []
            for index in sorted(lane, key=lambda i: (spans[i]["start"], -spans[i]["dur"])):
                while stack and (spans[stack[-1]]["end"] <= spans[index]["start"] and spans[index]["dur"]
                                 or spans[stack[-1]]["end"] < spans[index]["end"]):
                    stack.pop()
                spans[index]["parent"] = stack[-1] if stack else None
                stack.append(index)

    if not any(s["labels"] for s in spans) and len({s["thread"] for s in spans}) > 1:
        for span in spans:
            span["labels"] = {"Thread": threads.get(span["thread"]) or "thread %s" % (span["thread"][1],)}

    children = defaultdict(list)
    for index, span in enumerate(spans):
        span["started_by"] = by_id.get(span["started_by"]) if explicit else None
        if span["parent"] is not None:
            children[span["parent"]].append(span)
    for index, span in enumerate(spans):
        # Own time: not in a container, not a wait, and not the time that a child covers.
        inside = merge((max(c["start"], span["start"]), min(c["end"], span["end"])) for c in children[index])
        span["self"] = 0 if span["container"] or span["wait"] else span["dur"] - sum(b - a for a, b in inside)
    return spans


def merge(intervals):
    merged = []
    for start, end in sorted(i for i in intervals if i[1] > i[0]):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


def duration(us):
    ms = us / 1000
    if ms < 1000:
        return "%.3g ms" % ms if ms < 1 else "%d ms" % round(ms)
    if ms < 60000:
        return "%.1f s" % (ms / 1000)
    minutes, seconds = divmod(round(ms / 1000), 60)
    return "%d min %02d s" % (minutes, seconds) if minutes < 60 else "%d h %02d min" % divmod(round(ms / 60000), 60)


def one_line(text, limit=80):
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit - 1] + "…"


def summary(title, header, spans, ignored):
    wall, work = max(s["end"] for s in spans), sum(s["self"] for s in spans)
    busy = sum(b - a for a, b in merge((s["start"], s["end"]) for s in spans if s["self"]))
    share = lambda value: "%5.1f%%" % (100 * value / work) if work else "-"
    failed = [s for s in spans if s["error"]]
    out = [title] + ([str(header["source"])] if header.get("source") else [])
    out.append("From start to end %s, with work in %s of it" % (duration(wall), duration(busy)))
    out.append("Work %s, parallel work counted in full, %d spans, %d errors" % (duration(work), len(spans), len(failed)))

    def table(name, key, limit):
        groups = defaultdict(lambda: [0, 0, 0])
        for span in spans:
            if span["self"] and key(span):
                group = groups[key(span)]
                group[0] += span["self"]
                group[1] += 1
                group[2] = max(group[2], span["dur"])
        if groups:
            out.append("\nWork by %s" % name)
        ranked = sorted(groups.items(), key=lambda g: -g[1][0])
        for label, (total, count, longest) in ranked[:limit]:
            out.append("  %14s  %s  %s (%d, longest %s)" % (duration(total), share(total), one_line(label), count, duration(longest)))
        if len(ranked) > limit:
            out.append("  %14s  %s  %d more" % (duration(sum(g[1][0] for g in ranked[limit:])),
                                               share(sum(g[1][0] for g in ranked[limit:])), len(ranked) - limit))
    table("name", lambda s: s["name"], 10)
    table("kind", lambda s: s["kind"], 8)
    for label in dict.fromkeys(k for s in spans for k in s["labels"]):
        table(label, lambda s: s["labels"].get(label), 8)

    line = lambda s: "  %14s  at %s  %s" % (duration(s["dur"]), duration(s["start"]),
                                            one_line(s["name"] + ("  " + s["detail"] if s["detail"] else ""), 100))
    out.append("\nLongest spans with work of their own")
    out.extend(line(s) for s in sorted((s for s in spans if s["self"]), key=lambda s: -s["self"])[:5])
    if failed:
        out.append("\nErrors, the first %d" % min(5, len(failed)))
        out.extend(line(s) for s in sorted(failed, key=lambda s: s["start"])[:5])
    if ignored:
        out.append("\nLeft out, because they are not complete spans: "
                   + ", ".join("%s (%d)" % item for item in sorted(ignored.items())))
    return "\n".join(out)


def write_page(title, header, spans, path):
    kept = ("name", "kind", "parent", "layer", "container", "wait", "error", "labels", "detail", "input", "result",
            "note", "started_by", "more")
    started = header.get("startedAt")
    data = {"title": title, "source": str(header.get("source") or ""),
            "startedAt": started if isinstance(started, (int, float)) else None,
            "kinds": [str(k) for k in header["kinds"]] if isinstance(header.get("kinds"), list) else [],
            "spans": [{"start": s["start"] / 1000, "dur": s["dur"] / 1000, "self": s["self"] / 1000,
                       **{k: s[k] for k in kept if s[k] not in ("", None, False, 0, {}) or k == "parent"}} for s in spans]}
    # "<" must not end the script element.
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    head, tail = (Path(__file__).resolve().parent.parent / "assets" / "viewer.html").read_text(encoding="utf-8").split("/*DATA*/null")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(head + text + tail, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Turn a trace file into an interactive flame graph.")
    parser.add_argument("trace", metavar="TRACE.json")
    parser.add_argument("--out", metavar="FILE.html", help="default: next to the trace")
    args = parser.parse_args()
    source = Path(args.trace).expanduser()
    events, threads, header, ignored = read_events(source)
    spans = normalise(events, threads)
    name = source.name[:-5] if source.name.endswith(".json") else source.name
    title = one_line(str(header.get("title") or name), 120)
    out = Path(args.out).expanduser() if args.out else source.with_name(name.removesuffix(".trace") + ".flame.html")
    try:
        write_page(title, header, spans, out)
    except OSError as error:
        sys.exit("Cannot write the report: %s" % error)
    print(summary(title, header, spans, ignored))
    print("\nReport: %s" % out)


if __name__ == "__main__":
    main()
