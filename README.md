# memories-2026

A memory book: Pilar's surprise party and Mom's birthday. Unlisted (noindex).
Uses the [hugo-photography-memory-book-1](https://github.com/FabioSol/hugo-photography-memory-book-1) theme.

## Content

| What | Where |
|---|---|
| Event title, date, place, story, highlights | `content/<event>/_index.md` |
| Who is in each photo | `data/people/<event>.yaml`: `DSC_1659: [eli, pilar]` (first names, lowercase) |
| Photos + manifest | `scripts/prepare.py` from web exports (one folder per event, `<date>_<Event-name>`) |

Re-exporting an event after a cleanup: empty its export folder first (`photos export` only adds files), and remove
the event's old images from `static/photos/` (`prepare.py` keeps existing files).

## Run

```sh
python3 scripts/prepare.py ~/Pictures/Exports/memory-book-1
hugo server
```

After `prepare.py`, restart `hugo server`: it doesn't regenerate the per-photo pages when `data/photos.json` changes
(a full `hugo` build, like the GitHub one, always does).

Published at https://photography.fabiosol.com/memories-2026/ (GitHub Pages; the user site FabioSol.github.io holds photography.fabiosol.com).
`hugo server` uses the theme folders next to this one (`config/development/hugo.toml`); the GitHub build uses the
published theme modules.
