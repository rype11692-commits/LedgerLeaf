# LedgerLeaf

A small, privacy-first personal finance CSV analyzer.

LedgerLeaf turns a bank-export CSV into a clear monthly spending summary. It runs locally, does not upload data, and uses only the Python standard library.

## Features

- Categorizes transactions using editable keyword rules
- Summarizes income, spending, and net cash flow by month
- Shows spending by category
- Flags uncategorized transactions for review
- Exports a categorized CSV without changing the original
- Includes sample data and automated tests

## Quick start

Requires Python 3.10 or newer. No third-party packages are required.

```bash
python -m ledgerleaf.cli sample-transactions.csv
```

Analyze your own export:

```bash
python -m ledgerleaf.cli my-transactions.csv --date-column Date --description-column Description --amount-column Amount
```

Amounts should be signed: positive values are income/refunds and negative values are expenses. Dates should be recognizable by Python's ISO date parser or common US date formats.

Export categorized transactions:

```bash
python -m ledgerleaf.cli my-transactions.csv --output categorized.csv
```

## CSV format

The default column names are `Date`, `Description`, and `Amount`. Use the flags above to map a different bank export. The amount column must use positive numbers for money coming in and negative numbers for money going out.

## Customize categories

Edit `ledgerleaf/rules.py`. Add or change keywords in `CATEGORY_RULES`. Rules are checked from top to bottom, so put more specific rules first.

## Privacy

LedgerLeaf processes files on your computer. It makes no network requests and does not send transaction data anywhere. Review the code before using it with sensitive financial records.

## Development

```bash
python -m unittest discover -s tests -v
```

## Roadmap

- Add support for configurable date and currency formats
- Add optional budget targets
- Improve category rules through community contributions

## Contributing

Issues and pull requests are welcome. Please include tests for bug fixes and new behavior. Keep sample data synthetic; never commit real financial records.

## License

MIT. See [LICENSE](LICENSE).
