<div align="center">

# 🪐 Orbit CSV Diff

**Orbit Studios · Built by CHEVO**

Compare two CSV exports by SKU, ID, or another unique column. See which rows were added or removed and what changed inside each edited cell.

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Offline](https://img.shields.io/badge/Offline-Local%20Files-5D36AA?style=for-the-badge)
![Dependencies](https://img.shields.io/badge/Dependencies-Standard%20Library-157A72?style=for-the-badge)
[![MIT License](https://img.shields.io/badge/License-MIT-2D794C?style=for-the-badge)](LICENSE)

[Quick start](#quick-start) · [Example walkthrough](#example-walkthrough) · [JSON report](#json-report) · [Troubleshooting](#troubleshooting)

</div>

---

## Overview

CSV exports often arrive in a different order from one run to the next. Orbit CSV Diff uses an explicit key column to pair records across exports. Once paired, it compares the text in their shared columns and reports each changed cell with its old and new value.

| Report entry | What it means |
| --- | --- |
| 🟢 Added row | The key appears only in the newer export. |
| 🔴 Removed row | The key appears only in the older export. |
| 🟡 Changed cell | The same key exists in both exports and a shared column has a different value. |
| 🔵 Added or removed column | A header appears in only one export. |

The command runs locally using the Python standard library. It reads the source files and writes a report to the terminal or to standard output for another program to consume.

## Use cases

| Workflow | Example key | What to review |
| --- | --- | --- |
| Inventory snapshots | `sku` | New items, discontinued items, and changed stock values. |
| Price-list review | `product_id` | Price updates before sharing a catalog export. |
| Data migration rehearsal | `record_id` | Missing records, unexpected additions, and changed fields between exports. |
| Data pipeline regression check | `id` | Changes between a reference snapshot and a newly generated CSV. |
| Export schema review | `id` | Added or removed headers after changing an export configuration. |

## Quick start

### 1. Check your Python version

The project targets **Python 3.10 or later**. Open a terminal in the project directory after downloading or extracting it. The directory should contain `compare.py` and the `examples` folder.

```sh
python3 --version
```

On Windows, use `py -3 --version` if you installed Python with the Windows launcher. The example command becomes `py -3 compare.py examples/before.csv examples/after.csv --key sku`.

### 2. Run the bundled comparison

```sh
python3 compare.py examples/before.csv examples/after.csv --key sku
```

```text
+ 'OR-103'
- 'OR-102'
~ 'OR-101'
  'price': '19.90' → '21.90'
Rows: 1 added, 1 removed, 1 changed
```

The plus sign marks the added SKU, the minus sign marks the removed SKU, and the tilde marks the SKU with an edited cell. The final line counts changed **rows**. If several cells in the same row change, that row contributes one to the count.

### 3. Compare your own files

Choose an identifier that stays stable across exports, occurs only once per file, and is present in both headers. Put the older export first so additions and removals read in the intended direction.

```sh
python3 compare.py "exports/catalog previous.csv" "exports/catalog current.csv" --key product_id
```

Quote paths that contain spaces. To list every supported flag, run `python3 compare.py --help`.

## Example walkthrough

The [older catalog](examples/before.csv) contains two records.

```csv
sku,name,price
OR-101,Desk Lamp,19.90
OR-102,Notebook,4.50
```

The [newer catalog](examples/after.csv) places the existing lamp after the new item.

```csv
sku,name,price
OR-103,Pencil Case,8.00
OR-101,Desk Lamp,21.90
```

Orbit CSV Diff finds a match for `OR-101` and reports its price change from `19.90` to `21.90`. The lamp itself moved to a different row position, which has no effect on the comparison. It also reports `OR-102` as removed and `OR-103` as added.

Reversing the input paths reverses the directions. The notebook then counts as added, the pencil case counts as removed, and the price change runs from `21.90` to `19.90`.

## Input rules

| Input detail | Behavior |
| --- | --- |
| File format | CSV files with a header row. Export spreadsheet files such as `.xlsx` to CSV first. |
| Encoding | UTF-8 with or without a byte-order mark. |
| Header names | Each must contain a non-whitespace character and be unique within its file. |
| Key column | The exact header supplied to `--key` must exist in both files. |
| Key values | Each must contain a non-whitespace character and be unique within its file. Matching uses the original text. |
| Record width | Each nonblank row must contain the same number of fields as its header. |
| Quoting | Double-quoted fields can include separators and line breaks. |
| Delimiter | Comma by default. One custom delimiter can be supplied for both inputs. |

Keys are case-sensitive. For example, `OR-101` and `or-101` refer to different records. Whitespace is preserved, so `OR-101` and ` OR-101` also differ. Use the same spelling and export format on both sides if they refer to the same record.

## How comparisons work

1. The tool reads each header and validates it before building a lookup table by key.
2. Keys in one lookup table only become added or removed rows.
3. For keys in both tables, the tool compares the values under shared header names.
4. Headers found on just one side appear separately as column changes.

The tool compares parsed field values as text. It preserves differences such as `001` versus `1`, `1` versus `1.0`, and an empty field versus a space. Different CSV quoting can produce the same parsed value. For example, `Desk Lamp` and `"Desk Lamp"` compare as equal.

Moving a row or rearranging headers produces no change. Renaming a header produces one removed column and one added column. Only columns present in both exports contribute to cell-level changes for matched rows.

## CLI reference

| Argument | Purpose |
| --- | --- |
| `before` | Path to the older or reference CSV. |
| `after` | Path to the newer or candidate CSV. |
| `--key COLUMN` | Required. Name of a column with a stable unique value for each record. |
| `--delimiter CHARACTER` | Field separator for both files. The default is a comma. |
| `--json` | Write a structured JSON report to standard output. |
| `--check` | Return a nonzero exit status when rows, shared cell values, or columns differ. |
| `--help` | Show the command-line help. |

For semicolon-separated exports, pass the separator as a quoted argument.

```sh
python3 compare.py previous.csv current.csv --key sku --delimiter ";"
```

## JSON report

Use JSON when a script needs to read the results, or when you want to archive the full report for later review.

```sh
python3 compare.py examples/before.csv examples/after.csv --key sku --json
```

```json
{
  "key_column": "sku",
  "columns_added": [],
  "columns_removed": [],
  "rows_added": [
    {
      "sku": "OR-103",
      "name": "Pencil Case",
      "price": "8.00"
    }
  ],
  "rows_removed": [
    {
      "sku": "OR-102",
      "name": "Notebook",
      "price": "4.50"
    }
  ],
  "rows_changed": [
    {
      "key": "OR-101",
      "cells": {
        "price": {
          "before": "19.90",
          "after": "21.90"
        }
      }
    }
  ]
}
```

`rows_added` and `rows_removed` contain full records from their respective files. Each `rows_changed` entry identifies the matched record with `key` and lists the changed fields under `cells`. All CSV field values remain strings. Arrays are empty when that category has no differences.

Save the report to a file with shell redirection.

```sh
python3 compare.py before.csv after.csv --key id --json > diff-report.json
```

## Automation and exit codes

Use `--check` when a shell script or CI job should flag a difference. A report is still produced. Combine `--check` and `--json` when a job needs both a status code and a machine-readable artifact.

```sh
python3 compare.py reference.csv generated.csv --key id --json --check > diff-report.json
```

| Exit code | Meaning |
| --- | --- |
| `0` | Comparison succeeded. With `--check`, the snapshots have no reported differences. |
| `1` | Comparison succeeded and differences were found while `--check` was enabled. |
| `2` | A CLI argument or input file was invalid, or a file could not be read. |

Applications that consume standard output should handle status `2` before trying to parse JSON. Error messages go to standard error. The normal text report lists keys for added and removed rows, and JSON includes their full field values.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| `missing key column` | Check the exact header spelling and case in both files. Also check whether the export uses semicolons. |
| `duplicate key` | Confirm that the chosen identifier is unique. If duplicates are valid, prepare a new unique ID column in both exports first. |
| `empty key` | Fill in or remove records that lack identifiers before running the comparison. |
| `expected … fields` | Check for missing columns, unquoted separators inside fields, or an incorrect delimiter. |
| `expected distinct, non-empty column names` | Check that the first row is a valid header and that the export did not duplicate any column names. |
| An existing record appears as both added and removed | Compare the raw key values for capitalization, leading spaces, or leading zeroes. |
| Numeric values look unchanged but appear in the report | Check their text representation. If numeric equivalence matters, normalize both exports before comparison. |
| Python is not found | Confirm that Python is installed and that your terminal recognizes `python3` or `py -3`. |

## Data handling and limits

Input files stay on the local machine. Reports can still contain source values, so check them before posting terminal output, sharing JSON, or saving a CI artifact. The README’s badges load from Shields.io when displayed by a Markdown viewer with network access. The comparison command has no network dependency.

Both tables are read into memory. Large-file performance and memory usage have not been benchmarked. The tool supports one key column, one delimiter shared by both files, and exact text comparison. For compound identifiers, prepare a stable combined key outside the tool.

## Project layout

| Path | Contents |
| --- | --- |
| [compare.py](compare.py) | CSV validation, key-based comparison, and the public CLI entry point. |
| [test_compare.py](test_compare.py) | Automated tests for parsing, reporting, and exit codes. |
| [examples/before.csv](examples/before.csv) | Older sample catalog. |
| [examples/after.csv](examples/after.csv) | Newer sample catalog. |
| [LICENSE](LICENSE) | MIT license terms. |

## Tests

Run the suite from the project root.

```sh
python3 -m unittest -v
```

The five tests cover row additions and removals, cell edits, header changes, row and header reordering, UTF-8 BOMs, quoted multiline fields, invalid inputs, and CLI exit statuses. The suite and bundled example were run on Linux. Windows, macOS, and large-file performance have not been verified.

## Contributing

For a comparison issue, prepare two small example CSVs with fictional data. Include the command, Python version, expected report, and actual report so the behavior can be reproduced. When changing the parser or comparison rules, add a focused case to `test_compare.py`.

## License

Released under the [MIT License](LICENSE).

---

<div align="center">

**🪐 Orbit Studios · CHEVO**

[CHEVO on GitHub](https://github.com/chevotr) · [Orbit Studios](https://github.com/chevotr/orbit-studios-website)

</div>
