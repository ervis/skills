"""Tests for skills/engineering/visualize-concept. Run: python3 -m unittest discover -s tests/visualize-concept"""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

SKILL = Path(__file__).resolve().parents[2] / "skills/engineering/visualize-concept"
SCRIPT = SKILL / "scripts/draw.py"


class Draw(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name).resolve()
        self.home = self.folder / "home"
        self.home.mkdir()

    def run_script(self, spec, *args, path=""):
        source = self.folder / "try.json"
        source.write_text(json.dumps(spec), encoding="utf-8")
        env = {**os.environ, "HOME": str(self.home), "PATH": path}
        return subprocess.run([sys.executable, "-I", str(SCRIPT), str(source), *args], capture_output=True, text=True, env=env)

    def draw(self, spec):
        """Return (elements, output)."""
        run = self.run_script(spec)
        self.assertEqual(run.returncode, 0, run.stderr)
        ElementTree.parse(self.folder / "try.svg")
        return json.loads((self.folder / "try.excalidraw").read_text(encoding="utf-8"))["elements"], run.stdout

    def fails(self, spec, words):
        run = self.run_script(spec)
        self.assertEqual(run.returncode, 1)
        self.assertIn(words, run.stderr)
        self.assertFalse((self.folder / "try.excalidraw").exists())

    def box(self, elements, text):
        """The rectangle with this text in it."""
        inner = next(e for e in elements if e["type"] == "text" and e["text"] == text)
        return next(e for e in elements if e["id"] == inner["containerId"])

    # The form of the file

    def test_ids_are_unique_and_links_go_both_ways(self):
        elements, _ = self.draw({"sheets": [self.boxes(), self.boxes()]})
        by_id = {e["id"]: e for e in elements}
        self.assertEqual(len(by_id), len(elements))
        for e in elements:
            for bound in e["boundElements"]:
                self.assertIn(bound["id"], by_id)
            if e.get("containerId"):
                self.assertIn({"id": e["id"], "type": "text"}, by_id[e["containerId"]]["boundElements"])
        for arrow in (e for e in elements if e["type"] == "arrow"):
            for end in ("startBinding", "endBinding"):
                self.assertIn({"id": arrow["id"], "type": "arrow"}, by_id[arrow[end]["elementId"]]["boundElements"])

    def test_each_example_of_the_reference_draws_with_nothing_to_look_at(self):
        text = (SKILL / "references/diagrams.md").read_text(encoding="utf-8")
        examples = [json.loads(e) for e in re.findall(r"```json\n(.*?)```", text, re.S)]
        types = {e["type"]: e for e in examples}
        self.assertEqual(set(types), {"boxes", "sequence", "calls", "paths", "compare"})
        for side in types["compare"]["sides"]:
            side.update(parts=types["sequence"]["parts"], steps=types["sequence"]["steps"])
        for name, example in types.items():
            with self.subTest(name):
                _, out = self.draw(example)
                self.assertNotIn("Look at", out)

    # boxes

    def boxes(self, **more):
        return {"title": "t", "type": "boxes", "columns": [
            [{"text": "a", "kind": "person"}],
            [{"text": "group", "children": [{"text": "one", "kind": "code"}, {"text": "two", "kind": "code", "point": True}]}]],
            "arrows": [{"from": "a", "to": "group"}], **more}

    def test_a_group_holds_its_boxes_and_moves_with_them(self):
        elements, _ = self.draw(self.boxes())
        one, two = self.box(elements, "one"), self.box(elements, "two")
        name = next(e for e in elements if e["type"] == "text" and e["text"] == "group")
        group = next(e for e in elements if e["type"] == "rectangle" and e["groupIds"] and e["id"] not in (one["id"], two["id"]))
        for inner in (one, two, name):
            self.assertGreaterEqual(inner["x"], group["x"])
            self.assertGreaterEqual(inner["y"], group["y"])
            self.assertLessEqual(inner["x"] + inner["width"], group["x"] + group["width"])
            self.assertLessEqual(inner["y"] + inner["height"], group["y"] + group["height"])
            self.assertEqual(inner["groupIds"], group["groupIds"])
        self.assertGreaterEqual(two["y"], one["y"] + one["height"])

    def test_an_arrow_past_other_boxes_goes_around_them(self):
        chain = {"title": "t", "type": "boxes", "columns": [["a"], ["b", "b2"], ["c"], [{"text": "d", "point": True}]],
                 "arrows": [{"from": "a", "to": "b"}, {"from": "b", "to": "c"}, {"from": "c", "to": "d"},
                            {"from": "d", "to": "a", "kind": "loop", "text": "again"}]}
        elements, out = self.draw(chain)
        self.assertNotIn("Look at", out)
        loop = next(e for e in elements if e["type"] == "arrow" and e["strokeColor"] == "#1971c2")
        low = self.box(elements, "b2")
        self.assertGreater(max(loop["y"] + p[1] for p in loop["points"]), low["y"] + low["height"])

    def test_two_arrows_between_two_groups_do_not_share_a_line(self):
        spec = {"title": "t", "type": "boxes", "columns": [[{"text": "g", "children": ["a", "b", "c"]}], [{"text": "h", "children": ["d", "e", "f"]}]],
                "arrows": [{"from": "g", "to": "h"}, {"from": "h", "to": "g", "kind": "loop"}]}
        elements, _ = self.draw(spec)
        there, back = (e["y"] for e in elements if e["type"] == "arrow")
        self.assertGreater(abs(there - back), 13)

    def test_a_name_that_is_wrong_or_not_unique_is_an_error(self):
        self.fails(self.boxes(arrows=[{"from": "a", "to": "nowhere"}]), "no box has that text or id")
        self.fails(self.boxes(columns=[["a", "a"], ["b"]], arrows=[{"from": "a", "to": "b"}]), "several boxes")

    def test_an_id_tells_two_boxes_with_one_text_apart(self):
        self.draw(self.boxes(columns=[[{"text": "a", "id": "a1"}, {"text": "a", "id": "a2"}], ["b"]], arrows=[{"from": "a2", "to": "b"}]))

    def test_an_unknown_kind_or_type_is_an_error(self):
        self.fails(self.boxes(columns=[[{"text": "a", "kind": "robot"}]], arrows=[]), 'unknown kind "robot"')
        self.fails({"title": "t", "type": "pie"}, 'unknown type "pie"')

    def test_the_legend_has_other_only_when_the_user_gives_it_a_word(self):
        elements, _ = self.draw(self.boxes(columns=[["a"], ["group"]]))
        self.assertNotIn("anything else", [e.get("text") for e in elements])
        elements, _ = self.draw(self.boxes(columns=[["a"], ["group"]], legend={"other": "a cache"}))
        self.assertIn("a cache", [e.get("text") for e in elements])

    def test_an_arrow_does_not_start_where_another_one_ends(self):
        spec = {"title": "t", "type": "boxes", "columns": [["a", "b", {"text": "c", "point": True}, "d", "e"]],
                "arrows": [{"from": "a", "to": "c"}, {"from": "c", "to": "e"}]}
        elements, out = self.draw(spec)
        first, second = (e for e in elements if e["type"] == "arrow")
        self.assertGreater(abs(first["y"] + first["points"][-1][1] - second["y"]), 12)
        self.assertNotIn("Look at", out)

    def test_no_marked_point_is_something_to_look_at(self):
        _, out = self.draw(self.boxes(columns=[["a"], ["group"]]))
        self.assertIn("nothing is marked", out)

    # sequence

    def test_steps_are_numbered_and_go_down(self):
        elements, _ = self.draw({"title": "t", "type": "sequence", "parts": ["A", "B"], "steps": [
            {"from": "A", "to": "B", "text": "ask", "point": True}, {"from": "B", "to": "A", "text": "answer", "gap": 2}]})
        first, second = (e for e in elements if e["type"] == "arrow")
        self.assertGreater(second["y"], first["y"] + 88)
        self.assertGreater(first["points"][1][0], 0)
        self.assertLess(second["points"][1][0], 0)
        self.assertTrue({"1. ask", "2. answer"} <= {e.get("text") for e in elements})

    def test_a_step_to_a_part_that_does_not_exist_is_an_error(self):
        self.fails({"title": "t", "type": "sequence", "parts": ["A"], "steps": [{"from": "A", "to": "C", "text": "ask"}]}, 'step 1: no part is called "C"')

    def sequence(self, steps, **more):
        return {"title": "t", "type": "sequence", "parts": ["A", "B", "C"], "steps": steps, **more}

    def test_the_text_of_a_wait_is_beside_its_bar(self):
        steps = [{"from": "A", "to": "B", "text": "ask"}, {"from": "B", "to": "C", "text": "ask"}, {"from": "C", "to": "B", "text": "ok"},
                 {"from": "B", "to": "A", "text": "ok"}]
        elements, _ = self.draw(self.sequence(steps, waits=[{"part": "A", "from": 1, "to": 4, "text": "first"}, {"part": "C", "from": 2, "to": 3, "text": "last"}]))
        first, last = (next(e for e in elements if e.get("text") == t) for t in ("first", "last"))
        bars = sorted((e for e in elements if e["type"] == "line" and e["strokeWidth"] == 4), key=lambda e: e["x"])
        for text, bar in ((first, bars[0]), (last, bars[1])):
            self.assertTrue(bar["y"] <= text["y"] + text["height"] / 2 <= bar["y"] + bar["height"])
        self.assertLess(first["x"] + first["width"], bars[0]["x"])
        self.assertGreater(last["x"], bars[1]["x"])

    def test_the_line_of_a_part_that_stops_ends_at_that_step(self):
        elements, _ = self.draw(self.sequence([{"from": "A", "to": "B", "text": "ask"}, {"from": "B", "to": "B", "text": "dies", "stops": True, "point": True},
                                               {"from": "A", "to": "C", "text": "ask"}]))
        a, b, c = sorted((e for e in elements if e["type"] == "line" and e["strokeStyle"] == "dashed"), key=lambda e: e["x"])
        self.assertLess(b["height"], a["height"])
        self.assertEqual(a["height"], c["height"])

    def test_a_step_that_is_not_checked_is_dashed_and_in_the_legend(self):
        elements, _ = self.draw(self.sequence([{"from": "A", "to": "B", "text": "ask", "check": True}]))
        self.assertEqual([e["strokeStyle"] for e in elements if e["type"] == "arrow"], ["dashed"])
        self.assertIn("extra, or not checked", [e.get("text") for e in elements])

    # calls

    def test_a_call_is_as_wide_as_the_calls_in_it(self):
        elements, _ = self.draw({"title": "t", "type": "calls", "calls": [
            {"text": "top", "children": [{"text": "left"}, {"text": "right", "point": True}]}]})
        top, left, right = (self.box(elements, t) for t in ("top", "left", "right"))
        self.assertAlmostEqual(top["x"], left["x"])
        self.assertAlmostEqual(top["x"] + top["width"], right["x"] + right["width"])
        self.assertGreater(left["y"], top["y"])

    # A local Excalidraw

    def editor(self):
        """A home folder with the extension, and an editor that records what it opens."""
        (self.home / ".vscode/extensions/pomdtr.excalidraw-editor-3.9.3").mkdir(parents=True)
        tools = self.folder / "bin"
        tools.mkdir()
        code = tools / "code"
        code.write_text(f'#!/bin/sh\necho "$1" > "{self.folder}/opened"\n', encoding="utf-8")
        code.chmod(0o755)
        return str(tools)

    def test_opens_in_a_local_editor_that_has_the_extension(self):
        run = self.run_script(self.boxes(), "--open", path=self.editor())
        self.assertIn("Local: VS Code", run.stdout)
        self.assertIn("Opened with: code", run.stdout)
        self.assertEqual((self.folder / "opened").read_text(encoding="utf-8").strip(), str(self.folder / "try.excalidraw"))

    def test_says_when_there_is_no_local_one(self):
        run = self.run_script(self.boxes(), "--open")
        self.assertIn("Local: none found", run.stdout)
        self.assertIn("Not opened", run.stdout)

    def test_finds_the_plugin_of_the_vault_that_holds_the_drawing(self):
        (self.folder / ".obsidian/plugins/obsidian-excalidraw-plugin").mkdir(parents=True)
        self.assertIn("Local: Obsidian", self.run_script(self.boxes()).stdout)


if __name__ == "__main__":
    unittest.main()
