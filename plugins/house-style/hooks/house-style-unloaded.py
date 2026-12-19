#!/usr/bin/env python3
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import artifact_page

try:
    import hook_decisions
except Exception:
    hook_decisions = None
try:
    import hook_mode
except Exception:
    hook_mode = None
try:
    import skill_held
except Exception:
    skill_held = None

CHECK_ID = "house-style-unloaded"
SKILL = "house-style"

STYLE_RE = re.compile(r"<style[^>]*>", re.I)
SHEET_RE = re.compile(r"<link[^>]+rel\s*=\s*[\"']?stylesheet", re.I)
DESIGN_CANVAS_RE = re.compile(
    r"--cds-[a-z0-9-]+\s*:|\bdc-(?:canvas|artboard)\b|\bappifact-doc\b", re.I)

EXEMPTIONS = (
    ("design-canvas",
     lambda path, text: path.lower().endswith(".dc.html") or bool(DESIGN_CANVAS_RE.search(text))),
    ("no-visual-system",
     lambda path, text: not (STYLE_RE.search(text) or SHEET_RE.search(text))),
)

MESSAGE = (
    "This page is headed for publishing — a standalone HTML page written outside any "
    "repository — and the house style has not been loaded in this session, so its "
    "palette, type scale and component values would be invented for this one page.\n\n"
    "Load it first, then write the page against it:\n\n"
    "    Skill(skill=\"house-style\")\n\n"
    "It carries the generated token block a page pastes whole — every variable name, "
    "`--background` through `--muted-foreground`, with its value in both themes — the "
    "type scale, the component classes and the chart palette.\n\n"
    "A design-canvas artboard and a page that declares no CSS never reach this message. "
    "A page that belongs to a project is written inside that project's repository, "
    "where this gate is silent. This refusal repeats until the skill is loaded."
)


ANTIGRAVITY_MESSAGE = (
    "This page is headed for publishing — a standalone HTML page written outside any "
    "repository — and the house style has not been loaded in this session, so its "
    "palette, type scale and component values would be invented for this one page.\n\n"
    "Load it first by reading the `house-style` skill's `SKILL.md` (via `read_file`), "
    "then write the page against it.\n\n"
    "It carries the generated token block a page pastes whole — every variable name, "
    "`--background` through `--muted-foreground`, with its value in both themes — the "
    "type scale, the component classes and the chart palette.\n\n"
    "A design-canvas artboard and a page that declares no CSS never reach this message. "
    "A page that belongs to a project is written inside that project's repository, "
    "where this gate is silent. This refusal repeats until the skill is loaded."
)

ANTIGRAVITY_WRITE_TOOLS = ("write_file", "write_to_file")
ANTIGRAVITY_EDIT_TOOLS = ("edit_file", "replace_file_content", "multi_replace_file_content")
ANTIGRAVITY_READ_TOOLS = ("read_file", "view_file", "Read")
MAX_TRANSCRIPT_BYTES = 256 * 1024 * 1024


def is_antigravity(payload):
    return isinstance(payload, dict) and (
        isinstance(payload.get("toolCall"), dict)
        or "conversationId" in payload
        or "transcriptPath" in payload
    )


def _first_str(mapping, *keys):
    for key in keys:
        val = mapping.get(key)
        if isinstance(val, str) and val:
            return val
    return None


def _normalize_antigravity_payload(payload):
    tool_call = payload.get("toolCall")
    if not isinstance(tool_call, dict):
        return None
    name = tool_call.get("name")
    args = tool_call.get("args")
    if not isinstance(name, str) or not isinstance(args, dict):
        return None
    path = _first_str(args, "Path", "TargetFile", "file_path", "path")
    if not path:
        return None

    if name in ANTIGRAVITY_WRITE_TOOLS:
        content = _first_str(args, "Content", "CodeContent", "content") or ""
        if args.get("Append"):
            try:
                with open(os.path.expanduser(path), encoding="utf-8", errors="replace") as fh:
                    content = fh.read(artifact_page.READ_CAP) + content
            except Exception:
                pass
        return {
            "tool_name": "Write",
            "tool_input": {"file_path": path, "content": content},
        }

    if name in ANTIGRAVITY_EDIT_TOOLS:
        old = _first_str(args, "Target", "TargetContent", "old_string")
        new = _first_str(args, "Replacement", "ReplacementContent", "new_string")
        tool_input = {"file_path": path}
        if old is not None and new is not None:
            tool_input["old_string"] = old
            tool_input["new_string"] = new
            if name == "edit_file":
                tool_input["replace_all"] = True
        return {
            "tool_name": "Edit",
            "tool_input": tool_input,
        }

    return None


def _antigravity_skill_held(payload, skill):
    transcript_path = payload.get("transcriptPath")
    if not isinstance(transcript_path, str) or not transcript_path:
        return False
    try:
        size = os.path.getsize(transcript_path)
    except FileNotFoundError:
        return False
    except OSError:
        return None
    if size > MAX_TRANSCRIPT_BYTES:
        return None

    skill_re = re.compile(r"/" + re.escape(skill) + r"/SKILL\.md$")
    try:
        with open(transcript_path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(rec, dict):
                    continue
                tool_calls = rec.get("tool_calls")
                if not isinstance(tool_calls, list):
                    continue
                for tc in tool_calls:
                    if not isinstance(tc, dict):
                        continue
                    if tc.get("name") not in ANTIGRAVITY_READ_TOOLS:
                        continue
                    args = tc.get("args")
                    if not isinstance(args, dict):
                        continue
                    read_path = _first_str(args, "Path", "AbsolutePath", "file_path", "path")
                    if read_path and skill_re.search(read_path.strip().strip('"')):
                        return True
    except OSError:
        return None
    return False


def acting():
    if hook_mode is None:
        return False
    try:
        return bool(hook_mode.acting(CHECK_ID))
    except Exception:
        return False


def log(verdict, detail, session):
    if hook_decisions is None:
        return
    try:
        hook_decisions.log(check=CHECK_ID, verdict=verdict, detail=detail, session=session,
                           event="PreToolUse", mode="enforce" if acting() else "observe")
    except Exception:
        pass


def exemption(path, text):
    for name, applies in EXEMPTIONS:
        try:
            if applies(path, text):
                return name
        except Exception:
            return "row-cannot-decide"
    return None


def verdict(payload):
    agy = is_antigravity(payload)
    if agy:
        normalized = _normalize_antigravity_payload(payload)
        page = artifact_page.authored(normalized) if normalized else None
    else:
        page = artifact_page.authored(payload)
    if page is None:
        return None
    path, text = page
    if exemption(path, text):
        return None
    if agy:
        if _antigravity_skill_held(payload, SKILL) is not False:
            return None
        session = payload.get("conversationId")
    else:
        if skill_held is None or skill_held.held(payload, SKILL) is not False:
            return None
        session = payload.get("session_id")
    session = session if isinstance(session, str) and session else "unknown"
    detail = os.path.basename(path)
    if not acting():
        log("would-deny", detail, session)
        return None
    log("deny", detail, session)
    return ANTIGRAVITY_MESSAGE if agy else MESSAGE


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return
    reason = verdict(payload)
    if is_antigravity(payload):
        if reason:
            print(json.dumps({
                "decision": "deny",
                "reason": reason,
            }))
        else:
            print(json.dumps({"decision": "allow"}))
    elif reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }}))


if __name__ == "__main__":
    main()
