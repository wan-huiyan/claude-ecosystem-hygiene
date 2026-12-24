#!/usr/bin/env python3
"""Tests for validate_plugins.py with plugins whose source is another repo."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "validate_plugins.py")
REPO = os.path.dirname(os.path.dirname(HERE))

EXTERNAL = {"source": "git-subdir", "url": "https://github.com/o/away.git",
            "path": "plugins/away"}


def run(entry, local_copy=False, script=SCRIPT):
    """Validate a one-entry marketplace. The script runs from .github/scripts, as a user installs it."""
    with tempfile.TemporaryDirectory() as root:
        installed = os.path.join(root, ".github", "scripts", "validate_plugins.py")
        os.makedirs(os.path.dirname(installed))
        shutil.copy(script, installed)
        os.makedirs(os.path.join(root, ".claude-plugin"))
        with open(os.path.join(root, ".claude-plugin", "marketplace.json"), "w") as f:
            json.dump({"name": "m", "owner": {"name": "o"}, "plugins": [entry]}, f)
        if local_copy:
            os.makedirs(os.path.join(root, "plugins", "away"))
        return subprocess.run([sys.executable, installed, root],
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


class ReservedName(unittest.TestCase):
    """`claude plugin validate` rejects a third party's plugin name that looks like Anthropic's."""

    def test_reserved_plugin_names_are_rejected_by_both_copies(self):
        copies = [SCRIPT, os.path.join(REPO, "plugins", "plugin-repo-ci-release",
                                       "scripts", "validate_plugins.py")]
        for script in copies:
            for name in ("claude-helper", "anthropic-x", "cc-plugin-x", "claude", "official-claude",
                         "Claude-x", "claude.x", "claude_x"):
                r = run({"name": name, "source": "./plugins/" + name}, script=script)
                self.assertEqual(r.returncode, 1, f"{script} {name}: {r.stdout}{r.stderr}")
                self.assertIn("reserved", r.stdout, f"{script} {name}")
            r = run({"name": "helper-for-claude", "source": "./plugins/helper-for-claude"}, script=script)
            self.assertNotIn("reserved", r.stdout, script)

    def test_removed_and_renamed_plugins_resolve(self):
        with open(os.path.join(REPO, ".claude-plugin", "marketplace.json")) as f:
            market = json.load(f)
        names = {p["name"] for p in market["plugins"]}
        renames = market["renames"]
        self.assertEqual(renames["claude-plugin-repo-ci-release"], "plugin-repo-ci-release")
        self.assertIsNone(renames["repo-hygiene"])
        self.assertIsNone(renames["skill-portfolio-repo-placement-scan"])
        for old, new in renames.items():
            self.assertNotIn(old, names)
            self.assertTrue(new is None or new in names, (old, new))


if __name__ == "__main__":
    unittest.main()
