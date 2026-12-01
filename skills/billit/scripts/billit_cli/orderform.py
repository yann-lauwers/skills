import json
from collections import defaultdict

from . import pages
from .errors import DISAGREES, PRECONDITION, Fail
from .projects import Project, label

FORM_ID = "orderform"
SAVED = {"X-Requested-With": "XMLHttpRequest"}


def route(order):
    return "/Order/%s/%s/%s" % (order.get("OrderDirection"), order.get("OrderType"), order["OrderID"])


def read(app, order):
    return pages.serialize_form(app.portal_get(route(order) + "/EditOrder"), FORM_ID)


def swapped(fields, values):
    names = [name for name, _ in fields]
    for name in values:
        if name not in names:
            raise Fail(PRECONDITION, "the order form carries no %s field" % name)
    done, seen = [], set()
    for name, value in fields:
        if name in values and name not in seen:
            value = values[name]
            seen.add(name)
        done.append((name, value))
    return done


def post(app, order, fields):
    text = app.portal_post(route(order) + "/EditOrderUpdate", fields, SAVED)
    if app.dry_run:
        return
    try:
        ok = json.loads(text).get("Success") is True
    except (ValueError, AttributeError):
        ok = False
    if not ok:
        raise Fail(PRECONDITION, "the portal did not accept the order form")


def by_name(fields):
    found = defaultdict(list)
    for name, value in fields:
        found[name].append(value)
    return found


def moved(expected, actual):
    want, got = by_name(expected), by_name(actual)
    return ["%s: %r -> %r" % (name, want.get(name, []), got.get(name, []))
            for name in sorted(set(want) | set(got)) if want.get(name, []) != got.get(name, [])]


def project_id(app, order):
    return pages.number_or_text(pages.find_input(app.portal_get(route(order) + "/EditOrder"), "ProjectID") or "")


def project_of(fields):
    values = dict(fields)
    if not values.get("ProjectID"):
        return None
    return Project(int(values["ProjectID"]), values.get("ProjectName") or "")


def project_change(app, order_id, target):
    order = app.get("/v1/orders/%s" % order_id)
    fields = read(app, order)
    if "ProjectID" not in dict(fields):
        raise Fail(PRECONDITION, "the portal carries no project on a %s %s" % (order.get("OrderDirection"),
                                                                             order.get("OrderType")))
    current = project_of(fields)
    if current and target and current.id != target.id:
        raise Fail(PRECONDITION, "the order is on project %s; --clear-project it first" % label(current))
    return order, fields, current


def set_project(app, order_id, target):
    order, fields, current = project_change(app, order_id, target)
    if (current and current.id) == (target and target.id):
        return "%s  ProjectID: already %s" % (order_id, label(current))
    change = "%s  ProjectID: %s → %s" % (order_id, label(current), label(target))
    if app.dry_run:
        return change
    expected = swapped(fields, {"ProjectID": str(target.id) if target else "",
                                "ProjectName": target.name if target else ""})
    post(app, order, expected)
    problems = moved(expected, read(app, order))
    if problems:
        raise Fail(DISAGREES, "the form reads back otherwise: %s" % "; ".join(problems))
    return change + "  verified"
