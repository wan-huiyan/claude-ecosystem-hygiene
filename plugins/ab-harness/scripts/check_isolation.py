#!/usr/bin/env python3
"""Show which parts of a setup reach the model under each way of turning it off.

Builds a throwaway setup (no real files are read), points the `claude` CLI at a
small local server that stands in for the API, and records what the CLI sends.
No login, no network, no cost.

Usage:  python3 check_isolation.py
Exit 0 every mode was checked; exit 2 something could not be checked. A part that the
full setup itself did not send is shown as "?": its absence elsewhere proves nothing.
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SENT = []


class Stub(BaseHTTPRequestHandler):
    """Answers every request with the word "ok" and keeps the request body."""

    def log_message(self, *args):
        pass

    def do_GET(self):
        self._json({})

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

    def _json(self, obj):
        data = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("content-length", 0)))
        body = json.loads(raw or b"{}")
        if "count_tokens" in self.path:
            return self._json({"input_tokens": 1})
        SENT.append(raw.decode("utf-8", "replace"))
        message = {"id": "msg_stub", "type": "message", "role": "assistant",
                   "model": body.get("model"), "content": [], "stop_reason": None,
                   "stop_sequence": None,
                   "usage": {"input_tokens": 1, "output_tokens": 1}}
        if not body.get("stream"):
            message.update(content=[{"type": "text", "text": "ok"}], stop_reason="end_turn")
            return self._json(message)
        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.end_headers()
        events = [
            ("message_start", {"message": message}),
            ("content_block_start", {"index": 0, "content_block": {"type": "text", "text": ""}}),
            ("content_block_delta", {"index": 0, "delta": {"type": "text_delta", "text": "ok"}}),
            ("content_block_stop", {"index": 0}),
            ("message_delta", {"delta": {"stop_reason": "end_turn", "stop_sequence": None},
                               "usage": {"output_tokens": 1}}),
            ("message_stop", {}),
        ]
        for name, data in events:
            payload = json.dumps(dict(type=name, **data))
            self.wfile.write(f"event: {name}\ndata: {payload}\n\n".encode())


PARTS = [
    ("user CLAUDE.md", "MARK-USER-CLAUDEMD"),
    ("file it imports", "MARK-IMPORTED-FILE"),
    ("user skill", "MARK-USER-SKILL"),
    ("auto memory", "MARK-AUTO-MEMORY"),
    ("project CLAUDE.md", "MARK-PROJECT-CLAUDEMD"),
]


def build(root):
    cfg, project = root / "home" / ".claude", root / "project"
    skill = cfg / "skills" / "marker-skill"
    skill.mkdir(parents=True)
    project.mkdir()
    (cfg / "CLAUDE.md").write_text("MARK-USER-CLAUDEMD\n@imported.md\n")
    (cfg / "imported.md").write_text("MARK-IMPORTED-FILE\n")
    (skill / "SKILL.md").write_text(
        "---\nname: marker-skill\ndescription: MARK-USER-SKILL\n---\nbody\n")
    hook = root / "hook-ran"
    (cfg / "settings.json").write_text(json.dumps({"hooks": {"SessionStart": [
        {"hooks": [{"type": "command", "command": f"touch '{hook}'"}]}]}}))
    (project / "CLAUDE.md").write_text("MARK-PROJECT-CLAUDEMD\n")
    # A git hook exports these; left set, `git init` would act on the caller's repo.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    subprocess.run(["git", "init", "-q"], cwd=project, check=True, env=env)
    slug = "".join(c if c.isalnum() else "-" for c in str(project))
    memory = cfg / "projects" / slug / "memory"
    memory.mkdir(parents=True)
    (memory / "MEMORY.md").write_text("- MARK-AUTO-MEMORY\n")
    return cfg, project, hook


def main():
    claude = shutil.which("claude")
    if not claude:
        print("could not check: no `claude` on PATH")
        return 2
    server = ThreadingHTTPServer(("127.0.0.1", 0), Stub)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    unchecked = 0
    unseen = set()
    with tempfile.TemporaryDirectory(prefix="isolation-") as tmp:
        root = pathlib.Path(tmp).resolve()
        cfg, project, hook = build(root)
        (root / "empty").mkdir()
        # A minimal environment, so nothing from the caller's session leaks in.
        base = {"PATH": os.environ["PATH"], "HOME": str(root / "home"),
                "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{server.server_port}",
                "ANTHROPIC_API_KEY": "not-a-real-key",
                "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"}
        modes = [("full setup", [], cfg),
                 ("empty CLAUDE_CONFIG_DIR", [], root / "empty"),
                 ("--safe-mode", ["--safe-mode"], cfg),
                 ("--bare", ["--bare"], cfg)]
        version = subprocess.run([claude, "--version"], capture_output=True,
                                 text=True, env=base).stdout.strip()
        print(f"claude {version}\n")
        names = [label for label, _ in PARTS] + ["SessionStart hook"]
        print("| mode | " + " | ".join(names) + " |")
        print("|---" * (len(names) + 1) + "|")
        for label, flags, config in modes:
            SENT.clear()
            hook.unlink(missing_ok=True)
            try:
                subprocess.run([claude, "-p", "--model", "haiku", *flags, "say ok"],
                               cwd=project, env={**base, "CLAUDE_CONFIG_DIR": str(config)},
                               stdin=subprocess.DEVNULL, capture_output=True, timeout=90)
            except subprocess.TimeoutExpired:
                SENT.clear()
            if not SENT:
                print(f"| {label} | could not check: no request arrived |")
                unchecked += 1
                if label == "full setup":
                    unseen = set(range(len(names)))
                continue
            sent = "".join(SENT)
            cells = ["sent" if mark in sent else "-" for _, mark in PARTS]
            cells.append("ran" if hook.exists() else "-")
            if label == "full setup":
                unseen = {i for i, cell in enumerate(cells) if cell == "-"}
            cells = ["?" if i in unseen else cell for i, cell in enumerate(cells)]
            print(f"| {label} | " + " | ".join(cells) + " |")
    server.shutdown()
    if unseen:
        print("\ncould not check: the full setup did not show "
              + ", ".join(names[i] for i in sorted(unseen)))
    return 2 if unchecked or unseen else 0


if __name__ == "__main__":
    sys.exit(main())
