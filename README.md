# Fake Data Museum

A generator for realistic but fictional personal records (receipts first, then library cards, train tickets and boarding passes). Records are seeded, so the same seed always gives the same output, which makes bugs reproducible. Output is JSON for developers and an HTML gallery to browse.

## Goals
- Realistic records that never use real people's data.
- Internally consistent: a receipt's total always equals its line items plus tax.
- Reproducible: `--seed` gives identical output every run.

## Milestone 1 (current)
- Grocery receipt template.
- Money in integer paise, so no float rounding errors.
- Totals verified by tests.
- `receipts.json` and `gallery.html` written to an output folder.

## Layout
```
museum/
  receipt.py   generates one receipt from a seeded random generator
  render.py    turns receipts into HTML cards and a gallery page
  cli.py       command-line entry point
tests/
  test_receipt.py
```

## Run
```
python3 -m museum.cli --count 10 --seed 42 --out out
python3 -m unittest discover -s tests
```

## Next milestones
2. Library card and train ticket templates, sharing one template format.
3. Regenerate a single record by ID.
4. Filter the gallery by record type.
