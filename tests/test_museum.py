import io
import os
import random
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

from museum import library_card, receipt, train_ticket
from museum.cli import main
from museum.core import TEMPLATES, generate, parse_id, problems, regenerate
from museum.money import format_money
from museum.render import render_card, render_gallery, render_single


class TemplateTests(unittest.TestCase):
    def test_every_kind_generates_consistent_records(self):
        for kind in TEMPLATES:
            for i in range(300):
                record = generate(kind, seed=1, index=i)
                self.assertEqual(problems(record), [], f"{kind} #{i}")

    def test_receipt_check_catches_a_wrong_total(self):
        record = receipt.generate(random.Random(4))
        record["total_paise"] += 1
        self.assertIn("total != subtotal + tax", receipt.check(record))

    def test_train_check_catches_wrong_arrival(self):
        record = train_ticket.generate(random.Random(4))
        record["arrives_at"] = record["departs_at"]
        self.assertIn("arrival time does not match the duration", train_ticket.check(record))

    def test_library_check_catches_expiry_before_issue(self):
        record = library_card.generate(random.Random(4))
        record["expires"], record["member_since"] = record["member_since"], record["expires"]
        self.assertIn("card expires before it was issued", library_card.check(record))

    def test_format_money(self):
        self.assertEqual(format_money(1234), "12.34")
        self.assertEqual(format_money(5), "0.05")


class IdTests(unittest.TestCase):
    def test_same_id_always_rebuilds_the_same_record(self):
        for kind in TEMPLATES:
            first = generate(kind, seed=42, index=3)
            again = regenerate(first["id"])
            self.assertEqual(first, again)

    def test_record_does_not_depend_on_how_many_others_exist(self):
        # The record at index 3 is the same whether or not indexes 0-2 were built.
        alone = generate("receipt", seed=9, index=3)
        in_batch = [generate("receipt", seed=9, index=i) for i in range(10)][3]
        self.assertEqual(alone, in_batch)

    def test_parse_id_round_trips(self):
        self.assertEqual(parse_id("library_card-42-7"), ("library_card", 42, 7))

    def test_bad_ids_are_rejected(self):
        for bad in ["receipt", "receipt-x-1", "toaster-1-1", "receipt-1-"]:
            with self.assertRaises(ValueError, msg=bad):
                parse_id(bad)

    def test_unknown_kind_is_rejected(self):
        with self.assertRaises(ValueError):
            generate("toaster", seed=1, index=0)


class RenderTests(unittest.TestCase):
    def test_gallery_has_filter_buttons_and_kind_markers(self):
        records = [generate(k, seed=2, index=0) for k in TEMPLATES]
        page = render_gallery(records)
        for kind in TEMPLATES:
            self.assertIn(f"data-filter='{kind}'", page)
            self.assertIn(f"data-kind='{kind}'", page)

    def test_text_is_escaped_in_every_kind(self):
        payloads = {
            "receipt": ("store", "<b>x</b>"),
            "library_card": ("holder", "<b>x</b>"),
            "train_ticket": ("passenger", "<b>x</b>"),
        }
        for kind, (field, bad) in payloads.items():
            record = generate(kind, seed=3, index=0)
            record[field] = bad
            html = render_card(record)
            self.assertNotIn("<b>x</b>", html, kind)
            self.assertIn("&lt;b&gt;x&lt;/b&gt;", html, kind)

    def test_single_page_contains_only_that_record(self):
        record = generate("train_ticket", seed=5, index=1)
        page = render_single(record)
        self.assertIn(record["id"], page)
        self.assertEqual(page.count("class='card "), 1)


class CliTests(unittest.TestCase):
    def test_generate_writes_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            with redirect_stdout(io.StringIO()):
                code = main(["generate", "--count", "3", "--seed", "1", "--out", tmp])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.exists(os.path.join(tmp, "records.json")))
            self.assertTrue(os.path.exists(os.path.join(tmp, "gallery.html")))

    def test_generate_rejects_unknown_kind(self):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(main(["generate", "--kinds", "toaster"]), 2)

    def test_show_rebuilds_a_record_by_id(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = main(["show", "library_card-42-7"])
        self.assertEqual(code, 0)
        self.assertIn('"id": "library_card-42-7"', out.getvalue())

    def test_show_rejects_bad_id(self):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(main(["show", "nope"]), 2)


if __name__ == "__main__":
    unittest.main()
