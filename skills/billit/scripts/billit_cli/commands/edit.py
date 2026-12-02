from .. import orderform, projects, records
from ..batch import each
from ..errors import DISAGREES, USAGE, Fail
from ..surface import new_command

FORM_ONLY = ("ProjectID", "ProjectName")
SET_HELP = ("Dotted path and new value, repeatable; a number segment indexes a list, and the value takes the type "
            "the field has now")


def set_pairs(texts):
    pairs = []
    for text in texts or []:
        path, sep, value = text.partition("=")
        if not sep or not path:
            raise Fail(USAGE, "--set takes PATH=VALUE, got %r" % text)
        pairs.append((path, value))
    return pairs


def report(out, outcome):
    if outcome is None:
        return 0
    out.say(str(outcome.record_id))
    if not outcome.problems:
        out.say("verified")
        return 0
    for problem in outcome.problems:
        out.say(problem)
    return DISAGREES


def replaced(app, kind, record_id, changes):
    paths = ", ".join(path for path, _ in changes)
    outcome = records.replace(app, kind, record_id, changes)
    if outcome is None:
        return "%s  %s: previewed above; nothing sent" % (record_id, paths)
    if outcome.problems:
        raise Fail(DISAGREES, "%s reads back otherwise: %s" % (outcome.record_id, "; ".join(outcome.problems)))
    return "%s  %s set, verified" % (outcome.record_id, paths)


def edit_orders(ns, app, out):
    changes = set_pairs(ns.set)
    for path, _ in changes:
        if path.split(".")[0] in FORM_ONLY:
            raise Fail(USAGE, "%s changes through --project or --clear-project" % path)
    moves_project = ns.project is not None or ns.clear_project
    if not changes and not moves_project:
        raise Fail(USAGE, "name a change: --set, --project or --clear-project")
    target = projects.resolve(app, ns.project)

    def edit_one(order_id):
        lines = []
        if changes:
            if moves_project:
                orderform.current_project(app, order_id, target)
            lines.append(replaced(app, "orders", order_id, changes))
        if moves_project:
            lines.append(orderform.set_project(app, order_id, target))
        return "\n".join(lines)

    lines, code = each(out, ns.ids, edit_one)
    for line in lines:
        out.say(line)
    return code


def edit_party(ns, app, out):
    lines, code = each(out, [ns.id], lambda party_id: replaced(app, "parties", party_id, set_pairs(ns.set)))
    for line in lines:
        out.say(line)
    return code


VERIFY = ("Each --set reads the full record, changes only the named paths, posts the whole record back through the "
          "API, reads it again and compares every key; a key lost or changed outside the named paths exits 5 with "
          "the diff. A sales invoice is posted without its PDF, so Billit generates a new one from the changed "
          "record.")


def add_orders_edit(sub):
    command = new_command(
        sub, "edit", "Change orders: fields, and the project they are on.",
        "Writes to Billit, each order on its own line; the exit code is the worst one. " + VERIFY + " --project and "
        "--clear-project go through the order's portal form, which takes them on a paid, bank-linked order too, and "
        "only the project fields change in what is posted; the form is read back and any other field that moved "
        "exits 5. An order already on another project exits 7 and nothing is written for it: --clear-project it "
        "first. --dry-run prints each change, with the project's name, and the API request, and sends nothing.",
        example="  billit orders edit --project Nexus 158283043 158283168 --dry-run", write=True)
    command.add_argument("--set", action="append", metavar="PATH=VALUE", default=None,
                         help=SET_HELP + "; ProjectID goes through --project (default: none).")
    which = command.add_mutually_exclusive_group()
    which.add_argument("--project", metavar="REF", default=None,
                       help="Put the orders on this project: %s (default: leave it)." % projects.REF_HELP)
    which.add_argument("--clear-project", action="store_true",
                       help="Take the orders off their project (default: leave it).")
    command.add_argument("ids", nargs="+", type=int, metavar="ID", help="Order ids to change (required).")
    command.set_defaults(handler=edit_orders)


def add_parties_edit(sub):
    command = new_command(
        sub, "edit", "Change fields of a party.",
        "Writes to Billit. " + VERIFY + " --dry-run prints the full request and sends nothing.",
        example="  billit parties edit --set Email=a@example.test 36590609 --dry-run", write=True)
    command.add_argument("--set", action="append", required=True, metavar="PATH=VALUE",
                         help=SET_HELP + " (required).")
    command.add_argument("id", type=int, metavar="ID", help="Id of the party to change (required).")
    command.set_defaults(handler=edit_party)
