"""Locate spreadsheet formula-like CSV cells without revealing their contents."""
from __future__ import annotations
import argparse
import csv
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

FORMULA_PREFIXES = ('=', '+', '-', '@')

@dataclass
class Finding:
    record: int
    column: int
    code: str = 'formula_prefix'

@dataclass
class Report:
    path: str
    records: int
    findings: list[Finding]
    issue: str = ''

def audit_stream(stream, path: str = '<input>') -> Report:
    reader = csv.reader(stream, strict=True)
    findings: list[Finding] = []
    records = 0
    try:
        for records, row in enumerate(reader, 1):
            for column, value in enumerate(row, 1):
                candidate = value.lstrip()
                if candidate.startswith(FORMULA_PREFIXES):
                    findings.append(Finding(records, column))
    except csv.Error:
        return Report(path, records, findings, 'invalid_csv')
    return Report(path, records, findings)

def audit_file(path: Path) -> Report:
    with path.open('r', encoding='utf-8-sig', errors='strict', newline='') as stream:
        return audit_stream(stream, str(path))

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description='Locate formula-like CSV cells without printing values or modifying the file.')
    parser.add_argument('file', type=Path)
    args = parser.parse_args(argv)
    try:
        report = audit_file(args.file)
    except UnicodeError:
        print(json.dumps(asdict(Report(str(args.file), 0, [], 'invalid_utf8'))))
        return 2
    except OSError as exc:
        print(f'error: cannot read input ({exc.__class__.__name__})', file=sys.stderr)
        return 2
    print(json.dumps(asdict(report), ensure_ascii=False, indent=2))
    if report.issue:
        return 2
    return 1 if report.findings else 0

if __name__ == '__main__':
    raise SystemExit(main())
