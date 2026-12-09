# OVERTIME — season one

A five-episode photoreal webtoon. A welder, a scientist and a gym trainer from a mill town get dragged into an alien invasion, a royal invitation, and one very tall tower in Manhattan.

Open `index.html` for the episode list. Each episode is a vertical-scroll reader: scroll down, clips play as you reach them, and the "Sound off" button turns on the music.

| Episode | Title | Reader |
|---|---|---|
| 1 | Friday Night | `reader/` |
| 2 | Audience with the King | `ep2/reader/` |
| 3 | Hostile Takeover | `ep3/reader/` |
| 4 | Trial and Error | `ep4/reader/` |
| 5 | Round Two | `ep5/reader/` |

This is a draft cut. Names, town and dialogue are placeholders.

## What is in here
- `reader/`, `ep2/reader/` … `ep5/reader/` — the finished readers (HTML, 1200 px JPG panels, MP4 clips with sound, music).
- `videos/`, `ep*/videos/` — the clips as rendered, before sound.
- `sheets/` — character sheets.
- `panels/contact/`, `ep*/panels/contact/` — contact sheets of every panel.
- `SHOTLIST.md`, `EP2_SHOTLIST.md` … `EP5_SHOTLIST.md`, `SEASON.md` — shot plans and production logs.
- `tools/` — the Python scripts that build the readers, place the lettering and mix the sound.

## What is left out
- The full-size PNG panel masters (about 1.5 GB).
- The reference photos the characters were built from.
- The raw library sound effects. They are licensed for use inside the clips, not for sharing as files.

## How it was made
Pictures, clips and music were generated with Higgsfield. Sound effects come from a licensed library and are mixed into the clips. Story planning, lettering, sound mixing and the reader were done with Claude.
