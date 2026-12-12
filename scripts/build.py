#!/usr/bin/env python3
"""
Build DoorDarius Display: Roboto 3.015 with the open A from the DOOR DARIUS logo.

The logo is set in Roboto Black with the crossbar removed from the A. Roboto
draws its A as three overlapping contours (left leg, right leg, crossbar), so
deleting the crossbar contour in every master gives exactly the logo A at
weight 900 and a matching open A at every other weight, with interpolation
intact.

Steps:
  1. Download the pinned variable Roboto from google/fonts and check its SHA-256.
  2. Drop the crossbar contour from A and Aogonek (the accented A's are
     composites of A and follow automatically).
  3. Pin the width axis to 100 and limit the weight axis to 400-900; below
     400 the open A thins into a bare chevron.
  4. Add a kerning pair between A's so the feet of a double A (AANVRAAG,
     STRAAT) do not touch.
  5. Rename the family (SIL OFL 1.1 allows a modified version; Google's
     trademark notice and the license fields stay).
  6. Drop hinting, subset to Latin + Latin Extended-A and write the variable
     TTF and WOFF2, six static TTFs and a release zip.

Run (from the repo root):
  python3 -m venv .venv
  .venv/bin/pip install -r requirements.txt
  .venv/bin/python scripts/build.py
"""

from __future__ import annotations

import io
import hashlib
import sys
import urllib.request
import zipfile
from pathlib import Path

from fontTools import subset
from fontTools.otlLib import builder as otl
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / 'scripts' / '.cache'
FONTS = ROOT / 'fonts'
DIST = ROOT / 'dist'

ROBOTO_COMMIT = '6183fc0d26361f6ddfd6f6b7a736e1467c6d8a43'  # google/fonts "Roboto 3.015 update"
ROBOTO_FILE = 'Roboto%5Bwdth,wght%5D.ttf'
ROBOTO_SHA256 = 'd7598e12c5dbef095ff8272cfc55da0250bd07fbdecbac8a530b9b277872a134'
ROBOTO_BASE = f'https://raw.githubusercontent.com/google/fonts/{ROBOTO_COMMIT}/ofl/roboto'

FAMILY = 'DoorDarius Display'
PS_FAMILY = 'DoorDariusDisplay'
VERSION = 1.0
WEIGHT_RANGE = (400, 900)
STATICS = [
	(400, 'Regular'),
	(500, 'Medium'),
	(600, 'SemiBold'),
	(700, 'Bold'),
	(800, 'ExtraBold'),
	(900, 'Black'),
]

# Extra advance between two A's, in font units (2048 per em). At Black the
# open A's feet touch at 0.
KERN_AA = 120
A_FAMILY = ['A', 'Agrave', 'Aacute', 'Acircumflex', 'Atilde', 'Adieresis', 'Aring']

# Google Fonts' "latin" range (covers Dutch, é ë ï, €) plus Latin Extended-A
# (Ā Ă Ą, IJ ij, Polish, Czech). Greek and Cyrillic are left out: their Alpha
# and А are built from A and would turn open as well.
UNICODES = (
	'U+0000-00FF,U+0100-017F,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,'
	'U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'
)

# The open A at wght 900, in font units: two overlapping legs. Their inner
# edges cross at (697, 1050), the notch apex of the logo A.
EXPECTED_A_900 = {
	(-4, 0), (373, 0), (531, 1456), (620, 1456), (666, 1150),
	(728, 1150), (770, 1456), (862, 1456), (1022, 0), (1400, 0),
}


def fetch(name: str, sha256: str | None = None) -> Path:
	CACHE.mkdir(parents=True, exist_ok=True)
	path = CACHE / name.replace('%5B', '[').replace('%5D', ']')
	if not path.exists():
		print(f'download {name}')
		with urllib.request.urlopen(f'{ROBOTO_BASE}/{name}') as response:
			path.write_bytes(response.read())
	if sha256:
		digest = hashlib.sha256(path.read_bytes()).hexdigest()
		if digest != sha256:
			path.unlink()
			sys.exit(f'{name}: sha256 {digest} does not match the pinned {sha256}')
	return path


def copy(font: TTFont) -> TTFont:
	# deepcopy breaks the lazily loaded gvar data; a save/load round trip does not.
	buffer = io.BytesIO()
	font.save(buffer)
	buffer.seek(0)
	return TTFont(buffer)


def drop_crossbar(font: TTFont, glyph_name: str) -> None:
	"""Remove contour 2 (the crossbar) from a glyph and from all its gvar deltas."""
	glyf, gvar = font['glyf'], font['gvar']
	glyph = glyf[glyph_name]
	glyph.expand(glyf)
	coords = glyph.coordinates
	start = glyph.endPtsOfContours[1] + 1
	end = glyph.endPtsOfContours[2]
	bar = coords[start : end + 1]
	ys = [y for _, y in bar]
	# Guard: the crossbar is a flat horizontal band well above the baseline.
	if not (min(ys) > 200 and max(ys) - min(ys) < 400):
		sys.exit(f'{glyph_name}: contour 2 does not look like the crossbar (y {min(ys)}..{max(ys)})')
	n = len(coords)
	keep = [i for i in range(n) if not start <= i <= end]
	removed = end - start + 1
	glyph.coordinates = GlyphCoordinates([coords[i] for i in keep])
	glyph.flags = bytearray(glyph.flags[i] for i in keep)
	glyph.endPtsOfContours = [e if j < 2 else e - removed for j, e in enumerate(glyph.endPtsOfContours) if j != 2]
	glyph.numberOfContours = len(glyph.endPtsOfContours)
	glyph.program = ttProgram.Program()
	glyph.program.fromBytecode(b'')
	for variation in gvar.variations.get(glyph_name, []):
		deltas = variation.coordinates
		variation.coordinates = [deltas[i] for i in keep] + deltas[n:]  # keep the 4 phantom points
	glyph.recalcBounds(glyf)


def add_aa_kerning(font: TTFont) -> None:
	gpos = font['GPOS'].table
	value = otl.buildValue({'XAdvance': KERN_AA})
	pairs = {(a, b): (value, None) for a in A_FAMILY for b in A_FAMILY}
	subtables = otl.buildPairPosGlyphs(pairs, font.getReverseGlyphMap())
	lookup = otl.buildLookup(subtables)
	gpos.LookupList.Lookup.append(lookup)
	gpos.LookupList.LookupCount = len(gpos.LookupList.Lookup)
	index = gpos.LookupList.LookupCount - 1
	kern = [r for r in gpos.FeatureList.FeatureRecord if r.FeatureTag == 'kern']
	if not kern:
		sys.exit('no kern feature to extend')
	for record in kern:
		record.Feature.LookupListIndex.append(index)
		record.Feature.LookupCount = len(record.Feature.LookupListIndex)


def set_names(font: TTFont, names: dict[int, str]) -> None:
	table = font['name']
	for name_id, text in names.items():
		table.removeNames(nameID=name_id)
		table.setName(text, name_id, 3, 1, 0x409)
		table.setName(text, name_id, 1, 0, 0)


def rename(font: TTFont) -> None:
	set_names(
		font,
		{
			0: 'Copyright 2011 The Roboto Project Authors (https://github.com/googlefonts/roboto-classic). '
			'Modifications copyright 2026 DoorDarius (https://www.doordarius.nl).',
			1: FAMILY,
			2: 'Regular',
			3: f'{VERSION:.3f};NONE;{PS_FAMILY}-Regular',
			4: f'{FAMILY} Regular',
			5: f'Version {VERSION:.3f}; based on Roboto 3.015',
			6: f'{PS_FAMILY}-Regular',
			8: 'DoorDarius',
			9: 'Christian Robertson (Roboto); open A by DoorDarius',
			10: f'{FAMILY} is a modified version of Roboto with an open A (no crossbar), '
			'drawn after the DOOR DARIUS logo.',
			11: 'https://www.doordarius.nl',
			12: 'https://www.doordarius.nl',
			14: 'https://openfontlicense.org',
			25: PS_FAMILY,
		},
	)
	for record in font['name'].names:
		if record.nameID >= 256:
			text = record.toUnicode()
			if 'Roboto' in text:
				record.string = text.replace('Roboto-', f'{PS_FAMILY}-').replace('Roboto', FAMILY)
	leftovers = [r.nameID for r in font['name'].names if 'Roboto' in r.toUnicode() and r.nameID not in (0, 5, 7, 9, 10, 13)]
	if leftovers:
		sys.exit(f'name records still say Roboto: {sorted(set(leftovers))}')
	font['head'].fontRevision = VERSION
	font['OS/2'].achVendID = 'NONE'


def static_instance(variable: TTFont, weight: int, style: str) -> TTFont:
	"""One fixed weight, named the way desktop apps group a family (RIBBI + typographic names)."""
	font = instancer.instantiateVariableFont(copy(variable), {'wght': weight})
	if 'STAT' in font:
		del font['STAT']
	table = font['name']
	table.names = [r for r in table.names if r.nameID < 256 and r.nameID not in (16, 17, 25)]
	ribbi = style in ('Regular', 'Bold')
	postscript = f'{PS_FAMILY}-{style}'
	names = {
		1: FAMILY if ribbi else f'{FAMILY} {style}',
		2: style if ribbi else 'Regular',
		3: f'{VERSION:.3f};NONE;{postscript}',
		4: f'{FAMILY} {style}',
		6: postscript,
	}
	if not ribbi:
		names |= {16: FAMILY, 17: style}
	set_names(font, names)
	os2 = font['OS/2']
	os2.usWeightClass = weight
	selection = os2.fsSelection & ~0b1100001  # clear ITALIC, BOLD, REGULAR
	os2.fsSelection = selection | (1 << 5 if style == 'Bold' else 1 << 6)
	font['head'].macStyle = 1 if style == 'Bold' else 0
	return font


def write(font: TTFont, path: Path, flavor: str | None = None) -> None:
	options = subset.Options()
	options.hinting = False
	options.layout_features = ['*']
	options.name_IDs = ['*']
	options.name_languages = ['*']
	options.name_legacy = True
	options.notdef_outline = True
	options.glyph_names = False
	options.flavor = flavor
	subsetter = subset.Subsetter(options)
	subsetter.populate(unicodes=subset.parse_unicodes(UNICODES))
	out = copy(font)
	subsetter.subset(out)
	out.flavor = flavor
	path.parent.mkdir(parents=True, exist_ok=True)
	out.save(path)
	print(f'wrote {path.relative_to(ROOT)} ({path.stat().st_size / 1024:.1f} KB)')


def a_points(font: TTFont) -> tuple[int, set[tuple[int, int]]]:
	glyph = font['glyf']['A']
	points = {(round(x), round(y)) for x, y in glyph.getCoordinates(font['glyf'])[0]}
	return glyph.numberOfContours, points


def check(variable: Path, black: Path) -> None:
	at_900 = instancer.instantiateVariableFont(TTFont(variable), {'wght': 900})
	for label, font in (('variable at 900', at_900), ('static Black', TTFont(black))):
		contours, points = a_points(font)
		if contours != 2 or points != EXPECTED_A_900:
			sys.exit(f'{label}: open A does not match the logo A: {sorted(points)}')
	print('check: A at weight 900 matches the logo A (variable and static Black)')


def package(paths: list[Path]) -> None:
	DIST.mkdir(exist_ok=True)
	archive = DIST / f'{PS_FAMILY}-{VERSION:.3f}.zip'
	with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as zf:
		for path in paths:
			zf.write(path, f'{PS_FAMILY}-{VERSION:.3f}/{path.relative_to(ROOT)}')
	print(f'wrote {archive.relative_to(ROOT)} ({archive.stat().st_size / 1024:.1f} KB)')


def main() -> None:
	source = fetch(ROBOTO_FILE, ROBOTO_SHA256)
	ofl = fetch('OFL.txt')

	font = TTFont(source)
	font['gvar'].ensureDecompiled()  # gvar decodes lazily from the current point count
	for glyph_name in ('A', 'Aogonek'):
		drop_crossbar(font, glyph_name)

	font = instancer.instantiateVariableFont(font, {'wdth': 100, 'wght': WEIGHT_RANGE})
	add_aa_kerning(font)
	rename(font)

	variable = FONTS / 'variable' / f'{PS_FAMILY}[wght].ttf'
	write(font, variable)
	write(font, FONTS / 'variable' / f'{PS_FAMILY}[wght].woff2', 'woff2')
	statics = []
	for weight, style in STATICS:
		path = FONTS / 'ttf' / f'{PS_FAMILY}-{style}.ttf'
		write(static_instance(font, weight, style), path)
		statics.append(path)
	check(variable, FONTS / 'ttf' / f'{PS_FAMILY}-Black.ttf')

	header = 'Copyright 2026 DoorDarius (https://www.doordarius.nl), modifications.\n'
	(ROOT / 'OFL.txt').write_text(header + ofl.read_text())

	package([*statics, variable, variable.with_suffix('.woff2'), ROOT / 'OFL.txt', ROOT / 'FONTLOG.md', ROOT / 'README.md'])


if __name__ == '__main__':
	main()
