r"""The dressing of the side wings of native_wings.py: the marble beside a window lies one level below it, in
its shade. Everything is made of the game's own pieces, read from DATA.SLF.

Between window and wall runs a dark gap of four columns on both sides, as between the panels in the upper
part of the character's page. It parts the window from the wall also where the window has no lit edge of its
own (the 640 windows). The light of the game's windows comes from the upper left, so on the right the
window also throws a soft shadow on the wall. A 5:5:5 picture has only three steps from the wall's colour
down to black; inside the shadow the colours between two steps go up or down by chance (a fixed seed), else
the shadow would end in stripes.

The slab has the triple moulding of the conversation panel as its frame, NPC INTERACTION\NPC_BOTTOMPANEL
frame 7, at its own size and with its own corners: along the monitor's edge and along the top and the bottom,
where it runs on under the window. So the two wings look like one framed slab on which the window lies. The
files that the game cuts for other canvases (1708) have no frame: the cut would take its sides away.

The reliefs, only in the ultrawide wings (--wide), in the middle of the wall between window and frame:
the winged dragon in its frame, REVIEW\REVIEWSKILLSPAGE frame 0 (330x165):

  bar 360 px and wider (32:9)   the picture at its own size
  bar 200 px and wider (21:9 beside a 640 window)
                                the same picture 204 px wide: the game has no smaller dragon in this style,
                                and 330 px do not fit into that wing
  narrower bars                 no relief

On the left wing the relief inside the frame is mirrored, so both dragons face the window; the frame's
outer edge is not, its light stays at the upper left. It sits in the wall like the windows do: a dark
groove around it and a soft shadow to the lower right."""

import math
import random

SKILLS = r'REVIEW\REVIEWSKILLSPAGE.STI'
PANEL = r'NPC INTERACTION\NPC_BOTTOMPANEL.STI'
FILES = (SKILLS, PANEL)

FRAME_EDGE = 8                                  # the raised outer edge of the dragon's frame
SMALL_WIDTH = 204                               # the dragon of the 252 px wing
MOULDING = 7                                    # the panel's frame with the moulding, 141x92
MOULDING_SIDE = (12, 13)                        # its columns at the left and at the right edge
MOULDING_ROWS = 12                              # its rows at the top and at the bottom
CORNER = 14                                     # rows of the sides that belong to a corner
SHADE = 0.74                                    # the wall below the window
GAP = (0.35, 0.40, 0.55, 0.80)                  # brightness of the wall's columns beside the window
WINDOW_SHADOW = (48, 0.62)                      # on the right wing: how far, and how dark at the window
STEP = 8                                        # one step of a 5-bit colour
GROOVE = {1: 0.09, 2: 0.43, 3: 0.74, 4: 0.92}   # brightness of the wall by the distance to the piece


def scaled(p, k):
    return tuple(v * k for v in p)


def smooth(t):
    return t * t * (3 - 2 * t)


def repeated(rows, length, joint):
    """rows repeated to a length; over the first joint rows of a repeat the end of the one above fades out"""
    step = len(rows) - joint
    out = []
    for y in range(length):
        i = y % step
        row = rows[i]
        if y >= step and i < joint:
            k = (i + 1.0) / (joint + 1)
            row = [tuple(a * k + b * (1 - k) for a, b in zip(p, q)) for p, q in zip(row, rows[step + i])]
        out.append(row)
    return out


def set_frame(wall, frames, side):
    """the moulding round the slab: top, bottom and the monitor's side of the wall"""
    w, h, px = frames[PANEL][MOULDING]
    height, bar, wide, rows = len(wall), len(wall[0]), MOULDING_SIDE[side], MOULDING_ROWS

    def across(strip):
        return [list(r) for r in zip(*repeated([list(c) for c in zip(*strip)][16:124], bar, 4))]

    wall[:rows] = across(px[:rows])
    wall[-rows:] = across(px[-rows:])
    edge = [list(row[-wide:] if side else row[:wide]) for row in px]
    edge = edge[:CORNER] + repeated(edge[CORNER:h - CORNER], height - 2 * CORNER, 4) + edge[-CORNER:]
    for row, piece in zip(wall, edge):
        row[bar - wide if side else 0:bar if side else wide] = piece


def dragon(frames, side):
    """the winged dragon, rows of colours; side 0 (left wing) mirrored inside the frame"""
    w, h, px = frames[SKILLS][0]
    if side:
        return px
    e = FRAME_EDGE
    return [row if y < e or y >= h - e else row[:e] + row[e:w - e][::-1] + row[w - e:]
            for y, row in enumerate(px)]


def lanczos(x):
    if abs(x) >= 3:
        return 0.0
    return 1.0 if x == 0 else 3 * math.sin(math.pi * x) * math.sin(math.pi * x / 3) / (math.pi * x) ** 2


def shrink_columns(rows, width):
    """every row resampled to a smaller width: Lanczos filter, three lobes of the target's pixels"""
    size = len(rows[0])
    step = size / float(width)
    taps = []
    for x in range(width):
        c = (x + 0.5) * step
        idx = range(max(0, int(c - 3 * step)), min(size, int(c + 3 * step) + 1))
        w = [lanczos((i + 0.5 - c) / step) for i in idx]
        taps.append([(i, v / sum(w)) for i, v in zip(idx, w)])
    return [[tuple(max(0.0, min(255.0, sum(row[i][ch] * v for i, v in t))) for ch in range(3)) for t in taps]
            for row in rows]


def shrink(px, width):
    """a picture at a smaller width, proportions kept"""
    height = int(round(len(px) * width / float(len(px[0]))))
    columns = shrink_columns(px, width)
    return [list(r) for r in zip(*shrink_columns(list(zip(*columns)), height))]


def relief_for(frames, bar, side):
    if bar >= 360:
        return dragon(frames, side)
    if bar >= 200:
        return shrink(dragon(frames, side), SMALL_WIDTH)
    return None


def set_relief(wall, frames, side, first, last):
    """the relief that fits, in the middle of the columns first..last-1 of the wall"""
    h = len(wall)
    px = relief_for(frames, len(wall[0]), side)
    if px is None:
        return
    rh, rw = len(px), len(px[0])
    x0, y0 = (first + last - rw) // 2, (h - rh) // 2
    for y in range(max(0, y0 - 5), min(h, y0 + rh + 12)):
        for x in range(max(first, x0 - 5), min(last, x0 + rw + 12)):
            dx, dy = max(x0 - x, x - (x0 + rw - 1), 0), max(y0 - y, y - (y0 + rh - 1), 0)
            if dx == 0 and dy == 0:
                wall[y][x] = px[y - y0][x - x0]
                continue
            sx = 1 - max(x0 + 4 - x, x - (x0 + rw + 1), 0) / 9.0
            sy = 1 - max(y0 + 4 - y, y - (y0 + rh + 1), 0) / 9.0
            wall[y][x] = scaled(wall[y][x], GROOVE.get(max(dx, dy), 1.0) * (1 - 0.35 * max(0.0, sx) * max(0.0, sy)))


def set_shadow(wall):
    """the window's shadow on the right wing"""
    reach, dark = WINDOW_SHADOW
    chance = random.Random(21)
    for row in wall:
        for x in range(min(reach, len(row))):
            t = (x + 0.5) / reach
            k = dark + (1 - dark) * smooth(t)
            shift = (chance.random() - 0.5) * STEP * (1 - t)
            row[x] = tuple(v * k + shift for v in row[x])


def dress(wall, frames, side, outer, relief):
    """wall: rows of (r, g, b) of one wing, changed in place. outer: the wing ends at the monitor's edge;
    relief: with the dragon that fits"""
    bar = len(wall[0])
    if outer:
        set_frame(wall, frames, side)
    if relief:
        e, gap = MOULDING_SIDE[side] if outer else 0, len(GAP)
        set_relief(wall, frames, side, gap if side else e, bar - e if side else bar - gap)
    for x in range(bar):
        d = x if side else bar - 1 - x
        k = SHADE * (GAP[d] if d < len(GAP) else 1.0)
        for row in wall:
            row[x] = scaled(row[x], k)
    if side:
        set_shadow(wall)
