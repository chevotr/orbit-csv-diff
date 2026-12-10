<div align="center">

# 🪐 Orbit CSV Diff

**Orbit Studios · Built by CHEVO**

Compare CSV snapshots by a unique key and report row, column, and cell changes offline.

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Offline](https://img.shields.io/badge/Offline-5D36AA?style=for-the-badge)
[![MIT](https://img.shields.io/badge/License-MIT-2D794C?style=for-the-badge)](LICENSE)

</div>

---

## ✨ What it does

Use a unique column such as `sku` or `id` to match rows across two exports. The report lists added and removed rows and columns, plus before-and-after values for edited cells. Reordering rows or columns does not count as a change.

## 🚀 Quick start

Install Python 3.10 or later. Download the project and run this command from its directory. No third-party packages are required.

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

On Windows, use `py -3` in place of `python3` if that is how Python is installed.

## ⚙️ Options

| Option | Behavior |
| --- | --- |
| `--key sku` | Required. Column used to match records. |
| `--delimiter ";"` | Use a semicolon or another single-character separator in both files. The default is a comma. |
| `--json` | Write a structured report to standard output. |
| `--check` | Return exit status 1 if the input tables differ. |

Invalid files return exit status 2. Successful comparisons return 0 unless `--check` detects changes.

Both inputs need a UTF-8 header and a non-empty, unique key in every row. Values compare as text, so `1` and `1.0` are distinct. Files are read into memory. Reports include source values and should be handled with the same care as the CSVs.

## 🧪 Tests

```sh
python3 -m unittest -v
```

The suite covers row and column differences, reordered rows and headers, UTF-8 BOM, quoted multiline cells, malformed inputs, and CLI exit statuses. The suite was run on Linux. Windows, macOS, and large-file performance were not verified.

## 📜 License

[MIT](LICENSE) · [CHEVO on GitHub](https://github.com/chevotr)
