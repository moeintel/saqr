"""Combine unmodified browser screenshot regions for visual page inspection.

No page renderer or browser driver: all inputs were captured through the IAB.
Run with the bundled Python (Pillow) and the local screenshot directory.
"""
import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

folder = Path(sys.argv[1])
for key in ('strategy', 'atlas', 'investment', 'operating', 'research'):
    audit = json.loads((folder / f'{key}-browser.json').read_text())
    pages = []
    for number in sorted({c['page'] for c in audit['captures']}):
        captures = [c for c in audit['captures'] if c['page'] == number]
        first = captures[0]
        raw = Image.open(first['file']).convert('RGB')
        ratio = raw.width / first['viewport']['width']
        paper = first['paper']
        page = Image.new('RGB', (round(paper['width'] * ratio), round(paper['height'] * ratio)), '#fbf9f4')
        coverage = []
        for capture in captures:
            shot = Image.open(capture['file']).convert('RGB')
            r = capture['paper']
            top = max(0, r['top'], capture['toolbarBottom'])
            bottom = min(capture['viewport']['height'], r['bottom'])
            left = max(0, r['left'])
            right = min(capture['viewport']['width'], r['right'])
            box = tuple(round(v * ratio) for v in (left, top, right, bottom))
            patch = shot.crop(box)
            destination = (round((left - r['left']) * ratio), round((top - r['top']) * ratio))
            page.paste(patch, destination)
            coverage.append((destination[1], destination[1] + patch.height))
        coverage.sort()
        end = 0
        for start, stop in coverage:
            assert start <= end + 2, (key, number, 'Screenshot gap', coverage)
            end = max(end, stop)
        assert end >= page.height - 2, (key, number, 'Missing lower region')
        page.save(folder / f'{key}-sheet-{number}.png')
        pages.append(page)
    columns = 3
    cell_w, cell_h = 476, 710
    rows = math.ceil(len(pages) / columns)
    contact = Image.new('RGB', (columns * cell_w, rows * cell_h), '#f3f0e8')
    draw = ImageDraw.Draw(contact)
    for index, page in enumerate(pages):
        thumb = page.copy()
        thumb.thumbnail((cell_w - 20, cell_h - 35))
        x = (index % columns) * cell_w + 10
        y = (index // columns) * cell_h + 28
        contact.paste(thumb, (x, y))
        draw.text((x, y - 18), f'{key.upper()} / SHEET {index + 1}', fill='#173b57')
    contact.save(folder / f'{key}-contact.png')
print('33 complete page composites and five inspection sheets saved. No PDF generated.')
