# CSV Formula Audit

Streaming, read-only scanner for CSV cells whose first non-whitespace character is `=`, `+`, `-`, or `@`. Reports logical record and column numbers only. It never prints cell text or changes the file. Python 3.11+; standard library only.

## Usage

```powershell
python csv_formula_audit.py .\export.csv
python -m unittest discover -s tests -v
```

The prefix check is a heuristic for spreadsheet formula-like cells, not a determination that a cell will execute in every spreadsheet application. Negative numeric values such as `-42` are intentionally reported for review. Quoted fields and multiline CSV records use the standard CSV parser.

Exit codes: `0` no candidates, `1` candidates found, `2` input/CSV error.

## License

MIT. See [LICENSE](LICENSE).
