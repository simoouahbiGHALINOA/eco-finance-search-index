import unittest

from eco_finance_search_index import PortfolioActivity, PortfolioActivityIndex


class PortfolioActivityIndexTests(unittest.TestCase):
    def setUp(self) -> None:
        self.index = PortfolioActivityIndex()
        self.index.add(
            PortfolioActivity(
                event_id="sample-002",
                portfolio_id="sample-alpha",
                event_type="cash_credit",
                currency="USD",
                amount_minor=12500,
                description="Monthly cash activity reconciliation",
            )
        )
        self.index.add(
            PortfolioActivity(
                event_id="sample-001",
                portfolio_id="sample-beta",
                event_type="position_snapshot",
                currency="USD",
                amount_minor=900,
                description="Position snapshot reviewed",
            )
        )

    def test_search_is_case_insensitive_all_terms_and_stably_ranked(self) -> None:
        hits = self.index.search("CASH ACTIVITY")
        self.assertEqual([hit.activity.event_id for hit in hits], ["sample-002"])
        self.assertEqual(hits[0].score, 3)
        self.assertEqual(self.index.search("cash absent"), [])

    def test_rejects_empty_query_duplicate_id_and_invalid_amount(self) -> None:
        with self.assertRaisesRegex(ValueError, "at least one"):
            self.index.search(" !!! ")
        with self.assertRaisesRegex(ValueError, "240 characters"):
            self.index.search("x" * 241)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.index.add(self.index._activities["sample-002"])
        with self.assertRaisesRegex(ValueError, "non-negative"):
            self.index.add(
                PortfolioActivity("sample-003", "sample-alpha", "cash_debit", "USD", -1, "cash debit")
            )
        with self.assertRaisesRegex(ValueError, "non-negative"):
            self.index.add(
                PortfolioActivity("sample-004", "sample-alpha", "cash_debit", "USD", True, "cash debit")
            )

    def test_rejects_unknown_activity_type_and_blank_description(self) -> None:
        for record in (
            PortfolioActivity("sample-003", "sample-alpha", "trade", "USD", 10, "sample"),
            PortfolioActivity("sample-004", "sample-alpha", "cash_debit", "USD", 10, " "),
        ):
            with self.subTest(record=record), self.assertRaises(ValueError):
                self.index.add(record)


if __name__ == "__main__":
    unittest.main()
