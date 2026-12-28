r"""The panels that get wider with the canvas, up to 16:9: the message log, the roof, the caption on the
bottom line, the panels of the sub-screens (talk, item choice, spells, trap), the pages of the options
and the saves with their rows, the journal's bar (docs\wide-canvas.md, "Pictures").

A panel grows as a nine-slice picture with tiled sides does (CSS border-image with "repeat"; Unity's
9-slicing, draw mode "Tiled"): its left end stays, its right end moves out, and the stone between them
goes on as wallpaper does, so a wider panel only shows more of it. The game's own panels are made that
way: their stone is a wallpaper, and the frame is laid over it.

  dark stone      MAIN INTERFACE\BASIC_FILL_TEXTURE.PCX, pixel for pixel; the options page has a taller
                  piece patched together from it, which goes on by itself. The wallpaper is laid of
                  equal pieces of 97 columns, once with 13 more between two of them: its columns
                  294..317 are the columns 207 to the left once more, so there it passes into itself.
  cracked stone   the save page's; its rows show the same stone at the same place. The cracks repeat
                  every 128 columns, the shades do not, so it repeats after 256.
  frame lines     a few rows of cracked stone with light and dark lines, most of them brighter towards
                  one end. The light keeps its level from the cut on, the grain repeats after 128
                  columns, and the original's right end takes over with the level it has there.

Where one piece takes over from another is a minimum error boundary cut (Efros and Freeman, "Image
Quilting for Texture Synthesis and Transfer", SIGGRAPH 2001); for the end of a frame line, which has
another place at every width, the error is the sum over the widths.

python -I stretch_panels.py [--slf DATA.SLF] [--out DIR]
-> S<object>_<frame>_<image>_856.sti, 16-bit 856 x 960, two layers: rows 0..479 the panel at its widest
   without its right end, rows 480..959 the right end at its place in the widest panel, 0 = transparent.
   For a canvas W wide the game moves the right end 856 - W columns to the left and lays it over the
   first layer (WideArt.cpp, LoadStrip). And a preview of each panel at the widths of PREVIEW."""
import argparse
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(__file__))
import artkit  # noqa: E402
from native_wings import ROOT, SLF_DEFAULT, read_sti8, slf_read  # noqa: E402

WINDOW, WIDEST, ROWS = 640, 856, 480
MORE = WIDEST - WINDOW                  # columns a panel gains at most
WALLPAPER = r'MAIN INTERFACE\BASIC_FILL_TEXTURE.PCX'
SAVE_PAGE = r'OPTIONS\SAVE_LOAD_BACK.STI'
OPTIONS_PAGE = r'OPTIONS\OPTIONS_BASE.STI'
CRACKS_PERIOD = 128
# the stones: rows, period, columns in which the stone passes into its own copy
DARK = (((0, 340),), 207, (294, 318))
OPTIONS_DARK = (((18, 462),), 207, (304, 328))
CRACKED = (((18, 384), (414, 422)), 256, (290, 350))
CUT_W = 24                              # the frame lines' right end takes over in so many columns
LEVEL = 8                               # a step of a colour channel in the game's 16-bit pictures
SHADE_W = 128                           # columns in which a row's shade is measured
PREVIEW = (690, 768, 854)


class Panel:
    """cut: the column up to which the frame lines are the original's; the 128 columns before it have no
    corners in them. stone: (first row, end, name of the stone, dy, dx): panel pixel (x, y) shows the
    stone's (x + dx, y + dy). right: (first row, end, column), what the right end has over the stone; where
    that is a recess's frame, the stone right of it goes along, so the two meet along that column. All
    other rows are frame lines."""

    def __init__(self, sti, image, cut, stone, right):
        self.sti, self.image, self.cut, self.stone, self.right = sti, image, cut, stone, right


ROW_CUT = 322       # behind the last crack that runs through a row's frame into its stone


def row_panel(image, *strip):
    return Panel(r'OPTIONS\SAVE_LOAD_GAMELISTS.STI', image, ROW_CUT,
                 stone=[(8, 48, 'cracked', 18, 10), (51, 65, *strip)],
                 right=[(8, 48, 345), (51, 65, 345)])


PANELS = {
    'S087_0_0': Panel(r'MAIN INTERFACE\MAIN_TEXTBOX_BACK.STI', 0, 249,
                      stone=[(4, 88, 'dark', -4, -38)], right=[(4, 88, 329)]),
    'S085_0_0': Panel(r'MAIN INTERFACE\MAIN_ROOF.STI', 0, 340,
                      stone=[(2, 15, 'dark', -2, -177)], right=[(2, 15, 463)]),
    'S07E_0_6': Panel(r'MAIN INTERFACE\MAIN_BOTTOM_BAR.STI', 6, 160,
                      stone=[(3, 26, 'dark', -3, -2)], right=[(3, 26, 182)]),
    # its recess holds the page strip's frame of light lines (rows 11, 31 and 32, columns 141 to 388)
    'S1B7_0_1': Panel(r'JOURNAL\JOURNAL_BASE.STI', 1, 345,
                      stone=[(8, 11, 'dark', -8, -103), (12, 31, 'dark', -8, -103),
                             (33, 36, 'dark', -8, -103)],
                      right=[(8, 36, 387)]),
    # a saved game's row, plain and lit up, with a dark strip for its note and without; an empty row
    'S0F9_0_0': row_panel(0, 'dark', -51, -92),
    'S0F9_0_1': row_panel(1, 'dark', -51, -92),
    'S0F9_0_2': row_panel(2, 'cracked', 18, 10),
    'S0F9_0_3': row_panel(3, 'cracked', 18, 10),
    'S0F9_0_4': Panel(r'OPTIONS\SAVE_LOAD_GAMELISTS.STI', 4, ROW_CUT,
                      stone=[(8, 65, 'cracked', 18, 10)], right=[(8, 65, 345)]),
    'S1A9_0_1': Panel(r'NPC INTERACTION\NPC_BOTTOMPANEL.STI', 1, 197,
                      stone=[(4, 88, 'dark', -4, -2)], right=[(4, 88, 310)]),
    'S097_0_1': Panel(r'MAIN INTERFACE\ITEM_BOTTOMPANEL.STI', 1, 197,
                      stone=[(3, 88, 'dark', -3, -1)], right=[(3, 88, 310)]),
    'S190_0_1': Panel(r'SPELL CASTING\MAGICBOTTOMNEW.STI', 1, 141,
                      stone=[(2, 88, 'dark', -1, 1)], right=[(2, 88, 171)]),
    'S1B1_0_1': Panel(r'LOCKS AND TRAPS\TRAPS_BOTTOMPANEL.STI', 1, 270,
                      stone=[(4, 88, 'dark', -4, -142)], right=[(4, 88, 272)]),
    'S0EE_0_1': Panel(OPTIONS_PAGE, 1, 199, stone=[(18, 462, 'options', 0, 0)], right=[(18, 462, 362)]),
    # with the recess of the page strip (rows 384 to 413) and the strip of the name (428 to 461)
    'S0F7_0_0': Panel(SAVE_PAGE, 0, 199,
                      stone=[(18, 384, 'cracked', 0, 0), (385, 388, 'dark', -385, -26),
                             (389, 408, 'dark', -385, -26), (410, 413, 'dark', -385, -26),
                             (414, 422, 'cracked', 0, 0), (428, 462, 'dark', -428, -10)],
                      # the piece right of the recess goes down to the frame: its cracks end there
                      right=[(18, 384, 362), (385, 413, 308), (384, 422, 349), (428, 462, 362)]),
    'S0F3_0_0': Panel(r'OPTIONS\OPTIONS_PAGINGBASE.STI', 0, 200,
                      stone=[(1, 4, 'dark', -1, 0), (5, 24, 'dark', -1, 0), (26, 29, 'dark', -1, 0)],
                      right=[(1, 29, 284)]),
}


def colour(p):
    """whole 8-bit channels"""
    return tuple(max(0, min(255, int(v + .5))) for v in p)


def error(p, q):
    return sum((a - b) ** 2 for a, b in zip(p, q))


def boundary_cut(errors):
    """errors[y][i]: how much two pictures differ in row y, column i of the part they share. The column
    at which the second one takes over, for each row (Efros and Freeman, section 2.1)."""
    cost = [list(errors[0])]
    for row in errors[1:]:
        above = cost[-1]
        cost.append([e + min(above[max(0, i - 1):i + 2]) for i, e in enumerate(row)])
    at = min(range(len(cost[-1])), key=cost[-1].__getitem__)
    line = [at]
    for above in reversed(cost[:-1]):
        at = min((i for i in (at, at - 1, at + 1) if 0 <= i < len(above)), key=above.__getitem__)
        line.append(at)
    return line[::-1]


class Stone:
    """A stone that goes on to the right for ever: from the cut on it is its own copy, `period` columns
    further."""

    def __init__(self, picture, rows, period, cut):
        self.picture, self.period, self.first = picture, period, cut[0]
        self.line = {}
        for top, bottom in rows:
            columns = boundary_cut([[error(picture[y][x], picture[y][x - period]) for x in range(*cut)]
                                    for y in range(top, bottom)])
            self.line.update((top + i, cut[0] + c) for i, c in enumerate(columns))

    def at(self, x, y):
        while x >= self.line[y]:
            x -= self.period
        return self.picture[y][x]


def slope(row, first, end):
    """how much brighter a frame line gets from one column to the next (least squares)"""
    mean_x = (first + end - 1) / 2
    square = sum((x - mean_x) ** 2 for x in range(first, end))
    return sum((x - mean_x) * sum(row[x]) / 3 for x in range(first, end)) / square


def layers(panel, picture, stones):
    """-> the panel at its widest without its right end, the right end (at its place in the original)"""
    width, wide = len(picture[0]), len(picture[0]) + MORE
    under = [list(row) + [None] * MORE for row in picture]
    over = [[None] * width for _ in picture]
    frame = set(range(len(picture)))
    for first, end, name, dy, dx in panel.stone:
        stone = stones[name]
        for y in range(first, end):
            frame.discard(y)
            # the panel's own pixels up to where the stone's copy may begin; the rows under a frame line
            # are a shade darker than the stone itself
            own = min([stone.first - dx] +
                      [column for top, bottom, column in panel.right if top <= y < bottom])
            shade = [statistics.median(picture[y][x][c] - stone.at(x + dx, y + dy)[c]
                                       for x in range(max(own - SHADE_W, -dx), own)) for c in range(3)]
            for x in range(own, wide):
                under[y][x] = [v + s for v, s in zip(stone.at(x + dx, y + dy), shade)]
    for y in frame:
        source = panel.cut - CRACKS_PERIOD
        rise = slope(picture[y], source, panel.cut)
        for x in range(panel.cut, wide):
            near = source + (x - source) % CRACKS_PERIOD
            # by whole levels of the 32 the game shows, in all channels alike: the colour stays
            more = LEVEL * round(rise * (panel.cut - near) / LEVEL)
            under[y][x] = [v + more for v in picture[y][near]]
    for first, end, column in panel.right:
        for y in range(first, end):
            over[y][column:] = picture[y][column:]
    last = min([panel.cut + CUT_W] + [column for _, _, column in panel.right])
    rows = sorted(frame)
    while rows:
        band = [y for i, y in enumerate(rows) if y == rows[0] + i]
        rows = rows[len(band):]
        cut = boundary_cut([[sum(error(under[y][x + more], picture[y][x]) for more in range(8, MORE + 1, 8))
                             for x in range(panel.cut, last + 1)] for y in band])
        for y, c in zip(band, cut):
            over[y][panel.cut + c:] = picture[y][panel.cut + c:]
    return under, over


def joined(under, over, width, more):
    """the panel as the game shows it `more` columns wider than the original (WideArt.cpp, LoadStrip)"""
    return [[over[y][x - more] if x >= more and over[y][x - more] is not None else under[y][x]
             for x in range(width + more)] for y in range(len(under))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--slf', default=SLF_DEFAULT)
    ap.add_argument('--out', default=os.path.join(ROOT, r'build\tmp\stretch-panels'))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    files = slf_read(a.slf, sorted({WALLPAPER, SAVE_PAGE} | {p.sti for p in PANELS.values()}))

    def picture_of(sti, image):
        _, _, rows, offset = read_sti8(files[sti.lower()])[image]
        assert offset == (0, 0) and all(None not in row for row in rows), sti
        return rows

    stones = {'dark': Stone(artkit.read_pcx8(files[WALLPAPER.lower()])[2], *DARK),
              'options': Stone(picture_of(OPTIONS_PAGE, 1), *OPTIONS_DARK),
              'cracked': Stone(picture_of(SAVE_PAGE, 0), *CRACKED)}
    for key, panel in PANELS.items():
        picture = picture_of(panel.sti, panel.image)
        width = len(picture[0])
        under, over = layers(panel, picture, stones)
        sheet = [[0] * WIDEST for _ in range(2 * ROWS)]
        for y, (left, right) in enumerate(zip(under, over)):
            sheet[y][:width + MORE] = [artkit.encode(*colour(p)) for p in left]
            sheet[ROWS + y][MORE:MORE + width] = [artkit.encode(*colour(p)) if p else 0 for p in right]
        artkit.write_sti16(os.path.join(a.out, '%s_%d.sti' % (key, WIDEST)), WIDEST, sheet)
        for canvas in PREVIEW:
            more = canvas - WINDOW
            shown = [[colour(p) for p in row] for row in joined(under, over, width, more)]
            artkit.write_png(os.path.join(a.out, 'preview_%s_%d.png' % (key.lower(), canvas)), width + more,
                             len(shown), shown, False)
        print('ok', key)


if __name__ == '__main__':
    main()
