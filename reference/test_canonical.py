import unittest

from canonical import sha256_canonical, transaction_input_hash


class TestCanonical(unittest.TestCase):
    def test_sorted_key_hash_is_deterministic(self):
        left = sha256_canonical({"b": 2, "a": 1})
        right = sha256_canonical({"a": 1, "b": 2})
        self.assertEqual(left, right)

    def test_produced_at_is_excluded_from_transaction_hash(self):
        tx = {
            "transaction_id": "00000000-0000-0000-0000-000000000001",
            "account_id": "acct-001",
            "amount_minor": 100,
            "produced_at": "2026-01-01T00:00:00Z",
        }
        changed = dict(tx, produced_at="2026-01-01T00:00:01Z")
        self.assertEqual(transaction_input_hash(tx), transaction_input_hash(changed))


if __name__ == "__main__":
    unittest.main()
