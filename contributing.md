# Contributing

## Setting up

There are no dependencies to install. You need Python 3 and a copy of the project.

```
cd fake-data-museum
python3 -m unittest discover -s tests -v
```

All tests should pass before and after your change.

## Ground rules

- **Keep records consistent.** Every record kind must have a `check` function, and it must catch the problems it claims to catch. The generator must never produce a record that fails its own check.
- **Keep accession numbers stable.** Changing how a template draws random values changes every record of that kind, and existing accession numbers then rebuild different records. If you must change the drawing order, mention it in your commit message.
- **Keep the pages self-contained.** Each page must work from its own file. Don't add links to other local files.
- **Escape every value.** Anything from a record that goes into markup must pass through `html.escape`.
- **Keep the money integer.** Amounts are whole paise. Don't introduce floating point arithmetic for money.

## Adding a new record kind

Suppose you want to add boarding passes.

1. **Create the template.** Add `museum/boarding_pass.py` with two functions:
   - `generate(rng)` returns a dictionary with the record's fields. It must use only the `rng` it is given, so that the output depends on the accession number alone.
   - `check(record)` returns a list of problem strings. An empty list means the record is consistent.

2. **Register the kind.** In `museum/core.py`:
   - Import the new module.
   - Add it to `TEMPLATES`.
   - Add a label to `LABELS`.
   - Add the kind's name to the pattern in `_ID_RE`, so its accession numbers are accepted.

3. **Add its rendering.** In `museum/render.py`:
   - Write a function that returns the object's inner markup, escaping every value. Add it to `RENDERERS`.
   - Add a title function and a wall-text function, and extend `_title` and `_wall_text` so they handle the new kind.
   - Add a room name to `ROOM_NAMES`, a plain heading to `LABELS_PLAIN`, a description to `ROOM_DESCRIPTIONS`, and a Roman numeral to `ROMAN`.
   - Add a style for the object's card, if it needs one, in the `CSS` string.

4. **Add tests.** In `tests/test_museum.py`:
   - Check that many generated records are consistent. The existing `test_every_kind_generates_consistent_records` already does this if the kind is in `TEMPLATES`.
   - Check that the template's `check` catches a deliberately broken record.
   - Check that the new kind's text is escaped.

5. **Update the docs.** Add the new fields to [Record formats](records.md), and the room to [Pages](pages.md).

## Changing the look

The styles are in three strings in `museum/render.py`:

- `CSS` styles the masthead, rooms, hall, exhibits, placards and footer, and is shared by every page.
- `LANDING_CSS` adds the front hall's cream-paper style, and the gallery styles that are embedded in it.

Keep changes inside these strings. Check that the pages still render at phone width and that the reduced-motion rule still turns off the animations.

## Known issues

- `museum/render.py` defines `render_gallery` twice. The second definition is the one that runs, so the first is dead code. Remove the first when you next work in that file.

## Checking your change

Before you commit:

1. Run the tests.
2. Generate a small collection and open `index.html` and `gallery.html` in a browser.
3. Rebuild one record with `show` and confirm it matches the one in the gallery.

## Commit messages

Use a short summary line, then a paragraph explaining what changed and why. If the change was made with an assistant, keep the attribution lines the project already uses.
