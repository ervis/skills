"""Tests for skills/engineering/session-time. Run: python3 -m unittest discover -s tests/session-time

The logs are synthetic. Each expected number is worked out by hand from the
times in the test, in seconds, so the tests do not repeat the script's own sums.
"""

import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "skills/engineering/session-time/scripts/session_time.py"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("session_time", SCRIPT)
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)

ZERO = 1_760_000_000  # 2025-10-09


def at(seconds):
    return datetime.fromtimestamp(ZERO + seconds, timezone.utc).isoformat().replace("+00:00", "Z")


class Log:
    """Writes the rows of a Claude Code log. Times are seconds after ZERO."""

    def __init__(self):
        self.rows, self.count = [], 0

    def add(self, kind, time, **fields):
        self.rows.append({"type": kind, "timestamp": at(time), "cwd": "/work/app", **fields})
        return self

    def prompt(self, time, text="do it", origin="human", **fields):
        return self.add("user", time, message={"content": text}, **({"origin": {"kind": origin}} if origin else {}), **fields)

    def response(self, asked, *blocks, request_row=True):
        """blocks: (end, "think", seconds) | (end, "text") | (end, tool, id, input, seconds)"""
        self.count += 1
        ref = "ref%d" % self.count
        if request_row:
            self.add("api-request", asked, id=ref)
        for block in blocks:
            row = {"requestId": "req%d" % self.count, "requestRef": ref}
            if block[1] == "think":
                content, row["thinkingDurationMs"] = {"type": "thinking", "thinking": ""}, int(block[2] * 1000)
            elif block[1] == "text":
                content = {"type": "text", "text": "words"}
            else:
                content = {"type": "tool_use", "id": block[2], "name": block[1], "input": block[3]}
                row["toolInputStreamMs"] = int(block[4] * 1000)
            self.add("assistant", block[0], message={"content": [content]}, **row)
        return self

    def tool(self, call, started, ended, source="config"):
        if started is not None:
            self.add("call-started", started, toolUseId=call, name="x")
        return self.add("user", ended, message={"content": [{"type": "tool_result", "tool_use_id": call}]},
                        permissionDecision={"decision": "accept", "source": source})

    def write(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in self.rows))
        return path


class Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "projects"
        self.main = self.root / "-work-app" / "aaaa1111.jsonl"

    def analyse(self, log, **agents):
        """agents: name=(Log, id of the tool call that started it)"""
        path = log.write(self.main)
        for name, (agent, call) in agents.items():
            file = agent.write(path.with_suffix("") / "subagents" / ("agent-%s.jsonl" % name))
            file.with_suffix(".meta.json").write_text(json.dumps(
                {"description": name, "agentType": "helper", "toolUseId": call, "spawnDepth": 1}))
        return st.analyse(st.read_claude_code(path))

    def seconds(self, table):
        return {leaf[1]: ms / 1000 for leaf, ms in table.items()}


class Attribution(Case):
    def test_parallel_tools_count_once_in_wall_time_and_twice_in_agent_time(self):
        log = Log().prompt(0)
        log.response(1, (4, "think", 2), (5, "Bash", "b", {"command": "grep x ."}, 1), (6, "Read", "r", {"file_path": "/f"}, 1))
        log.tool("b", 6, 8).tool("r", 6, 10)
        log.response(10.5, (12.5, "text"))
        result = self.analyse(log)
        self.assertEqual(result["wall"], 12500)
        self.assertEqual(self.seconds(result["leaves"]), {
            "Unaccounted": 1.5,                      # 0-1 and 10-10.5
            "Model: waiting for first output": 1.0,  # 1-2
            "Model: thinking": 2.0,                  # 2-4
            "Model: writing tool calls": 2.0,        # 4-6
            "Read": 4.0,                             # 6-10, Read ends last, so it held the turn
            "Model: writing text": 2.0})             # 10.5-12.5
        agent = self.seconds(result["agent"])
        self.assertEqual((agent["Read"], agent["Bash (read and search)"]), (4.0, 2.0))
        # Both calls explore: 5 s of model time (1-6) and 6 s of tools (4 + 2).
        self.assertEqual(result["activities"]["explore"], [5000, 6000, 2])
        self.assertEqual(result["activities"]["answer"], [2000, 0, 0])
        self.assertEqual(result["programs"]["grep"][:3], [2500, 2000, 1])  # 1 own + 3/2 shared

    def test_a_tool_that_runs_while_the_model_writes_is_model_time(self):
        log = Log().prompt(0).response(0, (2, "Read", "r", {}, 2), (6, "Write", "w", {}, 4))
        log.tool("r", 2, 3).tool("w", 6, 7)
        wall = self.seconds(self.analyse(log)["leaves"])
        self.assertEqual(wall, {"Model: writing tool calls": 6.0, "Write": 1.0})

    def test_gaps_go_to_what_ended_them(self):
        log = Log().prompt(0).response(0, (2, "text"))
        log.prompt(12).response(12, (13, "text"))                             # 10 s human
        log.prompt(18, origin="task-notification").response(18, (19, "text"))  # 5 s background
        log.prompt(22, isMeta=True, origin=None).response(23, (24, "text"))    # nobody waited: 4 s
        wall = self.seconds(self.analyse(log)["leaves"])
        self.assertEqual(wall, {"Model: writing text": 5.0, "Waiting for the human": 10.0,
                                "Waiting for background work or another session": 5.0, "Unaccounted": 4.0})

    def test_question_to_the_human_is_waiting(self):
        log = Log().prompt(0).response(0, (1, "AskUserQuestion", "q", {"questions": []}, 1)).tool("q", None, 31, "user_temporary")
        result = self.analyse(log)
        self.assertEqual(self.seconds(result["leaves"]), {"Model: writing tool calls": 1.0, "Waiting for the human": 30.0})
        self.assertNotIn("Waiting for the human", self.seconds(result["agent"]))

    def test_interrupted_response_is_model_time_and_a_rewritten_prompt_is_human_time(self):
        log = Log().prompt(0).response(0, (1, "text"))
        log.prompt(3).add("api-request", 3, id="lost1")
        log.prompt(7, "[Request interrupted by user]", interruptedMessageId="m")   # 4 s of model
        log.prompt(10).add("api-request", 10, id="lost2")                         # 3 s of human
        log.prompt(15, "do it better").response(15, (16, "text"))                 # 5 s of human
        wall = self.seconds(self.analyse(log)["leaves"])
        self.assertEqual(wall, {"Model: writing text": 2.0, "Waiting for the human": 10.0,
                                "Model: interrupted, no output logged": 4.0})

    def test_idle_compaction_does_not_end_a_wait_or_extend_the_session(self):
        boundary = {"subtype": "compact_boundary", "compactMetadata": {"durationMs": 60000}}
        log = Log().prompt(0).response(0, (1, "text")).add("system", 3000, **boundary)
        log.prompt(4000).response(4000, (4001, "text")).add("system", 9000, **boundary)
        result = self.analyse(log)
        self.assertEqual(result["wall"], 4001000)
        self.assertEqual(self.seconds(result["leaves"]), {
            "Model: writing text": 2.0, "Model: compaction": 60.0, "Waiting for the human": 3939.0})

    def test_log_without_request_and_start_rows(self):
        log = Log().prompt(0).response(0, (3, "think", 2), (4, "Bash", "b", {"command": "make"}, 1), request_row=False)
        log.rows.append({"type": "user", "timestamp": at(9), "message": {"content": [{"type": "tool_result", "tool_use_id": "b"}]}})
        log.response(9, (11, "text"), request_row=False)
        result = self.analyse(log)
        self.assertEqual(self.seconds(result["leaves"]), {
            "Model: waiting for first output": 1.0, "Model: thinking": 2.0, "Model: writing tool calls": 1.0,
            "Bash (run)": 5.0, "Model: writing text": 2.0})
        self.assertEqual(result["approval_unseen"], 1)

    def test_call_without_a_result_counts_up_to_the_last_row(self):
        log = Log().prompt(0).response(0, (1, "Bash", "b", {"command": "make"}, 1), (2, "Read", "r", {}, 1)).tool("r", 2, 6)
        result = self.analyse(log)
        self.assertEqual((result["open"], result["wall"]), (1, 6000))


class SubAgents(Case):
    def background(self):
        """Two agents in the background. The main agent ends its turn at 3."""
        log = Log().prompt(0).response(0, (1, "Agent", "a1", {"prompt": "p"}, 1), (2, "Agent", "a2", {"prompt": "p"}, 1))
        log.tool("a1", 2, 2).tool("a2", 2, 2).response(2, (3, "text"))
        log.prompt(22, origin="peer", isMeta=True).response(22, (23, "text"))
        one = Log().add("attachment", -50, attachment={}).prompt(2, origin=None)
        one.response(2, (10, "Read", "r1", {}, 8)).tool("r1", None, 11).response(11, (12, "SubagentHandback", "h", {}, 1)).tool("h", None, 12)
        two = Log().prompt(2, origin=None).response(2, (20, "text"))
        return log, {"one": (one, "a1"), "two": (two, "a2")}

    def test_parallel_agents(self):
        log, agents = self.background()
        result = self.analyse(log, **agents)
        self.assertEqual(self.seconds(result["leaves"]), {
            "Model: writing tool calls": 2.0, "Model: writing text": 2.0,
            "Sub-agents": 17.0,                                          # 3-20, at least one works
            "Waiting for background work or another session": 2.0})      # 20-22
        # main 4 + one 10 + two 18. The copied attachment row at -50 is not work.
        self.assertEqual(sum(result["agent"].values()), 32000)
        self.assertEqual([l[0].name for l in result["lanes"]], ["Main agent", "one (helper)", "two (helper)"])
        self.assertEqual([l[3] for l in result["lanes"]], [0, 9000, 0])  # only one reads: 8 + 1
        # one writes its hand-back for 1 s, two answers for 18 s.
        self.assertEqual(result["activities"]["report"], [19000, 0, 1])

    def test_agent_in_the_foreground(self):
        log = Log().prompt(0).response(0, (1, "Task", "t", {"prompt": "p"}, 1)).tool("t", 1, 11).response(11, (12, "text"))
        agent = Log().prompt(1.5, origin=None).response(2, (10, "text"))
        result = self.analyse(log, helper=(agent, "t"))
        self.assertEqual(self.seconds(result["leaves"]), {
            "Model: writing tool calls": 1.0, "Sub-agents": 10.0, "Model: writing text": 1.0})
        self.assertEqual(sum(result["agent"].values()), 10000)  # the wait for the agent is not counted again


class Shell(unittest.TestCase):
    def test_classify(self):
        for command, expected in {
            "grep -rn foo src | head -5": ("explore", "grep"),
            "cd /x && ls -la 2>/dev/null; cat a.txt": ("explore", "ls"),
            "git -C \"$R\" log --oneline": ("explore", "git log"),
            "git commit -m 'grep it'": ("run", "git commit"),
            "ls && npm test": ("run", "npm"),
            "/usr/bin/time -v cargo test": ("run", "cargo"),
            "FOO=1 timeout 20 ./run.sh": ("run", "run.sh"),
            "for f in *.py; do wc -l $f; done": ("explore", "wc"),
            "cat > a.txt <<'EOF'\nnpm test; rm x\nEOF\nls": ("edit", "cat > file"),
            "sed -i s/a/b/ f": ("edit", "sed -i"),
            "sed -n 1,5p f": ("explore", "sed"),
            "echo \"unbalanced": ("run", "shell built-ins"),
            "python3 - <<'E'\nprint(1)\nE": ("run", "python3"),
            "": ("run", "shell built-ins"),
        }.items():
            with self.subTest(command=command):
                self.assertEqual(st.classify_shell(command), expected)

    def test_env_is_not_the_program(self):
        for command, program in [
            ("env -u VIRTUAL_ENV timeout 600 claude -p hi", "claude"),
            ("timeout 600 env -u VIRTUAL_ENV claude -p hi", "claude"),
            ("env FOO=1 python3 x.py", "python3"),
            ("env -i -u A --unset=B --unset C -C /tmp FOO=1 python3 x.py", "python3"),
            ("env -S 'python3 -u' x.py", "python3"),
            ("env", "shell built-ins"),
        ]:
            with self.subTest(command=command):
                self.assertEqual(st.classify_shell(command), ("run", program))


class CommandLine(Case):
    def run_script(self, *args, cwd=None):
        return subprocess.run([sys.executable, "-I", str(SCRIPT), "--logs", str(self.root), "--out-dir",
                               str(self.root.parent / "out"), *args], capture_output=True, text=True, cwd=cwd)

    def write_sessions(self):
        Log().prompt(0, "</script><img src=x onerror=alert(1)>").response(0, (5, "text")).write(self.main)
        with self.main.open("a") as handle:
            handle.write("not json\n")
        Log().prompt(86400 * 3).response(86400 * 3, (86400 * 3 + 9, "text")).write(self.root / "-work-app" / "bbbb2222.jsonl")
        Log().prompt(2).response(2, (4, "text")).write(self.root / "-other" / "cccc3333.jsonl")
        for number, name in enumerate(["-work-app/aaaa1111", "-work-app/bbbb2222", "-other/cccc3333"]):
            os.utime(self.root / (name + ".jsonl"), (ZERO + 86400 * 3 * (number == 1) + 99,) * 2)

    def report(self, done):
        self.assertEqual(done.returncode, 0, done.stderr)
        html = Path(re.search(r"^Report: (.+)$", done.stdout, re.M)[1]).read_text()
        blocks = re.findall(r'<script type="application/json" id="(\w+)">(.*?)</script>', html, re.S)
        return html, {name: json.loads(text) for name, text in blocks}

    def test_selection(self):
        self.write_sessions()
        for args, expected in {
            ("aaaa",): ["aaaa1111"],
            ("aaaa1111", str(self.root / "-other" / "cccc3333.jsonl")): ["aaaa1111", "cccc3333"],
            ("--project", "/work/app"): ["bbbb2222", "aaaa1111"],
            ("--all",): ["bbbb2222", "aaaa1111", "cccc3333"],  # longest first
            ("--all", "--since", "2025-10-11"): ["bbbb2222"],
            ("--all", "--until", "2025-10-10"): ["aaaa1111", "cccc3333"],
        }.items():
            with self.subTest(args=args):
                _, data = self.report(self.run_script(*args))
                self.assertEqual([s["id"] for s in data["index"]["sessions"]], expected)

    def test_default_is_the_latest_session_of_the_current_project(self):
        self.write_sessions()
        with tempfile.TemporaryDirectory() as folder:
            place = self.root / re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(folder))
            (self.root / "-work-app").rename(place)
            _, data = self.report(self.run_script(cwd=folder))
        self.assertEqual([s["id"] for s in data["index"]["sessions"]], ["bbbb2222"])

    def test_report_is_self_contained_and_adds_up(self):
        self.write_sessions()
        done = self.run_script("--all")
        html, data = self.report(done)
        self.assertNotIn("<img", html)
        self.assertNotRegex(html, r"(src|href)=[\"']?https?:|@import|url\(")
        total = data["index"]["total"]
        self.assertEqual(total["wall"], 16000)  # 5 + 9 + 2
        self.assertEqual(total["clock"], 14000)  # the 2 s session runs inside the 5 s one
        self.assertEqual(sum(row[2] for row in total["leaves"]), 16000)
        self.assertIn("1 line(s) are not valid records", done.stdout)
        self.assertEqual(sorted(data), ["index", "s0", "s1", "s2"])

    def test_errors_say_what_is_wrong(self):
        self.write_sessions()
        for args, message in {("zzzz",): "No session zzzz", ("--all", "aaaa"): "not a mix",
                              ("--project", "/nowhere"): "No Claude Code sessions for the project",
                              ("--all", "--since", "2030-01-01"): "No session with work"}.items():
            with self.subTest(args=args):
                done = self.run_script(*args)
                self.assertNotEqual(done.returncode, 0)
                self.assertIn(message, done.stderr)


if __name__ == "__main__":
    unittest.main()
