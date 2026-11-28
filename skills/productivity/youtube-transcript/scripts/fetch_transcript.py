#!/usr/bin/env python3
"""Download the transcript of a YouTube video as a clean Markdown file.

Usage: fetch_transcript.py URL --out-dir DIR [--lang CODE]

Writes DIR/<video id>/transcript.md and prints its path. If the file is
already there, it prints the path and downloads nothing.

Needs yt-dlp on PATH. Uses only the Python standard library.
"""

import argparse
import json
import os
import subprocess
import sys

# A paragraph ends at a sentence end after SOFT seconds, or at any caption
# break after HARD seconds. Automatic captions often have no punctuation.
SOFT_SECONDS = 30
HARD_SECONDS = 60


def run_yt_dlp(args):
    cmd = ["yt-dlp", "--no-update", "--no-warnings", *args]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
    except FileNotFoundError:
        sys.exit("yt-dlp is not installed. Install it, then try again.")
    if result.returncode != 0:
        sys.exit("yt-dlp failed:\n" + result.stderr.strip())
    return result.stdout


def pick_track(meta, lang):
    """Return (kind, code) of the best caption track, or None.

    Order: captions that a person wrote, then the automatic captions in the
    spoken language. Automatic translations come last, because they are a
    machine translation of a machine transcript.
    """
    manual = meta.get("subtitles") or {}
    auto = meta.get("automatic_captions") or {}
    manual.pop("live_chat", None)

    wanted = lang or meta.get("language") or "en"
    base = wanted.split("-")[0]

    for code in (wanted, base):
        if code in manual:
            return "manual", code
    for code in manual:
        if code.split("-")[0] == base:
            return "manual", code
    for code in (f"{wanted}-orig", f"{base}-orig", wanted, base):
        if code in auto:
            return "auto", code
    if not lang:
        if manual:
            return "manual", next(iter(manual))
        orig = [c for c in auto if c.endswith("-orig")]
        if orig:
            return "auto", orig[0]
    return None


def stamp(ms):
    s = int(ms // 1000)
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def paragraphs(json3):
    """Join the caption events into paragraphs of 30 to 60 seconds."""
    out = []
    start = None
    words = []
    for event in json3.get("events", []):
        segs = event.get("segs")
        if not segs:
            continue
        text = "".join(seg.get("utf8", "") for seg in segs).replace("\n", " ").strip()
        if not text:
            continue
        t = event.get("tStartMs", 0)
        if start is None:
            start = t
        words.append(text)
        age = t - start
        if age >= HARD_SECONDS * 1000 or (age >= SOFT_SECONDS * 1000 and text[-1:] in ".?!"):
            out.append((start, " ".join(words)))
            start, words = None, []
    if words:
        out.append((start, " ".join(words)))
    return out


def main():
    parser = argparse.ArgumentParser(description="Download the transcript of a YouTube video.")
    parser.add_argument("url")
    parser.add_argument("--out-dir", required=True, help="folder that holds one subfolder per video")
    parser.add_argument("--lang", help="caption language code, for example en or de")
    opts = parser.parse_args()

    meta = json.loads(run_yt_dlp(["-J", "--skip-download", opts.url]))
    if meta.get("_type") == "playlist":
        sys.exit("This URL is a playlist. Give the URL of one video.")

    # The data root in the init file is written with ~, and a quoted "~/..."
    # reaches us unexpanded.
    video_dir = os.path.join(os.path.expanduser(opts.out_dir), meta["id"])
    target = os.path.join(video_dir, "transcript.md")
    if os.path.exists(target):
        print(target)
        return

    track = pick_track(meta, opts.lang)
    if track is None:
        sys.exit("This video has no captions in the requested language.")
    kind, code = track

    os.makedirs(video_dir, exist_ok=True)
    sub_flag = "--write-subs" if kind == "manual" else "--write-auto-subs"
    run_yt_dlp([
        "--skip-download", sub_flag,
        "--sub-langs", code, "--sub-format", "json3",
        "-o", os.path.join(video_dir, "captions.%(ext)s"),
        opts.url,
    ])
    caption_file = os.path.join(video_dir, f"captions.{code}.json3")
    if not os.path.exists(caption_file):
        sys.exit("yt-dlp did not write the caption file. YouTube may limit requests; wait and try again.")
    with open(caption_file, encoding="utf-8") as f:
        body = paragraphs(json.load(f))

    lines = [
        f"# {meta.get('title', meta['id'])}",
        "",
        f"- URL: {meta.get('webpage_url', opts.url)}",
        f"- Channel: {meta.get('channel') or meta.get('uploader', 'unknown')}",
        f"- Uploaded: {meta.get('upload_date', 'unknown')}",
        f"- Duration: {stamp((meta.get('duration') or 0) * 1000)}",
        f"- Captions: {code}, {'written by a person' if kind == 'manual' else 'automatic (speech recognition)'}",
    ]
    chapters = meta.get("chapters") or []
    if chapters:
        lines += ["", "## Chapters", ""]
        lines += [f"- [{stamp(c['start_time'] * 1000)}] {c['title']}" for c in chapters]
    if meta.get("description"):
        lines += ["", "## Description", "", meta["description"].strip()]
    lines += ["", "## Transcript", ""]
    for start, text in body:
        lines += [f"[{stamp(start)}] {text}", ""]

    with open(target, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(target)


if __name__ == "__main__":
    main()
