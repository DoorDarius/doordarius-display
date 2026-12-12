# FONTLOG: DoorDarius Display

DoorDarius Display is a modified version of Roboto 3.015 (SIL Open Font License 1.1, see
`OFL.txt`). It carries the open A of the DOOR DARIUS logo: Roboto's A without the
crossbar, open at the baseline.

## Files

| File | Use |
|---|---|
| `fonts/ttf/DoorDariusDisplay-*.ttf` | Six static weights for desktop apps (Word, Keynote, Affinity, Canva uploads) |
| `fonts/variable/DoorDariusDisplay[wght].ttf` | One variable file, weight 400 to 900, for Figma, Adobe apps and Font Book |
| `fonts/variable/DoorDariusDisplay[wght].woff2` | The variable font for websites |
| `OFL.txt` | License; ships with every copy of the font |

All files cover Latin and Latin Extended-A. The width is fixed at 100. Hinting is
removed.

## Changes from Roboto

- **A and Ą:** the crossbar contour is removed in every master, so the open A works at
  every weight. Á À Â Ã Ä Å Ā Ă are built from A and follow it. At weight 900 the A
  matches the logo A.
- **Kerning:** +120 units (of 2048) between two A's, so the feet of a double A do not
  touch in Dutch words such as AANVRAAG and STRAAT.
- **Weight range:** 400 to 900; below 400 the open A thins into a bare chevron.
- **Character set:** Latin only. Greek Alpha and Cyrillic А are built from A and would turn
  open too, so they are left out.
- **Names:** family "DoorDarius Display"; Google's trademark notice and the license
  fields are kept.

Æ, ª and the small-cap A keep their crossbar.

## Build

`scripts/build.py` downloads Roboto from google/fonts at a pinned commit, checks its
SHA-256, writes every font file and checks the A at weight 900 against the logo outline.
`scripts/specimen.py` renders the images in `docs/`.

## Version history

- 1.000 (2026-12-12): first version.
