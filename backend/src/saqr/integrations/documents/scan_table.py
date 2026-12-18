"""Extra whole-page OCR for itemized commercial scans. Never replace primary text."""
import re
from pathlib import Path
from tempfile import TemporaryDirectory

from . import ocr
from .parser import UnsupportedDocument


def clear_rules(image):
    """Mask long horizontal and vertical lines on the OCR input only."""
    from PIL import ImageChops, ImageFilter
    mask = image.point(lambda v: 255 if v < 148 else 0)
    for dx, dy in ((1, 0),(0, 1)):
        runs = mask
        for step in (1, 2, 4, 8, 16, 32):
            runs = ImageChops.darker(runs, ImageChops.offset(runs, dx*step, dy*step))
        for step in (1, 2, 4, 8, 16, 32):
            runs = ImageChops.lighter(runs, ImageChops.offset(runs, -dx*step, -dy*step))
        image = ImageChops.lighter(image, runs.filter(ImageFilter.MaxFilter(3)))
    return image


def lines(words, dpi):
    """Group word centres within four PDF points, without completing clipped tokens."""
    bands = []
    for word in sorted(words, key=lambda w: w["y"] + w["h"] / 2):
        y = word["y"] + word["h"] / 2
        if not bands or y - bands[-1][0] > 4 * dpi / 72:
            bands.append((y, []))
        bands[-1][1].append(word)
    return [" ".join(w["text"] for w in sorted(group, key=lambda w: w["x"]))
            for _, group in bands]


def check_table(path, page, budget):
    """Two table layouts and a separate issuer reading within the upload deadline."""
    if not all(re.search(p, page["text"], re.I) for p in
               ("price", "sub ?total", "shipping|freight", "tax", r"\$[0-9]")):
        return
    import pypdfium2 as pdfium

    with pdfium.PdfDocument(str(path)) as doc, TemporaryDirectory(prefix="saqr-table-") as tmp:
        sheet = doc[0]
        width, height = sheet.get_size()
        readings = []
        for dpi, modes in ((250, (3, 11)), (300, (11,))):
            pixels = int(width*dpi/72+1) * int(height*dpi/72+1)
            if pixels > ocr.MAX_PAGE_PIXELS or budget["pixels"] + pixels > ocr.MAX_DOCUMENT_PIXELS:
                return
            budget["pixels"] += pixels
            bitmap = sheet.render(scale=dpi/72)
            try:
                image = bitmap.to_pil().convert("L")
            finally:
                bitmap.close()
            if len(modes) > 1:
                image = clear_rules(image)
            target = Path(tmp)/"page.png"
            image.save(target)
            for mode in modes:
                size, words = ocr._recognize(target, mode, budget)
                if size != image.size:
                    raise UnsupportedDocument("Table OCR dimensions differ from the complete page")
                readings.append(lines(words, dpi))
            image.close()
        sheet.close()
    page["reading"]["table_scan"] = {"version": 1, "layouts": readings[:2], "issuer_lines": readings[2]}
