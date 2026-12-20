#!/usr/bin/env python3
"""inspect-stack resolver: detect a project's stack from a few signal files and
installed tools, suggest the bundles that match, list what an enabled bundle
needs from the user, check what the agent really has (the doctor), bind one
provider to each capability, and record it all in the project's stack.lock.

No model is needed: the same inputs give the same result. Detection reads only
the files that bundle declarations name, never the whole project. Detection is
a hint: the user's word enables a bundle. This script installs nothing and
writes nothing into the project; the user runs each setup step.

Subcommands (the formats are in ../references/):
  resolve  detect, suggest, bind, and record the resolution (the default)
  decide   record the user's choice for a bundle: enable, decline, or later
  asks     list what a bundle needs from the user, in order, with the next one
  answer   record the user's answer to an ask, such as the path of a venv, or
           the project doc that says how to set it up
  docs     find the project's own setup steps for an ask, in its docs
  doctor   run the checks of the enabled bundles; print a checklist; record it
  check    record the result of a check that the agent ran, such as a query
           with the session's language-server tool, which a script cannot run
  use      record in the session which provider served a capability
  where    print the state paths for a project

Python 3.11 or later (for tomllib), standard library only.
"""

import argparse
import datetime as _dt
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

try:
    import tomllib
except ImportError:  # pragma: no cover
    sys.exit("inspect-stack needs Python 3.11 or later (for tomllib)")

RESOLVER_VERSION = "inspect-stack-resolver/1"
LOCK_FORMAT = "ezskills-stack-lock/1"
RESOLUTION_FORMAT = "ezskills-stack-resolution/1"
BUNDLE_FORMAT = "ezskills-bundle/1"
PINS_FORMAT = "ezskills-stack-pins/1"
SESSION_FORMAT = "ezskills-stack-session/1"

EXACTNESS = {"exact": 0, "partial": 1, "approximate": 2}
CHOICES = ("enable", "decline", "later")
STATUS_MARK = {"ok": "ok", "missing": "MISSING", "failed": "FAILED", "skipped": "skipped"}
# low -> high; the prompt is above all of them
LAYERS = ("home", "project", "project-local", "session")
SKIP_DIRS = {"draft", "deprecated", "in-progress", "node_modules", "__pycache__"}
MAX_SIGNAL_BYTES = 1 << 20
SESSION_MAX_AGE_S = 7 * 24 * 3600

SKILL_DIR = Path(__file__).resolve().parent.parent

Json = dict[str, Any]


# ---------------------------------------------------------------- small helpers

def now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_json(obj: Any) -> str:
    return sha256_bytes(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode())


def expand(path_text: str, base: Path | None = None) -> Path:
    """Expand ~ and $VARS. A relative path is relative to base when given."""
    p = Path(os.path.expandvars(os.path.expanduser(str(path_text))))
    if not p.is_absolute() and base is not None:
        p = base / p
    return p


def read_json(path: Path | None, default: Any = None) -> Any:
    if path is None:
        return default
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return default


def write_json_atomic(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(".%s.%d.tmp" % (path.name, os.getpid()))
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2)
        fh.write("\n")
    os.replace(tmp, path)


def git(project: Path, *args: str) -> str | None:
    try:
        out = subprocess.run(["git", "-C", str(project), *args], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", text).strip("-")


def remote_key(url: str) -> str:
    """git@github.com:apache/superset.git -> github.com-apache-superset"""
    u = re.sub(r"^[a-z+]+://", "", url.strip())
    u = re.sub(r"^[^@/]+@", "", u)
    u = re.sub(r"\.git$", "", u)
    return slug(u.replace(":", "/"))


def fill(text: str, placeholders: dict[str, str], quote: bool = False) -> str:
    """Replace {name} with its value, shell-quoted when quote is true."""
    def rep(m: re.Match) -> str:
        key = m.group(1)
        if key not in placeholders:
            return m.group(0)
        return shlex.quote(placeholders[key]) if quote else placeholders[key]
    return re.sub(r"\{([a-z_]+)\}", rep, text)


# ---------------------------------------------------------------- init file

def read_init(init_path: Path) -> tuple[dict[str, str], dict[str, str]]:
    """The `## global` keys and the `### inspect-stack` keys of the init file.
    A missing file gives empty dicts, so each default applies."""
    glob: dict[str, str] = {}
    skill: dict[str, str] = {}
    try:
        text = init_path.read_text(encoding="utf-8")
    except OSError:
        return glob, skill
    section = None
    for line in text.splitlines():
        if line.startswith("## "):
            section = "global" if line[3:].strip() == "global" else "other"
        elif line.startswith("### "):
            section = "skill" if line[4:].strip() == "inspect-stack" else "other"
        else:
            m = re.match(r"^\s*-\s*([A-Za-z0-9_.-]+)\s*:\s*(.+?)\s*$", line)
            if m and section == "global":
                glob[m.group(1)] = m.group(2)
            elif m and section == "skill":
                skill[m.group(1)] = m.group(2)
    return glob, skill


# ---------------------------------------------------------------- context

class Ctx:
    """What is fixed for one run: the project, its key, and the paths of each
    layer."""

    def __init__(self, args: argparse.Namespace):
        self.init_path = expand(args.init or os.environ.get("EZSKILLS_INIT") or "~/.ezskills/config/init.md")
        self.init_global, self.init_skill = read_init(self.init_path)

        given = Path(args.project or os.getcwd()).resolve()
        top = git(given, "rev-parse", "--show-toplevel")
        self.root = Path(top).resolve() if top else given
        remote = git(self.root, "remote", "get-url", "origin") if top else None
        self.key, self.key_source = (remote_key(remote), "git remote origin") if remote else (slug(str(self.root)), "path")

        projects = (args.projects or os.environ.get("EZSKILLS_PROJECTS")
                    or self.init_skill.get("projects") or "~/.ezskills/projects")
        self.projects = expand(projects)
        self.project_dir = self.projects / self.key
        self.lock_path = self.project_dir / "stack.lock"
        data = expand(args.data or self.init_global.get("data") or "~/.ezskills/data")
        self.home_pins_path = expand(self.init_skill.get("pins") or str(data / "inspect-stack" / "pins.json"))
        self.team_pins_path = self.root / ".ezskills" / "stack.toml"
        self.session = args.session
        self.session_path = (self.project_dir / "sessions" / (slug(self.session) + ".json")) if self.session else None

        roots = [expand(r) for r in (args.registry or [])]
        roots += [expand(r.strip()) for r in self.init_skill.get("registry", "").split(",") if r.strip()]
        if not args.registry_only:
            parent = SKILL_DIR.parent
            if parent.parent.name == "skills":  # the repo layout: skills/<bucket>/<skill>
                parent = parent.parent
            roots += [parent, expand("~/.claude/skills"), expand("~/.agents/skills")]
        self.registry_roots: list[Path] = []
        for r in roots:
            rr = r.resolve() if r.exists() else r
            if rr not in self.registry_roots:
                self.registry_roots.append(rr)

    def placeholders(self, values: dict[str, str]) -> dict[str, str]:
        """{project}, {home}, and each value that the user gave for a bundle,
        such as {venv}. A value that the user has not given stays as {name}."""
        ph = {"project": str(self.root), "home": str(Path.home())}
        ph.update({k: str(v) for k, v in values.items()})
        return ph


# ---------------------------------------------------------------- lock and layers

def load_lock(ctx: Ctx) -> Json:
    lock = read_json(ctx.lock_path) or {}
    lock.setdefault("format", LOCK_FORMAT)
    lock["project"] = {"key": ctx.key, "key_source": ctx.key_source}
    lock.setdefault("decisions", {})
    for k in ("bundles", "providers", "values", "docs"):
        lock["decisions"].setdefault(k, {})
    lock.setdefault("health", {})
    return lock


def load_layers(ctx: Ctx, lock: Json, prompt_pins: dict[str, str]) -> list[tuple[str, str | None, Json]]:
    """The pins of each layer, low -> high, with the prompt last."""
    team: Json = {}
    if ctx.team_pins_path.is_file():
        with open(ctx.team_pins_path, "rb") as fh:
            team = tomllib.load(fh)
    sess = read_json(ctx.session_path, {}) or {}
    return [
        ("home", str(ctx.home_pins_path), read_json(ctx.home_pins_path, {}) or {}),
        ("project", str(ctx.team_pins_path), team),
        ("project-local", str(ctx.lock_path), lock["decisions"]),
        ("session", str(ctx.session_path) if ctx.session_path else None, sess.get("pins", {})),
        ("prompt", None, {"providers": dict(prompt_pins)}),
    ]


def merge_layers(layers: list[tuple[str, str | None, Json]], warnings: list[str]) -> tuple[Json, Json, Json]:
    """A later layer overrides an earlier one, for each bundle, capability,
    and value. Each keeps the layer that set it."""
    choices: Json = {}
    pins: Json = {}
    values: Json = {}
    for name, _path, data in layers:
        for b, docs in (data.get("docs") or {}).items():  # kept under "docs:<bundle>"
            for k, v in (docs or {}).items():
                values.setdefault("docs:" + b, {})[k] = {"value": v, "layer": name}
        for b, vals in (data.get("values") or {}).items():
            for k, v in (vals or {}).items():
                values.setdefault(b, {})[k] = {"value": v, "layer": name}
        for b, rec in (data.get("bundles") or {}).items():
            rec = rec if isinstance(rec, dict) else {"choice": rec}
            if rec.get("choice") not in CHOICES:
                warnings.append("layer %s: bundle %s has an unknown choice %r" % (name, b, rec.get("choice")))
                continue
            choices[b] = dict(rec, layer=name)
        for cap, prov in (data.get("providers") or {}).items():
            pins[cap] = {"provider": prov, "layer": name}
    return choices, pins, values


def plain_values(values: Json, bundle: str) -> dict[str, str]:
    return {k: v["value"] for k, v in (values.get(bundle) or {}).items()}


# ---------------------------------------------------------------- registry

def discover(ctx: Ctx, warnings: list[str]) -> dict[str, Json]:
    """Find each bundle: a folder with SKILL.md and bundle.toml. The first
    registry root that holds a name wins. Adding a bundle edits nothing here."""
    found: dict[str, Json] = {}
    for root in ctx.registry_roots:
        if not root.is_dir():
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            depth = len(Path(dirpath).relative_to(root).parts)
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".") and depth < 3)
            if "SKILL.md" not in filenames or "bundle.toml" not in filenames:
                continue
            path = Path(dirpath) / "bundle.toml"
            try:
                raw = path.read_bytes()
                decl = tomllib.loads(raw.decode("utf-8"))
            except (OSError, ValueError) as exc:
                warnings.append("skipped %s: cannot parse (%s)" % (path, exc))
                continue
            if decl.get("format") != BUNDLE_FORMAT:
                warnings.append("skipped %s: format is not %s" % (path, BUNDLE_FORMAT))
                continue
            if decl.get("name") != Path(dirpath).name:
                warnings.append("skipped %s: name %r does not match its folder" % (path, decl.get("name")))
                continue
            if decl["name"] in found:
                continue
            decl["_dir"] = str(Path(dirpath).resolve())
            decl["_sha"] = sha256_bytes(raw)
            found[decl["name"]] = decl
    return found


# ---------------------------------------------------------------- signals

class SignalReader:
    """Evaluates signals, and remembers each file and tool that it looked at,
    so that the fingerprint covers exactly what detection read."""

    def __init__(self, root: Path, placeholders: dict[str, str] | None = None):
        self.root = root
        self.files: dict[str, str] = {}        # rel path -> sha256, "absent", "dir"
        self.globs: dict[str, list[str]] = {}  # pattern -> matches
        self.tools: dict[str, str | None] = {} # name -> path on PATH
        self.placeholders = placeholders or {}
        self._text: dict[str, str] = {}

    def _file_state(self, rel: str) -> str:
        if rel not in self.files:
            p = self.root / rel
            if p.is_dir():
                self.files[rel] = "dir"
            elif p.is_file():
                try:
                    with open(p, "rb") as fh:
                        data = fh.read(MAX_SIGNAL_BYTES)
                    self.files[rel] = sha256_bytes(data)
                    self._text[rel] = data.decode("utf-8", "replace")
                except OSError:
                    self.files[rel] = "unreadable"
            else:
                self.files[rel] = "absent"
        return self.files[rel]

    def tool(self, name: str) -> str | None:
        if name not in self.tools:
            self.tools[name] = shutil.which(name)
        return self.tools[name]

    def eval(self, sig: Any) -> tuple[bool, list[str]]:
        """(held, evidence): one line for each leaf signal that held, or why
        the signal did not hold."""
        if sig is None or sig is True or (isinstance(sig, dict) and sig.get("always")):
            return True, ["always"]
        if not isinstance(sig, dict):
            return False, ["bad signal %r" % (sig,)]
        if "any" in sig:
            ev: list[str] = []
            for s in sig["any"]:
                held, e = self.eval(s)
                if held:
                    ev += e
            return (True, ev) if ev else (False, ["none of %d signals held" % len(sig["any"])])
        if "all" in sig:
            ev = []
            for s in sig["all"]:
                held, e = self.eval(s)
                if not held:
                    return False, e
                ev += e
            return True, ev
        if "not" in sig:
            held, e = self.eval(sig["not"])
            return (not held), ["not (%s)" % "; ".join(e)]
        if "file" in sig:
            rel = sig["file"]
            if self._file_state(rel) == "absent":
                return False, ["%s is absent" % rel]
            text = self._text.get(rel, "")
            if "contains" in sig:
                ok = sig["contains"] in text
                return ok, ["%s %s %r" % (rel, "contains" if ok else "does not contain", sig["contains"])]
            if "matches" in sig:
                m = re.search(sig["matches"], text, re.MULTILINE)
                return bool(m), ["%s %s %r" % (rel, "matches" if m else "does not match", sig["matches"])]
            return True, ["%s exists" % rel]
        if "glob" in sig:
            pat = sig["glob"]
            if "**" in pat:
                return False, ["glob %r is recursive; signals read only a few files" % pat]
            if pat not in self.globs:
                hits = []
                for p in self.root.glob(pat):
                    rel_parts = p.relative_to(self.root).parts
                    if not any(part.startswith(".") for part in rel_parts):
                        hits.append("/".join(rel_parts))
                self.globs[pat] = sorted(hits)[:20]
            hits = self.globs[pat]
            return (True, ["%s matches %s" % (pat, ", ".join(hits[:3]))]) if hits else (False, ["no file matches %s" % pat])
        if "tool" in sig:
            path = self.tool(sig["tool"])
            return (True, ["%s at %s" % (sig["tool"], path)]) if path else (False, ["%s is not on PATH" % sig["tool"]])
        # The two below are for tool checks only, never for detection.
        if "path" in sig:
            p = Path(fill(sig["path"], self.placeholders))
            return (True, ["%s exists" % p]) if p.exists() else (False, ["%s is absent" % p])
        if "cmd" in sig:
            cmd = fill(sig["cmd"], self.placeholders, quote=True)
            try:
                ok = subprocess.run(cmd, shell=True, capture_output=True, timeout=60, cwd=str(self.root)).returncode == 0
            except subprocess.TimeoutExpired:
                ok = False
            return ok, ["`%s` %s" % (cmd, "exits 0" if ok else "fails")]
        return False, ["unknown signal %r" % (sig,)]

    def missing_tools(self, sig: Any) -> list[str]:
        """The tool names that a signal that did not hold is missing."""
        if not isinstance(sig, dict) or self.eval(sig)[0]:
            return []
        if "tool" in sig:
            return [sig["tool"]]
        return [t for s in (sig.get("any") or sig.get("all") or []) for t in self.missing_tools(s)]



# ---------------------------------------------------------------- asks and checks

def ask_list(ctx: Ctx, decl: Json, values: dict[str, str], health: Json | None,
             tools_cache: dict[str, str | None] | None = None, docs: dict[str, Any] | None = None) -> list[Json]:
    """What the bundle needs from the user, in order. Each ask has its state:
    done (its check passed), answered (a value is recorded but not checked
    yet, or its check failed), next (the first open ask), or open."""
    ph = ctx.placeholders(values)
    reader = SignalReader(ctx.root, ph)
    if tools_cache is not None:
        reader.tools = tools_cache
    results = {c["id"]: c for c in (health or {}).get("checks", [])}
    out: list[Json] = []
    seen_next = False
    for a in decl.get("asks", []):
        ids = [a["check"]] if isinstance(a.get("check"), str) else list(a.get("check") or [])
        rs = [results[i] for i in ids if i in results]
        check = None
        if rs:
            bad = [r for r in rs if r["status"] != "ok"]
            check = bad[0] if bad else rs[-1]
            if len(rs) < len(ids) and not bad:
                check = dict(rs[-1], status="partial")
        value = values.get(a["value"]) if a.get("value") else None
        if check and check["status"] == "ok" and len(rs) == len(ids):
            state = "done"
        elif value is not None and not check:
            state = "answered"
        elif any(not any(o["id"] == n and o["state"] == "done" for o in out) for n in a.get("needs", [])):
            state = "waiting"
        elif not seen_next:
            state, seen_next = "next", True
        else:
            state = "open"
        found = []
        for c in a.get("candidates", []):
            cp = os.path.expandvars(fill(c, ph))
            if "$" not in cp and Path(cp).exists() and cp not in found:
                found.append(cp)
        out.append({"id": a["id"], "state": state, "ask": fill(a["ask"], ph), "kind": a.get("kind", "confirm"),
                    "by": a.get("by", "user"),
                    "value": a.get("value"), "answer": value, "optional": bool(a.get("optional")),
                    "needs": a.get("needs", []), "found": found,
                    "looked_at": [os.path.expandvars(fill(c, ph)) for c in a.get("candidates", [])], "doc": (docs or {}).get(a["id"]),
                    "check": a.get("check"), "check_result": check,
                    "undo": fill(a["undo"], ph) if a.get("undo") else None})
    return out


def run_check(ctx: Ctx, decl: Json, check: Json, values: dict[str, str], done: dict[str, Json]) -> Json:
    """Run one check. Never raises: a failure is a result."""
    res: Json = {"id": check["id"], "name": check.get("name", check["id"]), "deep": bool(check.get("deep")),
                 "at": now_iso()}
    missing = [v for v in check.get("needs", []) if v not in values]
    if missing:
        fix = check.get("fix") or "answer the ask for %s" % ", ".join(missing)
        return dict(res, status="missing", detail="no %s yet" % ", ".join(missing),
                    fix=re.sub(r"\{([a-z_]+)\}", r"<\1>", fill(fix, ctx.placeholders(values))))
    blocked = [a for a in check.get("after", []) if done.get(a, {}).get("status") != "ok"]
    if blocked:
        return dict(res, status="skipped", detail="needs %s to pass first" % ", ".join(blocked), fix=None)
    ph = ctx.placeholders(values)
    if check.get("by") == "agent":
        return dict(res, by="agent", status="missing", detail="the agent runs this check: " + fill(check.get("how", ""), ph),
                    fix="run it as the skill says, then record it with: resolve.py check --bundle %s --id %s "
                        "--status ok|failed --detail '...'" % (decl["name"], check["id"]))
    timeout = int(check.get("timeout_s", 60))
    started = time.time()
    try:
        if "script" in check:
            script = Path(decl["_dir"]) / check["script"]
            cmd = [sys.executable if script.suffix == ".py" else "sh", str(script)]
            cmd += [fill(a, ph) for a in check.get("args", [])] + ["--project", str(ctx.root)]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=str(ctx.root))
            lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
            try:
                out = json.loads(lines[-1]) if lines else {}
            except ValueError:
                out = {}
            if not out:
                out = {"status": "failed", "detail": "exit %d: %s" % (r.returncode, (r.stderr or r.stdout).strip()[-300:])}
            res.update(out)
        else:
            cmd_text = fill(check["run"], ph, quote=True)
            r = subprocess.run(cmd_text, shell=True, capture_output=True, text=True, timeout=timeout, cwd=str(ctx.root))
            first = ((r.stdout or r.stderr).strip().splitlines() or [""])[0]
            if r.returncode == 0:
                res.update(status="ok", detail=first)
            else:
                res.update(status="failed", detail="`%s` exit %d: %s" % (cmd_text, r.returncode,
                                                                         (r.stderr or r.stdout).strip()[-300:]))
    except subprocess.TimeoutExpired:
        res.update(status="failed", detail="timed out after %ds" % timeout)
    except OSError as exc:
        res.update(status="failed", detail=str(exc))
    if res.get("status") != "ok":
        res.setdefault("fix", check.get("fix"))
        if res.get("fix"):  # a value that the user has not given shows as <name>
            res["fix"] = re.sub(r"\{([a-z_]+)\}", r"<\1>", fill(res["fix"], ph))
    res["seconds"] = round(time.time() - started, 1)
    return res


def doctor(ctx: Ctx, bundles: dict[str, Json], names: list[str], values: Json, lock: Json, quick: bool) -> Json:
    """Run the checks of each bundle. A quick run skips the deep checks and
    keeps their last results, marked as from the last full run."""
    out: Json = {}
    for n in names:
        decl = bundles[n]
        vals = plain_values(values, n)
        prev = {c["id"]: c for c in (lock["health"].get(n) or {}).get("checks", [])}
        done: dict[str, Json] = {}
        for check in decl.get("checks", []):
            old = prev.get(check["id"])
            if any(done.get(a, {}).get("status") != "ok" for a in check.get("after", [])) \
                    or any(v not in vals for v in check.get("needs", [])):
                # a check that it needs failed now: no earlier result stands
                done[check["id"]] = run_check(ctx, decl, check, vals, done)
                continue
            if check.get("by") == "agent" and old and old.get("by") == "agent" and old.get("status") != "missing" \
                    and old.get("values") == vals:
                done[check["id"]] = old  # the agent's last result stands until the values change
                continue
            if quick and check.get("deep"):
                old = prev.get(check["id"])
                done[check["id"]] = dict(old, from_last_full_run=True) if old else {
                    "id": check["id"], "name": check.get("name", check["id"]), "deep": True,
                    "status": "skipped", "detail": "deep check; run the doctor in full", "fix": None}
                continue
            done[check["id"]] = run_check(ctx, decl, check, vals, done)
        out[n] = {"at": now_iso(), "root": str(ctx.root), "quick": quick, "values": vals,
                  "checks": list(done.values()), "can": can_from(decl, list(done.values()))}
    return out


def can_from(decl: Json, results: list[Json]) -> Json:
    """What the environment can do: each check that declares `can` gives a
    yes or a no, with the reason for a no."""
    by_id = {c["id"]: c for c in results}
    can: Json = {}
    for check in decl.get("checks", []):
        if not check.get("can") or check["id"] not in by_id:
            continue
        r = by_id[check["id"]]
        can[check["can"]] = {"value": r["status"] == "ok", "check": check["id"], "at": r.get("at"),
                             "why": None if r["status"] == "ok" else "%s: %s" % (r["status"], r.get("detail"))}
    return can


def checklist_text(health: Json, previous: Json | None = None, docs: Json | None = None,
                   ask_of: Json | None = None) -> str:
    """ok / MISSING / FAILED / skipped for each check, with how to fix it:
    first the project's own docs, when an answer recorded them."""
    lines: list[str] = []
    for n, h in health.items():
        lines.append("%s (%s%s):" % (n, "quick check" if h["quick"] else "full check", ", values: " +
                                     ", ".join("%s=%s" % kv for kv in h["values"].items()) if h["values"] else ""))
        old = {c["id"]: c for c in ((previous or {}).get(n) or {}).get("checks", [])}
        for c in h["checks"]:
            mark = STATUS_MARK.get(c["status"], c["status"])
            note = " (from the last full run, %s)" % c.get("at") if c.get("from_last_full_run") else ""
            was = old.get(c["id"], {}).get("status")
            if was == "ok" and c["status"] != "ok":
                note += " (was ok before: this now fails)"
            lines.append("  [%s] %s: %s%s" % (mark, c["name"], c.get("detail", ""), note))
            if c["status"] in ("missing", "failed") and c.get("by") != "agent":
                ask = (ask_of or {}).get(n, {}).get(c["id"])
                doc = ((docs or {}).get(n) or {}).get(ask) if ask else None
                if doc:
                    lines.append("        the project's docs say (%s:%s): %s" % (doc["path"], doc.get("line", "?"), doc.get("quote", "")))
                elif ask:
                    lines.append("        find the project's own steps: resolve.py docs --bundle %s --ask %s" % (n, ask))
                if c.get("fix"):
                    lines.append("        fix: %s" % c["fix"])
        for k, v in sorted(h["can"].items()):
            why = (" (%s)" % (v["why"][:117] + "..." if len(v["why"]) > 120 else v["why"])) if v.get("why") else ""
            lines.append("  can %s: %s%s" % (k, "yes" if v.get("value") else "no", why))
    return "\n".join(lines)


# ---------------------------------------------------------------- resolution

def closure(names: list[str], bundles: dict[str, Json], warnings: list[str]) -> tuple[list[str], dict[str, str]]:
    """The bundles plus each bundle that they require, and who required it."""
    out: list[str] = []
    why: dict[str, str] = {}
    todo = list(names)
    while todo:
        n = todo.pop(0)
        if n in out or n not in bundles:
            continue
        out.append(n)
        for r in bundles[n].get("requires", []):
            if r not in bundles:
                warnings.append("bundle %s requires %s, which is not in the registry" % (n, r))
            elif r not in out and r not in todo:
                why.setdefault(r, n)
                todo.append(r)
    return out, why


def specificity(name: str, bundles: dict[str, Json], stack: tuple[str, ...] = ()) -> int:
    """0 for a bundle that applies always (a fallback); else 1 + the
    specificity of the most specific bundle that it requires."""
    decl = bundles.get(name)
    if not decl or name in stack or (decl.get("applies_when") or {}).get("always"):
        return 0
    req = [specificity(r, bundles, stack + (name,)) for r in decl.get("requires", [])]
    return 1 + max(req, default=0)


class State:
    """The registry, the lock, and the merged layers, read once."""

    def __init__(self, ctx: Ctx, prompt_pins: dict[str, str]):
        self.warnings: list[str] = []
        self.bundles = discover(ctx, self.warnings)
        self.lock = load_lock(ctx)
        self.layers = load_layers(ctx, self.lock, prompt_pins)
        self.choices, self.pins, self.values = merge_layers(self.layers, self.warnings)
        for b, c in self.choices.items():
            if c["choice"] == "enable" and b not in self.bundles:
                self.warnings.append("bundle %s is enabled in layer %s but is not in the registry" % (b, c["layer"]))
        self.enabled, self.required_by = closure(
            sorted(b for b, c in self.choices.items() if c["choice"] == "enable"), self.bundles, self.warnings)

    def docs(self, bundle: str) -> dict[str, Any]:
        return {k: v["value"] for k, v in (self.values.get("docs:" + bundle) or {}).items()}

    def ask_of_checks(self) -> Json:
        """bundle -> check id -> the ask whose answer that check verifies."""
        out: Json = {}
        for b, d in self.bundles.items():
            for a in d.get("asks", []):
                for cid in ([a["check"]] if isinstance(a.get("check"), str) else a.get("check") or []):
                    out.setdefault(b, {}).setdefault(cid, a["id"])
        return out

    def bundle_for(self, name: str) -> str:
        """A bundle name, or a system name that a bundle declares, such as python."""
        if name in self.bundles:
            return name
        hits = sorted(b for b, d in self.bundles.items() if name.lower() in [s.lower() for s in d.get("systems", [])])
        if not hits:
            sys.exit("no bundle in the registry handles %r; bundles: %s" % (name, ", ".join(sorted(self.bundles))))
        return hits[0]


def resolve(ctx: Ctx, prompt_pins: dict[str, str], force: bool = False, no_write: bool = False) -> Json:
    st = State(ctx, prompt_pins)
    bundles, lock, warnings, enabled = st.bundles, st.lock, st.warnings, st.enabled

    # 1. Detect: each bundle's signals, and each provider's needs. A hint only.
    reader = SignalReader(ctx.root)
    signals: Json = {}
    for n in sorted(bundles):
        held, ev = reader.eval(bundles[n].get("applies_when"))
        signals[n] = {"held": held, "evidence": ev}
    needs: dict[tuple[str, str, int], tuple[bool, list[str], list[str]]] = {}
    for n in sorted(bundles):
        for cap, provs in sorted((bundles[n].get("provides") or {}).items()):
            for i, p in enumerate(provs):
                held, ev = reader.eval(p.get("needs"))
                needs[(n, cap, i)] = (held, ev, reader.missing_tools(p.get("needs")))

    # 2. Fingerprint what detection read, the registry, the layers, and the health.
    inputs = {
        "resolver": RESOLVER_VERSION,
        "root": str(ctx.root),
        "signal_files": dict(sorted(reader.files.items())),
        "globs": dict(sorted(reader.globs.items())),
        "tools": dict(sorted(reader.tools.items())),
        "bundles": {n: d["_sha"] for n, d in sorted(bundles.items())},
        "layers": {name: sha256_json(data) for name, _p, data in st.layers},
        "health": sha256_json(lock["health"]),
    }
    fp = sha256_json(inputs)
    previous = lock.get("resolution") or {}
    if previous.get("fingerprint", {}).get("sha256") == fp and not force:
        return dict(previous, fresh=True)

    # 3. Suggestions: signals hold, not enabled, and no standing decision.
    suggestions: list[Json] = []
    declined: list[Json] = []
    for n in sorted(bundles):
        if n in enabled or not signals[n]["held"]:
            continue
        c = st.choices.get(n)
        if c and c["choice"] == "decline":
            if sorted(c.get("signals") or []) == sorted(signals[n]["evidence"]):
                declined.append({"bundle": n, "choice": "decline", "layer": c["layer"], "at": c.get("at")})
                continue
            why = "declined before, but its signals changed"
        elif c and c["choice"] == "later" and c["layer"] == "session":
            declined.append({"bundle": n, "choice": "later", "layer": "session", "at": c.get("at")})
            continue
        else:
            why = "its signals hold, and the user has not decided"
        with_req, _ = closure([n], bundles, warnings)
        asks = ask_list(ctx, bundles[n], plain_values(st.values, n), None, reader.tools)
        suggestions.append({
            "bundle": n, "systems": bundles[n].get("systems", []), "summary": bundles[n].get("summary"),
            "why": why, "signals": signals[n]["evidence"],
            "also_enables": [r for r in with_req if r != n and r not in enabled],
            "providers": [provider_line(bundles, b, cap, i, needs) for b in with_req
                          for cap, provs in sorted((bundles[b].get("provides") or {}).items()) for i in range(len(provs))],
            "asks": [{"id": a["id"], "ask": a["ask"], "found": a["found"], "looked_at": a["looked_at"],
                      "optional": a["optional"], "by": a["by"]} for a in asks if a["by"] == "user"],
            "skill": str(Path(bundles[n]["_dir"]) / "SKILL.md"),
        })

    # 4. Bind one provider to each capability of an enabled bundle. A provider
    #    with checks is usable only when they passed in the last doctor run here.
    capabilities: Json = {}
    missing_tools: list[Json] = []
    for cap in sorted({c for b in enabled for c in (bundles[b].get("provides") or {})}):
        cands: list[Json] = []
        for b in enabled:
            h = lock["health"].get(b) or {}
            results = {c["id"]: c for c in h.get("checks", [])} if h.get("root") == str(ctx.root) else {}
            for i, p in enumerate((bundles[b].get("provides") or {}).get(cap, [])):
                held, ev, missing = needs[(b, cap, i)]
                status, reason = "usable", "; ".join(ev)
                if not held:
                    status, reason = "missing-tool", "needs " + (" or ".join(missing) or "; ".join(ev))
                    missing_tools.append({"tool": " or ".join(missing), "needed_by": "%s / %s" % (b, p["provider"])})
                for cid in p.get("checks", []):
                    r = results.get(cid)
                    if status != "usable":
                        break
                    if r is None:
                        status, reason = "not-checked", "check %s has not run here; run the doctor" % cid
                    elif r["status"] != "ok":
                        status, reason = "check-" + r["status"], "%s: %s" % (cid, r.get("detail"))
                    else:
                        reason = "%s: %s" % (cid, r.get("detail"))
                cands.append({"provider": p["provider"], "bundle": b, "exactness": p.get("exactness", "approximate"),
                              "specificity": specificity(b, bundles), "order": i, "status": status, "reason": reason,
                              "file": str(Path(bundles[b]["_dir"]) / p["file"]) if p.get("file") else None,
                              "via": p.get("via"), "covers": p.get("covers", []), "misses": p.get("misses", [])})
        usable = [c for c in cands if c["status"] == "usable"]
        chosen, chosen_by = None, None
        pin = st.pins.get(cap)
        if pin:
            match = [c for c in usable if c["provider"] == pin["provider"]]
            if match:
                chosen, chosen_by = match[0], "pinned in layer " + pin["layer"]
            else:
                warnings.append("capability %s: the pinned provider %s (layer %s) is not usable; using the next one"
                                % (cap, pin["provider"], pin["layer"]))
        if not chosen and usable:
            chosen = sorted(usable, key=lambda c: (-c["specificity"], EXACTNESS.get(c["exactness"], 9), c["bundle"], c["order"]))[0]
            chosen_by = "fallback" if chosen["specificity"] == 0 else "more specific bundle, then more exact provider"
        entry: Json = {"provider": None, "candidates": cands}
        if chosen:
            entry.update(provider=chosen["provider"], bundle=chosen["bundle"], exactness=chosen["exactness"],
                         file=chosen["file"], via=chosen["via"], chosen_by=chosen_by, evidence=chosen["reason"],
                         covers=chosen["covers"], misses=chosen["misses"])
            better = [c for c in cands if EXACTNESS.get(c["exactness"], 9) < EXACTNESS.get(chosen["exactness"], 9)]
            if better:
                entry["degraded"] = "; ".join("%s is %s (%s)" % (c["provider"], c["status"], c["reason"]) for c in better)
        else:
            entry["degraded"] = "no provider of an enabled bundle is usable; consumers use their own fallback"
        capabilities[cap] = entry

    # 5. The enabled bundles, with their asks, and what the doctor found.
    enabled_list: list[Json] = []
    can: Json = {}
    for b in enabled:
        if not signals[b]["held"]:
            warnings.append("bundle %s is enabled, but its signals do not hold in this project" % b)
        h = lock["health"].get(b)
        here = h if h and h.get("root") == str(ctx.root) else None
        for k, v in ((here or {}).get("can") or {}).items():
            can[k] = dict(v, bundle=b)
        asks = ask_list(ctx, bundles[b], plain_values(st.values, b), here, reader.tools, st.docs(b))
        enabled_list.append({
            "bundle": b,
            "enabled_by": ("required by " + st.required_by[b]) if b in st.required_by
            else "enabled in layer " + st.choices[b]["layer"],
            "summary": bundles[b].get("summary"), "skill": str(Path(bundles[b]["_dir"]) / "SKILL.md"),
            "signals": signals[b]["evidence"],
            "values": {k: v for k, v in (st.values.get(b) or {}).items()},
            "asks_open": [a["id"] for a in asks if a["state"] != "done" and not a["optional"] and a["by"] == "user"],
            "health": {"at": here["at"], "quick": here["quick"],
                       "checks": {c["id"]: c["status"] for c in here["checks"]}} if here else None,
        })

    resolution: Json = {
        "format": RESOLUTION_FORMAT,
        "resolver": RESOLVER_VERSION,
        "generated_at": now_iso(),
        "fresh": False,
        "project": {"root": str(ctx.root), "key": ctx.key, "key_source": ctx.key_source,
                    "commit": git(ctx.root, "rev-parse", "HEAD")},
        "fingerprint": {"sha256": fp, "inputs": inputs},
        "layers": [{"layer": n, "path": p, "set": bool(d.get("bundles") or d.get("providers") or d.get("values"))}
                   for n, p, d in st.layers],
        "registry": {"roots": [str(r) for r in ctx.registry_roots],
                     "bundles": {n: d["_dir"] for n, d in sorted(bundles.items())}},
        "signals": signals,
        "enabled": enabled_list,
        "capabilities": capabilities,
        "can": can,
        "suggestions": suggestions,
        "declined": declined,
        "missing_tools": missing_tools,
        "warnings": warnings,
    }
    if not no_write:
        lock["resolution"] = resolution
        write_json_atomic(ctx.lock_path, lock)
    return resolution


def provider_line(bundles: dict[str, Json], b: str, cap: str, i: int,
                  needs: dict[tuple[str, str, int], tuple[bool, list[str], list[str]]]) -> Json:
    p = bundles[b]["provides"][cap][i]
    held, ev, missing = needs[(b, cap, i)]
    return {"capability": cap, "provider": p["provider"], "bundle": b, "exactness": p.get("exactness", "approximate"),
            "tools_found": held, "evidence": ev, "missing": missing, "checks": p.get("checks", []),
            "misses": p.get("misses", [])}


# ---------------------------------------------------------------- session

def update_session(ctx: Ctx, prompt_pins: dict[str, str], resolution: Json) -> None:
    if not ctx.session_path:
        return
    sess = read_json(ctx.session_path) or {"format": SESSION_FORMAT, "session": ctx.session,
                                            "started_at": now_iso(), "pins": {}, "runs": [], "used": []}
    if prompt_pins:  # a provider named in the prompt stays for the rest of the session
        sess.setdefault("pins", {}).setdefault("providers", {}).update(prompt_pins)
    sess["runs"] = (sess.get("runs", []) + [{"at": now_iso(), "fingerprint": resolution["fingerprint"]["sha256"],
                                              "fresh": resolution.get("fresh", False)}])[-50:]
    write_json_atomic(ctx.session_path, sess)
    # Session state dies with the session. A harness rarely says when a session
    # ends, so prune this resolver's own session files after a week.
    cutoff = time.time() - SESSION_MAX_AGE_S
    for f in ctx.session_path.parent.glob("*.json"):
        try:
            if f.stat().st_mtime < cutoff:
                f.unlink()
        except OSError:
            pass


# ---------------------------------------------------------------- output

def summary_text(res: Json, notes: list[str] | None = None) -> str:
    """Names, the last health check, and pointers; never skill bodies. This is
    what the session-start hook prints."""
    lines: list[str] = []
    if res.get("enabled"):
        lines.append("Enabled stack for this project (inspect-stack):")
        for b in res["enabled"]:
            h = b.get("health")
            health = ("last check %s: %s" % (h["at"], ", ".join("%s %s" % kv for kv in h["checks"].items()))
                      if h else "not checked yet: run the inspect-stack doctor")
            lines.append("- %s (%s; %s). Load %s when a task needs its providers." % (b["bundle"], b["enabled_by"], health, b["skill"]))
            if b["asks_open"]:
                lines.append("  open asks: %s (run inspect-stack to finish the setup with the user)" % ", ".join(b["asks_open"]))
        lines.append("Capabilities (provider, exactness, how to use it):")
        for cap, e in sorted(res.get("capabilities", {}).items()):
            if e.get("provider"):
                via = (" (%s)" % e["via"]) if e.get("via") else ""
                lines.append("  - %s via %s%s: %s. How: %s" % (cap, e["provider"], via, e["exactness"], e["file"]))
                if e.get("degraded"):
                    lines.append("    (degraded: %s)" % e["degraded"])
            else:
                lines.append("  - %s: no usable provider (%s)" % (cap, e.get("degraded")))
        if res.get("can"):
            lines.append("Verified by the last health check: " + "; ".join(
                "can %s: %s%s" % (k, "yes" if v.get("value") else "no", (" (%s)" % v["why"][:120]) if v.get("why") else "")
                for k, v in sorted(res["can"].items())))
    for n in notes or []:
        lines.append("inspect-stack: %s" % n)
    sugg = res.get("suggestions", [])
    if sugg:
        lines.append("inspect-stack: %d new suggestion(s) for this project: %s. Run the inspect-stack skill to "
                     "review them with the user; nothing is enabled without the user's yes."
                     % (len(sugg), ", ".join(s["bundle"] for s in sugg)))
    return "\n".join(lines)


def report_text(res: Json) -> str:
    """What detection found and suggests, for the agent to show the user."""
    lines = ["Project: %s (key %s, from the %s)" % (res["project"]["root"], res["project"]["key"], res["project"]["key_source"]),
             "", "Detected (a hint; the user decides):"]
    held = [(n, s) for n, s in sorted(res["signals"].items()) if s["held"]]
    lines += ["- %s: %s" % (n, "; ".join(s["evidence"])) for n, s in held] or ["- no bundle's signals hold"]
    if res["enabled"]:
        lines += ["", summary_text(dict(res, suggestions=[]))]
    for s in res["suggestions"]:
        lines += ["", "Suggest %s (%s): %s" % (s["bundle"], ", ".join(s["systems"]) or "-", s.get("summary") or ""),
                  "  why: %s" % s["why"]]
        if s["also_enables"]:
            lines.append("  also enables (required): %s" % ", ".join(s["also_enables"]))
        for p in s["providers"]:
            found = "tools found" if p["tools_found"] else "missing %s" % " or ".join(p["missing"] or ["-"])
            lines.append("  - %s via %s [%s]: %s%s" % (p["capability"], p["provider"], p["exactness"], found,
                                                       "; then checks: " + ", ".join(p["checks"]) if p["checks"] else ""))
        if s["asks"]:
            lines.append("  if enabled, it asks the user for:")
            for a in s["asks"]:
                lines.append("    - %s%s: %s" % (a["id"], " (optional)" if a["optional"] else "", a["ask"]))
                if a.get("looked_at"):
                    lines.append("      found here: %s" % (", ".join(a["found"]) if a["found"] else
                                                          "none (looked at %s)" % ", ".join(a["looked_at"])))
    for d in res["declined"]:
        lines += ["", "Not suggested again: %s (%s in layer %s)" % (d["bundle"], d["choice"], d["layer"])]
    lines += ["warning: " + w for w in res["warnings"]]
    return "\n".join(lines)


def asks_text(bundle: str, asks: list[Json]) -> str:
    lines = ["%s needs these from the user. Ask one at a time, starting with the one marked next:" % bundle]
    for i, a in enumerate(asks, 1):
        who = " (the agent does this one)" if a["by"] == "agent" else ""
        lines.append("%d. [%s] %s%s%s: %s" % (i, a["state"], a["id"], " (optional)" if a["optional"] else "", who, a["ask"]))
        if a["answer"] is not None:
            lines.append("     answer: %s = %s" % (a["value"], a["answer"]))
        if a["found"] and a["answer"] is None:
            lines.append("     found here (offer it): %s" % ", ".join(a["found"]))
        if a["doc"]:
            d = a["doc"]
            lines.append("     the project's docs (%s:%s): %s" % (d["path"], d.get("line", "?"), d.get("quote", "")))
        if a["check_result"]:
            c = a["check_result"]
            lines.append("     check %s: %s %s" % (a["check"], c["status"], c.get("detail", "")))
        if a["undo"]:
            lines.append("     undo: %s" % a["undo"])
        if a["needs"] and a["state"] == "waiting":
            lines.append("     waits for: %s" % ", ".join(a["needs"]))
    return "\n".join(lines)


# ---------------------------------------------------------------- commands

def write_layer(ctx: Ctx, layer: str, update: Any) -> Path:
    """Apply update(pins) to the pins of one layer, and write it."""
    if layer == "project-local":
        lock = load_lock(ctx)
        update(lock["decisions"])
        write_json_atomic(ctx.lock_path, lock)
        return ctx.lock_path
    if layer == "session":
        if not ctx.session_path:
            sys.exit("the session layer needs --session")
        sess = read_json(ctx.session_path) or {"format": SESSION_FORMAT, "session": ctx.session, "started_at": now_iso()}
        update(sess.setdefault("pins", {}))
        write_json_atomic(ctx.session_path, sess)
        return ctx.session_path
    if layer == "home":
        data = read_json(ctx.home_pins_path) or {"format": PINS_FORMAT}
        update(data)
        write_json_atomic(ctx.home_pins_path, data)
        return ctx.home_pins_path
    sys.exit("the project layer is the team's file %s: the user edits and commits it" % ctx.team_pins_path)


def cmd_decide(ctx: Ctx, args: argparse.Namespace) -> None:
    st = State(ctx, {})
    bundle = st.bundle_for(args.bundle)
    rec: Json = {"choice": args.choice, "at": now_iso()}
    if args.choice == "decline":  # suggested again only when these signals change
        held, ev = SignalReader(ctx.root).eval(st.bundles[bundle].get("applies_when"))
        rec["signals"] = sorted(ev) if held else []
    path = write_layer(ctx, args.layer, lambda pins: pins.setdefault("bundles", {}).__setitem__(bundle, rec))
    print("recorded: %s %s in layer %s (%s)" % (args.choice, bundle, args.layer, path))


def cmd_asks(ctx: Ctx, args: argparse.Namespace) -> None:
    st = State(ctx, {})
    bundle = st.bundle_for(args.bundle)
    h = st.lock["health"].get(bundle)
    asks = ask_list(ctx, st.bundles[bundle], plain_values(st.values, bundle),
                    h if h and h.get("root") == str(ctx.root) else None, docs=st.docs(bundle))
    print(json.dumps(asks, indent=2) if args.format == "json" else asks_text(bundle, asks))


def cmd_answer(ctx: Ctx, args: argparse.Namespace) -> None:
    st = State(ctx, {})
    bundle = st.bundle_for(args.bundle)
    ask = next((a for a in st.bundles[bundle].get("asks", []) if a["id"] == args.ask), None)
    if not ask:
        sys.exit("%s has no ask %r" % (bundle, args.ask))
    if args.doc:
        path_text, _, line = args.doc.partition(":")
        if not (ctx.root / path_text).is_file():
            sys.exit("%s is not a file in the project" % path_text)
        rec = {"path": path_text, "line": int(line) if line.isdigit() else None, "quote": args.quote or "", "at": now_iso()}
        path = write_layer(ctx, args.layer,
                           lambda pins: pins.setdefault("docs", {}).setdefault(bundle, {}).__setitem__(ask["id"], rec))
        print("recorded: %s ask %s is set up as %s:%s says (%s)" % (bundle, ask["id"], path_text, line, path))
        if args.value is None:
            return
    if args.value is None:
        sys.exit("answer needs --value, --doc, or both")
    if not ask.get("value"):
        sys.exit("%s ask %r takes no value" % (bundle, args.ask))
    value = args.value
    if ask.get("kind") == "path":
        p = expand(value, ctx.root).resolve()
        if not p.exists():
            sys.exit("%s does not exist; ask the user again" % p)
        value = str(p)
    path = write_layer(ctx, args.layer,
                       lambda pins: pins.setdefault("values", {}).setdefault(bundle, {}).__setitem__(ask["value"], value))
    print("recorded: %s %s = %s in layer %s (%s)" % (bundle, ask["value"], value, args.layer, path))


def run_doctor(ctx: Ctx, bundle_arg: str | None, quick: bool) -> tuple[Json, Json]:
    st = State(ctx, {})
    names = [st.bundle_for(bundle_arg)] if bundle_arg else st.enabled
    previous = {n: st.lock["health"].get(n) for n in names}
    health = doctor(ctx, st.bundles, names, st.values, st.lock, quick)
    lock = load_lock(ctx)  # read again: checks can take minutes
    lock["health"].update(health)
    write_json_atomic(ctx.lock_path, lock)
    return health, previous


def cmd_doctor(ctx: Ctx, args: argparse.Namespace) -> None:
    health, previous = run_doctor(ctx, args.bundle, args.quick)
    if not health:
        print("No bundle is enabled for %s; nothing to check. Run resolve, and enable a bundle with the user's yes." % ctx.root)
        return
    st = State(ctx, {})
    docs = {b: st.docs(b) for b in health}
    print(json.dumps(health, indent=2) if args.format == "json"
          else checklist_text(health, previous, docs, st.ask_of_checks()))
    print("\nrecorded in %s" % ctx.lock_path)


DOC_NAMES = re.compile(r"^(readme|contributing|development|develop|hacking|install|setup|getting[-_]started|agents|claude)"
                       r"[^/]*\.(md|mdx|rst|txt)$|^makefile$|^justfile$|^docker-compose[^/]*\.ya?ml$|^compose[^/]*\.ya?ml$", re.I)
DOC_DIR_NAMES = re.compile(r"(contribut|develop|setup|install|getting[-_]started|hacking)", re.I)


def setup_docs(root: Path) -> list[Path]:
    """The project's setup docs: known names at the root and in .devcontainer,
    and files under docs/ whose path names setup or contributing. Bounded:
    at most 4 levels deep, and versioned copies of docs are skipped."""
    found: list[Path] = []
    for p in sorted(root.iterdir()):
        if p.is_file() and DOC_NAMES.match(p.name):
            found.append(p)
    dc = root / ".devcontainer"
    if dc.is_dir():
        found += sorted(q for q in dc.iterdir() if q.is_file())
    for docs_dir in ("docs", "doc", "documentation"):
        base = root / docs_dir
        if not base.is_dir():
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            depth = len(Path(dirpath).relative_to(base).parts)
            dirnames[:] = sorted(d for d in dirnames if not d.startswith(".") and "version" not in d
                                 and d not in SKIP_DIRS and depth < 4)
            for f in sorted(filenames):
                rel = str((Path(dirpath) / f).relative_to(base))
                if re.search(r"\.(md|mdx|rst|txt)$", f, re.I) and DOC_DIR_NAMES.search(rel):
                    found.append(Path(dirpath) / f)
    return found


def cmd_docs(ctx: Ctx, args: argparse.Namespace) -> None:
    st = State(ctx, {})
    bundle = st.bundle_for(args.bundle)
    ask = next((a for a in st.bundles[bundle].get("asks", []) if a["id"] == args.ask), None)
    if not ask:
        sys.exit("%s has no ask %r" % (bundle, args.ask))
    terms = ask.get("doc_terms", [])
    if not terms:
        sys.exit("%s ask %s names no doc_terms to search for" % (bundle, args.ask))
    # Terms match case-sensitively, so "requirements" skips a "Requirements"
    # heading. A file ranks higher the more distinct terms it has, so a setup
    # page beats a file that mentions one term in passing.
    def word(t: str) -> str:  # whole words, so "pyright" skips "copyright"
        return ("\\b" if t[:1].isalnum() else "") + re.escape(t) + ("\\b" if t[-1:].isalnum() else "")
    pat = re.compile("|".join(word(t) for t in terms))
    files = setup_docs(ctx.root)
    seen_hashes: set[str] = set()
    ranked: list[tuple[int, int, str, list[tuple[int, list[str]]]]] = []
    for f in files:
        try:
            raw = f.read_bytes()
        except OSError:
            continue
        digest = sha256_bytes(raw)
        if digest in seen_hashes:  # a copy, such as CLAUDE.md of AGENTS.md
            continue
        seen_hashes.add(digest)
        text = raw.decode("utf-8", "replace").splitlines()
        hits: list[tuple[int, list[str]]] = []
        distinct: set[str] = set()
        for i, line in enumerate(text):
            found = pat.findall(line)
            if found:
                distinct.update(found)
                hits.append((i + 1, text[max(0, i - 1):i + 2]))
        if hits:
            rel = str(f.relative_to(ctx.root))
            ranked.append((-len(distinct), rel.count("/"), rel, hits))
    print("The project's setup docs for %s / %s (terms: %s), from %d doc files:" % (bundle, args.ask, ", ".join(terms), len(files)))
    if not ranked:
        print("- nothing found. The project documents no step for this: offer a generic suggestion, and say it is generic.")
        return
    count = 0
    for neg, _depth, rel, hits in sorted(ranked)[:4]:
        print("- %s (%d of the terms, %d matching lines)" % (rel, -neg, len(hits)))
        for line, ctx_lines in hits[:max(1, min(4, args.max - count))]:
            count += 1
            print("  %s:%d" % (rel, line))
            for cl in ctx_lines:
                print("    | %s" % cl.rstrip()[:160])
    print("\nRead the matching doc, quote its step to the user, and record it: "
          "resolve.py answer --bundle %s --ask %s --doc PATH:LINE --quote '...'" % (bundle, args.ask))


def cmd_check(ctx: Ctx, args: argparse.Namespace) -> None:
    st = State(ctx, {})
    bundle = st.bundle_for(args.bundle)
    decl = st.bundles[bundle]
    check = next((c for c in decl.get("checks", []) if c["id"] == args.id), None)
    if not check or check.get("by") != "agent":
        sys.exit("%s has no check %r that the agent runs" % (bundle, args.id))
    vals = plain_values(st.values, bundle)
    lock = load_lock(ctx)
    h = lock["health"].get(bundle) or {"at": now_iso(), "root": str(ctx.root), "quick": False, "values": vals, "checks": []}
    res = {"id": check["id"], "name": check.get("name", check["id"]), "deep": bool(check.get("deep")), "by": "agent",
           "status": args.status, "detail": args.detail, "values": vals, "at": now_iso()}
    if args.status != "ok":
        res["fix"] = fill(check.get("fix", ""), ctx.placeholders(vals)) or None
    h["checks"] = [c for c in h["checks"] if c["id"] != check["id"]] + [res]
    order = [c["id"] for c in decl.get("checks", [])]
    h["checks"].sort(key=lambda c: order.index(c["id"]) if c["id"] in order else 99)
    h["can"] = can_from(decl, h["checks"])
    lock["health"][bundle] = h
    write_json_atomic(ctx.lock_path, lock)
    print("recorded: %s check %s = %s (%s)" % (bundle, check["id"], args.status, ctx.lock_path))


def cmd_use(ctx: Ctx, args: argparse.Namespace) -> None:
    if not ctx.session_path:
        sys.exit("use needs --session")
    sess = read_json(ctx.session_path) or {"format": SESSION_FORMAT, "session": ctx.session, "started_at": now_iso()}
    sess.setdefault("used", []).append({"at": now_iso(), "capability": args.capability, "provider": args.provider})
    write_json_atomic(ctx.session_path, sess)


def cmd_hook(ctx: Ctx, args: argparse.Namespace) -> None:
    """Session start: a quick doctor of the enabled bundles (deep checks keep
    their last result), then the summary, with a note for each check that
    passed before and fails now."""
    notes: list[str] = []
    st = State(ctx, {})
    if st.enabled and not args.no_checks:
        health, previous = run_doctor(ctx, None, quick=True)
        for n, h in health.items():
            old = {c["id"]: c["status"] for c in ((previous.get(n) or {}).get("checks") or [])}
            for c in h["checks"]:
                if old.get(c["id"]) == "ok" and c["status"] != "ok":
                    notes.append("%s: check %s now fails (%s).%s" % (n, c["id"], c.get("detail"),
                                                                     (" Fix: " + c["fix"]) if c.get("fix") else ""))
    res = resolve(ctx, {}, no_write=args.no_write)
    if not args.no_write:
        update_session(ctx, {}, res)
    text = summary_text(res, notes)
    if text:
        print(text)


# ---------------------------------------------------------------- main

def parse_pins(values: list[str] | None) -> dict[str, str]:
    out = {}
    for v in values or []:
        if "=" not in v:
            sys.exit("--pin takes CAPABILITY=PROVIDER, got %r" % v)
        k, p = v.split("=", 1)
        out[k.strip()] = p.strip()
    return out


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0].startswith("-"):
        argv.insert(0, "resolve")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--project", help="the project folder (default: the current folder)")
    common.add_argument("--session", help="the session id, for the session layer")
    common.add_argument("--init", help="the init file (default: $EZSKILLS_INIT or ~/.ezskills/config/init.md)")
    common.add_argument("--projects", help="the projects root (default: $EZSKILLS_PROJECTS, "
                                           "<inspect-stack.projects>, or ~/.ezskills/projects)")
    common.add_argument("--data", help="the data root, for the home layer (default: <data> of the init file)")
    common.add_argument("--registry", action="append", help="another folder to search for bundles; searched first")
    common.add_argument("--registry-only", action="store_true", help="search only --registry and <inspect-stack.registry>")
    common.add_argument("--format", choices=["json", "text"], default="text")

    ap = argparse.ArgumentParser(prog="resolve.py", description=(__doc__ or "").split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd")
    r = sub.add_parser("resolve", parents=[common], help="detect, suggest, bind, and record")
    r.add_argument("--pin", action="append", help="CAPABILITY=PROVIDER that the prompt names; wins over each layer")
    r.add_argument("--force", action="store_true", help="resolve again, also when the lock is fresh")
    r.add_argument("--no-write", action="store_true", help="write nothing")
    r.add_argument("--summary", action="store_true", help="print the short summary, not the report")
    d = sub.add_parser("decide", parents=[common], help="record the user's choice for a bundle")
    d.add_argument("--bundle", required=True, help="a bundle name, or a system name such as python")
    d.add_argument("--choice", required=True, choices=CHOICES)
    d.add_argument("--layer", default="project-local", choices=LAYERS)
    a = sub.add_parser("asks", parents=[common], help="list what a bundle needs from the user")
    a.add_argument("--bundle", required=True)
    an = sub.add_parser("answer", parents=[common], help="record the user's answer to an ask")
    an.add_argument("--bundle", required=True)
    an.add_argument("--ask", required=True)
    an.add_argument("--value", help="the answer, such as a path")
    an.add_argument("--doc", help="PATH:LINE of the project doc that says how to set this up")
    an.add_argument("--quote", help="the step that the doc gives, quoted")
    dc = sub.add_parser("docs", parents=[common], help="find the project's own setup steps for an ask")
    dc.add_argument("--bundle", required=True)
    dc.add_argument("--ask", required=True)
    dc.add_argument("--max", type=int, default=12)
    an.add_argument("--layer", default="project-local", choices=LAYERS)
    dr = sub.add_parser("doctor", parents=[common], help="run the checks, print a checklist, record it")
    dr.add_argument("--bundle", help="check only this bundle (default: each enabled bundle)")
    dr.add_argument("--quick", action="store_true", help="skip the deep checks; keep their last results")
    ck = sub.add_parser("check", parents=[common], help="record a check that the agent ran")
    ck.add_argument("--bundle", required=True)
    ck.add_argument("--id", required=True)
    ck.add_argument("--status", required=True, choices=["ok", "failed", "missing"])
    ck.add_argument("--detail", required=True, help="what ran and what it found, as evidence")
    h = sub.add_parser("hook", parents=[common], help="session start: quick doctor and summary; never fails")
    h.add_argument("--hook-input", action="store_true", help="read the hook's JSON (cwd, session_id) from stdin")
    h.add_argument("--no-checks", action="store_true", help="skip the quick doctor")
    h.add_argument("--no-write", action="store_true", help="write nothing")
    us = sub.add_parser("use", parents=[common], help="record which provider served a capability")
    us.add_argument("--capability", required=True)
    us.add_argument("--provider", required=True)
    sub.add_parser("where", parents=[common], help="print the state paths")
    args = ap.parse_args(argv)

    if args.cmd == "hook":
        try:
            if args.hook_input:
                try:
                    hook = json.load(sys.stdin)
                except ValueError:
                    hook = {}
                args.project = args.project or hook.get("cwd")
                args.session = args.session or hook.get("session_id")
            cmd_hook(Ctx(args), args)
        except Exception as exc:  # a session must start even when the resolver fails
            print("inspect-stack hook failed: %s" % exc, file=sys.stderr)
        return 0

    ctx = Ctx(args)
    if args.cmd == "resolve":
        pins = parse_pins(args.pin)
        res = resolve(ctx, pins, force=args.force, no_write=args.no_write)
        if not args.no_write:
            update_session(ctx, pins, res)
        if args.format == "json":
            print(json.dumps(res, indent=2))
        elif args.summary:
            print(summary_text(res))
        else:
            print(report_text(res))
            state = " (fresh: nothing changed, reused)" if res.get("fresh") else " (not written: --no-write)" if args.no_write else ""
            print("\nlock: %s%s" % (ctx.lock_path, state))
    elif args.cmd == "decide":
        cmd_decide(ctx, args)
    elif args.cmd == "asks":
        cmd_asks(ctx, args)
    elif args.cmd == "answer":
        cmd_answer(ctx, args)
    elif args.cmd == "docs":
        cmd_docs(ctx, args)
    elif args.cmd == "doctor":
        cmd_doctor(ctx, args)
    elif args.cmd == "check":
        cmd_check(ctx, args)
    elif args.cmd == "use":
        cmd_use(ctx, args)
    elif args.cmd == "where":
        print(json.dumps({"root": str(ctx.root), "key": ctx.key, "key_source": ctx.key_source,
                          "lock": str(ctx.lock_path), "home_pins": str(ctx.home_pins_path),
                          "team_pins": str(ctx.team_pins_path),
                          "session": str(ctx.session_path) if ctx.session_path else None,
                          "registry_roots": [str(r) for r in ctx.registry_roots]}, indent=2))
    else:
        ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
