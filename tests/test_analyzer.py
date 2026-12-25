from datetime import date
from ledgerleaf.analyzer import Transaction
import csv
import tempfile
import unittest
from pathlib import Path
from ledgerleaf.analyzer import (
    load_transactions, summarize, export_transactions, filter_transactions
)
from ledgerleaf.rules import categorize

class LedgerLeafTests(unittest.TestCase):
    def test_categorize(self):
        self.assertEqual(categorize("Trader Joe's grocery", -20), "Groceries")
        self.assertEqual(categorize("Monthly payroll", 100), "Income")
        self.assertEqual(categorize("Unknown merchant", -10), "Uncategorized")

    def test_summary(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.csv"
            path.write_text("Date,Description,Amount\n2026-01-01,Payroll,1000\n2026-01-02,Unknown,-25\n")
            txns = load_transactions(path)
            result = summarize(txns)
            self.assertEqual(result["transaction_count"], 2)
            self.assertAlmostEqual(result["total_income"], 1000)
            self.assertAlmostEqual(result["total_spending"], 25)
            self.assertAlmostEqual(result["net"], 975)

    def test_export(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "input.csv"
            target = Path(folder) / "output.csv"
            source.write_text("Date,Description,Amount\n2026-01-01,Payroll,100\n")
            export_transactions(load_transactions(source), target)
            with target.open() as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(rows[0]["Category"], "Income")
    def test_date_range_filter(self):
        transactions = [
            Transaction(date(2026, 1, 1), "Rent", -1000, "Housing"),
            Transaction(date(2026, 1, 15), "Paycheck", 2000, "Income"),
            Transaction(date(2026, 2, 1), "Groceries", -100, "Groceries"),
        ]

        result = filter_transactions(
            transactions, "2026-01-10", "2026-01-31"
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].description, "Paycheck")
if __name__ == "__main__":
    unittest.main()
