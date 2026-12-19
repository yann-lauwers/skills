#!/usr/bin/env python3
import json
import os
import subprocess
import sys

CHECK_ID = "antigravity-local-instructions"
LOCAL_FILE = "AGENTS.local.md"
GLOBAL_FILE = "~/.agents/AGENTS.local.md"


def repo_root(cwd):
    try:
        out = subprocess.run(["git", "-C", cwd, "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return cwd
    return out.stdout.strip() if out.returncode == 0 and out.stdout.strip() else cwd


def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read().strip()
    except OSError:
        return ""


def main():
    raw = sys.stdin.read()
    payload = json.loads(raw) if raw.strip() else {}
    workspace_paths = payload.get("workspacePaths") or []
    cwd = payload.get("cwd") or (workspace_paths[0] if workspace_paths else "")
    paths = [os.path.expanduser(GLOBAL_FILE)]
    if cwd:
        paths.append(os.path.join(repo_root(cwd), LOCAL_FILE))
    blocks = []
    for path in dict.fromkeys(paths):
        text = read(path)
        if text:
            blocks.append("Instructions from %s, local to this machine; where they differ from AGENTS.md, they win:\n\n%s" % (path, text))
    if not blocks:
        print("{}")
        return 0
    context = "\n\n".join(blocks)
    print(json.dumps({
        "injectSteps": [{
            "systemMessage": {
                "systemMessage": context,
            }
        }]
    }))
    os.environ.setdefault("AGENT_HOOK_PROVIDER", "antigravity")
    try:
        import hook_decisions
        hook_decisions.log(CHECK_ID, "injected", "bytes=%d files=%d" % (len(context), len(blocks)),
                           session=payload.get("conversationId"), event="SessionStart")
    except Exception:
        pass
    return 0

if __name__ == "__main__":
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
    try:
        from hook_run import run as _run
    except Exception:
        def _run(_check, fn, event=None):
            return fn() or 0
    sys.exit(_run(CHECK_ID, main, event="SessionStart"))
