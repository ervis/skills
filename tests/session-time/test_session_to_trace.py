"""Tests for the trace file of a session. Run: python3 -m unittest discover -s tests/session-time

The logs are synthetic, and each expected number is worked out by hand.
"""

import json
import subprocess
import sys
import unittest

from test_session_time import SCRIPT, Case, Log

TRACE = SCRIPT.with_name("session_to_trace.py")


class TraceFile(Case):
    def trace(self, log, **agents):
        self.analyse(log, **agents)  # writes the logs
        run = subprocess.run([sys.executable, "-I", str(TRACE), str(self.main), "--out-dir", str(self.root / "out")],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        with open(run.stdout.strip(), encoding="utf-8") as handle:
            data = json.load(handle)
        return data, [e for e in data["traceEvents"] if e["ph"] == "X"]

    def session(self):
        log = Log().prompt(0, "fix it")
        log.response(1, (4, "think", 2), (5, "Bash", "b", {"command": "grep x ."}, 1), (6, "Read", "r", {"file_path": "/f"}, 1))
        log.tool("b", 6, 8).tool("r", 6, 10)
        log.response(10, (12, "Agent", "a", {"prompt": "look"}, 1))
        log.tool("a", 12, 20)
        log.response(20, (22, "text"))
        agent = Log().prompt(12, "look", origin=None)
        agent.response(13, (15, "Bash", "c", {"command": "npm test"}, 1)).tool("c", None, 19)
        return self.trace(log, helper=(agent, "a"))

    def test_spans_have_the_times_and_the_nesting_of_the_session(self):
        _, spans = self.session()
        by_id = {s["args"]["id"]: s for s in spans}
        read = next(s for s in spans if s["name"] == "Read")
        self.assertEqual((read["ts"], read["dur"]), (6_000_000, 4_000_000))
        chain, up = [], read
        while up:
            chain.append(up["cat"])
            up = by_id.get(up["args"]["parent"])
        self.assertEqual(chain, ["Read and search", "Step", "Turn", "Session"])
        lane = next(s for s in spans if s["cat"] == "Sub-agent")
        self.assertEqual(by_id[lane["args"]["startedBy"]]["name"], "Agent (start or wait)")

    def test_spans_on_one_thread_never_cross(self):
        _, spans = self.session()
        threads = {}
        for span in spans:
            threads.setdefault(span["tid"], []).append((span["ts"], span["ts"] + span["dur"]))
        for lane in threads.values():
            for a, b in lane:
                for c, d in lane:
                    self.assertFalse(a < c < b < d, "%s crosses %s" % ((a, b), (c, d)))

    def test_calls_carry_their_command_their_result_and_their_error(self):
        log = Log().prompt(0).response(1, (3, "Bash", "b", {"command": "npm test"}, 1))
        log.add("user", 5, message={"content": [
            {"type": "tool_result", "tool_use_id": "b", "is_error": True, "content": [{"type": "text", "text": "x" * 5000}]}]})
        _, spans = self.trace(log)
        call = next(s for s in spans if s["name"].startswith("Bash (") and s["cat"] != "Step")["args"]
        self.assertEqual((call["input"], call["error"]), ("npm test", True))
        self.assertTrue(call["result"].startswith("xxx"))
        self.assertLess(len(call["result"]), 1600)
        self.assertEqual(call["labels"]["Shell program"], "npm")


if __name__ == "__main__":
    unittest.main()
