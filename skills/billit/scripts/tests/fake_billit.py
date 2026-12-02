import io
import json
import os
import sys
import urllib.parse
from html import escape

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from billit_cli.cli import main
from billit_cli.runtime import Runtime
from billit_cli.transport import Transport

API = "https://api.billit.be"
PORTAL = "https://my.billit.be"


def render_field(name, value):
    if name == "Order.OrderDescription":
        return '<textarea name="%s">\r\n%s</textarea>' % (name, escape(value))
    return '<input type="hidden" id="%s" name="%s" value="%s" />' % (name.replace(".", "_"), name, escape(value))


def render_form(fields):
    return ('<html><form id="orderform" method="post">%s<input type="hidden" id="Order_CostCategoryCode" value="" />'
            '</form></html>' % "".join(render_field(n, v) for n, v in fields))


class FakeBillit(Transport):
    def __init__(self, projects, orders):
        self.projects = projects
        self.orders = orders
        self.forms = {}
        self.writes = []
        self.on_post = None
        self.time = {}

    def order_form(self, order_id, project_id="", project_name="", note="Nexus"):
        self.forms[order_id] = [("Order.OrderID", str(order_id)), ("ProjectName", project_name),
                                ("ProjectID", str(project_id)), ("Order.PaidDate", "20/11/2026 0:00:00"),
                                ("Order.OrderDescription", note)]

    def answer(self, status, payload):
        raw = payload.encode() if isinstance(payload, str) else json.dumps(payload).encode()
        return status, {}, raw

    def request(self, method, url, headers, body):
        parts = urllib.parse.urlsplit(url)
        path = parts.path
        if method != "GET" or path.endswith("EditOrderUpdate"):
            self.writes.append((method, path, body))
        if url.startswith(API):
            return self.api(method, path, body)
        return self.portal(method, path, body)

    def api(self, method, path, body):
        if path == "/v1/account/ssoToken":
            return self.answer(200, {"ssoToken": "token"})
        if path == "/v1/projects":
            return self.answer(200, {"Items": self.projects})
        if path == "/v1/orders" and method == "POST":
            sent = json.loads(body)
            kept = self.orders[sent["OrderID"]].get("OrderPDF")
            self.orders[sent["OrderID"]] = dict(sent, OrderPDF=kept) if kept else sent
            return self.answer(200, sent["OrderID"])
        if path.startswith("/v1/orders/"):
            order_id = int(path.rsplit("/", 1)[1])
            return self.answer(200, self.orders[order_id]) if order_id in self.orders else self.answer(404, {})
        if path == "/v1/timeregistrations" and method == "POST":
            sent = json.loads(body)
            new_id = 600000 + len(self.time)
            self.time[new_id] = dict(sent, TimeRegistrationID=new_id)
            return self.answer(200, new_id)
        if path.startswith("/v1/timeregistrations/"):
            return self.answer(200, self.time[int(path.rsplit("/", 1)[1])])
        return self.answer(404, {})

    def portal(self, method, path, body):
        if path in ("/Account/LogOn", "/TimeRegistration/Index"):
            return self.answer(200, "<html>portal</html>")
        segments = path.strip("/").split("/")
        if segments[0] == "Order" and len(segments) == 5:
            order_id = int(segments[3])
            if segments[4] in ("EditOrder", "Redirect") and method == "GET":
                return self.answer(200, render_form(self.forms[order_id]))
            if segments[4] == "EditOrderUpdate" and method == "POST":
                posted = urllib.parse.parse_qsl(body.decode(), keep_blank_values=True)
                self.forms[order_id] = self.on_post(posted) if self.on_post else posted
                return self.answer(200, {"Success": True})
        return self.answer(404, "<html>missing</html>")


def run_cli(fake, *argv):
    out, err = io.StringIO(), io.StringIO()
    rt = Runtime(env={"BILLIT_API_KEY": "key"}, transport=fake, stdout=out, stderr=err, stdin=io.StringIO())
    code = main(list(argv), rt)
    return code, out.getvalue(), err.getvalue()
