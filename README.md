# Fake Data Museum

A generator for realistic but fictional personal records: receipts, library cards and train tickets. Every name, number, station and train is made up. Records are seeded, so the same input always gives the same output. Output is JSON for developers and an HTML gallery you can filter by type.

## Goals
- Realistic records that never use real people's data.
- Internally consistent: totals add up, arrival times match durations, expiry dates come after issue dates.
- Reproducible: any single record can be rebuilt from its ID.

## Record kinds
| Kind           | What it is                                           |
|----------------|------------------------------------------------------|
| `receipt`      | Grocery receipt with line items, tax and total       |
| `library_card` | Library membership card with dates and loan limit    |
| `train_ticket` | Train ticket with route, times, class, seat and fare |

Money is stored as whole paise (1 rupee = 100 paise), so there are no rounding errors.

## Record IDs
An ID looks like `<kind>-<seed>-<index>`, for example `receipt-42-3`. Each record is generated from its own seeded random generator, so `show receipt-42-3` rebuilds exactly the record the gallery shows, without generating the others.

## Layout
```
museum/
  core.py          record kinds, IDs, generate / regenerate / problems
  receipt.py       receipt template and consistency check
  library_card.py  library card template and consistency check
  train_ticket.py  train ticket template and consistency check
  names.py         fictional name pools
  money.py         paise formatting
  render.py        HTML cards, filterable gallery, single-record page
  cli.py           command-line entry point
  __main__.py      lets you run `python3 -m museum`
tests/
  test_museum.py
```

## Run
Generate records and a gallery (the default makes 10 of each kind):
```
python3 -m museum generate --count 10 --seed 42 --out out
```
Generate only some kinds:
```
python3 -m museum generate --kinds library_card,train_ticket --count 5 --seed 7
```
Rebuild one record by ID, printing JSON and optionally writing an HTML page:
```
python3 -m museum show train_ticket-42-3 --html ticket.html
```
Run the tests:
```
python3 -m unittest discover -s tests -v
```

## Milestones
1. Grocery receipt template, consistency checks, HTML gallery. (done)
2. Library card and train ticket templates, sharing one structure. (done)
3. Regenerate a single record by ID. (done)
4. Filter the gallery by record type. (done)

## Possible next steps
- Boarding pass template.
- Export a gallery as a single PNG per record.
- A seed-free "random" mode for quick demos.
