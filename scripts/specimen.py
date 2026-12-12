#!/usr/bin/env python3
"""
Render the README images from the built fonts:
  docs/specimen.png  the family at a glance
  docs/open-a.png    Roboto Black's A next to the open A

Run after scripts/build.py (it needs fonts/ttf/ and the cached Roboto source):
  .venv/bin/python scripts/specimen.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features

ROOT = Path(__file__).resolve().parents[1]
TTF = ROOT / 'fonts' / 'ttf'
ROBOTO = ROOT / 'scripts' / '.cache' / 'Roboto[wdth,wght].ttf'
DOCS = ROOT / 'docs'

PAPER = '#f3f2ed'
INK = '#0b0d11'
MUTED = '#6b6a66'
WIDTH = 1760
MARGIN = 96
# Kerning (including the A-A pair) needs the Raqm layout engine.
LAYOUT = ImageFont.Layout.RAQM if features.check('raqm') else ImageFont.Layout.BASIC

WEIGHTS = [(400, 'Regular'), (500, 'Medium'), (600, 'SemiBold'), (700, 'Bold'), (800, 'ExtraBold'), (900, 'Black')]


def face(style: str, size: int) -> ImageFont.FreeTypeFont:
	return ImageFont.truetype(str(TTF / f'DoorDariusDisplay-{style}.ttf'), size, layout_engine=LAYOUT)


def text(draw: ImageDraw.ImageDraw, xy: tuple[float, float], value: str, font, fill: str = INK) -> float:
	"""Draw with the baseline at y; return the advance width."""
	draw.text(xy, value, font=font, fill=fill, anchor='ls')
	return draw.textlength(value, font=font)


def specimen() -> None:
	image = Image.new('RGB', (WIDTH, 1300), PAPER)
	draw = ImageDraw.Draw(image)
	y = MARGIN + 28
	text(draw, (MARGIN, y), 'DoorDarius Display', face('Medium', 30))
	label = 'Roboto with an open A  ·  weights 400–900  ·  SIL OFL 1.1'
	draw.text((WIDTH - MARGIN, y), label, font=face('Regular', 30), fill=MUTED, anchor='rs')

	size = 300
	while draw.textlength('AANVRAAG', font=face('Black', size)) > WIDTH - 2 * MARGIN:
		size -= 4
	y += 40 + round(size * 0.82)
	text(draw, (MARGIN, y), 'AANVRAAG', face('Black', size))

	y += 70 + 150
	step = (WIDTH - 2 * MARGIN) / len(WEIGHTS)
	for i, (weight, style) in enumerate(WEIGHTS):
		x = MARGIN + i * step
		text(draw, (x, y), 'Aa', face(style, 170))
		draw.text((x, y + 44), f'{weight} {style}', font=face('Regular', 24), fill=MUTED, anchor='ls')

	y += 44 + 130
	text(draw, (MARGIN, y), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', face('Bold', 76))
	y += 108
	text(draw, (MARGIN, y), 'abcdefghijklmnopqrstuvwxyz 0123456789', face('Regular', 76))
	y += 108
	text(draw, (MARGIN, y), 'ÀÁÂÃÄÅ ĀĂĄ ÇÉËÏÑÖÜ ß € & ?! (A–Z)', face('SemiBold', 76))

	image = image.crop((0, 0, WIDTH, y + MARGIN - 20))
	image.save(DOCS / 'specimen.png', optimize=True)
	print(f'wrote docs/specimen.png ({image.width}x{image.height}, layout {LAYOUT.name})')


def open_a() -> None:
	image = Image.new('RGB', (WIDTH, 760), PAPER)
	draw = ImageDraw.Draw(image)
	roboto = ImageFont.truetype(str(ROBOTO), 520, layout_engine=LAYOUT)
	roboto.set_variation_by_axes([900, 100])  # Roboto's axis order: wght, wdth
	ours = face('Black', 520)
	half = WIDTH / 2
	baseline = 600
	for center, font, caption in ((half / 2, roboto, 'Roboto Black'), (half + half / 2, ours, 'DoorDarius Display Black')):
		draw.text((center, baseline), 'A', font=font, fill=INK, anchor='ms')
		draw.text((center, baseline + 90), caption, font=face('Regular', 32), fill=MUTED, anchor='ms')
	image.save(DOCS / 'open-a.png', optimize=True)
	print('wrote docs/open-a.png')


if __name__ == '__main__':
	DOCS.mkdir(exist_ok=True)
	specimen()
	open_a()
