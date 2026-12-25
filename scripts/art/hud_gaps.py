r"""The stone between the edge parts of the main screen's HUD and its middle, which stops at the 16:9
width on a wider canvas (docs\wide-canvas.md, "HUD wider than 16:9"). Everything is the game's own
picture at its own size; read from DATA.SLF and from the bare wall that native_wings.py --wide leaves in
its out folder (BAREWALL_1708.STI; the WIDEFRAME files carry a shade and lines, they are no source).

  beside the log     the niche of the lock mechanism, as wide as the gap (niche_quilt.py); on 32:9 in its
                     shadow the winged dragon of the skills page (REVIEW\REVIEWSKILLSPAGE frame 0), both
                     dragons looking at the log
  the bottom line    a plain stone panel with the thin light edge of the radar panel
  the roof           plain stone between the rims of the roof

python -I hud_gaps.py --marble <native_wings out>\wings\BAREWALL_1708.STI [--slf DATA.SLF] [--out DIR]
-> HUDGAPS_1144.STI (21:9), HUDGAPS_1704.STI (32:9), HUDGAPS_1708.STI (no dragon and no shadow at the
   niche's left end: the game cuts it for every other canvas wider than 16:9), 16-bit W x 480, every
   piece at its place on the canvas (MainGameLayout.cpp, kHudGaps), 0 = transparent; and
   preview_<W>.png. About 3 min: the stone of the two niches is drawn once, for the widest gap."""
import argparse
import multiprocessing
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import artkit  # noqa: E402
from make_lock_niche import NICHE_W, SHADOW_W  # noqa: E402
from native_wings import ROOT, SLF_DEFAULT, encode, read_sti8, shown, slf_read  # noqa: E402
from niche_quilt import quilt  # noqa: E402
from wing_reliefs import SKILLS  # noqa: E402

H = 480
MIDDLE = 856                                  # the middle's width, W8_WINDOW_MAX_W
WIDTHS = (1144, 1704, 1708)
RADAR = r'MAIN INTERFACE\MAIN_RADAR_BACK.STI'
ROOF = r'MAIN INTERFACE\MAIN_ROOF.STI'
LOCK = r'LOCKS AND TRAPS\LOCKPICK_BOTTOMPANEL.STI'  # frame 0: its left end is the niche

# band: first row, rows, distance of the gaps from the left and the right canvas edge (kHudGaps)
LOG, BOTTOM, TOP = (358, 92, 128, 128), (450, 30, 343, 112), (0, 18, 177, 177)

GREY = (1.03, 0.925, 1.055)                   # from the wings' marble to the neutral grey of the HUD
RIM = 4                                       # width of the radar panel's edge
MARBLE_X = (8, 520, 1190, 1700)               # columns of the marble picture without a window's edge
DRAGON_ROWS, DRAGON_COLUMNS = (28, 120), (26, 298)  # what the niche shows of the picture (330 x 165)
DRAGON_LIGHT = 0.62
FADE_TOP, FADE_BOTTOM, FADE_SIDE = 5, 8, 30   # the dragon's picture passes into the niche


def marble_columns(path):
    _, w, h, px = artkit.read_sti16(path)
    a, b, c, d = MARBLE_X
    return [[tuple(v * k for v, k in zip(p, GREY))
             for p in px[y * w + a:y * w + b] + px[y * w + c:y * w + d]]
            for y in range(h)]


def mirrored(n, length):
    """0..n-1, n-1..0, 0.. : an edge longer than its picture goes on without a joint"""
    return [i % n if i // n % 2 == 0 else n - 1 - i % n for i in range(length)]


def stone_panel(marble, edge, w, h, spot):
    """marble with the edge of the radar panel around it"""
    x0, y0 = (37 + spot * 211) % (len(marble[0]) - w), (23 + spot * 97) % (H - h)
    out = [marble[y0 + y][x0:x0 + w] for y in range(h)]
    eh, ew = len(edge), len(edge[0])
    xs, ys = mirrored(ew - 2 * RIM, w), mirrored(eh - 2 * RIM, h)
    for y in range(h):
        for x in range(w):
            if RIM <= x < w - RIM and RIM <= y < h - RIM:
                continue
            ex = x if x < RIM else x - w + ew if x >= w - RIM else RIM + xs[x]
            ey = y if y < RIM else y - h + eh if y >= h - RIM else RIM + ys[y]
            out[y][x] = edge[ey][ex]
    return out


def niche(lock, side):
    """the lock niche continued to the widest gap; each side has its own drawing"""
    width = SHADOW_W + (max(WIDTHS) - MIDDLE) // 2
    return quilt([row[:NICHE_W] for row in lock], width, random.Random(side), lock)


def fade(i, n, before, after):
    """0..1 over the first and the last pixels of n, smooth at both ends"""
    t = min(1.0, (i + 1) / before, (n - i) / after)
    return t * t * (3 - 2 * t)


def put_dragon(field, picture):
    """the dragon in the middle of the niche; where its picture is darker than the stone the stone
    stays, in the dragon's shadow. In the 32 levels of the game's 16-bit colours, the rounding error
    of the brightness handed on to the neighbours (Floyd-Steinberg), so the dark wings show no steps"""
    h, w = len(picture), len(picture[0])
    x0 = (len(field[0]) - w) // 2
    error = [[0.0] * (w + 2) for _ in range(h + 1)]           # one column more on each side
    for y in range(h):
        step = 1 if y % 2 == 0 else -1
        for x in range(w)[::step]:
            k = fade(y, h, FADE_TOP, FADE_BOTTOM) * fade(x, w, FADE_SIDE, FADE_SIDE)
            stone = [v >> 3 for v in field[y][x0 + x]]
            drawn = [v * DRAGON_LIGHT * 31 / 255 for v in picture[y][x]]
            level = [s * (1 - k) + max(d, s * 0.6) * k for s, d in zip(stone, drawn)]
            wanted = sum(level) / 3 + error[y][x + 1]
            put = [max(0, round(v - sum(level) / 3 + round(wanted))) for v in level]
            rest = wanted - sum(put) / 3
            error[y][x + 1 + step] += rest * 7 / 16
            for dx, part in ((-step, 3), (0, 5), (step, 1)):
                error[y + 1][x + 1 + dx] += rest * part / 16
            field[y][x0 + x] = tuple(v * 8 for v in put)


def roof_stone(marble, roof, w, side):
    """marble with the rims of the roof (its upper and lower three rows, softened to their median)"""
    x0 = 50 + side * 300
    out = [marble[200 + y][x0:x0 + w] for y in range(18)]
    for y in (0, 1, 2, 15, 16, 17):
        rim = roof[y][490:630]
        mid = [(s[69] + s[70]) / 2 for s in (sorted(p[c] for p in rim) for c in range(3))]
        out[y] = [tuple(v / 2 + m / 2 for v, m in zip(rim[x % len(rim)], mid)) for x in range(w)]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--slf', default=SLF_DEFAULT)
    ap.add_argument('--marble', required=True, help='BAREWALL_1708.STI of native_wings.py --wide')
    ap.add_argument('--out', default=os.path.join(ROOT, 'build', 'tmp', 'hud-gaps'))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    files = slf_read(a.slf, (RADAR, ROOF, LOCK, SKILLS))

    def frame(name):
        return [[p or (0, 0, 0) for p in row] for row in read_sti8(files[name.lower()])[0][2]]

    edge, roof, lock, skills = (frame(name) for name in (RADAR, ROOF, LOCK, SKILLS))
    (top, bottom), (a0, b0) = DRAGON_ROWS, DRAGON_COLUMNS
    to_left = [row[a0:b0] for row in skills[top:bottom]]      # as drawn: it looks to the left
    dragons = ([row[::-1] for row in to_left], to_left)
    with multiprocessing.Pool(2) as pool:
        niches = pool.starmap(niche, ((lock, 0), (lock, 1)))
    marble = marble_columns(a.marble)
    for W in WIDTHS:
        gap = (W - MIDDLE) // 2
        rng = random.Random(W)
        picture = [[0] * W for _ in range(H)]

        def put(band, side, rows):
            top, height, left, right = band
            x0 = left if side == 0 else W - right - gap
            for y in range(height):
                for x in range(gap):
                    p = rows[y][x]
                    if any(v != int(v) for v in p):
                        # not a colour of the game's palettes: round up or down by chance, all channels alike
                        t = rng.random()
                        p = tuple(min(31, int(v * 31 / 255 + t)) * 8 for v in p)
                    picture[top + y][x0 + x] = encode(*(int(v) for v in p))

        for side in (0, 1):
            x0 = SHADOW_W if W == 1708 else 0
            field = [row[x0:x0 + gap] for row in niches[side]]
            if W == 1704:
                put_dragon(field, dragons[side])
            put(LOG, side, field)
            put(BOTTOM, side, stone_panel(marble, edge, gap, BOTTOM[1], 5 + side))
            put(TOP, side, roof_stone(marble, roof, gap, side))
        artkit.write_sti16(os.path.join(a.out, 'HUDGAPS_%d.STI' % W), W, picture)
        artkit.write_png(os.path.join(a.out, 'preview_%d.png' % W), W, H,
                         [[shown(v) if v else (255, 0, 255) for v in row] for row in picture], False)
        print('HUDGAPS_%d.STI: gaps of %d px' % (W, gap))


if __name__ == '__main__':
    main()
