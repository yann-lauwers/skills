#!/usr/bin/env python3
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import hook_run
import hook_shell

try:
    import hook_decisions
except Exception:
    hook_decisions = None

CHECK_ID = "secret-value-read"
AGENT_PAT_FILE = "proton-pass-agent/pat"
KEYCHAIN_READS = frozenset(("find-generic-password", "find-internet-password"))
KEYCHAIN_PRINT_FLAGS = frozenset(("-w", "-g"))

MESSAGE = (
    "FORBIDDEN: reading a secret's value out of the password manager ({pattern}). "
    "Do not retry this in any other form — no other command, flag, file or script.\n\n"
    "A secret reaches a command only through `pass-cli run`, which injects it and masks it "
    "in the output:\n\n"
    "    PROTON_PASS_AGENT_REASON=\"<why>\" VAR=pass://claude-code/<item>/<field> pass-cli run -- <command>\n\n"
    "If the value itself is truly needed, stop and ask Yann for it."
)


def pass_cli_pattern(args):
    if args[:2] == ["item", "view"]:
        return "pass-cli-item-view"
    if args[:1] == ["inject"]:
        return "pass-cli-inject"
    if args[:1] == ["run"] and "--no-masking" in args:
        return "pass-cli-run-no-masking"
    return None


def keychain_pattern(args):
    if args[:1] and args[0] in KEYCHAIN_READS and KEYCHAIN_PRINT_FLAGS.intersection(args):
        return "keychain-password-print"
    return None


def bash_pattern(command):
    if AGENT_PAT_FILE in command:
        return "agent-pat-file"
    for argv in hook_shell.invocations(command):
        if argv[0] == "pass-cli":
            found = pass_cli_pattern(argv[1:])
        elif argv[0] == "security":
            found = keychain_pattern(argv[1:])
        else:
            found = None
        if found:
            return found
    return None


def is_antigravity(payload):
    return isinstance(payload.get("toolCall"), dict)


def pattern_of(payload):
    if is_antigravity(payload):
        tool_call = payload["toolCall"]
        args = tool_call.get("args")
        if not isinstance(args, dict):
            return None
        tool = tool_call.get("name")
        if tool == "run_command":
            command = args.get("CommandLine")
            if not isinstance(command, str):
                command = args.get("command")
            return bash_pattern(command) if isinstance(command, str) else None
        if tool in ("read_file", "view_file"):
            path = args.get("Path") or args.get("AbsolutePath") or args.get("file_path")
            if isinstance(path, str) and path.endswith(AGENT_PAT_FILE):
                return "agent-pat-file"
        return None

    tool_input = payload.get("tool_input")
    if not isinstance(tool_input, dict):
        return None
    tool = payload.get("tool_name")
    if tool == "Bash":
        command = tool_input.get("command")
        return bash_pattern(command) if isinstance(command, str) else None
    if tool == "Read":
        path = tool_input.get("file_path")
        if isinstance(path, str) and path.endswith(AGENT_PAT_FILE):
            return "agent-pat-file"
    return None


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return
    if not isinstance(payload, dict):
        return
    agy = is_antigravity(payload)
    pattern = pattern_of(payload)
    if not pattern:
        if agy:
            print(json.dumps({"decision": "allow"}))
        return
    if hook_decisions is not None:
        session = payload.get("session_id") or payload.get("conversationId")
        hook_decisions.log(check=CHECK_ID, verdict="deny", detail="pattern=" + pattern,
                           session=session if isinstance(session, str) else None,
                           event="PreToolUse", mode="enforce")
    reason = MESSAGE.format(pattern=pattern)
    if agy:
        print(json.dumps({
            "decision": "deny",
            "reason": reason,
        }))
    else:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }}))


if __name__ == "__main__":
    sys.exit(hook_run.run(CHECK_ID, main, event="PreToolUse"))
