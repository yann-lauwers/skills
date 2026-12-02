import json
import unittest

from fake_billit import FakeBillit, run_cli

NEXUS = {"ProjectID": 35042, "ProjectName": "Nexus"}
OTHER = {"ProjectID": 40001, "ProjectName": "Atlas"}


def cost_order(order_id):
    return {"OrderID": order_id, "OrderDirection": "Cost", "OrderType": "Invoice", "OrderTitle": "Nexus"}


class OrdersEditProject(unittest.TestCase):
    def setUp(self):
        self.fake = FakeBillit([NEXUS, OTHER], {158283043: cost_order(158283043)})

    def test_a_dry_run_names_the_project_and_sends_nothing(self):
        self.fake.order_form(158283043)
        code, out, _ = run_cli(self.fake, "orders", "edit", "--project", "Nexus", "158283043", "--dry-run")
        self.assertEqual((code, out), (0, "158283043  ProjectID: (none) → 35042 (Nexus)\n"))
        self.assertEqual([w for w in self.fake.writes if w[1] != "/Account/LogOn"], [])

    def test_an_order_on_another_project_exits_7_and_is_not_written(self):
        self.fake.order_form(158283043, 40001, "Atlas")
        code, _, err = run_cli(self.fake, "orders", "edit", "--project", "Nexus", "158283043")
        self.assertEqual(code, 7)
        self.assertIn("40001 (Atlas)", err)
        self.assertEqual([w for w in self.fake.writes if w[1] != "/Account/LogOn"], [])

    def test_a_project_is_posted_alone_and_verified(self):
        self.fake.order_form(158283043, note="Nexus\nline two")
        before = list(self.fake.forms[158283043])
        code, out, _ = run_cli(self.fake, "orders", "edit", "--project", "35042", "158283043")
        self.assertEqual((code, out), (0, "158283043  ProjectID: (none) → 35042 (Nexus)  verified\n"))
        after = dict(self.fake.forms[158283043])
        self.assertEqual((after["ProjectID"], after["ProjectName"]), ("35042", "Nexus"))
        self.assertEqual({k: v for k, v in after.items() if not k.startswith("Project")},
                         {k: v for k, v in before if not k.startswith("Project")})

    def test_a_cleared_project_keeps_the_note(self):
        self.fake.order_form(158283043, 35042, "Nexus", note="Nexus")
        code, out, _ = run_cli(self.fake, "orders", "edit", "--clear-project", "158283043")
        self.assertEqual((code, out), (0, "158283043  ProjectID: 35042 (Nexus) → (none)  verified\n"))
        after = dict(self.fake.forms[158283043])
        self.assertEqual((after["ProjectID"], after["ProjectName"], after["Order.OrderDescription"]), ("", "", "Nexus"))

    def test_a_form_that_moves_another_field_exits_5(self):
        self.fake.order_form(158283043)
        self.fake.on_post = lambda posted: [(n, "01/01/2026 0:00:00" if n == "Order.PaidDate" else v) for n, v in posted]
        code, _, err = run_cli(self.fake, "orders", "edit", "--project", "Nexus", "158283043")
        self.assertEqual(code, 5)
        self.assertIn("Order.PaidDate", err)

    def test_a_name_matching_no_project_exits_2(self):
        self.fake.order_form(158283043)
        code, _, _ = run_cli(self.fake, "orders", "edit", "--project", "nexus", "158283043")
        self.assertEqual(code, 2)


class OrdersEditSet(unittest.TestCase):
    def test_a_sales_invoice_is_posted_without_its_generated_pdf(self):
        invoice = {"OrderID": 160962729, "OrderDirection": "Income", "OrderType": "Invoice", "Reference": "",
                   "OrderPDF": {"FileID": "generated", "FileName": "Facture_15.pdf"}}
        fake = FakeBillit([NEXUS], {160962729: invoice})
        fake.order_form(160962729)
        code, _, _ = run_cli(fake, "orders", "edit", "--set", "Reference=PO-7", "160962729")
        self.assertEqual(code, 0)
        posted = [json.loads(body) for _, path, body in fake.writes if path == "/v1/orders"]
        self.assertEqual([("OrderPDF" in sent, sent["Reference"]) for sent in posted], [(False, "PO-7")])


class TimeAddProject(unittest.TestCase):
    def test_a_name_and_an_id_book_the_same_project(self):
        booked = []
        for ref in ("Nexus", "35042"):
            fake = FakeBillit([NEXUS, OTHER], {})
            code, _, _ = run_cli(fake, "time", "add", "--project", ref, "2026-09-29=8")
            self.assertEqual(code, 0)
            booked += [entry["ProjectID"] for entry in fake.time.values()]
        self.assertEqual(booked, [35042, 35042])


if __name__ == "__main__":
    unittest.main()
