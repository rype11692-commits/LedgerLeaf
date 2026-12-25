"""Command-line interface for LedgerLeaf."""

import argparse
from .analyzer import load_transactions, summarize, export_transactions

def money(value: float) -> str:
    return f"${value:,.2f}"

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Analyze a bank-export CSV locally.")
    parser.add_argument("csv_file", help="Path to a CSV with signed transaction amounts")
    parser.add_argument("--date-column", default="Date")
    parser.add_argument("--description-column", default="Description")
    parser.add_argument("--amount-column", default="Amount")
    parser.add_argument("--output", help="Optional path for categorized transaction CSV")
    args = parser.parse_args(argv)
    try:
        transactions = load_transactions(args.csv_file, args.date_column,
                                         args.description_column, args.amount_column)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    report = summarize(transactions)
    print("\nLedgerLeaf spending report")
    print("=" * 30)
    print(f"Transactions: {report['transaction_count']}")
    print(f"Income:       {money(report['total_income'])}")
    print(f"Spending:     {money(report['total_spending'])}")
    print(f"Net:          {money(report['net'])}")
    print("\nBy month")
    for month, values in report["monthly"].items():
        print(f"  {month}: income {money(values['income'])} | spending {money(values['spending'])} | net {money(values['net'])}")
    print("\nBy category (positive = income/refund; negative = spending)")
    for category, amount in report["categories"].items():
        print(f"  {category}: {money(amount)}")
    uncategorized = sum(t.category == "Uncategorized" for t in transactions)
    if uncategorized:
        print(f"\nReview needed: {uncategorized} transaction(s) are Uncategorized.")
    if args.output:
        export_transactions(transactions, args.output)
        print(f"\nCategorized CSV saved to: {args.output}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
