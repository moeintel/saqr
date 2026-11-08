"""Build the workspace title font from the AIXORA wordmark outlines.

Run with: uv run --no-project --with fonttools==4.61.1 python web/scripts/build-strata-display.py
"""

import re
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path

WEB = Path(__file__).resolve().parents[1]
ART = WEB / 'src/ai-project/assets/aixora'

# Keep the five logo glyphs exact. Their positions within the wordmark are
# discarded so the font can space them alongside any other letter.
cover = (ART / 'cover-preview.js').read_text().split('export const strataLetters = `', 1)[1].split('`', 1)[0]
letters = dict(zip('IXORA', re.findall(r'<path[^>]* d="([^"]+)"', cover), strict=True))

# Continue the logo's 52-unit cap height, ten-unit stems and 45-degree corners.
# C follows O's outer profile, and P uses the bowl and stem of R.
letters.update({
    'B': 'M0 0H29L39 10V19L33 25L41 33V42L31 52H0ZM10 10V21H25L29 17V14L25 10ZM10 31V42H27L31 38V35L27 31Z',
    'C': 'M10 0H35L45 10V14H35L31 10H14L10 14V38L14 42H31L35 38H45V42L35 52H10L0 42V10Z',
    'D': 'M0 0H31L43 12V40L31 52H0ZM10 10V42H27L33 36V16L27 10Z',
    'E': 'M0 0H41V10H10V21H36V31H10V42H41V52H0Z',
    'F': 'M0 0H40V10H11V22H35V32H11V52H0Z',
    'G': 'M10 0H35L45 10V16H35V14L31 10H14L10 14V38L14 42H31L35 38V31H23V21H45V42L35 52H10L0 42V10Z',
    'H': 'M0 0H10V20H33V0H43V52H33V30H10V52H0Z',
    'J': 'M28 0H38V42L28 52H10L0 42V34H10V38L14 42H24L28 38Z',
    'K': 'M0 0H10V21H15L31 0H44L24 26L45 52H32L15 31H10V52H0Z',
    'L': 'M0 0H11V42H37V52H0Z',
    'M': 'M0 0H11L26 24L41 0H52V52H42V17L29 38H23L10 17V52H0Z',
    'N': 'M0 0H10L34 35V0H44V52H34L10 17V52H0Z',
    'P': 'M0 0H29L39 10V26L32 33H10V52H0ZM10 10V24H25L29 20V14L25 10Z',
    'Q': 'M10 0H35L45 10V42L42 45L49 52H36L35 51L34 52H10L0 42V10ZM14 10L10 14V38L14 42H26L19 35H32L35 38V14L31 10Z',
    'S': 'M10 0H36L46 10V14H36L32 10H14L10 14V17L14 21H36L46 31V42L36 52H10L0 42V38H10L14 42H32L36 38V35L32 31H10L0 21V10Z',
    'T': 'M0 0H44V10H27V52H17V10H0Z',
    'U': 'M0 0H10V38L14 42H30L34 38V0H44V42L34 52H10L0 42Z',
    'V': 'M0 0H11L24 39L37 0H48L30 52H18Z',
    'W': 'M0 0H11L19 36L29 4H39L49 36L57 0H68L55 52H44L34 21L24 52H13Z',
    'Y': 'M0 0H12L23 20L34 0H46L28 31V52H18V31Z',
    'Z': 'M0 0H43V9L14 42H43V52H0V43L29 10H0Z',
})

letters.update({
    '0': 'M10 0H32L42 10V42L32 52H10L0 42V10ZM14 10L10 14V38L14 42H28L32 38V14L28 10Z',
    '1': 'M0 8L13 0H23V42H34V52H0V42H13V12L0 20Z',
    '2': 'M10 0H31L41 10V22L11 42H41V52H0V40L31 19V14L27 10H14L10 14V17H0V10Z',
    '3': 'M0 0H31L41 10V20L35 26L41 32V42L31 52H0V42H27L31 38V34L27 30H13V21H27L31 17V14L27 10H0Z',
    '4': 'M0 0H10V27H30V0H40V52H30V37H0Z',
    '5': 'M0 0H40V10H10V20H30L40 30V42L30 52H0V42H26L30 38V34L26 30H0Z',
    '6': 'M10 0H39V10H14L10 14V21H30L40 31V42L30 52H10L0 42V10ZM10 31V38L14 42H26L30 38V35L26 31Z',
    '7': 'M0 0H42V9L21 52H10L31 10H0Z',
    '8': 'M10 0H31L41 10V20L35 26L41 32V42L31 52H10L0 42V32L6 26L0 20V10ZM14 10L10 14V17L14 21H27L31 17V14L27 10ZM14 31L10 35V38L14 42H27L31 38V35L27 31Z',
    '9': 'M10 0H30L40 10V42L30 52H1V42H26L30 38V31H10L0 21V10ZM14 10L10 14V17L14 21H30V14L26 10Z',
})


def outline(path):
    bounds = BoundsPen(None)
    parse_path(path, bounds)
    left, _, right, bottom = bounds.bounds
    pen = TTGlyphPen(None)
    parse_path(path, TransformPen(pen, (14, 0, 0, -14, 28 - 14 * left, 14 * bottom)))
    return pen.glyph(), (round((right - left + 5) * 14), 28)


glyphs = {'.notdef': TTGlyphPen(None).glyph(), 'space': TTGlyphPen(None).glyph()}
metrics = {'.notdef': (500, 0), 'space': (275, 0)}
for letter, path in letters.items():
    name = 'uni%04X' % ord(letter)
    glyphs[name], metrics[name] = outline(path)

font = FontBuilder(1000, isTTF=True)
font.setupGlyphOrder(list(glyphs))
font.setupCharacterMap({32: 'space', **{ord(letter): 'uni%04X' % ord(letter) for letter in letters}})
font.setupGlyf(glyphs)
font.setupHorizontalMetrics(metrics)
font.setupHorizontalHeader(ascent=850, descent=-150)
font.setupNameTable({'familyName': 'Strata Display', 'styleName': 'Bold', 'psName': 'StrataDisplay-Bold', 'uniqueFontIdentifier': 'Saqr:StrataDisplay-Bold:2.0'})
font.setupOS2(sTypoAscender=850, sTypoDescender=-150, usWinAscent=850, usWinDescent=150, sCapHeight=728, usWeightClass=700, fsSelection=32)
font.setupPost()
font.font['head'].macStyle = 1
font.font['head'].fontRevision = 2.0
font.font['head'].created = font.font['head'].modified = 3877027200
font.font.recalcTimestamp = False
font.font.flavor = 'woff'
font.save(WEB / 'src/assets/fonts/StrataDisplay-Bold.woff')
