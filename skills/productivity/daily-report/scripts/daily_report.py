#!/usr/bin/env python3
"""Collect one day of work and render it as the daily report table.

Two subcommands:

  collect  Read Claude Code and Codex session transcripts, the notes vault and
           the user's GitHub activity for one local day. Print JSON.
  render   Merge the collected JSON with the session rows the agent wrote and
           print the final markdown report.

Everything here is read-only: it never writes to the sessions, the vault or
GitHub. Standard library only, so it runs wherever python3 does.
"""

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

SOURCES = [
    # (key in collected JSON, Source column value, name on the Skipped line)
    ("claude", "Claude session", "Claude sessions"),
    ("codex", "Codex session", "Codex sessions"),
    ("github", "GitHub", "GitHub"),
    ("notes", "Notes vault", "Notes vault"),
]
SESSION_SOURCES = {"Claude session", "Codex session"}

PROMPT_CHARS = 300
REPLY_CHARS = 300
MAX_REPLIES = 3
MAX_PROMPTS = 12


# ---------------------------------------------------------------- time window

def day_window(date_text):
    """Local midnight to next local midnight for the given YYYY-MM-DD."""
    day = dt.date.fromisoformat(date_text) if date_text else dt.date.today()
    start = dt.datetime.combine(day, dt.time()).astimezone()
    end = dt.datetime.combine(day + dt.timedelta(days=1), dt.time()).astimezone()
    return day, start, end


def parse_ts(value):
    if not value:
        return None
    try:
        if isinstance(value, (int, float)):
            return dt.datetime.fromtimestamp(value / 1000 if value > 1e11 else value,
                                             dt.timezone.utc)
        return dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def heading_date(day):
    return f"{WEEKDAYS[day.weekday()]} {day.day} {MONTHS[day.month - 1]} {day.year}"


def tilde(path):
    home = str(Path.home())
    path = str(path)
    return "~" + path[len(home):] if path == home or path.startswith(home + "/") else path


def touched_in(path, start):
    try:
        return path.stat().st_mtime >= start.timestamp()
    except OSError:
        return False


# ---------------------------------------------------------------- projects

def git(cwd, *args):
    try:
        out = subprocess.run(["git", "-C", cwd, *args], capture_output=True,
                             text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def github_repo_from_url(url):
    m = re.search(r"github\.com[:/]+([^/]+/[^/]+?)(?:\.git)?/?$", url or "")
    return m.group(1) if m else None


class Projects:
    """Turns a working directory into a project name.

    Worktrees (treehouse pools, no-mistakes runs, ...) resolve to the main
    checkout's directory name, so all work on one repo groups together.
    GitHub repos map to the same local name when a session shows the link.
    """

    def __init__(self):
        self.by_cwd = {}
        self.local_name_for_repo = {}
        self.learned = False

    def resolve(self, cwd):
        if not cwd:
            return {"project": "-", "repo": None}
        if cwd in self.by_cwd:
            return self.by_cwd[cwd]
        info = self._resolve(cwd)
        self.by_cwd[cwd] = info
        return info

    def _resolve(self, cwd):
        path = Path(cwd)
        if path == Path.home():
            return {"project": "-", "repo": None}
        if not path.is_dir():
            # a removed worktree or temp dir: the name is only a guess
            return {"project": path.name or "-", "repo": None, "project_known": False}
        common = git(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
        if not common:
            return {"project": path.name, "repo": None, "project_known": False}
        repo = github_repo_from_url(git(cwd, "remote", "get-url", "origin"))
        common = Path(common)
        bare = common.name != ".git"
        local = None if bare else common.parent.name
        if local and repo:
            self.local_name_for_repo.setdefault(repo, local)
        return {"project": local, "repo": repo, "project_known": True,
                "fallback": common.name.removesuffix(".git")}

    def finish(self, items):
        """Fill names that were only resolvable after every session was seen."""
        for item in items:
            fallback = item.pop("fallback", None)
            if item.get("project"):
                continue
            repo = item.get("repo")
            item["project"] = (self.local_name_for_repo.get(repo)
                               or (repo.split("/")[1] if repo else None)
                               or fallback or "-")

    def name_for_repo(self, repo):
        if repo not in self.local_name_for_repo and not self.learned:
            self.learn_from_claude_history()
        return self.local_name_for_repo.get(repo) or repo.split("/")[1]

    def learn_from_claude_history(self):
        """Learn local names of repos that had no session today.

        Each Claude Code project folder holds sessions from one directory;
        the newest one's cwd is enough to find the checkout behind it.
        """
        self.learned = True
        for folder in claude_root().glob("*"):
            newest = max(folder.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, default=None)
            for n, record in enumerate(read_jsonl(newest) if newest else ()):
                if record.get("cwd"):
                    self.resolve(record["cwd"])
                    break
                if n > 50:
                    break


# ---------------------------------------------------------------- sessions

def clip(text, limit):
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"


def text_blocks(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content
                         if isinstance(b, dict) and b.get("type") in ("text", "input_text", "output_text"))
    return ""


def clean_prompt(text):
    """Drop harness noise; keep what the person (or their supervisor) typed."""
    text = text.strip()
    if not text:
        return None
    m = re.search(r"<command-name>(.*?)</command-name>", text, re.S)
    if m:
        args = re.search(r"<command-args>(.*?)</command-args>", text, re.S)
        return f"{m.group(1).strip()} {args.group(1).strip() if args else ''}".strip()
    if text.startswith("<"):
        # task notifications, local command output, system reminders,
        # environment context, injected instructions
        return None
    return text


def new_session(tool, session_id, path):
    return {"tool": tool, "session_id": session_id, "file": tilde(path),
            "cwd": None, "branches": [], "title": None, "first_at": None,
            "last_at": None, "prompt_count": 0, "prompts": [], "last_replies": []}


def note_prompt(session, text):
    session["prompt_count"] += 1
    prompts = session["prompts"]
    clipped = clip(text, PROMPT_CHARS)
    if len(prompts) < MAX_PROMPTS:
        prompts.append(clipped)
    else:
        # keep the first prompts (what the work was) and the latest (where it ended)
        prompts[MAX_PROMPTS // 2:] = prompts[MAX_PROMPTS // 2 + 1:] + [clipped]


def note_reply(session, text):
    # the last few replies say where the work ended up
    session["last_replies"] = (session["last_replies"] + [clip(text, REPLY_CHARS)])[-MAX_REPLIES:]


def note_time(session, ts):
    stamp = ts.astimezone().strftime("%H:%M")
    session["first_at"] = session["first_at"] or stamp
    session["last_at"] = stamp


def read_jsonl(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                try:
                    record = json.loads(line)
                except ValueError:
                    continue
                if isinstance(record, dict):
                    yield record
    except OSError:
        return


def claude_session(path, start, end):
    s = new_session("claude", path.stem, path)
    active = False
    for r in read_jsonl(path):
        if r.get("type") == "ai-title" and r.get("aiTitle"):
            s["title"] = r["aiTitle"]
        if r.get("type") == "custom-title" and r.get("customTitle"):
            s["title"] = r["customTitle"]
        ts = parse_ts(r.get("timestamp"))
        if not ts or not (start <= ts < end) or r.get("isSidechain"):
            continue
        if r.get("cwd"):
            s["cwd"] = r["cwd"]
        branch = r.get("gitBranch")
        if branch and branch != "HEAD" and branch not in s["branches"]:
            s["branches"].append(branch)
        kind = r.get("type")
        msg = r.get("message") or {}
        if kind == "user" and not r.get("isMeta") and not r.get("toolUseResult"):
            prompt = clean_prompt(text_blocks(msg.get("content")))
            if prompt:
                active = True
                note_time(s, ts)
                note_prompt(s, prompt)
        elif kind == "assistant":
            reply = text_blocks(msg.get("content")).strip()
            if reply:
                active = True
                note_time(s, ts)
                note_reply(s, reply)
    return s if active else None


def claude_root():
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"


def collect_claude(start, end, projects):
    root = claude_root()
    if not root.is_dir():
        return {"status": "unavailable", "reason": f"no Claude Code session directory at {tilde(root)}"}
    sessions = []
    for path in sorted(root.glob("*/*.jsonl")):
        if touched_in(path, start):
            s = claude_session(path, start, end)
            if s:
                sessions.append(s)
    return finish_sessions(sessions, projects)


def codex_titles(home):
    titles = {}
    for r in read_jsonl(home / "session_index.jsonl"):
        sid = r.get("id") or r.get("session_id")
        name = r.get("thread_name") or r.get("name") or r.get("title")
        if sid and name:
            titles[sid] = name
    return titles


def codex_session(path, start, end, titles):
    s = new_session("codex", path.stem, path)
    active = False
    typed = []      # event_msg user_message: what the person typed
    raw_user = []   # response_item user messages, used only if no typed ones
    for r in read_jsonl(path):
        # newer rollouts wrap each line as {timestamp, type, payload}
        p = r.get("payload") if isinstance(r.get("payload"), dict) else r
        kind = r.get("type")
        if kind == "session_meta" or (p.get("cwd") and p.get("id") and not p.get("role")):
            s["session_id"] = p.get("id") or s["session_id"]
            s["cwd"] = p.get("cwd") or s["cwd"]
            branch = (p.get("git") or {}).get("branch")
            if branch and branch not in s["branches"]:
                s["branches"].append(branch)
            continue
        if kind == "turn_context" and p.get("cwd"):
            s["cwd"] = p["cwd"]
        ts = parse_ts(r.get("timestamp") or p.get("timestamp"))
        if not ts or not (start <= ts < end):
            continue
        ptype = p.get("type")
        if ptype == "user_message" and p.get("message"):
            prompt = clean_prompt(p["message"])
            if prompt:
                typed.append((ts, prompt))
        elif ptype == "message" and p.get("role") == "user":
            prompt = clean_prompt(text_blocks(p.get("content")))
            if prompt:
                raw_user.append((ts, prompt))
        elif (ptype == "agent_message" and p.get("message")) or \
                (ptype == "message" and p.get("role") == "assistant"):
            reply = (p.get("message") or text_blocks(p.get("content"))).strip()
            if reply:
                active = True
                note_time(s, ts)
                note_reply(s, reply)
    for ts, prompt in typed or raw_user:
        active = True
        note_time(s, ts)
        note_prompt(s, prompt)
    s["title"] = titles.get(s["session_id"])
    return s if active else None


def collect_codex(start, end, projects):
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    dirs = [d for d in (home / "sessions", home / "archived_sessions") if d.is_dir()]
    if not dirs:
        return {"status": "unavailable", "reason": f"no Codex session directory at {tilde(home / 'sessions')}"}
    titles = codex_titles(home)
    sessions = []
    for d in dirs:
        for path in sorted(d.rglob("*.jsonl")):
            if touched_in(path, start):
                s = codex_session(path, start, end, titles)
                if s:
                    sessions.append(s)
    return finish_sessions(sessions, projects)


def finish_sessions(sessions, projects):
    for s in sessions:
        s.update(projects.resolve(s["cwd"]))
        s["cwd"] = tilde(s["cwd"]) if s["cwd"] else None
    if not sessions:
        return {"status": "empty", "reason": "none found today", "items": []}
    return {"status": "ok", "items": sessions}


# ---------------------------------------------------------------- GitHub

def gh_json(*args):
    out = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip() or f"gh {' '.join(args)} failed")
    return json.loads(out.stdout or "null")


def gh_search(query):
    data = gh_json("api", "-X", "GET", "search/issues", "-f", f"q={query}", "-f", "per_page=100")
    return data.get("items", [])


def collect_github(start, end, projects):
    if not shutil.which("gh"):
        return {"status": "unavailable", "reason": "the GitHub CLI (gh) is not installed"}
    try:
        login = gh_json("api", "user")["login"]
    except Exception as exc:  # not logged in, offline, ...
        return {"status": "unavailable", "reason": f"gh is not usable ({clip(str(exc), 120)})"}

    window = f"{start.isoformat(timespec='seconds')}..{end.isoformat(timespec='seconds')}"
    found = {}   # (repo, number) -> item

    def item_for(repo, number, issue=None):
        key = (repo, number)
        if key not in found:
            issue = issue or gh_json("api", f"repos/{repo}/issues/{number}")
            found[key] = {"repo": repo, "number": number,
                          "kind": "PR" if issue.get("pull_request") else "issue",
                          "title": issue.get("title") or "", "url": issue.get("html_url"),
                          "actions": []}
        return found[key]

    def add(repo, number, action, issue=None):
        item = item_for(repo, number, issue)
        if action not in item["actions"]:
            item["actions"].append(action)

    def repo_of(issue):
        return issue["repository_url"].split("/repos/", 1)[1]

    def in_window(stamp):
        ts = parse_ts(stamp)
        return bool(ts and start <= ts < end)

    try:
        for issue in gh_search(f"author:{login} created:{window}"):
            add(repo_of(issue), issue["number"], "opened", issue)
        for issue in gh_search(f"author:{login} is:pr merged:{window}"):
            add(repo_of(issue), issue["number"], "merged", issue)
        for issue in gh_search(f"author:{login} is:issue closed:{window}"):
            add(repo_of(issue), issue["number"], "closed", issue)
        # search can only say "reviewed or commented at some point and updated
        # today", so each hit is checked for a review or comment made today
        for issue in gh_search(f"reviewed-by:{login} updated:{window}"):
            repo = repo_of(issue)
            reviews = gh_json("api", f"repos/{repo}/pulls/{issue['number']}/reviews?per_page=100")
            if any(r.get("user", {}).get("login") == login and in_window(r.get("submitted_at"))
                   for r in reviews):
                add(repo, issue["number"], "reviewed", issue)
        for issue in gh_search(f"commenter:{login} updated:{window}"):
            repo = repo_of(issue)
            since = start.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            comments = gh_json("api", f"repos/{repo}/issues/{issue['number']}/comments?since={since}&per_page=100")
            if any(c.get("user", {}).get("login") == login and in_window(c.get("created_at"))
                   for c in comments):
                add(repo, issue["number"], "commented on", issue)
        # the events feed catches what search misses: merging or closing
        # someone else's PR or issue, and very fresh activity search has not
        # indexed yet
        events = gh_json("api", f"users/{login}/events?per_page=100")
        for event in events:
            if not in_window(event.get("created_at")):
                continue
            payload, repo = event.get("payload") or {}, event["repo"]["name"]
            number = payload.get("number") or (payload.get("pull_request") or {}).get("number") \
                or (payload.get("issue") or {}).get("number")
            action, etype = payload.get("action"), event.get("type")
            if not number:
                continue
            if etype == "PullRequestEvent":
                if action == "closed" and (payload.get("pull_request") or {}).get("merged"):
                    action = "merged"
                if action in ("opened", "merged", "closed", "reopened"):
                    add(repo, number, action)
            elif etype == "IssuesEvent" and action in ("opened", "closed", "reopened"):
                add(repo, number, action)
            elif etype == "PullRequestReviewEvent":
                add(repo, number, "reviewed")
            elif etype in ("IssueCommentEvent", "PullRequestReviewCommentEvent") and action == "created":
                add(repo, number, "commented on")
    except Exception as exc:
        return {"status": "unavailable", "reason": f"GitHub query failed ({clip(str(exc), 120)})"}

    items = sorted(found.values(), key=lambda i: (i["repo"], i["number"]))
    for item in items:
        if "merged" in item["actions"] and "closed" in item["actions"]:
            item["actions"].remove("closed")
        item["project"] = projects.name_for_repo(item["repo"])
    if not items:
        return {"status": "empty", "reason": "no PR or issue activity today", "items": [], "login": login}
    return {"status": "ok", "items": items, "login": login}


# ---------------------------------------------------------------- notes vault

def birth_time(path):
    st = path.stat()
    born = getattr(st, "st_birthtime", None)
    if born:
        return born
    try:  # GNU stat knows the birth time on Linux filesystems that record it
        out = subprocess.run(["stat", "-c", "%W", str(path)], capture_output=True, text=True, timeout=5)
        value = int(out.stdout.strip())
        return value or None
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def collect_notes(start, end, vault):
    if not vault:
        return {"status": "unavailable", "reason": "$AGENT_NOTES_DIR is unset", "needs_vault_path": True}
    root = Path(vault).expanduser()
    if not root.is_dir():
        return {"status": "unavailable", "reason": f"vault {tilde(root)} does not exist"}
    notes = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]   # .obsidian, .trash, .git
        for name in filenames:
            if not name.endswith(".md"):
                continue
            path = Path(dirpath, name)
            mtime = path.stat().st_mtime
            if not (start.timestamp() <= mtime < end.timestamp()):
                continue
            born = birth_time(path)
            rel = path.relative_to(root)
            notes.append({"name": path.stem, "path": rel.with_suffix("").as_posix(),
                          "folder": rel.parent.as_posix() if rel.parent != Path(".") else "",
                          "created": bool(born and start.timestamp() <= born < end.timestamp()),
                          "modified_at": dt.datetime.fromtimestamp(mtime).astimezone().strftime("%H:%M")})
    # Obsidian links by name; it needs the path only when two notes share one
    names = [n["name"] for n in notes]
    for n in notes:
        n["display"] = n["path"] if names.count(n["name"]) > 1 else n["name"]
        n["wikilink"] = f"[[{n['display']}]]"
        n["project"] = "-"
    notes.sort(key=lambda n: n["path"])
    if not notes:
        return {"status": "empty", "reason": "no notes created or edited today", "items": [], "vault": tilde(root)}
    return {"status": "ok", "items": notes, "vault": tilde(root)}


# ---------------------------------------------------------------- commands

def cmd_collect(args):
    day, start, end = day_window(args.date)
    projects = Projects()
    wanted = set(args.only.split(",")) if args.only else {k for k, _, _ in SOURCES}
    vault = args.vault or os.environ.get("AGENT_NOTES_DIR")
    out = {"date": day.isoformat(), "heading": f"# Daily report - {heading_date(day)}",
           "window": [start.isoformat(timespec="seconds"), end.isoformat(timespec="seconds")],
           "sources": {}}
    for key, _, _ in SOURCES:
        if key not in wanted:
            continue
        if key == "claude":
            out["sources"][key] = collect_claude(start, end, projects)
        elif key == "codex":
            out["sources"][key] = collect_codex(start, end, projects)
        elif key == "notes":
            out["sources"][key] = collect_notes(start, end, vault)
    for key in ("claude", "codex"):
        projects.finish(out["sources"].get(key, {}).get("items", []))
    if "github" in wanted:   # last, so session checkouts name the repos
        out["sources"]["github"] = collect_github(start, end, projects)
    json.dump(out, sys.stdout, indent=1, ensure_ascii=False)
    print()


def github_what(item):
    actions = [a for a in ("opened", "reviewed", "commented on", "merged", "closed", "reopened")
               if a in item["actions"]]
    verbs = actions[0] if len(actions) == 1 else ", ".join(actions[:-1]) + " and " + actions[-1]
    title = f' "{item["title"]}"' if item["title"] else ""
    return f"{verbs[0].upper()}{verbs[1:]} {item['kind']} #{item['number']}{title}"


def cell(text):
    return re.sub(r"\s+", " ", str(text)).replace("|", "\\|").strip() or "-"


def cmd_render(args):
    collected = json.loads(Path(args.collected).read_text())
    session_rows = json.loads(Path(args.rows).read_text()) if args.rows else []
    order = {source: i for i, (_, source, _) in enumerate(SOURCES)}
    rows = []
    for i, row in enumerate(session_rows):
        if row.get("source") not in SESSION_SOURCES:
            sys.exit(f"row {i}: source must be one of {sorted(SESSION_SOURCES)}, got {row.get('source')!r}")
        if not row.get("what"):
            sys.exit(f"row {i}: 'what' is empty")
        rows.append((row.get("project") or "-", row["what"], row["source"], "-", i))
    sources = collected["sources"]
    for n, item in enumerate(sources.get("github", {}).get("items", [])):
        rows.append((item["project"], github_what(item), "GitHub", item["url"], n))
    for n, note in enumerate(sources.get("notes", {}).get("items", [])):
        verb = "Created" if note["created"] else "Edited"
        rows.append((note.get("project") or "-", f'{verb} note "{note["display"]}"', "Notes vault", note["wikilink"], n))

    # by project (no project last), then by source, then in the order given
    rows.sort(key=lambda r: (r[0] == "-", r[0].lower(), order[r[2]], r[4]))
    table = [["Project", "What", "Source", "Link"]] + [[cell(c) for c in r[:4]] for r in rows]
    widths = [max(len(line[c]) for line in table) for c in range(4)]

    def line(cells):
        return "| " + " | ".join(c.ljust(w) for c, w in zip(cells, widths)) + " |"

    out = [collected["heading"], "", line(table[0]),
           "|" + "|".join("-" * (w + 2) for w in widths) + "|"]
    out += [line(r) for r in table[1:]]

    used = {r[2] for r in rows}
    skipped = []
    for key, source, label in SOURCES:
        info = sources.get(key)
        if info is None:
            skipped.append(f"{label} (not collected in this run)")
        elif source not in used:
            reason = info.get("reason") if info.get("status") != "ok" else "nothing worth reporting today"
            skipped.append(f"{label} ({reason})")
    out += ["", "Skipped: " + ("; ".join(skipped) if skipped else "none")]
    print("\n".join(out))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("collect", help="gather one day of activity as JSON")
    c.add_argument("--date", help="local day as YYYY-MM-DD (default: today)")
    c.add_argument("--vault", help="notes vault path (default: $AGENT_NOTES_DIR)")
    c.add_argument("--only", help="comma list of sources: claude,codex,github,notes")
    c.set_defaults(func=cmd_collect)
    r = sub.add_parser("render", help="print the report from collected JSON and session rows")
    r.add_argument("collected", help="file written by 'collect'")
    r.add_argument("rows", nargs="?", help="JSON list of session rows: {project, what, source}")
    r.set_defaults(func=cmd_render)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
