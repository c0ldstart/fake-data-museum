import random
import unittest

from museum.receipt import Receipt, check_consistency, generate_receipt, format_money, ITEMS
from museum.render import render_card


class ReceiptTests(unittest.TestCase):
    def test_every_generated_receipt_is_consistent(self):
        rng = random.Random(1)
        for _ in range(500):
            receipt = generate_receipt(rng)
            self.assertEqual(check_consistency(receipt), [])

    def test_same_seed_gives_same_receipts(self):
        a = [generate_receipt(random.Random(7)).to_dict() for _ in range(5)]
        b = [generate_receipt(random.Random(7)).to_dict() for _ in range(5)]
        self.assertEqual(a, b)

    def test_different_seeds_give_different_receipts(self):
        a = generate_receipt(random.Random(1)).to_dict()
        b = generate_receipt(random.Random(2)).to_dict()
        self.assertNotEqual(a, b)

    def test_items_are_distinct_within_a_receipt(self):
        rng = random.Random(3)
        for _ in range(200):
            names = [i.name for i in generate_receipt(rng).items]
            self.assertEqual(len(names), len(set(names)))

    def test_consistency_check_catches_a_wrong_total(self):
        receipt = generate_receipt(random.Random(4))
        receipt.total_paise += 1
        self.assertIn("total != subtotal + tax", check_consistency(receipt))

    def test_format_money(self):
        self.assertEqual(format_money(1234), "12.34")
        self.assertEqual(format_money(5), "0.05")

    def test_card_escapes_html_in_store_name(self):
        receipt = generate_receipt(random.Random(5))
        receipt.store = "<script>alert(1)</script>"
        html = render_card(receipt)
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)


if __name__ == "__main__":
    unittest.main()
