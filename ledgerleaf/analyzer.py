"""CSV loading and transaction summaries."""

from __future__ import annotations
import csv
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Iterable
from .rules import categorize

@dataclass(frozen=True)
class Transaction:
    date: date
    description: str
    amount: float
    category: str

def parse_date(value: str) -> date:
    value = value.strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%d/%m/%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"Unsupported date: {value!r}; use YYYY-MM-DD or MM/DD/YYYY")

def load_transactions(path: str | Path, date_column="Date",
                      description_column="Description", amount_column="Amount") -> list[Transaction]:
    """Load and categorize transactions from a CSV file."""
    transactions = []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        required = {date_column, description_column, amount_column}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError("Missing CSV column(s): " + ", ".join(sorted(missing)))
        for line_number, row in enumerate(reader, start=2):
            try:
                txn_date = parse_date(row[date_column])
                description = (row[description_column] or "").strip()
                amount = float((row[amount_column] or "").replace("$", "").replace(",", "").strip())
            except (ValueError, TypeError) as exc:
                raise ValueError(f"Row {line_number}: {exc}") from exc
            transactions.append(Transaction(txn_date, description, amount,
                                            categorize(description, amount)))
    return transactions

def summarize(transactions: Iterable[Transaction]) -> dict:
    """Build deterministic monthly and category totals."""
    monthly = defaultdict(lambda: {"income": 0.0, "spending": 0.0, "net": 0.0, "count": 0})
    categories = defaultdict(float)
    for txn in transactions:
        key = txn.date.strftime("%Y-%m")
        bucket = monthly[key]
        if txn.amount >= 0:
            bucket["income"] += txn.amount
        else:
            bucket["spending"] += abs(txn.amount)
        bucket["net"] += txn.amount
        bucket["count"] += 1
        categories[txn.category] += txn.amount
    return {
        "monthly": dict(sorted(monthly.items())),
        "categories": dict(sorted(categories.items(), key=lambda item: (-abs(item[1]), item[0]))),
        "transaction_count": sum(x["count"] for x in monthly.values()),
        "total_income": sum(x["income"] for x in monthly.values()),
        "total_spending": sum(x["spending"] for x in monthly.values()),
        "net": sum(x["net"] for x in monthly.values()),
    }

def export_transactions(transactions: Iterable[Transaction], path: str | Path) -> None:
    """Write categorized transactions to a new CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["Date", "Description", "Amount", "Category"])
        for txn in transactions:
            writer.writerow([txn.date.isoformat(), txn.description, f"{txn.amount:.2f}", txn.category])


def filter_transactions(transactions: Iterable[Transaction],
                        start_date: date | str | None = None,
                        end_date: date | str | None = None) -> list[Transaction]:
    """Return transactions within an optional inclusive date range."""
    if isinstance(start_date, str):
        start_date = parse_date(start_date)
    if isinstance(end_date, str):
        end_date = parse_date(end_date)

    if start_date and end_date and start_date > end_date:
        raise ValueError("Start date cannot be after end date.")

    return [
        txn for txn in transactions
        if (start_date is None or txn.date >= start_date)
        and (end_date is None or txn.date <= end_date)
    ]
