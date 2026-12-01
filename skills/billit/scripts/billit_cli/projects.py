from collections import namedtuple

from .errors import USAGE, Fail

Project = namedtuple("Project", "id name")

REF_HELP = "the project's exact name or its id, as billit projects list shows them"


def resolve(app, ref):
    if ref is None:
        return None
    hits = [p for p in app.all("/v1/projects") if str(p.get("ProjectID")) == ref or p.get("ProjectName") == ref]
    if len(hits) != 1:
        found = "no project" if not hits else "%d projects" % len(hits)
        raise Fail(USAGE, "--project %r names %s; give %s" % (ref, found, REF_HELP))
    return Project(hits[0]["ProjectID"], hits[0].get("ProjectName") or "")


def label(project):
    return "%s (%s)" % (project.id, project.name) if project else "(none)"
