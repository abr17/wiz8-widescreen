import sys, os, json, glob
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from sti8 import read_sti8
stretch = os.path.abspath(os.path.join(here, '..', '..', 'build', 'stretch'))
root = os.path.join(stretch, 'en')
def find(n):
    return [p for p in glob.glob(os.path.join(root, '**', '*.STI'), recursive=True) if os.path.basename(p).lower() == n.lower()][0]
main = [('S087_0_0','main_textbox_back.sti',0,384,152,249), ('S085_0_0','main_roof.sti',0,640,300,340),
        ('S07E_0_6','main_bottom_bar.sti',6,185,84,100),
        ('S1B7_0_1','journal_base.sti',1,640,248,345),
        ('S0F9_0_0','save_load_gamelists.sti',0,352,171,299), ('S0F9_0_1','save_load_gamelists.sti',1,352,171,299),
        ('S0F9_0_2','save_load_gamelists.sti',2,352,171,299), ('S0F9_0_3','save_load_gamelists.sti',3,352,171,299),
        ('S0F9_0_4','save_load_gamelists.sti',4,352,171,299)]
sub = [('S1A9_0_1','Npc_bottompanel.sti',1,100,197), ('S097_0_1','item_bottompanel.sti',1,100,197),
       ('S190_0_1','MagicBottomNew.sti',1,61,141), ('S1B1_0_1','traps_bottompanel.sti',1,152,184),
       ('S0EE_0_1','options_base.sti',1,102,199), ('S0F7_0_0','save_load_back.sti',0,102,199),
       ('S0F3_0_0','options_pagingbase.sti',0,130,159)]
cfg = []
for k, n, i, w, a, b in main:
    p = find(n); sx, sy, iw, ih, _ = read_sti8(p)[1][i]
    print(k, 'sx', sx, 'sy', sy, 'w', iw, 'h', ih, 'call width', w)
    cfg.append(dict(key=k, sti=p, image=i, width=w, cut=[a, b]))
    if k == 'S085_0_0':
        cfg[-1]['src'] = [235, 455]  # the whole roof gutter without the dark left edge (x 177..230)
for k, n, i, a, b in sub:
    p = find(n); sx, sy, iw, ih, _ = read_sti8(p)[1][i]
    print(k, 'sx', sx, 'sy', sy, 'w', iw, 'h', ih)
    cfg.append(dict(key=k, sti=p, image=i, width=sx + iw, cut=[sx + a, sx + b]))
for c in cfg:
    if c['cut'][1] - c['cut'][0] == 97:
        c['period'] = 97  # the background pattern repeats exactly every 97 px (find_slice.py)
# At W = 856 these strips show visible repeats with the default keys; wider source
# areas, gradient removal (detrend), spread-out pieces and patch quilting fix them.
NEW = {
    # save/load rows: whole stone area inside the inner frame (x 92..344 minus a margin),
    # one layout for all four variants, frame gradient removed from moved pieces
    'S0F9_0_0': dict(src=[96, 342], guide=[0, 2], detrend=True, spread=True, patch=[48, 14]),
    'S0F9_0_1': dict(src=[96, 342], guide=[0, 2], guide_part=0, detrend=True, spread=True, patch=[48, 14]),
    'S0F9_0_2': dict(src=[96, 342], guide=[0, 2], detrend=True, spread=True, patch=[48, 14]),
    'S0F9_0_3': dict(src=[96, 342], guide=[0, 2], guide_part=1, detrend=True, spread=True, patch=[48, 14]),
    # 1.0.2: the disabled (empty) row, missed in 1.0.1 (the play-tester's wiz8wide.log "no strip")
    'S0F9_0_4': dict(src=[96, 342], detrend=True, spread=True, patch=[48, 14]),
    # bottom caption: inner area right of the dark left shadow
    'S07E_0_6': dict(src=[62, 131], detrend=True, spread=True, patch=[32, 10]),
    # traps panel: the right box (inner x 143..270, minus its left shadow); the big dark blob
    # (x 180..200) stays only in the right part
    'S1B1_0_1': dict(src=[152, 268], avoid=[[180, 200]], detrend=True, spread=True, patch=[28, 8]),
    # magic panel: right of the light strip boundary at x 58, left of the dark band at 170
    'S190_0_1': dict(src=[60, 166], detrend=True, spread=True, patch=[36, 10]),
    # paging bar: inside the box (x 40..285) right of its darker left end; the V cracks and
    # the thin vertical cracks are not repeated
    'S0F3_0_0': dict(src=[75, 282], avoid=[[128, 152], [160, 167], [225, 249], [257, 264]],
                     detrend=True, spread=True, patch=[28, 8]),
    # save/load background: keep the 97-px tile, but never take the input box's side edges
    'S0F7_0_0': dict(src=[65, 306]),
}
for c in cfg:
    c.update(NEW.get(c['key'], {}))
# Canvas widths beside 768 (16:10) and 856 (16:9): 720 (3:2). Wider canvases use the 856 strips: the
# options, save and journal windows and the middle of the main game screen stop at that width
# (W8_WINDOW_MAX_W in the decomp's canvas.h).
# The stone inside these panels is MAIN INTERFACE\BASIC_FILL_TEXTURE.PCX of DATA.SLF: where each
# panel's (0, 0) lies in it (dy, dx) and which of the panel's rows are stone (stretch_quilt.py, "fill").
FILL = {'S087_0_0': ((-4, -38), (6, 87)), 'S1A9_0_1': ((-4, -2), (6, 87)), 'S097_0_1': ((-3, -1), (5, 87)),
        'S190_0_1': ((-1, 1), (4, 87)), 'S1B1_0_1': ((-4, -142), (6, 87)), 'S07E_0_6': ((-3, -2), (5, 25)),
        'S085_0_0': ((-2, -177), (4, 14))}
for c in cfg:
    c['widths'] = [720]
    if c['key'] in FILL:
        at, rows = FILL[c['key']]
        c['fill'] = dict(pcx=os.path.join(root, 'MAIN INTERFACE', 'BASIC_FILL_TEXTURE.PCX'), at=at, rows=rows)
json.dump(cfg, open(os.path.join(stretch, 'config.json'), 'w'), indent=1)



