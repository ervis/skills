#!/usr/bin/env python3
"""The scripted checks of bundle-python, run by the inspect-stack doctor.

Each subcommand prints one JSON object as its last line:
  {"status": "ok" | "missing" | "failed", "detail": "...", "fix": "..."}

  deps            the project's declared dependencies are installed in the venv
  server          a Python language server (pyright or basedpyright) is installed
  pyright-config  the language server will use the venv
  tests           one narrow test file runs, with the network made unusable

None of them changes the project: no bytecode, no pytest cache, no installs.
The navigation check is not here: it needs the session's language-server
tool, which only the agent can call.

Python 3.11 or later, standard library only.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path


def emit(status, detail, fix=None, **extra):
    out = {"status": status, "detail": detail}
    if fix:
        out["fix"] = fix
    out.update(extra)
    print(json.dumps(out))
    return 0


def venv_python(venv):
    p = Path(venv) / "bin" / "python"
    if not p.exists():
        p = Path(venv) / "Scripts" / "python.exe"
    return p


# ---------------------------------------------------------------- deps

PROBE = r"""
import json, sys
from importlib import metadata
reqs = json.loads(sys.argv[1])
try:
    from packaging.requirements import Requirement
except Exception:
    Requirement = None
missing, checked, skipped = [], 0, 0
for text in reqs:
    name = text
    if Requirement is not None:
        try:
            r = Requirement(text)
            if r.marker is not None and not r.marker.evaluate():
                skipped += 1
                continue
            name = r.name
        except Exception:
            pass
    else:
        import re
        if ";" in text:  # no packaging here: skip each requirement with a marker
            skipped += 1
            continue
        name = re.match(r"[A-Za-z0-9._-]+", text).group(0)
    checked += 1
    try:
        metadata.version(name)
    except metadata.PackageNotFoundError:
        missing.append(name)
print(json.dumps({"checked": checked, "skipped": skipped, "missing": missing}))
"""


def declared_requirements(project):
    """The project's own declared dependencies: pyproject.toml's
    [project].dependencies, and requirements.txt at the root."""
    reqs, sources = [], []
    pp = project / "pyproject.toml"
    if pp.is_file():
        try:
            data = tomllib.loads(pp.read_text(encoding="utf-8"))
            deps = (data.get("project") or {}).get("dependencies") or []
            if deps:
                reqs += deps
                sources.append("pyproject.toml [project].dependencies")
            poetry = ((data.get("tool") or {}).get("poetry") or {}).get("dependencies") or {}
            extra = [n for n in poetry if n.lower() != "python"]
            if extra:
                reqs += extra
                sources.append("pyproject.toml [tool.poetry.dependencies]")
        except ValueError:
            pass
    rq = project / "requirements.txt"
    if rq.is_file():
        for line in rq.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.split("#", 1)[0].strip()
            if line and not line.startswith("-") and re.match(r"[A-Za-z0-9]", line):
                reqs.append(line)
        sources.append("requirements.txt")
    return reqs, sources


def cmd_deps(args):
    project = Path(args.project)
    py = venv_python(args.venv)
    if not py.exists():
        return emit("missing", "no Python in %s" % args.venv)
    reqs, sources = declared_requirements(project)
    if not reqs:
        return emit("ok", "the project declares no dependencies in pyproject.toml or requirements.txt")
    r = subprocess.run([str(py), "-c", PROBE, json.dumps(reqs)], capture_output=True, text=True, timeout=60,
                       env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    try:
        res = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return emit("failed", "could not inspect the venv: %s" % r.stderr.strip()[-300:])
    if res["missing"]:
        shown = ", ".join(res["missing"][:8]) + (" and %d more" % (len(res["missing"]) - 8) if len(res["missing"]) > 8 else "")
        return emit("failed", "%d of %d declared dependencies are not installed in the venv (from %s): %s"
                    % (len(res["missing"]), res["checked"], "; ".join(sources), shown))
    return emit("ok", "all %d declared dependencies are installed (from %s; %d skipped by their markers)"
                % (res["checked"], "; ".join(sources), res["skipped"]))


# ---------------------------------------------------------------- server

def cmd_server(args):
    for name, version_cmd in (("basedpyright-langserver", "basedpyright"), ("pyright-langserver", "pyright")):
        path = shutil.which(name)
        if not path:
            continue
        version = ""
        vc = shutil.which(version_cmd)
        if vc:
            try:
                r = subprocess.run([vc, "--version"], capture_output=True, text=True, timeout=30)
                version = (r.stdout.strip().splitlines() or [""])[0]
            except (OSError, subprocess.TimeoutExpired):
                pass
        return emit("ok", "%s at %s%s" % (name, path, (" (%s)" % version) if version else ""), server=name, version=version)
    return emit("missing", "neither basedpyright-langserver nor pyright-langserver is on PATH")


# ---------------------------------------------------------------- pyright-config

def strip_json_comments(text):
    return re.sub(r"(?m)^\s*//.*$", "", text)


def cmd_pyright_config(args):
    project = Path(args.project)
    venv = Path(args.venv).resolve()
    seen = []
    cfg = project / "pyrightconfig.json"
    if cfg.is_file():
        try:
            data = json.loads(strip_json_comments(cfg.read_text(encoding="utf-8")))
        except ValueError:
            data = {}
        if data.get("venvPath") and data.get("venv"):
            named = (project / data["venvPath"] / data["venv"]).resolve()
            if named == venv:
                return emit("ok", "pyrightconfig.json names it (venvPath %s, venv %s)" % (data["venvPath"], data["venv"]))
            seen.append("pyrightconfig.json names %s" % named)
    pp = project / "pyproject.toml"
    if pp.is_file():
        try:
            tool = (tomllib.loads(pp.read_text(encoding="utf-8")).get("tool") or {})
        except ValueError:
            tool = {}
        for key in ("pyright", "basedpyright"):
            t = tool.get(key) or {}
            if t.get("venvPath") and t.get("venv"):
                named = (project / t["venvPath"] / t["venv"]).resolve()
                if named == venv:
                    return emit("ok", "pyproject.toml [tool.%s] names it" % key)
                seen.append("[tool.%s] names %s" % (key, named))
    # With no config, pyright uses the python on PATH. The language server and
    # this check both inherit the session's environment, so the PATH here is
    # the one it sees (an inference: the session may run it differently).
    on_path = shutil.which("python") or shutil.which("python3")
    active = os.environ.get("VIRTUAL_ENV")
    if on_path and Path(on_path).resolve().parent.parent == venv or (active and Path(active).resolve() == venv):
        if not seen:
            return emit("ok", "the session's environment has the venv active (VIRTUAL_ENV=%s; python on PATH: %s)"
                        % (active, on_path))
    seen.append("the session's python is %s (VIRTUAL_ENV=%s)" % (on_path, active or "unset"))
    return emit("failed", "the language server will not use %s: %s" % (venv, "; ".join(seen)))


# ---------------------------------------------------------------- tests

TEST_NAME = re.compile(r"(^|/)(test_[^/]*|[^/]*_test)\.py$")


def narrow_test(project):
    """A small unit test file: from the files that git tracks, the smallest one
    over 300 bytes, preferring paths that say unit."""
    try:
        r = subprocess.run(["git", "-C", str(project), "ls-files", "*.py"], capture_output=True, text=True, timeout=30)
        files = [f for f in r.stdout.splitlines() if TEST_NAME.search(f)]
    except (OSError, subprocess.TimeoutExpired):
        files = []
    sized = []
    for f in files:
        try:
            size = (project / f).stat().st_size
        except OSError:
            continue
        if size > 300:
            sized.append(("unit" not in f, size, f))
    return sorted(sized)[0][2] if sized else None


def cmd_tests(args):
    project = Path(args.project)
    py = venv_python(args.venv)
    if not py.exists():
        return emit("missing", "no Python in %s" % args.venv)
    if subprocess.run([str(py), "-c", "import pytest"], capture_output=True).returncode != 0:
        return emit("missing", "pytest is not installed in the venv")
    target = args.test or narrow_test(project)
    if not target:
        return emit("missing", "found no test file (test_*.py or *_test.py) that git tracks")
    dead = "http://127.0.0.1:9"  # no network: each proxied request fails at once
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", HTTP_PROXY=dead, HTTPS_PROXY=dead, http_proxy=dead,
               https_proxy=dead, ALL_PROXY=dead, NO_PROXY="", no_proxy="")
    cmd = [str(py), "-m", "pytest", "-p", "no:cacheprovider", "-q", "-x", "--no-header", target]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=args.timeout, cwd=str(project), env=env)
    except subprocess.TimeoutExpired:
        return emit("failed", "`pytest %s` timed out after %ds" % (target, args.timeout))
    tail = [ln for ln in (r.stdout + r.stderr).strip().splitlines() if ln.strip()]
    last = tail[-1] if tail else ""
    how = "`pytest -p no:cacheprovider -q -x %s`, no bytecode, proxies set to a dead port" % target
    if r.returncode == 0:
        return emit("ok", "%s: %s" % (how, last), test=target)
    reason = next((ln for ln in tail if re.search(r"(Error|error:|ModuleNotFound|ImportError|refused)", ln)), last)
    return emit("failed", "%s: exit %d: %s" % (how, r.returncode, reason[:300]), test=target)


def main():
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("deps", "server", "pyright-config", "tests"):
        p = sub.add_parser(name)
        p.add_argument("--project", required=True)
        p.add_argument("--venv")
        if name == "tests":
            p.add_argument("--test", help="the test file to run (default: a small unit test file)")
            p.add_argument("--timeout", type=int, default=240)
    args = ap.parse_args()
    if args.cmd in ("deps", "pyright-config", "tests") and not args.venv:
        return emit("missing", "no venv given")
    try:
        return {"deps": cmd_deps, "server": cmd_server, "pyright-config": cmd_pyright_config, "tests": cmd_tests}[args.cmd](args)
    except Exception as exc:  # a check reports; it never crashes the doctor
        return emit("failed", "%s: %s" % (type(exc).__name__, exc))


if __name__ == "__main__":
    sys.exit(main())
