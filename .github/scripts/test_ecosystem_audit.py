#!/usr/bin/env python3
"""ecosystem-audit scores five areas and leaves skill use and cost to Claude Code's own commands."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN = os.path.join(os.path.dirname(os.path.dirname(HERE)), "plugins", "ecosystem-audit")
AREAS = ["memory", "handoffs", "adrs", "docs", "worktrees"]


def read(path):
    with open(os.path.join(PLUGIN, path), encoding="utf-8") as f:
        return f.read()


class FiveAreas(unittest.TestCase):
    def test_scorer_returns_the_five_areas_and_their_mean(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "data.json")
            with open(path, "w") as f:
                json.dump({"handoffs_current": 1, "handoffs_total": 4}, f)
            r = subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "score_health.py"),
                                "--input", path], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual(sorted(out), sorted(AREAS + ["overall"]))
        self.assertEqual(out["overall"], round(sum(out[a] for a in AREAS) / len(AREAS), 1))

    def test_readme_output_is_what_the_scorer_prints_for_the_readme_input(self):
        given, shown = re.findall(r"```json\n(.*?)```", read("README.md"), re.S)[:2]
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "data.json")
            with open(path, "w") as f:
                f.write(given)
            r = subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "score_health.py"),
                                "--input", path], capture_output=True, text=True)
        self.assertEqual(json.loads(shown), json.loads(r.stdout), r.stderr)

    def test_template_radar_has_the_five_areas_and_no_skills_axis(self):
        html = read("assets/report_template.html")
        labels = re.search(r"const labels = \[(.*?)\];", html).group(1)
        self.assertEqual([x.strip(" '").lower() for x in labels.split(",")], AREAS)
        for name in ("activeData", "dormantData"):
            values = re.search(r"const %s = \[(.*?)\];" % name, html).group(1)
            self.assertEqual(len(values.split(",")), len(AREAS), name)

    def test_skill_points_to_the_built_ins_and_no_longer_counts_use_itself(self):
        skill = read("SKILL.md")
        for text in ("/skill-doctor", "/doctor", "### 1A.", "ALWAYS run", "without SKILL.md", "overlap"):
            self.assertIn(text, skill)
        for text in ("Skill Usage Scan", "Niche-Dormant", "parse_skill_usage"):
            self.assertNotIn(text, skill)
        self.assertFalse(os.path.exists(os.path.join(PLUGIN, "scripts", "parse_skill_usage.py")))

    def test_trigger_phrases_stay_in_the_description(self):
        description = " ".join(read("SKILL.md").split("\n---")[0].split())
        for phrase in ("how many skills do I have", "which skills am I using", "what's dormant",
                       "which skills can I uninstall", "are there overlapping skills",
                       "skill is not triggering", "why is the wrong skill firing", "health dashboard"):
            self.assertIn(phrase, description.replace("show me a health", "health"), phrase)


if __name__ == "__main__":
    unittest.main()
