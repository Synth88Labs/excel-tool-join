# Excel Join / VLOOKUP

[![CI](https://github.com/Synth88Labs/excel-tool-join/actions/workflows/ci.yml/badge.svg)](https://github.com/Synth88Labs/excel-tool-join/actions/workflows/ci.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Join two spreadsheets by a **matching key column** — the automation of VLOOKUP /
XLOOKUP across a whole file. Pull columns from a lookup table into your main table in
one command, with `left`, `inner`, `right`, and `outer` join types.

Built for the everyday lookup: *"add each customer's name and city to the orders."*

> 📖 **New here?** Read the full step-by-step guide:
> [How to Join Two Excel Files (VLOOKUP in Python)](https://excelguru.io/tutorials/join-two-excel-files-by-a-key-column-vlookup-in-python/) on ExcelGuru.io.

## Features

- 🔗 **Key-based join** — match rows on a shared column (`--on`) or different names (`--left-on`/`--right-on`)
- 🔀 **Four join types** — `left` (VLOOKUP-style, default), `inner`, `right`, `outer`
- 📥 **Pull selected columns** from the lookup file (`--columns`)
- 📊 **Match report** — how many rows matched, and how many didn't
- 🧩 Reads **`.csv`, `.xlsx`, `.xls`**, writes `.xlsx` or `.csv`

## Installation

```bash
git clone https://github.com/Synth88Labs/excel-tool-join.git
cd excel-tool-join
pip install -r requirements.txt
```

Requires Python 3.9+.

## Usage

```bash
python join_excel.py <left> <right> --on KEY [-o out] [--how TYPE] [--columns COLS]
```

### Quick start (try it on the included sample data)

```bash
# VLOOKUP-style: add customer name & city to every order
python join_excel.py sample_data/orders.csv sample_data/customers.csv --on customer_id -o joined.xlsx

# Only keep orders that have a matching customer (inner join)
python join_excel.py sample_data/orders.csv sample_data/customers.csv --on customer_id --how inner

# Bring in only the "name" column
python join_excel.py sample_data/orders.csv sample_data/customers.csv --on customer_id --columns name
```

### Options

| Option | Description |
|---|---|
| `--on KEY` | Key column present in **both** files |
| `--left-on` / `--right-on` | Key columns when the names differ between files |
| `--how` | `left` (default), `inner`, `right`, `outer` |
| `--columns` | Only bring in these columns from the right file |
| `-o`, `--output` | Output path (`.xlsx` or `.csv`). Default: `joined.xlsx` |
| `--sheet NAME` | For Excel input, read a specific sheet (default: first) |

### Join types explained

| Type | Keeps |
|---|---|
| `left` | Every row from the left file; adds right columns where they match (unmatched left rows get blanks) |
| `inner` | Only rows that match in **both** files |
| `right` | Every row from the right file |
| `outer` | All rows from both files |

### Example

Joining `orders` with `customers` on `customer_id` (left join) turns:

`orders.csv` → `order_id, customer_id, amount`
`customers.csv` → `customer_id, name, city`

into `order_id, customer_id, amount, name, city` — each order enriched with its
customer's details. Orders with no matching customer keep blank `name`/`city`.

## Part of a bigger toolkit

- [Excel/CSV Merger](https://github.com/Synth88Labs/excel-tool-merger) — stack files vertically (rows); this joins them horizontally (columns)
- [Excel Compare](https://github.com/Synth88Labs/excel-tool-compare) · [Splitter](https://github.com/Synth88Labs/excel-tool-splitter) · [Cleaner](https://github.com/Synth88Labs/excel-tool-cleaner) · [Report Generator](https://github.com/Synth88Labs/excel-tool-reportgen) · [Summary & Pivot](https://github.com/Synth88Labs/excel-tool-summary) · [Excel ⇄ JSON](https://github.com/Synth88Labs/excel-tool-json) · [Find & Replace](https://github.com/Synth88Labs/excel-tool-findreplace) · [Validator](https://github.com/Synth88Labs/excel-tool-validate) · [Filter](https://github.com/Synth88Labs/excel-tool-filter)

## Running the tests

```bash
pip install pytest
python -m pytest
```

## 📚 Learn More — Free Excel Tutorials

Prefer to do the lookup inside Excel itself? These free step-by-step guides on
ExcelGuru.io cover the formulas this tool automates:

- 📘 [VLOOKUP — Step-by-Step Guide](https://excelguru.io/tutorials/vlookup-step-by-step-guide/)
- ⚖️ [XLOOKUP vs VLOOKUP — Which One Should You Use, and When?](https://excelguru.io/tutorials/xlookup-vs-vlookup-which-one-should-you-use-and-when/)

And for more — formulas, automation, and VBA — browse the full library:

👉 **[All free Excel tutorials on ExcelGuru.io »](https://excelguru.io/category/tutorials/)**

## License

MIT — see [LICENSE](LICENSE).
