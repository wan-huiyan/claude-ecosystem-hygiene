#!/usr/bin/env python3
"""check_isolation.py with a stand-in `claude`: no login and no real CLI needed."""
import os
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPT = os.path.join(REPO, "plugins", "ab-harness", "scripts", "check_isolation.py")

# Sends the markers named in $FAKE_SENDS when no switch is on, and runs the hook.
FAKE = """#!{python}
import json, os, pathlib, subprocess, sys, urllib.request
if "--version" in sys.argv:
    print("0.0.0"); sys.exit()
config = pathlib.Path(os.environ["CLAUDE_CONFIG_DIR"])
full = (config / "settings.json").exists() and not {{"--safe-mode", "--bare"}} & set(sys.argv)
if {silent}:
    sys.exit(1)
if full:
    hooks = json.loads((config / "settings.json").read_text())["hooks"]["SessionStart"]
    subprocess.run(hooks[0]["hooks"][0]["command"], shell=True)
body = json.dumps({{"model": "m", "messages": {sends!r} if full else "none"}}).encode()
urllib.request.urlopen(urllib.request.Request(os.environ["ANTHROPIC_BASE_URL"] + "/v1/messages", body)).read()
"""
ALL = "MARK-USER-CLAUDEMD MARK-IMPORTED-FILE MARK-USER-SKILL MARK-AUTO-MEMORY MARK-PROJECT-CLAUDEMD"


class CheckIsolation(unittest.TestCase):
    def run_with(self, sends=ALL, silent=False):
        with tempfile.TemporaryDirectory() as folder:
            fake = os.path.join(folder, "claude")
            with open(fake, "w") as f:
                f.write(FAKE.format(python=sys.executable, sends=sends, silent=silent))
            os.chmod(fake, 0o755)
            env = dict(os.environ, PATH=folder + os.pathsep + os.environ["PATH"])
            return subprocess.run([sys.executable, SCRIPT], env=env, capture_output=True, text=True)

    def test_every_part_seen_in_the_full_setup(self):
        r = self.run_with()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("| full setup | sent | sent | sent | sent | sent | ran |", r.stdout)
        self.assertIn("| --bare | - | - | - | - | - | - |", r.stdout)

    def test_a_part_the_full_setup_did_not_send_is_not_reported_as_removed(self):
        r = self.run_with(sends=ALL.replace("MARK-AUTO-MEMORY", ""))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("| --bare | - | - | - | ? | - | - |", r.stdout)
        self.assertIn("did not show auto memory", r.stdout)

    def test_no_request_at_all(self):
        r = self.run_with(silent=True)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertNotIn("| - |", r.stdout)


if __name__ == "__main__":
    unittest.main()
