import argparse
import json
import os
import re
import subprocess
import textwrap

from .errors import USAGE, Fail

EXIT_CODES = """\
Exit codes:
  0  done
  1  Billit or the portal failed
  2  usage
  3  not found
  4  auth: BILLIT_API_KEY unset, key refused, no portal session
  5  written, but the read-back disagrees (the id is printed)
  6  Billit refused the payload
  7  precondition not met, nothing written
"""


def wrap(text):
    return "\n".join(textwrap.fill(line, 78, subsequent_indent="  " if line.startswith("- ") else "")
                     for line in text.split("\n"))


def skill_commit():
    skill = os.path.join(os.path.dirname(os.path.realpath(__file__)), os.pardir, os.pardir)
    try:
        done = subprocess.run(["git", "-C", skill, "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return "unknown"
    return done.stdout.strip() if done.returncode == 0 and done.stdout.strip() else "unknown"


class CommitVersion(argparse._VersionAction):
    def __call__(self, parser, namespace, values, option_string=None):
        print("billit %s" % skill_commit())
        parser.exit()


def epilog(example, leaf):
    title = "Examples" if example and "\n" in example else "Example"
    head = "%s:\n%s\n\n" % (title, example) if example else ""
    return head + (EXIT_CODES if leaf else "")


def new_command(commands, name, summary, description, example=None, write=False, leaf=True, records=False,
                dry_run_help="Print what would change and send nothing (default: off, send)."):
    sub = commands.add_parser(name, help=summary, description=wrap(description), epilog=epilog(example, leaf),
                              formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    if records:
        sub.add_argument("--json", action="store_true", help="Print Billit's records as JSON (default: off, readable text).")
    if write:
        sub.add_argument("--dry-run", action="store_true", help=dry_run_help)
    return sub


def group(commands, name, summary, description):
    sub = new_command(commands, name, summary, description, leaf=False)
    return sub, sub.add_subparsers(title="commands", metavar="<command>", dest=name + "_command", required=True)


def day_arg(text):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        raise argparse.ArgumentTypeError("%r is not a date as YYYY-MM-DD" % text)
    return text


def add_window(sub, kept, dated):
    sub.add_argument("--since", type=day_arg, metavar="D", default=None,
                     help="Keep %s %s on or after D as YYYY-MM-DD (default: no lower bound)." % (kept, dated))
    sub.add_argument("--until", type=day_arg, metavar="D", default=None,
                     help="Keep %s %s on or before D as YYYY-MM-DD (default: no upper bound)." % (kept, dated))


def check_window(ns):
    if ns.since and ns.until and ns.since > ns.until:
        raise Fail(USAGE, "--since is after --until")


def add_file(sub, what, required=True):
    sub.add_argument("--file", required=required, metavar="FILE", default=None,
                     help="JSON %s, or - for standard input (%s)." % (what, "required" if required else "default: none"))


def read_json_file(rt, source):
    try:
        handle = rt.stdin if source == "-" else open(source)
        return json.loads(handle.read())
    except (OSError, ValueError) as error:
        raise Fail(USAGE, "cannot read the JSON file %s: %s" % (source, error))
