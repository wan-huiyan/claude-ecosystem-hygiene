#!/usr/bin/env python3
"""Tests for validate_plugins.py with plugins whose source is another repo."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "validate_plugins.py")
REPO = os.path.dirname(os.path.dirname(HERE))

EXTERNAL = {"source": "git-subdir", "url": "https://github.com/o/away.git",
            "path": "plugins/away"}


def run(entry, local_copy=False):
    with tempfile.TemporaryDirectory() as root:
        os.makedirs(os.path.join(root, ".claude-plugin"))
        with open(os.path.join(root, ".claude-plugin", "marketplace.json"), "w") as f:
            json.dump({"name": "m", "owner": {"name": "o"}, "plugins": [entry]}, f)
        if local_copy:
            os.makedirs(os.path.join(root, "plugins", "away"))
        return subprocess.run([sys.executable, SCRIPT, root],
                              capture_output=True, text=True)


class ExternalSource(unittest.TestCase):
    def test_git_subdir_entry_is_accepted(self):
        r = run({"name": "away", "source": EXTERNAL})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_missing_path_is_rejected(self):
        source = {k: v for k, v in EXTERNAL.items() if k != "path"}
        r = run({"name": "away", "source": source})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("`path`", r.stdout)

    def test_version_on_the_entry_is_rejected(self):
        r = run({"name": "away", "source": EXTERNAL, "version": "1.0.0"})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("version", r.stdout)

    def test_a_local_copy_beside_it_is_rejected(self):
        r = run({"name": "away", "source": EXTERNAL}, local_copy=True)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("plugins/away", r.stdout)

    def test_this_repo_keeps_no_copy_of_the_three_skills(self):
        with open(os.path.join(REPO, ".claude-plugin", "marketplace.json")) as f:
            entries = {p["name"]: p for p in json.load(f)["plugins"]}
        for name in ("memory-hygiene", "context-police", "test-effectiveness-auditor"):
            source = entries[name]["source"]
            self.assertIsInstance(source, dict, name)
            self.assertEqual(source["url"], f"https://github.com/wan-huiyan/{name}.git")
            self.assertFalse(os.path.exists(os.path.join(REPO, "plugins", name)), name)


if __name__ == "__main__":
    unittest.main()
