# eco-finance-search-index

A dependency-free inverted index for searching synthetic portfolio activity descriptions.

## What it does

`PortfolioActivityIndex` validates and indexes portfolio IDs, activity kinds, currencies, integer minor-unit amounts, and short descriptions. Search normalizes case and punctuation, matches all query terms, ranks by term frequency, and breaks ties by event ID for reproducible output. Duplicate event IDs, unsupported activity types, blank descriptions, invalid currency codes, and empty queries are rejected.

All records in the demo are synthetic. Use non-sensitive operational descriptions only; the index is in memory and does not connect to financial systems, execute trades, handle payment credentials, or offer investment or credit advice.

## Run and validate

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e '.[dev]'
.venv\Scripts\python -m eco_finance_search_index
.venv\Scripts\python -m unittest discover -s tests -v
.venv\Scripts\ruff check .
.venv\Scripts\python -m compileall -q src tests
```

See [architecture](docs/architecture.md) and the [project overview](docs/index.html).
