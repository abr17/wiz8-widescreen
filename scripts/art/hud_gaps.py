r"""The stone between the edge parts of the main screen's HUD and its middle, which stops at the 16:9
width on a wider canvas (docs\wide-canvas.md, "HUD wider than 16:9"). Everything is the game's own
picture at its own size, read from DATA.SLF.

  beside the log     the niche of the lock mechanism, as wide as the gap (niche_quilt.py); in its shadow
                     the winged dragon of the skills page (REVIEW\REVIEWSKILLSPAGE frame 0), both dragons
                     looking at the log
  the bottom line    the slab the line's plates are cut from, whole: REVIEW\BOTTOMBUTTONBAR, 640 x 30
  the roof           the roof's stone without the turn bar's recess: the top strip of AUTOMAP\MAP_BORDER

The plates and the roof show that stone at the very same columns. Its cracks repeat every 128 columns,
the fine grain does not; where a source ends or is covered, the columns a period away stand in. So a
gap goes on where the part beside it ends, without a joint, and is cut off by the recess, where the
original has an edge too.

python -I hud_gaps.py [--slf DATA.SLF] [--out DIR]
-> HUDGAPS_1708.STI, the picture for the widest canvas (32:9), and HUDNICHE_1708.STI, the same with the
   niche empty: for gaps in which the dragon has no room. 16-bit 1708 x 480, every piece at its place on
   the canvas (MainGameLayout.cpp, kHudGaps), 0 = transparent; and a preview of each. For every other
   canvas the game cuts the gaps out of them (WideArt.cpp, LoadHudGaps). About 3 min."""
import argparse
import multiprocessing
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import artkit  # noqa: E402
from make_lock_niche import NICHE_W  # noqa: E402
from native_wings import ROOT, SLF_DEFAULT, read_sti8, slf_read  # noqa: E402
from niche_quilt import quilt  # noqa: E402

H = 480
MIDDLE = 856                                  # the middle's width, W8_WINDOW_MAX_W
W = 1708                                      # W8_CANVAS_MAX_W
GAP = (W - MIDDLE) // 2
SKILLS = r'REVIEW\REVIEWSKILLSPAGE.STI'        # frame 0: the dragon in its frame, 330 x 165
ROOF_STONE = r'AUTOMAP\MAP_BORDER.STI'         # its rows 2..15 are the roof's, without the recess
ROOF = r'MAIN INTERFACE\MAIN_ROOF.STI'
SLAB = r'REVIEW\BOTTOMBUTTONBAR.STI'           # its rows 2..27 are the bottom line's, without a plate
PLATES = r'MAIN INTERFACE\MAIN_BOTTOM_BAR.STI' # frame 4: the first plate, at column 30; frame 6: the caption's
LOCK = r'LOCKS AND TRAPS\LOCKPICK_BOTTOMPANEL.STI'  # frame 0: its left end is the niche

# band: first row, rows, distance of the gaps from the left and the right canvas edge, columns the right
# gap is wider than the left one (kHudGaps)
LOG, BOTTOM, TOP = (358, 92, 128, 128, 0), (450, 30, 343, 112, 1), (0, 18, 176, 176, 0)

PERIOD = 128                                  # columns after which the stone's cracks come again
PLATE_X = 30                                  # column of the first plate on the bottom line
LINE_GRAIN = 25                               # columns of the running mean that is taken out of a light line
DRAGON_ROWS, DRAGON_COLUMNS = (28, 120), (26, 298)  # what the niche shows of the picture (330 x 165)
DRAGON_LIGHT = 0.62
FADE_TOP, FADE_BOTTOM, FADE_SIDE = 5, 8, 30   # the dragon's picture passes into the niche


def shown(v):
    return (((v >> 11) & 31) * 255 // 31, ((v >> 6) & 31) * 255 // 31, (v & 31) * 255 // 31)


def period(x, first):
    """the column that shows the same stone as x, in first .. first + PERIOD - 1"""
    return first + (x - first) % PERIOD


def light_line(row, level, columns):
    """the light upper edge at an even level, with the fine grain it has in the original"""
    n, half = len(row), LINE_GRAIN // 2
    out = []
    for i in range(columns):
        x = half + 1 + (i % (n - 2 * half - 2))
        grain = [row[x][c] - sum(p[c] for p in row[x - half:x + half + 1]) / LINE_GRAIN for c in range(3)]
        out.append(tuple(max(0, min(255, int(round(v + g)))) for v, g in zip(level, grain)))
    return out


def mean(row):
    return [sum(p[c] for p in row) / len(row) for c in range(3)]


def bottom_stone(slab, plate, caption, columns, side):
    """the slab's own columns: at the left those after the arrows' plate, which ends at column 342, at the
    right those before the button plate (528), whose last one is the dark joint that closes the caption's
    plate. The slab's rim is two pixels, the line's one: rows 1, 28 and 29 come from the first plate"""
    xs = range(343, 343 + columns) if side == 0 else range(528 - columns, 528)
    rows = [None] + [[slab[y][x if x < 636 else period(x, 636 - PERIOD)] for x in xs] for y in range(1, 30)]
    for y in (1, 28, 29):
        # the plate's stone passes into itself PERIOD columns on: where the step is smallest
        row = plate[y]
        first = min(range(5, 34), key=lambda a: sum(abs(sum(row[a + d]) - sum(row[a + d + PERIOD]))
                                                    for d in (-1, 0, 1)))
        rows[y] = [row[period(x - PLATE_X, first)] for x in xs]
    # as light as the edge is where the caption's plate begins and ends
    rows[0] = light_line(slab[0][40:540], mean(caption[0][2:16] if side == 0 else caption[0][-16:-3]), columns)
    if side == 1:
        for y, row in enumerate(rows):
            row[-1] = caption[y][-1]
    return rows


def roof_stone(border, roof, columns, side):
    """the roof's own columns: at the left those after 175, at the right those before 464 (between them is
    the recess with its edges). The map's letter N stands on 216..261; from 466 on it is the roof itself"""
    xs = range(176, 176 + columns) if side == 0 else range(464 - columns, 464)

    def column(x):
        if x < 98:
            return column(x + PERIOD)          # the view buttons lie on it
        if x >= 636:
            return column(x - PERIOD)
        if x < 176 or x >= 466:
            return roof, x
        return border, x + PERIOD if 216 <= x < 262 else x

    rows = [[picture[y][x] for picture, x in map(column, xs)] for y in range(18)]
    for y in (1, 16, 17):                      # the rims
        rows[y] = [roof[y][period(x, 480)] for x in xs]
    at = roof[0][166:187] if side == 0 else roof[0][454:475]
    rows[0] = light_line(roof[0][100:620], mean(at), columns)
    return rows


def niche(lock, side):
    """the lock niche continued to the width of the gap; each side has its own drawing"""
    return quilt([row[:NICHE_W] for row in lock], GAP, random.Random(side), lock)


def fade(i, n, before, after):
    """0..1 over the first and the last pixels of n, smooth at both ends"""
    t = min(1.0, (i + 1) / before, (n - i) / after)
    return t * t * (3 - 2 * t)


def put_dragon(field, picture):
    """the dragon in the middle of the niche; where its picture is darker than the stone the stone
    stays, in the dragon's shadow"""
    h, w = len(picture), len(picture[0])
    x0 = (len(field[0]) - w) // 2
    for y in range(h):
        for x in range(w):
            k = fade(y, h, FADE_TOP, FADE_BOTTOM) * fade(x, w, FADE_SIDE, FADE_SIDE)
            drawn = [v * DRAGON_LIGHT * 31 / 255 for v in picture[y][x]]
            field[y][x0 + x] = tuple(s * (1 - k) + max(d, s * 0.6) * k
                                     for s, d in zip(field[y][x0 + x], drawn))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--slf', default=SLF_DEFAULT)
    ap.add_argument('--out', default=os.path.join(ROOT, 'build', 'tmp', 'hud-gaps'))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    files = slf_read(a.slf, (ROOF_STONE, ROOF, SLAB, PLATES, LOCK, SKILLS))

    def frame(name, index=0):
        return [[p or (0, 0, 0) for p in row] for row in read_sti8(files[name.lower()])[index][2]]

    border, roof, slab, lock, skills = (frame(name) for name in (ROOF_STONE, ROOF, SLAB, LOCK, SKILLS))
    plate, caption = frame(PLATES, 4), frame(PLATES, 6)
    (top, bottom), (a0, b0) = DRAGON_ROWS, DRAGON_COLUMNS
    to_left = [row[a0:b0] for row in skills[top:bottom]]      # as drawn: it looks to the left
    dragons = ([row[::-1] for row in to_left], to_left)
    with multiprocessing.Pool(2) as pool:
        niches = pool.starmap(niche, ((lock, 0), (lock, 1)))
    for name, with_dragon in (('HUDGAPS', True), ('HUDNICHE', False)):
        picture = [[0] * W for _ in range(H)]

        def put(band, side, rows):
            top, height, left, right, more = band
            columns = GAP + side * more
            x0 = left if side == 0 else W - right - columns
            for y in range(height):
                picture[top + y][x0:x0 + columns] = [artkit.encode(*p) for p in rows[y]]

        for side in (0, 1):
            field = [list(row) for row in niches[side]]
            if with_dragon:
                put_dragon(field, dragons[side])
            field = artkit.diffuse(field, NICHE_W, random.Random(W + side))
            put(LOG, side, [[tuple(8 * v for v in p) for p in row] for row in field])
            put(BOTTOM, side, bottom_stone(slab, plate, caption, GAP + side * BOTTOM[4], side))
            put(TOP, side, roof_stone(border, roof, GAP, side))
        artkit.write_sti16(os.path.join(a.out, '%s_%d.STI' % (name, W)), W, picture)
        artkit.write_png(os.path.join(a.out, 'preview_%s.png' % name.lower()), W, H,
                         [[shown(v) if v else (255, 0, 255) for v in row] for row in picture], False)
        print('%s_%d.STI: gaps of %d px' % (name, W, GAP))


if __name__ == '__main__':
    main()
