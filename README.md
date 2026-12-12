# DoorDarius Display

DoorDarius Display is Roboto with an open A: the A has no crossbar, like the A in the
DOOR DARIUS logo. Everything else is Roboto 3.015. The family runs from Regular (400)
to Black (900) and covers Latin and Latin Extended-A.

![DoorDarius Display specimen](docs/specimen.png)

## The open A

The DOOR DARIUS logo is set in Roboto Black with the crossbar taken out of the A. Roboto
draws its A as three overlapping shapes: two legs and the crossbar. This font removes
the crossbar in every weight, so the A stays open from Regular to Black. At Black it
matches the logo A.

![Roboto Black A next to the DoorDarius Display Black A](docs/open-a.png)

Two A's in a row get a little extra space, so their feet do not touch in words such as
AANVRAAG and STRAAT. The accented A's (Á À Â Ã Ä Å Ā Ă) and Ą are open as well.

## Install

Download the zip from the [latest release](https://github.com/DoorDarius/doordarius-display/releases/latest), or the separate
files from the `fonts` folder.

| Folder | Files | Use it for |
|---|---|---|
| `fonts/ttf` | Six static weights, Regular to Black | Word, Pages, Keynote, Affinity, most desktop apps |
| `fonts/variable` | One variable TTF, weight 400 to 900 | Figma, Adobe apps, Font Book |
| `fonts/variable` | One variable WOFF2 | Websites |

Install either the static files or the variable file. With both installed, apps show
the family twice.

- **macOS:** double-click the files and choose Install Font, or drag them into Font Book.
- **Windows:** select the files, right-click and choose Install for all users.
- **Linux:** copy the files to `~/.local/share/fonts` and run `fc-cache -f`.

## Use in documents and PDFs

Use the static files from `fonts/ttf` in Word, Pages and Keynote: desktop office apps
handle static fonts more reliably than variable ones.

The fonts allow embedding, so a PDF exported from any app carries the font and looks
the same on computers that do not have it installed. A Word file carries the font only
when "Embed fonts in the file" is on in Word's save options; without it, the reader's
computer replaces the font with another one.

## Use on a website

```css
@font-face {
	font-family: 'DoorDarius Display';
	src: url('/fonts/DoorDariusDisplay[wght].woff2') format('woff2');
	font-weight: 400 900;
	font-display: swap;
}

h1 {
	font-family: 'DoorDarius Display', 'Helvetica Neue', sans-serif;
	font-weight: 800;
	letter-spacing: -0.012em;
}
```

The WOFF2 is 40 KB and holds every weight. Roboto's letters are wide and round; at
display sizes a small negative letter-spacing (about −0.01em to −0.02em) reads well.

## Limits

- No italics.
- No weights below 400: at Thin and Light the open A thins into a bare chevron.
- Latin only. Greek Alpha and Cyrillic А are built from the Latin A and would turn open,
  so Greek and Cyrillic are left out.
- Æ, ª and the small-cap A keep Roboto's crossbar.
- No hinting. The font is made for headings; at small text sizes on Windows it can look
  softer than the hinted Roboto.

## Build

The fonts are generated from Roboto by a script; the files in `fonts/` are never edited
by hand.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/build.py      # fonts/, OFL.txt and dist/*.zip
.venv/bin/python scripts/specimen.py   # docs/*.png
```

`scripts/build.py` downloads the variable Roboto from
[google/fonts](https://github.com/google/fonts/tree/6183fc0d26361f6ddfd6f6b7a736e1467c6d8a43/ofl/roboto)
at a pinned commit and checks its SHA-256. It then removes the crossbar, limits the
weights to 400–900, adds the A-A kerning, renames the family, subsets to Latin and
writes the files. It checks the A at weight 900 against the logo outline and stops when
they differ. [FONTLOG.md](FONTLOG.md) lists every change from Roboto.

## License

DoorDarius Display is licensed under the [SIL Open Font License 1.1](OFL.txt), like
Roboto. You can use it for free in any project, commercial or not, and you can modify
and share it. When you share the font files, include `OFL.txt`. A modified version must
stay under the OFL.

Roboto is copyright 2011 The Roboto Project Authors. Roboto is a trademark of Google.
The open A and this build are by [DoorDarius](https://www.doordarius.nl).
