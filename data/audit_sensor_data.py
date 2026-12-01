#!/usr/bin/env python3
"""Summarize a desalination sensor CSV without altering the source data."""
import argparse
import csv
import math
import statistics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv_path')
    args = parser.parse_args()
    with open(args.csv_path, newline='', encoding='utf-8-sig') as source:
        reader = csv.DictReader(source)
        rows = list(reader)
        columns = reader.fieldnames or []
    if not rows:
        raise SystemExit('CSV has no data rows.')
    print(f'Records: {len(rows):,}')
    print('Column | missing/invalid | min | median | max | distinct')
    for column in columns:
        values = []
        for row in rows:
            try:
                value = float(row[column])
                if math.isfinite(value):
                    values.append(value)
            except (TypeError, ValueError):
                pass
        if values:
            print(f'{column} | {len(rows)-len(values):,} | {min(values):.4g} | '
                  f'{statistics.median(values):.4g} | {max(values):.4g} | {len(set(values)):,}')
        else:
            print(f'{column} | {len(rows):,} | n/a | n/a | n/a | 0')
    fields = ('Feed_Flow_m3h', 'Recovery_Pct', 'Water_Production_m3h')
    if all(field in columns for field in fields):
        errors = []
        for row in rows:
            try:
                feed, recovery, product = (float(row[field]) for field in fields)
                if all(math.isfinite(v) for v in (feed, recovery, product)):
                    errors.append(abs(product - feed * recovery / 100))
            except (TypeError, ValueError):
                pass
        if errors:
            print(f'Production balance: {sum(e > 0.01 for e in errors):,} of '
                  f'{len(errors):,} complete records differ by more than 0.01 m3/h; '
                  f'maximum difference {max(errors):.3f} m3/h.')


if __name__ == '__main__':
    main()
