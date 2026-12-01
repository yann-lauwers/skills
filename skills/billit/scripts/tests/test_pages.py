import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from billit_cli import pages


class SerializeFormTextarea(unittest.TestCase):
    def test_a_resent_form_keeps_the_note_as_the_browser_shows_it(self):
        html = '<form id="orderform"><textarea name="Order.OrderDescription">\r\nNexus</textarea></form>'
        self.assertEqual(pages.serialize_form(html, "orderform"), [("Order.OrderDescription", "Nexus")])

    def test_a_note_opening_on_a_blank_line_keeps_that_line(self):
        html = '<form id="orderform"><textarea name="Order.OrderDescription">\n\nNexus</textarea></form>'
        self.assertEqual(pages.serialize_form(html, "orderform"), [("Order.OrderDescription", "\nNexus")])


if __name__ == "__main__":
    unittest.main()
