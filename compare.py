"""Compare two CSV snapshots by a unique key column."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import sys


def read_table(path: Path, key: str, delimiter: str) -> tuple[list[str], dict[str, dict[str, str]]]:
    with path.open(encoding='utf-8-sig', newline='') as handle:
        reader = csv.reader(handle, delimiter=delimiter, strict=True)
        columns = next(reader, [])
        if not columns or any(not name.strip() for name in columns) or len(set(columns)) != len(columns):
            raise ValueError(f'{path}: expected distinct, non-empty column names')
        if key not in columns:
            raise ValueError(f'{path}: missing key column {key!r}')

        rows = {}
        for values in reader:
            if not values:
                continue
            if len(values) != len(columns):
                raise ValueError(f'{path}:{reader.line_num}: expected {len(columns)} fields, found {len(values)}')
            row = dict(zip(columns, values))
            identifier = row[key]
            if not identifier.strip():
                raise ValueError(f'{path}:{reader.line_num}: empty key')
            if identifier in rows:
                raise ValueError(f'{path}:{reader.line_num}: duplicate key {identifier!r}')
            rows[identifier] = row
        return columns, rows


def compare(before: Path, after: Path, key: str, delimiter: str) -> dict:
    old_columns, old = read_table(before, key, delimiter)
    new_columns, new = read_table(after, key, delimiter)
    common_columns = [column for column in new_columns if column != key and column in old_columns]
    changed = []
    for identifier, row in new.items():
        if identifier not in old:
            continue
        changes = {
            column: {'before': old[identifier][column], 'after': row[column]}
            for column in common_columns if old[identifier][column] != row[column]
        }
        if changes:
            changed.append({'key': identifier, 'cells': changes})

    return {
        'key_column': key,
        'columns_added': [column for column in new_columns if column not in old_columns],
        'columns_removed': [column for column in old_columns if column not in new_columns],
        'rows_added': [row for identifier, row in new.items() if identifier not in old],
        'rows_removed': [row for identifier, row in old.items() if identifier not in new],
        'rows_changed': changed,
    }


def print_text(report: dict):
    for name in ('columns_added', 'columns_removed'):
        if report[name]:
            print(f'{name.replace("_", " ").capitalize()}: {", ".join(map(repr, report[name]))}')
    key = report['key_column']
    for row in report['rows_added']:
        print(f'+ {row[key]!r}')
    for row in report['rows_removed']:
        print(f'- {row[key]!r}')
    for change in report['rows_changed']:
        print(f'~ {change["key"]!r}')
        for column, values in change['cells'].items():
            print(f'  {column!r}: {values["before"]!r} → {values["after"]!r}')
    print('Rows: {0} added, {1} removed, {2} changed'.format(
        len(report['rows_added']), len(report['rows_removed']), len(report['rows_changed'])
    ))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before', type=Path)
    parser.add_argument('after', type=Path)
    parser.add_argument('--key', required=True, help='Column containing one unique value per row')
    parser.add_argument('--delimiter', default=',', help='CSV field separator (default: comma)')
    parser.add_argument('--json', action='store_true', help='Print a structured JSON report')
    parser.add_argument('--check', action='store_true', help='Return status 1 if rows or columns differ')
    args = parser.parse_args(argv)
    if len(args.delimiter) != 1 or args.delimiter in {'\n', '\r', '"'}:
        parser.error('--delimiter must be one character other than a newline or double quote')
    try:
        report = compare(args.before, args.after, args.key, args.delimiter)
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        print(f'Error: {error}', file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=True))
    else:
        print_text(report)
    return int(args.check and any(value for name, value in report.items() if name != 'key_column'))


if __name__ == '__main__':
    raise SystemExit(main())
