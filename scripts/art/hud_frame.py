r"""The frame round the world beside a HUD narrower than the canvas (docs\wide-canvas.md, "HUD narrower than
the canvas"): the triple moulding of the conversation panel, NPC INTERACTION\NPC_BOTTOMPANEL frame 7, at its
own size and with its own corners, along the monitor's edges and up to the HUD. The same frame lies round the
marble beside the windows (wing_reliefs.py), where it is darker with its wall; here it has the brightness of
the HUD's own stone.

python -I hud_frame.py [--slf DATA.SLF] [--out DIR]
-> HUDFRAME_1704.STI, 16-bit 1704 x 480, 0 = transparent, and preview.png. One file for every canvas: the game
   lays its left part at the canvas's left edge and its right part at the right one (Video2.cpp, DrawHudFrame),
   so the middle 640 columns, which no canvas shows, are empty."""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import artkit  # noqa: E402
from native_wings import ROOT, SLF_DEFAULT, encode, read_sti8, shown, slf_read  # noqa: E402
from wing_reliefs import PANEL, set_frame  # noqa: E402

W, H = 1704, 480                              # W8_CANVAS_MAX_W, the canvas's height
SIDE = (W - 640) // 2                         # beside the narrowest HUD


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--slf', default=SLF_DEFAULT)
    ap.add_argument('--out', default=os.path.join(ROOT, 'build', 'tmp', 'hud-frame'))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    frames = {PANEL: read_sti8(slf_read(a.slf, (PANEL,))[PANEL.lower()])}
    sides = []
    for side in (0, 1):
        view = [[None] * SIDE for _ in range(H)]
        set_frame(view, frames, side)
        sides.append([[encode(*(min(255, max(8, int(v))) for v in p)) if p else 0 for p in row] for row in view])
    picture = [left + [0] * 640 + right for left, right in zip(*sides)]
    artkit.write_sti16(os.path.join(a.out, 'HUDFRAME_%d.STI' % W), W, picture)
    artkit.write_png(os.path.join(a.out, 'preview.png'), W, H,
                     [[shown(v) if v else (255, 0, 255) for v in row] for row in picture], False)


if __name__ == '__main__':
    main()
