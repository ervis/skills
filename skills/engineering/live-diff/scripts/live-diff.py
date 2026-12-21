#!/usr/bin/env python3
"""Keep a diff of a git working tree open while an agent changes it.

The watched repository is only read. The viewer runs on a "shadow": a temporary
git directory that borrows the real objects, has its own HEAD and index, and
uses the real files as its working tree. HEAD of the shadow is the left side of
the comparison, so one plain "working tree" diff also covers the commits of a
branch, and nothing that the viewer does can lock or change the real index.

Needs git, Python 3.9+ and tuicr. Without tuicr it shows a coloured diff in less.
"""
import argparse
import hashlib
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

POLL_SECONDS = 1.0


class Fail(Exception):
    pass


def run(cmd, cwd=None, env=None, data=None, check=True):
    done = subprocess.run(cmd, cwd=cwd, env=env, input=data, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE)
    if check and done.returncode:
        raise Fail(f"{shlex.join(map(str, cmd))}: {done.stderr.decode(errors='replace').strip()}")
    return done.stdout


def clean_env(**extra):
    # A GIT_DIR or GIT_INDEX_FILE left over from a hook would point at another repository.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return {**env, "GIT_OPTIONAL_LOCKS": "0", **extra}


def git(repo, *args, check=True):
    """Run a git command that only reads, in the watched repository."""
    return run(["git", "-C", str(repo), *args], env=clean_env(), check=check).decode(
        errors="surrogateescape").strip()


# --- What to compare -------------------------------------------------------

def firstmate_meta(task):
    """The file where firstmate records the worktree of a task."""
    home = Path(os.environ.get("FM_HOME") or "~/c/firstmate").expanduser()
    return home / "state" / f"{task}.meta"


def resolve_target(target):
    """Return (top folder of the working tree, name to show)."""
    name = None
    path = Path(target).expanduser()
    if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", target) and firstmate_meta(target).is_file():
        found = re.findall(r"^worktree=(.+)$", firstmate_meta(target).read_text(), re.M)
        if not found:
            raise Fail(f"{firstmate_meta(target)} has no worktree= line")
        name, path = target, Path(found[-1].strip())
    if not path.is_dir():
        raise Fail(f"{path} is not a folder" + (f" (the worktree of task {name})" if name else
                   f", and {firstmate_meta(target).parent} has no task with that id"))
    top = git(path, "rev-parse", "--show-toplevel", check=False)
    if not top:
        raise Fail(f"{path} is not in a git working tree")
    return Path(top), name or Path(top).name


def branch_of(repo):
    return git(repo, "symbolic-ref", "--short", "-q", "HEAD", check=False) or "detached"


def find_base(repo, wanted=None):
    """Return (ref, commit): where the branch started, or (None, None)."""
    if wanted:
        commit = git(repo, "merge-base", wanted, "HEAD", check=False)
        if not commit:
            raise Fail(f"no common commit between '{wanted}' and HEAD")
        return wanted, commit
    remote = git(repo, "symbolic-ref", "--short", "-q", "refs/remotes/origin/HEAD", check=False)
    names = [remote.split("/", 1)[1]] if remote else ["main", "master"]
    current, best = branch_of(repo), None
    for ref in [f"origin/{n}" for n in names] + [n for n in names if n != current]:
        commit = git(repo, "merge-base", ref, "HEAD", check=False)
        if commit:
            # The local and the remote default branch can differ: the nearer one is the start.
            ahead = int(git(repo, "rev-list", "--count", f"{commit}..HEAD"))
            if best is None or ahead < best[0]:
                best = (ahead, ref, commit)
    return best[1:] if best else (None, None)


# --- The shadow ------------------------------------------------------------

class Shadow:
    def __init__(self, repo, folder, mode, base=None, refs=None):
        self.repo, self.mode, self.base_ref, self.refs = repo, mode, base, refs
        self.state = None
        self.index_seen = None
        self.view = Path(folder) / repo.name
        self.gitdir = self.view / ".git"
        self.files = self.view if mode == "refs" else repo
        self._create()

    def _real(self, what):
        return Path(git(self.repo, "rev-parse", "--path-format=absolute", "--git-path", what))

    def _create(self):
        kind = git(self.repo, "rev-parse", "--show-object-format")
        run(["git", "init", "-q", "--template=", f"--object-format={kind}", str(self.view)],
            env=clean_env())
        info = self.gitdir / "objects" / "info"
        info.mkdir(parents=True, exist_ok=True)
        (info / "alternates").write_text(f"{self._real('objects')}\n")
        (self.gitdir / "info").mkdir(exist_ok=True)
        for extra in ("info/exclude", "info/attributes", "shallow"):
            if self._real(extra).is_file():
                shutil.copyfile(self._real(extra), self.gitdir / extra)

        def quoted(path):
            return '"' + str(path).replace("\\", "\\\\").replace('"', '\\"') + '"'
        with open(self.gitdir / "config", "a") as config:
            config.write(f"[include]\n\tpath = {quoted(self._real('config'))}\n"
                         f"[core]\n\tbare = false\n\tfsmonitor = false\n"
                         f"\tworktree = {quoted(self.files)}\n")

    def git(self, *args, index="index", data=None, check=True):
        env = clean_env(GIT_DIR=str(self.gitdir), GIT_WORK_TREE=str(self.files),
                        GIT_INDEX_FILE=str(self.gitdir / index), GIT_LFS_SKIP_SMUDGE="1",
                        GIT_AUTHOR_NAME="live-diff", GIT_AUTHOR_EMAIL="live-diff@localhost",
                        GIT_COMMITTER_NAME="live-diff", GIT_COMMITTER_EMAIL="live-diff@localhost")
        return run(["git", *args], cwd=self.files, env=env, data=data, check=check)

    def _set_head(self, label, commit):
        if not label or subprocess.run(["git", "check-ref-format", f"refs/heads/{label}"]).returncode:
            label = "live-diff"
        # Drop the old branch first: "a" and "a/b" cannot both exist.
        shutil.rmtree(self.gitdir / "refs" / "heads", ignore_errors=True)
        (self.gitdir / "refs" / "heads").mkdir(parents=True)
        self.git("symbolic-ref", "HEAD", f"refs/heads/{label}")
        if commit:
            self.git("update-ref", f"refs/heads/{label}", commit)

    def sync(self):
        """Follow the watched repository. Return {changed path: fingerprint}."""
        return self._sync_refs() if self.mode == "refs" else self._sync_files()

    def _sync_files(self):
        head = git(self.repo, "rev-parse", "-q", "--verify", "HEAD", check=False)
        branch = branch_of(self.repo)
        if self.mode == "branch":
            ref, commit = find_base(self.repo, self.base_ref)
            if not commit:
                raise Fail("cannot find the default branch: give it with --base <ref>")
            label = f"{branch}-since-{ref.removeprefix('origin/')}"
        else:
            label, commit = branch, head
        if (label, commit) != self.state:
            self._set_head(label, commit)
            self.state = (label, commit)

        real = self._real("index")
        if real.is_file():
            stat = real.stat()
            seen = (stat.st_mtime_ns, stat.st_size, stat.st_ino)
            if seen != self.index_seen:
                for shared in real.parent.glob("sharedindex.*"):
                    shutil.copyfile(shared, self.gitdir / shared.name)
                for name in ("index", "index-watch"):
                    copy = self.gitdir / f"{name}.new"
                    shutil.copyfile(real, copy)
                    # git trusts a file that is older than the index, so keep the index's time.
                    os.utime(copy, ns=(0, stat.st_mtime_ns))
                    copy.replace(self.gitdir / name)
                self.index_seen = seen

        # A second copy of the index: only the viewer reads the first (see reloaded_at).
        out = self.git("status", "--porcelain=v2", "-z", "--untracked-files=all", "--no-renames",
                       index="index-watch")
        changes = {}
        for entry in out.split(b"\0"):
            fields = {b"1": 8, b"u": 10, b"?": 1}.get(entry[:1])
            if fields:
                changes[entry.split(b" ", fields)[-1]] = None
        if self.mode == "branch" and commit:
            for name in self.git("diff", "--cached", "--name-only", "-z", "--no-renames", "HEAD",
                                 index="index-watch").split(b"\0"):
                if name:
                    changes.setdefault(name, None)
        for name in changes:
            try:
                stat = os.lstat(os.path.join(os.fsencode(self.files), name))
                changes[name] = (stat.st_mtime_ns, stat.st_size, stat.st_mode)
            except OSError:
                changes[name] = (0, "deleted")
        return changes

    def _sync_refs(self):
        left, dots, right = self.refs
        a, b = (git(self.repo, "rev-parse", "-q", "--verify", f"{r}^{{commit}}", check=False)
                for r in (left, right))
        if not a or not b:
            raise Fail(f"'{left if not a else right}' is not a commit or a branch")
        if dots == "...":
            a = git(self.repo, "merge-base", a, b, check=False)
            if not a:
                raise Fail(f"no common commit between '{left}' and '{right}'")
        if (a, b) != self.state:
            # Only the changed files go in the two trees, so a big repository stays fast.
            raw = self.git("diff-tree", "-r", "-z", "--raw", "--no-abbrev", "--no-renames", a, b)
            parts = raw.split(b"\0")
            sides, self.changed = ([], []), {}
            for meta, path in zip(parts[::2], parts[1::2]):
                mode_a, mode_b, sha_a, sha_b, _ = meta[1:].split(b" ")
                for side, mode, sha in ((sides[0], mode_a, sha_a), (sides[1], mode_b, sha_b)):
                    if mode != b"000000":
                        side.append(mode + b" " + sha + b"\t" + path + b"\0")
                self.changed[path] = (0, sha_b)
            trees = []
            for side in sides:
                (self.gitdir / "index-build").unlink(missing_ok=True)
                self.git("update-index", "-z", "--index-info", index="index-build",
                         data=b"".join(side))
                trees.append(self.git("write-tree", index="index-build").decode().strip())
            commit = self.git("commit-tree", trees[0], "-m", left).decode().strip()
            self._set_head(refs_label(self.repo, self.refs), commit)
            self.git("read-tree", "--reset", "-u", trees[1])
            self.state = (a, b)
        return self.changed

    # The viewer reads the index each time that it loads the diff. An access time
    # in the past therefore changes exactly when the reader reloads.
    def arm(self):
        index = self.gitdir / "index"
        if index.exists():
            os.utime(index, ns=(0, index.stat().st_mtime_ns))

    def reloaded_at(self):
        index = self.gitdir / "index"
        return index.stat().st_atime_ns if index.exists() else 0


def refs_label(repo, refs):
    # print_comments finds the comments by this label, in the sessions of every repository.
    unique = hashlib.sha256(str(repo).encode()).hexdigest()[:6]
    return re.sub(r"[^A-Za-z0-9_-]", "-", f"{refs[0]}-to-{refs[2]}-{unique}")


# --- Watching --------------------------------------------------------------

class Watcher(threading.Thread):
    """Keeps the shadow in step, and counts the files that changed since the last load."""

    def __init__(self, shadow, title, log):
        super().__init__(daemon=True)
        self.shadow, self.title, self.log = shadow, title, log
        self.current = shadow.sync()
        self.loaded = {}
        self.waiting = None
        self.stop = threading.Event()
        self.lock = threading.Lock()
        self.can_count = self._access_times_work()

    def _access_times_work(self):
        self.shadow.arm()
        index = self.shadow.gitdir / "index"
        if index.exists():
            index.read_bytes()
        works = self.shadow.reloaded_at() > 0
        self.shadow.arm()
        return works

    def tick(self):
        with self.lock:
            # Look before sync: sync can replace the index, and lose the access time with it.
            loaded_at = self.shadow.reloaded_at()
            before, self.current = self.current, self.shadow.sync()
            if loaded_at:
                self.loaded = {}
                for name, mark in self.current.items():
                    # A file written after the load was not in it.
                    if mark[0] <= loaded_at:
                        self.loaded[name] = mark
                    elif name in before:
                        self.loaded[name] = before[name]
                self.shadow.arm()
            names = self.current.keys() | self.loaded.keys()
            waiting = sum(self.current.get(n) != self.loaded.get(n) for n in names)
            if waiting != self.waiting:
                self.waiting = waiting
                self.log(f"{waiting} file(s) waiting, {len(self.current)} in the diff")
                if self.can_count:
                    self.title(waiting, len(self.current))

    def run(self):
        while not self.stop.is_set():
            start = time.monotonic()
            try:
                self.tick()
            except (Fail, OSError) as error:  # for example in the middle of a rebase: try again
                self.log(f"skipped one check: {error}")
            self.stop.wait(max(POLL_SECONDS, 5 * (time.monotonic() - start)))


def window_title(name, own_window):
    """Return a function that shows the count in the tab that live-diff opened, and in no other."""
    if own_window == "tmux" and os.environ.get("TMUX_PANE"):
        rename = ["tmux", "rename-window", "-t", os.environ["TMUX_PANE"]]
    elif own_window == "herdr" and os.environ.get("HERDR_TAB_ID"):
        rename = ["herdr", "tab", "rename", os.environ["HERDR_TAB_ID"]]
    else:
        return lambda waiting, total: None

    def show(waiting, total):
        text = f"diff {name}" + (f" ●{waiting}" if waiting else "" if total else " (no changes)")
        subprocess.run([*rename, text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return show


# --- Viewing ---------------------------------------------------------------

def wait_for_changes(watcher, what, hint):
    print(f"No changes yet: {what}.\n{hint}Waiting for the first one. Ctrl-C stops.", flush=True)
    while not watcher.current:
        time.sleep(0.2)


def show_tuicr(shadow):
    return subprocess.run(["tuicr", "-w", "--no-update-check"], cwd=shadow.view,
                          env=clean_env()).returncode


def show_plain(shadow):
    """The fallback: no comments, no file tree, and a reload starts at the top."""
    while True:
        index = shadow.gitdir / "index-plain"
        if (shadow.gitdir / "index").exists():
            shutil.copy2(shadow.gitdir / "index-watch" if shadow.mode != "refs"
                         else shadow.gitdir / "index", index)
        if shadow.mode != "refs":
            shadow.git("add", "--intent-to-add", "--", ".", index=index.name)
        diff = shadow.git("diff", "--color=always", "--stat", "--patch", "HEAD", index=index.name)
        subprocess.run(["less", "-R", "-+F", "-+X"], input=diff)
        if input("Enter reloads the diff, q quits: ").strip().lower() == "q":
            return 0


def view(args, repo, name):
    log_file = open(args.log, "a", buffering=1) if args.log else None

    def log(text):
        if log_file:
            log_file.write(f"{time.strftime('%H:%M:%S')}.{time.time_ns() // 10**6 % 1000:03d} {text}\n")

    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    signal.signal(signal.SIGHUP, lambda *_: sys.exit(129))
    folder = tempfile.mkdtemp(prefix="live-diff-")
    try:
        return review(args, repo, name, folder, log)
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def review(args, repo, name, folder, log):
    shadow = Shadow(repo, folder, args.mode, args.base, args.refs)
    watcher = Watcher(shadow, window_title(name, args.own_window), log)
    what = {"head": "no uncommitted work", "branch": "nothing since the start of the branch",
            "refs": "the two sides are the same"}[args.mode]
    hint = ""
    if args.mode == "head":
        ref, commit = find_base(repo)
        count = int(git(repo, "rev-list", "--count", f"{commit}..HEAD")) if commit else 0
        if count:
            hint = f"The branch has {count} commit(s) since {ref}: --branch shows them.\n"
    watcher.start()
    try:
        while True:
            if not watcher.current:
                wait_for_changes(watcher, what, hint)
            code = show_tuicr(shadow) if shutil.which("tuicr") else show_plain(shadow)
            # tuicr refuses to start on an empty diff: the change went away again.
            if code == 0 or watcher.current:
                return code
    except KeyboardInterrupt:
        return 0
    finally:
        watcher.stop.set()
        watcher.join(timeout=5)


# --- The window ------------------------------------------------------------

def open_window(args, repo, name):
    """Open the view in a new tab, or print the command that does."""
    place = args.open
    if place == "auto":
        place = ("herdr" if os.environ.get("HERDR_PANE_ID") and shutil.which("herdr") else
                 "tmux" if os.environ.get("TMUX") and shutil.which("tmux") else
                 "zellij" if os.environ.get("ZELLIJ") and shutil.which("zellij") else "none")
    command = [sys.executable, os.path.abspath(__file__), str(repo), "--name", name]
    if args.mode == "branch":
        command += ["--branch"] + (["--base", args.base] if args.base else [])
    if args.mode == "refs":
        command += ["--refs", "".join(args.refs)]
    if args.log:
        command += ["--log", os.path.abspath(args.log)]
    if place != "none":
        try:
            open_in(place, [*command, "--own-window", place], repo, f"diff {name}")
            print(f"Opened 'diff {name}' in {place}. It shows {repo}.")
            return 0
        except (Fail, OSError) as error:
            print(f"Could not open a tab in {place}: {error}\n")
    print(f"Run this in a new terminal:\n\n{shlex.join(command)}")
    return 0


def open_in(place, command, repo, title):
    if place == "tmux":
        run(["tmux", "new-window", "-d", "-n", title, "-c", str(repo), shlex.join(command)])
    elif place == "zellij":
        run(["zellij", "run", "--name", title, "--cwd", str(repo), "--", *command])
    else:
        workspace = os.environ.get("HERDR_WORKSPACE_ID")
        reply = run(["herdr", "tab", "create", *(["--workspace", workspace] if workspace else []),
                     "--cwd", str(repo), "--label", title, "--no-focus"])
        try:
            pane = json.loads(reply)["result"]["root_pane"]["pane_id"]
        except (ValueError, KeyError, TypeError):
            raise Fail(f"herdr opened no tab that can be read. It answered: {reply.decode()[:200]}")
        run(["herdr", "pane", "run", pane, shlex.join(command)])


# --- The comments ----------------------------------------------------------

def print_comments(args, repo):
    if not shutil.which("tuicr"):
        raise Fail("comments need tuicr, and it is not installed")
    branch = branch_of(repo)
    # tuicr names a session <repo>@<branch with "-" for "/">/..., and the shadow sets the branch.
    if args.mode == "refs":
        where, labels = ["--all"], (refs_label(repo, args.refs) + "/",)
    else:
        # A worktree folder can be used again for another branch, so match the branch too.
        slug = branch.replace("/", "-")
        where, labels = ["--repo", str(repo)], (f"{slug}/", f"{slug}-since-")
    sessions = json.loads(run(["tuicr", "review", "list", *where]) or b"[]")
    count = 0
    for session in sessions:
        if not session.get("comment_count") \
                or not session["slug"].partition("@")[2].startswith(labels):
            continue
        for item in json.loads(run(["tuicr", "review", "comments", "--session", session["path"]])):
            count += 1
            kind = item.get("comment_type")
            old = " (old side: the line was changed or removed)" if item.get("side") == "old" else ""
            print(f"{count}. {item.get('location') or 'whole review'}{old}"
                  f"{f' [{kind}]' if kind and kind != 'none' else ''}\n"
                  + "\n".join(f"   {line}" for line in item["content"].splitlines()))
    print(f"\n{count} comment(s) on {branch if args.mode != 'refs' else ''.join(args.refs)} in {repo}."
          + (" A line number is from when the comment was written." if count else ""))
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Keep a diff of a git working tree open while an agent changes it. "
                    "In tuicr, :e loads the newest changes.")
    parser.add_argument("target", nargs="?", default=".",
                        help="a folder, or a firstmate task id (default: the current folder)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--branch", action="store_true",
                      help="everything since the branch left the default branch, with uncommitted work")
    mode.add_argument("--refs", metavar="A..B",
                      help="two commits or branches; A...B compares B with the commit where it left A")
    parser.add_argument("--base", metavar="REF",
                        help="the branch to start from, for --branch (default: found automatically)")
    parser.add_argument("--open", nargs="?", const="auto",
                        choices=["auto", "tmux", "herdr", "zellij", "none"],
                        help="open the view in a new tab of the terminal multiplexer")
    parser.add_argument("--comments", action="store_true",
                        help="print the saved review comments, and stop")
    parser.add_argument("--log", metavar="FILE", help="write what the watcher sees to FILE")
    parser.add_argument("--name", help=argparse.SUPPRESS)
    parser.add_argument("--own-window", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.base and args.refs:
        parser.error("--base is for --branch")
    args.mode = "refs" if args.refs else "branch" if args.branch or args.base else "head"
    if args.refs:
        parts = re.fullmatch(r"(.+?)(\.\.\.?)([^.].*)", args.refs)
        if not parts:
            parser.error("--refs needs A..B or A...B")
        args.refs = parts.groups()
    try:
        repo, name = resolve_target(args.target)
        if args.mode != "head" and not args.comments:
            # Fail here, not in a window that closes at once.
            if args.mode == "branch" and not find_base(repo, args.base)[1]:
                raise Fail("cannot find the default branch: give it with --base <ref>")
            for ref in args.refs[::2] if args.refs else ():
                if not git(repo, "rev-parse", "-q", "--verify", f"{ref}^{{commit}}", check=False):
                    raise Fail(f"'{ref}' is not a commit or a branch")
        if args.comments:
            return print_comments(args, repo)
        if args.open:
            return open_window(args, repo, args.name or name)
        if not sys.stdout.isatty():
            args.open = "none"
            return open_window(args, repo, args.name or name)
        return view(args, repo, args.name or name)
    except Fail as error:
        print(f"live-diff: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
