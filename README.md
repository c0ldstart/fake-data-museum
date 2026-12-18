<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.png">
    <img src="assets/logo-dark.png" width="300" alt="The Fake Data Museum logo">
  </picture>
</p>


# The Fake Data Museum
 
A museum of invented everyday paper. The tool generates realistic but fictional records (grocery receipts, library membership cards and train tickets), catalogues each one with an accession number, and displays them in a vintage-style museum. Every name, number, store, library, station and train is made up, so nothing here belongs to a real person.
 
It's useful for:
 
- **Testing apps and parsers** with realistic data that contains no personal information.
- **Designing screens** with messy, varied content instead of "John Doe" placeholders.
- **Reproducing a case**: every record can be rebuilt exactly from its accession number.
 
## Quick start
 
Requires Python 3. There are no third-party dependencies.
 
```
python3 -m museum generate --count 10 --seed 42 --out out
```
 
Open `out/index.html` in a browser. It's the front hall: a welcome page with the galleries built in. Click the **Enter the Galleries** button to see the rooms, or open `out/gallery.html` to go straight to them.
 
## Record kinds
 
| Kind           | Room                     | What it holds                                              |
|----------------|--------------------------|------------------------------------------------------------|
| `receipt`      | Gallery I, Everyday Paper | A grocery receipt with line items, 5% tax and a total      |
| `library_card` | Gallery II, Membership   | A library card with issue date, expiry and a loan limit    |
| `train_ticket` | Gallery III, Transit     | A train ticket with route, times, class, seat and fare     |
 
Money is stored as whole paise (1 rupee = 100 paise), so there are no rounding errors. Each kind has a consistency check. Receipt totals must add up, ticket arrival times must match the duration, and cards must expire after they were issued. Generation refuses to write output if any record fails its check.
 
## Accession numbers
 
Every record has an ID of the form `<kind>-<seed>-<index>`, for example `receipt-42-3`. Each record is generated from its own seeded random generator, so the same ID always gives the same record, and any single record can be rebuilt without generating the others.
 
Rebuild one record from its ID:
 
```
python3 -m museum show train_ticket-42-3
python3 -m museum show train_ticket-42-3 --html ticket.html
```
 
The first command prints the record as JSON. The second also writes it as a standalone HTML page.
 
## Command reference
 
### `generate`
 
Creates records, then writes `records.json`, `index.html` (the front hall) and `gallery.html` (the galleries on their own) to the output folder.
 
| Option    | Default                              | Meaning                                  |
|-----------|--------------------------------------|------------------------------------------|
| `--kinds` | `receipt,library_card,train_ticket`  | Which kinds to generate, comma-separated |
| `--count` | `10`                                 | How many records of each kind            |
| `--seed`  | `0`                                  | Same seed, same output                   |
| `--out`   | `out`                                | Output folder                            |
 
Example, with only library cards and train tickets:
 
```
python3 -m museum generate --kinds library_card,train_ticket --count 5 --seed 7
```
 
### `show`
 
Rebuilds one record from its accession number. Prints it as JSON, and optionally writes an HTML page with `--html FILE`.
 
## The pages
 
- **Front hall (`index.html`)**: a cream-paper welcome page with the title, a short description of the collection, a card for each gallery with its object count, and visitor information. The **Enter the Galleries** button reveals the rooms on the same page, so this one file works on its own.
- **Gallery (`gallery.html`)**: the rooms on a dark backdrop. Each object sits on a spotlit display with a placard giving its room, title, a line of wall text and its accession number. The room buttons filter the hall, and the **Front hall** link goes back to the landing page.
- **Single record**: the same exhibit on its own, from `show --html`.
 
The pages need an internet connection to load their fonts. Without one, they fall back to a standard serif font.
 
## Project layout
 
```
museum/
  core.py          record kinds, accession numbers, generate / regenerate / problems
  receipt.py       receipt template and consistency check
  library_card.py  library card template and consistency check
  train_ticket.py  train ticket template and consistency check
  names.py         fictional name pools
  money.py         paise formatting
  render.py        front hall, gallery and single-record pages
  cli.py           command-line interface (generate and show)
  __main__.py      lets you run `python3 -m museum`
tests/
  test_museum.py   20 tests covering the templates, accession numbers, pages and CLI
```
 
## Running the tests
 
```
python3 -m unittest discover -s tests -v
```
 
The tests check that every generated record is consistent, that the same accession number always rebuilds the same record, that user text is escaped in every template, that the pages contain the expected controls, and that the command-line tool writes its files.
 
## Adding a new kind of record
 
1. Create `museum/<kind>.py` with a `generate(rng)` function that returns a dict, and a `check(record)` function that returns a list of problems.
2. Register the module in `TEMPLATES` and add a label to `LABELS` in `museum/core.py`. Add the kind to the accession number pattern in the same file.
3. Add a renderer in `museum/render.py` and a room name and description for the pages.
4. Add tests. At minimum, check that generated records are consistent and that a broken record is caught.
 
## Notes
 
- The seed controls the output, so changing `--seed` gives a different collection.
- Accession numbers are stable. Adding more records of a kind doesn't change the earlier ones.
- Everything is local. The tool writes plain files and makes no network calls, apart from the optional font loading in the pages.
 