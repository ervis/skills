"""Tests for skills/research/extract-ways-of-working. Run: python3 -m unittest discover -s tests/extract-ways-of-working

Each test runs the script as the skill does, on small documents in a temporary
folder, with a HOME of its own so that the skills of this machine do not count.
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "skills/research/extract-ways-of-working/scripts/mine.py"
URL = "https://www.youtube.com/watch?v=abc"
TRANSCRIPT = f"""# Good talk

- URL: {URL}
- Channel: Boundary

## Transcript

[00:00:00] Hello and welcome. We don't read the code, we run swap code bench on

[00:01:05] every change and it tells the agent what to fix.

[00:02:10] >> Right. [laughter] And then we do it again until it is green.
"""
NOTE = f"""# Good talk

- Source: {URL}
- Verdict: rich - it shows a loop
- About: A loop with a metric.

## In short

- They let a metric review the code. [00:00:00]({URL}&t=0s)

## Mentions

- **swap code bench** (SlopCodeBench) | benchmark | testing | `sh` | measures the quality [00:00:00]({URL}&t=0s)

## Takeaways

### metric-loop

- Improves: daily work
- Goal: review speed
- Form: factory
- Stage: review
- Basis: does
- Detail: concrete
> "We don't read the code, ... swap code bench on every change" [00:00:00]({URL}&t=0s)
- What they do: They run a benchmark on each change.
- Why it works: It tells the agent what to fix.
- My inference: none
- Action: Run a metric in the loop.
- Fit: high - each day
- Overlap: partial - `tdd`: tests only
"""


class Run(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.docs, self.out = self.root / "docs", self.root / "out"
        self.write("home/.claude/skills/tdd/SKILL.md", "---\nname: tdd\ndescription: Test first.\n---\n")

    def write(self, path, text):
        path = self.root / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_script(self, *args, code=0):
        env = {**os.environ, "HOME": str(self.root / "home")}
        done = subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], cwd=self.root, env=env,
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def rows(self, name):
        lines = [line.split("\t") for line in (self.out / name).read_text(encoding="utf-8").splitlines()]
        return [dict(zip(lines[0], line)) for line in lines[1:]]

    def start(self, note=NOTE):
        self.write("docs/abc/transcript.md", TRANSCRIPT)
        self.run_script("plan", self.docs, "--out", self.out)
        self.run_script("skills", "--out", self.out)
        self.write("out/notes/abc.md", note)


class Plan(Run):
    def test_reads_the_header_and_names_a_document_by_its_folder(self):
        self.write("docs/abc/transcript.md", TRANSCRIPT)
        self.write("docs/abc/captions.json3", "{}")
        printed = self.run_script("plan", self.docs, "--out", self.out)
        row, = self.rows("sources.tsv")
        self.assertEqual((row["id"], row["title"], row["author"], row["url"]), ("abc", "Good talk", "Boundary", URL))
        self.assertIn("1 x .json3", printed)

    def test_a_batch_stays_under_the_limit(self):
        for name, words in (("a", 60), ("b", 60), ("c", 30), ("d", 500)):
            self.write(f"docs/{name}.txt", "word " * words)
        self.run_script("plan", self.docs, "--out", self.out, "--batch-words", 100)
        self.assertEqual([r["batch"] for r in self.rows("sources.tsv")], ["1", "2", "1", "3"])

    def test_a_document_with_a_note_is_done_until_it_changes(self):
        self.start()
        self.write("docs/new.md", "# New")
        self.run_script("plan", self.docs, "--out", self.out)
        self.assertEqual({r["id"]: r["status"] for r in self.rows("sources.tsv")}, {"abc": "done", "new": "pending"})
        later = (self.out / "notes/abc.md").stat().st_mtime + 10
        os.utime(self.docs / "abc/transcript.md", (later, later))
        self.run_script("plan", self.docs, "--out", self.out)
        self.assertEqual({r["status"] for r in self.rows("sources.tsv")}, {"pending"})

    def test_two_documents_with_one_name_get_two_ids(self):
        self.write("docs/x/talk.md", "# One")
        self.write("other/talk.md", "# Two")
        self.run_script("plan", self.docs / "x/talk.md", self.root / "other/talk.md", "--out", self.out)
        self.assertEqual([r["id"] for r in self.rows("sources.tsv")], ["talk", "talk-2"])


class Skills(Run):
    def test_finds_user_plugin_and_project_skills_and_marks_drafts(self):
        plugin = self.write("cache/p/skills/deploy/SKILL.md", "---\nname: deploy\ndescription: >\n  Ship\n  it.\n---\n")
        self.write("home/.claude/plugins/installed_plugins.json",
                   '{"plugins": {"p@m": [{"installPath": "%s"}]}}' % (self.root / "cache/p"))
        self.write("skills/draft/idea/SKILL.md", "no frontmatter")
        self.run_script("skills", "--out", self.out)
        rows = {r["name"]: r for r in self.rows("skills.tsv")}
        self.assertEqual({n: r["source"] for n, r in rows.items()},
                         {"tdd": "user", "deploy": "plugin p", "idea": "project (unfinished)"})
        self.assertEqual((rows["deploy"]["description"], rows["deploy"]["path"]), ("Ship it.", str(plugin)))

    def test_keeps_the_skills_that_the_agent_added(self):
        self.run_script("skills", "--out", self.out)
        with open(self.out / "skills.tsv", "a", encoding="utf-8") as f:
            f.write("simplify\tCleans up.\tsession\t-\n")
        self.run_script("skills", "--out", self.out)
        self.assertEqual([r["name"] for r in self.rows("skills.tsv")], ["simplify", "tdd"])


class Check(Run):
    def problems(self, old, new):
        self.assertIn(old, NOTE)
        self.start(NOTE.replace(old, new))
        return self.run_script("check", "--out", self.out, code=1)

    def test_a_true_note_passes_across_paragraphs_and_punctuation(self):
        self.start()
        self.assertIn("1 takeaways, 1 quotes, 1 mentions", self.run_script("check", "--out", self.out))

    def test_an_invented_quote_fails(self):
        self.assertIn("not in the document", self.problems("We don't read the code", "We always read the code"))

    def test_a_wrong_timestamp_fails_and_gives_the_right_one(self):
        out = self.problems(f'change" [00:00:00]({URL}&t=0s)', f'change" [00:02:10]({URL}&t=130s)')
        self.assertIn("the words are at 00:00:00", out)

    def test_a_link_that_opens_at_another_time_fails(self):
        self.assertIn("the link opens at 65 s", self.problems(f'change" [00:00:00]({URL}&t=0s)', f'change" [00:00:00]({URL}&t=65s)'))

    def test_a_link_to_another_page_fails(self):
        self.assertIn("does not open", self.problems(f'change" [00:00:00]({URL}&t=0s)', 'change" [00:00:00](https://other.example)'))

    def test_a_mention_that_the_document_does_not_name_fails(self):
        self.assertIn("Mention magic lint: not in the document", self.problems("**swap code bench**", "**magic lint**"))

    def test_a_skill_that_does_not_exist_fails(self):
        self.assertIn("`tddd`, which is not in skills.tsv", self.problems("`tdd`", "`tddd`"))

    def test_a_missing_reason_or_a_wrong_label_fails(self):
        self.assertIn("Why it works is missing", self.problems("- Why it works: It tells the agent what to fix.\n", ""))
        self.assertIn("Basis must start with", self.problems("- Basis: does", "- Basis: sure"))

    def test_a_point_with_a_time_that_is_no_paragraph_fails(self):
        self.assertIn("In short: needs", self.problems("the code. [00:00:00]", "the code. [00:00:30]"))

    def test_a_document_with_no_timestamps_uses_lines(self):
        doc = self.write("docs/post.md", "# Post\n\ntext\n\ntext\n\ntext\n\nWe always write the test before the fix.\n")
        self.run_script("plan", doc, "--out", self.out)
        self.run_script("skills", "--out", self.out)
        way = NOTE[NOTE.index("## Takeaways"):]
        quote = way[way.index("> "):way.index("- What they do")]
        for line, code in ((9, 0), (1, 1)):
            self.write("out/notes/post.md", "- Verdict: some\n- About: A post.\n\n## In short\n\n- Test first. [L9](/x)\n\n" + way.replace(
                quote, f'> "We always write the test before the fix" [L{line}]({doc})\n'))
            self.run_script("check", "--out", self.out, "--", "post", code=code)


CARD = """# SlopCodeBench

- Pitch: shows how code decays
- Identified: sure - the paper has the same example
- Checked: 2026-12-22

## The source said
They run it on every change.

## The research found
- What it is: a benchmark [paper](https://example.org/p)
- What it does: long tasks [paper](https://example.org/p)
- How to try it: [readme](https://example.org/r)
- Status and maturity: not found

## My inference
Worth a look.

## A deeper look must answer
- Does it run on our code?
"""


class Cards(Run):
    def test_a_card_needs_a_link_for_each_fact(self):
        self.start()
        self.write("out/cards/slopcodebench.md", CARD)
        self.assertIn("ok   cards/slopcodebench.md", self.run_script("check", "--out", self.out))
        self.write("out/cards/slopcodebench.md", CARD.replace("long tasks [paper](https://example.org/p)", "long tasks"))
        self.assertIn("What it does needs a [link]", self.run_script("check", "--out", self.out, code=1))
        self.write("out/cards/slopcodebench.md", CARD.replace("- Pitch: shows how code decays\n", ""))
        self.assertIn("Pitch is missing", self.run_script("check", "--out", self.out, code=1))

    def test_a_mention_that_nobody_can_identify_needs_no_facts(self):
        self.start()
        self.write("out/cards/x.md", "# x\n\n- Identified: no - three searches\n\n## The source said\n\n## The research found\n\n## My inference\n\n## A deeper look must answer\n")
        self.run_script("check", "--out", self.out)

    def test_collect_shows_which_mentions_have_a_card(self):
        self.start()
        self.run_script("collect", "--out", self.out)
        self.assertEqual(self.rows("mentions.tsv")[0]["card"], "none yet, slopcodebench")
        self.write("out/cards/slopcodebench.md", CARD)
        self.run_script("collect", "--out", self.out)
        self.assertEqual(self.rows("mentions.tsv")[0]["card"], "cards/slopcodebench.md")


class Merge(Run):
    def test_collects_the_takeaways_and_looks_for_the_command_of_each_mention(self):
        missing = f"- **welcome** (unclear) | app | all | `-` | something [00:00:00]({URL}&t=0s)\n- **Boundary** | service | all | `no-such-command` | makes tools [L4](/x)\n\n## Takeaways"
        self.start(NOTE.replace("\n## Takeaways", missing))
        self.run_script("collect", "--out", self.out)
        takeaway, = self.rows("takeaways.tsv")
        self.assertEqual((takeaway["ref"], takeaway["goal"], takeaway["form"], takeaway["basis"]), ("abc#metric-loop", "review speed", "factory", "does"))
        mentions = {r["mention"]: r for r in self.rows("mentions.tsv")}
        self.assertTrue(mentions["SlopCodeBench"]["installed"].startswith("yes, /"))
        self.assertEqual(mentions["SlopCodeBench"]["for"], "measures the quality")
        self.assertEqual(mentions["welcome"]["card"], "none yet, welcome")
        self.assertEqual(mentions["Boundary"]["installed"], "no `no-such-command` on PATH")
        self.assertIn("A loop with a metric.", (self.out / "index.md").read_text(encoding="utf-8"))

    def test_counts_documents_and_authors_and_refuses_a_wrong_group(self):
        for name, author in (("abc", "Boundary"), ("two", "Boundary"), ("three", "Other")):
            self.write(f"docs/{name}/transcript.md", TRANSCRIPT.replace("Boundary", author))
            self.write(f"out/notes/{name}.md", NOTE if name != "two" else NOTE.replace("Basis: does", "Basis: inferred"))
        self.run_script("plan", self.docs, "--out", self.out)
        self.run_script("collect", "--out", self.out)
        self.write("out/groups.txt", "loop = abc#metric-loop two#metric-loop\n")
        self.run_script("count", "--out", self.out)
        loop, alone = self.rows("counts.tsv")
        self.assertEqual((loop["takeaway"], loop["documents"], loop["authors"], loop["does"], loop["inferred"]), ("loop", "2", "1", "1", "1"))
        self.assertEqual((alone["takeaway"], alone["documents"]), ("three#metric-loop", "1"))
        self.write("out/groups.txt", "loop = abc#metric-loop abc#gone\nagain = abc#metric-loop\n")
        printed = self.run_script("count", "--out", self.out, code=1)
        self.assertIn("no takeaway abc#gone", printed)
        self.assertIn("abc#metric-loop is also in loop", printed)


def item(number, key):
    return f"""### Item {number}: Put a metric in the loop

- Key: {key}
- Goal: reliable software
- Improves: daily work
- **What they do:** They run it. "swap code bench on every change" [00:00:00]({URL}&t=0s)
- Why it works: It tells the agent what to fix.
- Research: none
- Build or adopt: a gate
- Steps:
  1. Run it.
- Done when: the gate fails on a bad change
- Already here: `tdd`
- My inference: none
- Open questions: none
- Evidence: 1 document [note](notes/abc.md)

"""


class Report(Run):
    def setUp(self):
        super().setUp()
        self.start(NOTE + NOTE[NOTE.index("### metric"):].replace("metric-loop", "second"))
        self.run_script("collect", "--out", self.out)
        self.run_script("count", "--out", self.out)

    def report(self, text, code=0):
        self.write("out/report.md", "# Report\n\n## Items\n\n" + text + "## Covered already\n\n## The other takeaways\n")
        return self.run_script("report", "--out", self.out, code=code)

    def test_a_complete_item_passes_and_a_missing_part_fails(self):
        whole = item(1, "abc#metric-loop")
        self.assertIn("ok: 1 items", self.report(whole))
        self.assertIn("Done when is missing", self.report(whole.replace("- Done when: the gate fails on a bad change\n", ""), 1))
        self.assertIn("no numbered steps", self.report(whole.replace("  1. Run it.\n", ""), 1))
        self.assertIn("notes/gone.md does not exist", self.report(whole.replace("notes/abc.md", "notes/gone.md"), 1))
        self.assertIn("no reference to the source", self.report(whole.replace("[00:00:00]", "[here]"), 1))
        self.assertIn("not in the document", self.report(whole.replace("swap code bench on every", "swap nothing on every"), 1))
        self.assertIn("the words are at 00:00:00", self.report(whole.replace(f"[00:00:00]({URL}&t=0s)", f"[00:02:10]({URL}&t=130s)"), 1))
        self.assertIn("is not in counts.tsv", self.report(whole.replace("abc#metric-loop", "invented"), 1))

    def test_the_last_section_lists_what_the_report_does_not_name(self):
        for _ in range(2):  # a second run does not find the keys of its own table
            self.assertIn("1 takeaways are in no other section", self.run_script("report", "--out", self.out) if _ else self.report(item(1, "abc#metric-loop")))
        last = (self.out / "report.md").read_text(encoding="utf-8").split("## The other takeaways")[1]
        self.assertIn("| abc#second |", last)
        self.assertNotIn("abc#metric-loop", last)
        self.assertIn("0 takeaways", self.report(item(1, "abc#metric-loop") + "## Principle\n\n- `abc#second`: no steps\n\n"))

    def test_an_item_keeps_its_number_when_the_order_changes(self):
        one, two = "abc#metric-loop", "abc#second"
        self.report(item(1, one))
        self.assertIn("take the next free one", self.report(item(1, two), 1))
        self.assertIn("is item 1 since an earlier report", self.report(item(1, two) + item(2, one), 1))
        self.report(item(2, two) + item(1, one))
        self.report(item(2, two))
        self.assertEqual({r["key"]: r["item"] for r in self.rows("items.tsv")}, {one: "1", two: "2"})


if __name__ == "__main__":
    unittest.main()
