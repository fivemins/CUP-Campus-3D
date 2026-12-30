"""Zhongyou Building (中油大厦): two parallel slabs, a low hall between them and two white corridors.
Seen from the south-east in the campus film (BV1Ke4y1s7Bp 00:57-00:58, red letters on the south slab wall) and from the
north-east in the drone film (BV16G4y1Z7oD 02:12-02:14). Plan: satellite images of 2024-01-18 and 2026-08-05,
image -> ground: x + 1.5, y + 2 + 0.28 * height. Both slabs share one design, 11 storeys and a set-back top storey.
West ends, ground floors, hall fronts and entrances are not visible in any source: assumed."""
import bpy, math
import numpy as np
import kit2
from kit2 import *
from kit import line
from campus_b import rc, inset

X0, X1, DEP = -226.5, -168.5, 24.5        # slabs: west end, east end, depth
YN, YS = -342.5, -413.5                   # south faces of the north and the south slab
FL, H, HT, HC = 3.6, 40.4, 43.6, 44.8     # storey, main parapet, white stair tower, set-back storey
TW, TD, TP = 11., 11., 1.2                # stair tower: width, depth, projection to the east
HALL = rc(-208.5, -179.5, -384., -350.)
LOW = rc(-212., -171.5, -389., -342.5)
COR_W, COR_E = rc(-222., -217.2, -389., -342.5), rc(-171.5, -167., -389., -342.5)
def _slab_xy(y): return rc(X0, X1, y, y + DEP)
def _tower_xy(y): return rc(X1 - TW, X1 + TP, y - .35, y + TD)
FOOT = [_slab_xy(YN), _slab_xy(YS), _tower_xy(YN), _tower_xy(YS), LOW, COR_W, COR_E]

def mats(c):
    P = mat_plain
    return dict(white=P('Zy_White', (.60, .61, .60), .5, var=.07), lite=P('Zy_GreyLight', (.34, .345, .34), .6, var=.08), dark=P('Zy_GreyDark', (.115, .125, .14), .6, var=.08),
                roof=P('Zy_Roof', (.13, .13, .13), .85), cope=P('Zy_Cope', (.50, .51, .51), .5), red=P('Zy_Red', (.55, .012, .02), .4), sky=P('Zy_Sky', (.30, .44, .46), .12), steel=P('Zy_Steel', (.62, .63, .63), .4),
                gl=c.M['gb'], gd=c.M['gd'], fr=c.M['fr'], fd=c.M['fd'])

def _win(t, z, w, h, M, mull=(2, 1), deep=.18, dark=False): return dict(t=t, z=z, w=w, h=h, glass=M['gl'], frame=M['fd'] if dark else M['fr'], mull=mull, deep=deep)
def _para(mb, q, z, hp, wall, M, w=.30):
    mb.prism(inset(q, w), z - .3, z, M['roof'], M['roof'])
    for i in range(4): P, L = line(q[i], q[(i + 1) % 4]); pbox(mb, P, 0, L, z - .02, z + hp, -w, .0, wall); pbox(mb, P, -.05, L + .05, z + hp, z + hp + .10, -w - .05, .06, M['cope'])

def _slab(name, y0, M, E, coll):
    mb = MB(name); y1 = y0 + DEP; zf = lambda f: f * FL + 2.0; W, zc = M['white'], 8 * FL + .55
    # south front: white, 14 columns of upright windows, each with a thin fin; then slots and the blank wall with the letters
    P, L = line((X0, y0), (X1 - TW, y0)); n = 14; p = (L - 4.4) / n; ts = [1. + p * (k + .5) for k in range(n)]
    facade(mb, P, 0, L, 0, H, W, [_win(t, zf(f), 1.35, 2.0, M, (2, 1)) for t in ts for f in range(11)] + [_win(L - 1.7, zf(f), .6, 1.9, M, (1, 1)) for f in range(11)], M['fr'])
    for t in ts: pbox(mb, P, t + .78, t + 1.0, .6, H - 1.1, 0, .32, W, skip='B')
    for f in range(11): pbox(mb, P, .6, L - 3.2, f * FL + 3.08, f * FL + 3.2, 0, .32, W)
    # north front and west end: light grey above the eighth floor, dark grey below, full-height fins
    for A, B, n in (((X1, y1), (X0, y1), 17), ((X0, y1), (X0, y0), 6)):
        P, L = line(A, B); p = (L - 1.4) / n; ts = [.7 + p * (k + .5) for k in range(n)]
        for z0, z1, w, fs in ((0, zc, M['dark'], range(8)), (zc, H, M['lite'], range(8, 11))): facade(mb, P, 0, L, z0, z1, w, [_win(t, zf(f), 1.75, 2.2, M, (2, 1), .22, True) for t in ts for f in fs], M['fd'])
        for k in range(n + 1): t = .7 + p * k; pbox(mb, P, t - .3, t + .3, 3.6, H - 1.2, 0, .5, M['lite'])
        pbox(mb, P, 0, L, zc - .25, zc + .15, 0, .56, M['lite'])
    # east end, grey part: two columns of paired windows
    P, L = line((X1, y0 + TD), (X1, y1))
    for z0, z1, w, fs in ((0, zc, M['dark'], range(8)), (zc, H, M['lite'], range(8, 11))): facade(mb, P, 0, L, z0, z1, w, [_win(t + d, zf(f), 1.7, 2.0, M, (2, 2), .18) for t in (3.6, 9.6) for d in (-1.05, 1.05) for f in fs], M['fr'])
    q = _slab_xy(y0); _para(mb, q, H - 1.1, 1.1, M['lite'], M)
    # white stair tower on the south-east corner: letters to the south, glazed bay between slots to the east
    q = _tower_xy(y0)
    for i in range(4):
        P, L = line(q[i], q[(i + 1) % 4]); z0 = 0 if i != 2 else H - 1.1
        if i == 1:
            facade(mb, P, 0, L, 0, HT, W, [_win(t, zf(f), .6, 1.9, M, (1, 1)) for t in (1.3, 10.2) for f in range(11)] + [dict(t=6., z=f * FL + 1.95, w=4.2, h=3.0, glass=M['sky'] if f in (3, 7, 10) else M['gl'], frame=M['fr'], mull=(4, 3), deep=.10) for f in range(11)], M['fr'])
            for f in range(12): pbox(mb, P, 3.75, 8.25, f * FL + .02, f * FL + .30, 0, .55, W)
            for t in (3.75, 8.25): pbox(mb, P, t - .16, t + .16, 0, HT - .6, 0, .55, W)
        else: facade(mb, P, 0, L, z0, HT, W, [], M['fr'])
    _para(mb, q, HT - .7, .7, W, M)
    P, L = line(q[2], (X1, q[2][1])); facade(mb, P, 0, L, 0, H, W, [], M['fr'])
    # set-back top storey: glazed ribbon to the south, posts to the north, skylight box and fans on its roof
    c = rc(X0 + .6, X1 - 9., y0 + 7.6, y1 - 6.6); zr = H - 1.1
    for i in range(4):
        P, L = line(c[i], c[(i + 1) % 4]); n = max(2, int(L / 3.2)); p = L / n
        facade(mb, P, 0, L, zr, HC, W if i == 0 else M['lite'], [_win(p * (k + .5), zr + 2.5, p - (.5 if i == 0 else 1.3), 2.3, M, (3, 1), .15) for k in range(n)], M['fr'])
        if i == 2: [pbox(mb, P, p * k - .16, p * k + .16, zr, HC - .3, 0, 1.0, M['lite']) for k in range(1, n)]
        pbox(mb, P, -.5, L + .5, HC - .35, HC, 0, .5, M['cope'])
    _para(mb, c, HC, .5, M['lite'], M); s = rc(-205., -190., c[0][1] + .4, c[2][1] - .4)
    for i in range(4): P, L = line(s[i], s[(i + 1) % 4]); n = int(L / 1.6); facade(mb, P, 0, L, HC, HC + 1.7, W, [_win(L / 2, HC + .95, L - .5, 1.2, M, (n, 1), .06)], M['fr'])
    mb.prism(s, HC + 1.7, HC + 1.85, W, M['sky'])
    for k in range(9): x = -204.6 + k * 1.78; mb.box(x, x + .14, s[0][1], s[2][1], HC + 1.85, HC + 2.0, W)
    ym = (c[0][1] + c[2][1]) / 2
    for x in (-219., -212., -183.): mb.box(x, x + 1.8, ym - .8, ym + .8, HC, HC + 1.1, M['steel']); mb.cyl(x + .9, ym, .55, .55, HC + 1.1, HC + 1.7, M['dark'], 12)
    if y0 == YN:                      # four cooling units on the tower and terrace (satellite)
        for x in (-182.6, -179.6): mb.box(x - 1.1, x + 1.1, y0 + 1.2, y0 + 5., zr, zr + 2.2, M['steel']); mb.cyl(x, y0 + 3.1, .9, .9, zr + 2.2, zr + 2.6, M['dark'], 14)
        for x in (-175., -171.): mb.box(x - 1.3, x + 1.3, y0 + 1.2, y0 + 5., HT - .7, HT + 1.5, M['steel']); mb.cyl(x, y0 + 3.1, .95, .95, HT + 1.5, HT + 1.9, M['dark'], 14)
    for x in np.arange(X1 - 8., X1 - .8, 1.2): mb.tube((x, y1 - .5, zr), (x, y1 - .5, zr + 2.1), .04, M['steel'], 5)      # terrace rail, north-east corner
    mb.build(coll)
    if y0 == YN:
        P, L = line((X1 - TW, y0 - .35), (X1 + TP, y0 - .35))
        for k, ch in enumerate('中油大厦'):
            o = E.text(ch, 2.5, M['red'], coll, .06); o.data.font = bpy.data.fonts.load(r'C:\Windows\Fonts\simhei.ttf', check_existing=True); o.location = P(5.6, 33.4 - 2.75 * k, .08); o.rotation_euler = (math.pi / 2, 0, 0)

def buildings(c, E):
    M, coll = mats(c), c.coll; W = M['white']
    _slab('ZY_NorthSlab', YN, M, E, coll); _slab('ZY_SouthSlab', YS, M, E, coll)
    mb = MB('ZY_Hall')                # hall with a roof higher than the low ring round it, ducts on the east side
    for i in range(4):
        P, L = line(HALL[i], HALL[(i + 1) % 4]); facade(mb, P, 0, L, 4.6, 10.4, M['lite'], [], M['fr'])
        P, L = line(LOW[i], LOW[(i + 1) % 4]); n = max(2, int(L / 4.6)); p = L / n
        facade(mb, P, 0, L, 0, 5., W, [_win(p * (k + .5), 2.4, p - 1.1, 2.8, M, (3, 2), .2) for k in range(n)] if i == 3 else [], M['fr'])
    _para(mb, HALL, 10.4, .5, M['lite'], M); _para(mb, LOW, 5., .6, W, M)
    for y in (-377., -371.5, -362.):
        mb.box(-177.6, -174.8, y - 1., y + 1., 5., 6.3, M['steel']); mb.tube((-179.5, y, 7.6), (-177., y, 7.6), .42, M['dark'], 12); mb.tube((-177., y, 7.9), (-177., y, 6.2), .42, M['dark'], 12)
    mb.build(coll)
    mb = MB('ZY_Corridors')
    for q, h, nf in ((COR_W, 4.8, 1), (COR_E, 8.4, 2)):
        for i in range(4):
            P, L = line(q[i], q[(i + 1) % 4])
            if i % 2 == 0: continue   # the ends butt against the slabs
            n = int(L / 4.6); p = L / n; door = q is COR_E and i == 1; mid = n // 2
            facade(mb, P, 0, L, 0, h, W, [_win(p * (k + .5), f * 4. + (1.7 if door and k == mid and f == 0 else 2.3), p - .7, 3. if door and k == mid and f == 0 else 2.0, M, (4, 1), .15) for k in range(n) for f in range(nf)], M['fr'])
            if door: t = p * (mid + .5); pbox(mb, P, t - 3.4, t + 3.4, 3.45, 3.75, 0, 2.6, W); [pbox(mb, P, t + s - .14, t + s + .14, 0, 3.45, 2.2, 2.48, W) for s in (-3.1, 3.1)]
        _para(mb, q, h, .5, W, M)
    # north entrance: canopy on two posts (assumed)
    P, L = line((X1, YN + DEP), (X0, YN + DEP)); t = L / 2; pbox(mb, P, t - 5.2, t + 5.2, 3.75, 4.2, 0, 3.6, W); [pbox(mb, P, t + s - .22, t + s + .22, 0, 3.75, 3., 3.44, W) for s in (-4.7, 4.7)]
    pbox(mb, P, t - 4.4, t + 4.4, .1, 3.5, .51, .57, M['gd']); [pbox(mb, P, t + s - .04, t + s + .04, .1, 3.5, .57, .63, M['fr']) for s in np.linspace(-4.4, 4.4, 7)]; pbox(mb, P, t - 5., t + 5., -.03, .1, 0, 3.4, E.granite)
    mb.build(coll)

def cameras(E):
    for n, a, b, l, ev in (('Campus_ZhongyouSE', (-74., -442., 60.), (-190., -350., 18.), 34, .1), ('Campus_ZhongyouNE', (-88., -322., 60.), (-190., -392., 16.), 30, .3)):
        E.look(n, a, b, l, (1500, 1000)); bpy.data.objects[n]['ev'] = ev
