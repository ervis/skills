"""Tests for skills/engineering/flame-graph. Run: python3 -m unittest discover -s tests/flame-graph

Each expected number is worked out by hand from the times in the test.
"""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "skills/engineering/flame-graph/scripts/trace_to_report.py"


def span(name, start, end, tid=1, **args):
    """Times in seconds."""
    return {"name": name, "cat": "step", "ph": "X", "ts": start * 1e6, "dur": (end - start) * 1e6, "pid": 1, "tid": tid,
            "args": args}


class Report(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def run_script(self, content):
        path = self.folder / "run.trace.json"
        path.write_text(content if isinstance(content, str) else json.dumps(content), encoding="utf-8")
        return subprocess.run([sys.executable, "-I", str(SCRIPT), str(path)], capture_output=True, text=True)

    def report(self, content):
        """Return (summary, spans by name, page)."""
        run = self.run_script(content)
        self.assertEqual(run.returncode, 0, run.stderr)
        page = (self.folder / "run.flame.html").read_text(encoding="utf-8")
        data = json.loads(re.search(r"const DATA=(.*);\n", page).group(1))
        for each in data["spans"]:
            each["parent"] = None if each["parent"] is None else data["spans"][each["parent"]]["name"]
        return run.stdout, {s["name"]: s for s in data["spans"]}, page

    def test_a_span_inside_another_on_its_thread_is_its_child(self):
        text, spans, _ = self.report([span("run", 0, 10), span("install", 0, 4), span("test", 4, 9), span("lint", 1, 3, tid=2)])
        self.assertEqual({n: s["parent"] for n, s in spans.items()}, {"run": None, "install": "run", "test": "run", "lint": None})
        self.assertEqual({n: s["self"] / 1000 for n, s in spans.items()}, {"run": 1, "install": 4, "test": 5, "lint": 2})
        self.assertIn("Work 12.0 s", text)

    def test_ids_set_the_parent_across_threads(self):
        _, spans, _ = self.report([span("run", 0, 10, id=1, parent=0), span("lint", 1, 3, tid=2, id=2, parent=1),
                                   span("test", 2, 6, tid=3, id=3, parent=1)])
        self.assertEqual(spans["lint"]["parent"], "run")
        self.assertEqual(spans["run"]["self"], 5000)  # 10 without 1-6: the overlap of the children counts once

    def test_containers_and_waits_are_not_work(self):
        text, spans, _ = self.report([span("job", 0, 10, container=True), span("queue", 0, 4, wait=True), span("test", 5, 8)])
        self.assertEqual({n: s["self"] for n, s in spans.items()}, {"job": 0, "queue": 0, "test": 3000})
        self.assertIn("From start to end 10.0 s, with work in 3.0 s of it", text)

    def test_begin_and_end_pairs_are_spans(self):
        event = lambda name, phase, time: {"name": name, "ph": phase, "ts": time * 1e6, "pid": 1, "tid": 1}
        text, spans, _ = self.report([event("a", "B", 5), event("b", "B", 6), event("b", "E", 8), event("a", "E", 9),
                                      event("c", "B", 9), event("n", "C", 9)])
        self.assertEqual((spans["a"]["start"], spans["a"]["dur"], spans["b"]["parent"]), (0, 4000, "a"))
        self.assertIn("Left out, because they are not complete spans: B without E (1), C (1)", text)

    def test_the_totals_of_clang_are_not_spans(self):
        text, spans, _ = self.report([span("ParseClass", 0, 2), {**span("Total ParseClass", 0, 2, tid=9), "args": {"count": 1, "avg ms": 2000}}])
        self.assertEqual(list(spans), ["ParseClass"])
        self.assertIn("totals of clang (1)", text)

    def test_text_from_the_trace_cannot_end_the_script(self):
        _, spans, page = self.report([span("</script><script>alert(1)</script>", 0, 1)])
        self.assertIn("</script><script>alert(1)</script>", spans)
        self.assertEqual(page.count("</script>"), 1)

    def test_a_file_that_is_not_a_trace_gives_a_reason_and_no_report(self):
        for content, reason in (("nope", "not valid JSON"), ({"a": 1}, "no traceEvents"), ([], "no spans"),
                                ([span("a", 0, 1, id=1, parent=2), span("b", 0, 1, id=2, parent=1)], "circle")):
            run = self.run_script(content)
            self.assertEqual(run.returncode, 1)
            self.assertIn(reason, run.stderr)
            self.assertNotIn("Traceback", run.stderr)
        self.assertFalse((self.folder / "run.flame.html").exists())


if __name__ == "__main__":
    unittest.main()
