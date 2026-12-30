# 理学院 A 座 School of Science, block A: south wing with the glazed corner bay, white shaft, east wing with exhaust ducts, north-east wing with the sloped end, west and north wings round the court. TRUE metres, ground z = 0.
# Plan: Esri satellite outline moved north by LEAN x height. East front: official photo p01_10 with the solved camera of Campus_NorthLawn (storey 3.77 m, eaves 12.5 / 12.9 / 16.0 m, window pitch 2.92-3.05 m).
# Lengths along the front come from the photo, the position from the satellite image (the two differ by 3-4 m in y).
# 推测: 所有朝院子、朝南、朝西、朝北的立面；东北楼 p01_10 画面以外的部分和它的入口；竖井以南被雕塑挡住的几米。
import bpy, math, numpy as np
from kit2 import *
from kit import line, inst
from campus_b import rc, inside, inset
XS, XE = -53., -42.5                                   # east faces of the south wing and of the east wing
YS, YE, YNE = 64.6, 84.1, 113.3                        # south ends of the three wings
HS, HE, HN = 12.5, 12.9, 16.0
SOUTH = [(-70.2, YS), (XS, YS), (XS, 83.8), (-73.2, 83.8), (-73.2, 67.4)]
EAST, NE = rc(-57.6, XE, YE, YNE), rc(-59., XE, YNE, 138.4)
WEST, NORTH = rc(-104., -87., 91.4, 131.6), [(-95., 117.2), (-67.5, 117.2), (-62.5, 123.4), (-62.5, 132.6), (-66.5, 132.6), (-66.5, 138.6), (-95., 138.6)]
ENT = (XE, 126.2)                                      # north-east entrance: the paved walk in the satellite image leads here
FOOT = [rc(XE, XE + 3.2, ENT[1] - 3.2, ENT[1] + 3.2)]
HEADS = (3.24, 7.01, 10.76, 14.15)


def win(M, t, zt, w=1.94, h=1.71, glass='gw', left=True):
    """one narrow casement beside a wide pane, transom light above"""
    a, b = t - w / 2, t + w / 2; k = a + w * .34 if left else b - w * .34; o = dict(z=zt - h / 2, h=h, glass=M[glass], frame=M['fd'], deep=.14, fw=.06, mull=(1, 2), zs=[0, .70, 1]); return [dict(o, t=(a + k) / 2, w=k - a - .001), dict(o, t=(k + b) / 2, w=b - k - .001)]

def duct(m, M, P, t, zb, zr, w=.70, d=.52, back=1.5, jog=None):
    """white sheet-metal exhaust duct on the wall, bent over the eaves; jog = (z, shift)"""
    D = M['duct']
    if jog: zj, dt = jog; pbox(m, P, t - w / 2, t + w / 2, zj, zr + .28, .04, .04 + d, D); pbox(m, P, min(t, t + dt) - w / 2, max(t, t + dt) + w / 2, zj - .62, zj, .04, .04 + d, D); pbox(m, P, t + dt - w / 2, t + dt + w / 2, zb, zj - .6, .04, .04 + d, D)
    else:
        pbox(m, P, t - w / 2, t + w / 2, zb + .25, zr + .28, .04, .04 + d, D); m.face([P(t - w / 2, zb + .25, .04 + d), P(t - w / 2, zb, .06), P(t + w / 2, zb, .06), P(t + w / 2, zb + .25, .04 + d)], D)
    pbox(m, P, t - w / 2, t + w / 2, zr + .02, zr + .52, -back, .04 + d * .72, D)
    for z in np.arange(zb + .9, zr, 1.15): pbox(m, P, t + (jog[1] if jog and z < jog[0] - .6 else 0) - w / 2 - .03, t + (jog[1] if jog and z < jog[0] - .6 else 0) + w / 2 + .03, z, z + .05, .03, .06 + d, D)

def vent(m, M, x, y, z, k=0):
    c = M['duct'] if k == 0 else M['orange'] if k == 1 else M['louv']; m.cyl(x, y, .20, .20, z, z + .55, c, 14); m.cyl(x, y, .42, .06, z + .55, z + .80, M['duct'] if k < 2 else M['louv'], 14)

def rail(m, M, pts, z, h=.55):
    for a, b in zip(pts, pts[1:]):
        m.tube((*a, z + h), (*b, z + h), .022, M['duct'], 5); a, b = np.array(a, float), np.array(b, float); n = max(1, round(np.linalg.norm(b - a) / 2.4)); [m.tube((*(a + (b - a) * i / n), z), (*(a + (b - a) * i / n), z + h), .018, M['duct'], 5) for i in range(n + 1)]


def build(c, E):
    M, coll = c.M, c.coll; r = np.random.default_rng(1310); fd, W = M['fd'], M['bgrey']; G = E.CLEAR['WindowGlass']; fl = lambda n: HEADS[:n]
    grid = lambda first, pitch, n, k, glass='gw', skip=lambda i, j: False: (lambda mb, P, L, z0, z1: facade(mb, P, 0, L, z0, z1, W, [o for j, h in enumerate(fl(k)) for i in range(n) if first + i * pitch + 1.1 < L and not skip(i, j) for o in win(M, first + i * pitch, h, glass=glass)], fd))
    def even(k, pitch=3.0, wall='bgrey', ac=0., w=1.94):
        def f(mb, P, L, z0, z1):
            n = max(0, int((L - 1.6 - w) / pitch) + 1); s = (L - (n - 1) * pitch) / 2; ops = [o for h in fl(k) for i in range(n) for o in win(M, s + i * pitch, h, w)]; facade(mb, P, 0, L, z0, z1, M[wall], ops, fd)
            for h in fl(k):
                for i in range(n):
                    if r.random() < ac: c.acunit(mb, P, s + i * pitch + w / 2 + .15, h - 2.45)
        return f
    # ---- south wing: portal frame, glazed corner bay in it, two ducts, three windows
    def south(mb, P, L, z0, z1):
        pw, bw = 1.12, 6.25; ops = [o for t in (8.15, 11.18, 14.2, 17.2) for h in fl(3) for o in win(M, t, h - .33, 2.03)]
        facade(mb, P, bw, L, z0, z1, W, ops, fd); facade(mb, P, 0, bw, 10.5, z1, W, [], fd); facade(mb, P, 0, pw, 0, 10.5, W, [], fd)      # wall, lintel, corner pier
        bk = -2.2; face = lambda a, b, z0, z1, m: mb.face([P(*a[:1], z0, a[1]), P(*b[:1], z0, b[1]), P(*b[:1], z1, b[1]), P(*a[:1], z1, a[1])], m)
        face((pw, 0), (pw, bk), 0, 10.5, W); face((bw, bk), (bw, 0), 0, 10.5, W); face((pw, bk), (bw, bk), 0, 3.0, M['gd']); mb.face([P(t, 10.5, d) for t, d in ((pw, bk), (bw, bk), (bw, 0), (pw, 0))], M['white'])
        def glass(a, b, z0, z1, n, rows):
            face(a, b, z0, z1, G if False else M['gb']); A, B = np.array(a, float), np.array(b, float)
            for i in range(n + 1): q = A + (B - A) * i / n; mb.tube(P(q[0], z0, q[1]), P(q[0], z1, q[1]), .05, fd, 6)
            for z in rows: mb.tube(P(A[0], z, A[1]), P(B[0], z, B[1]), .05, fd, 6)
        for c_, d0, z0_, z1_, n1, n2 in ((2.5, .30, 6.75, 10.46, 2, 4), (4.7, -.05, 3.75, 6.60, 4, 2)):      # upper bay further out than the lower one
            zz = [z0_, z0_ + (z1_ - z0_) * .36, z0_ + (z1_ - z0_) * .72, z1_]; glass((pw, bk), (c_, d0), z0_, z1_, n1, zz); glass((c_, d0), (bw, d0), z0_, z1_, n2, zz); poly = ((pw, bk), (bw, bk), (bw, d0), (c_, d0))
            mb.face([P(t, z0_, d) for t, d in poly], M['white']); mb.face([P(t, z1_ + .02, d) for t, d in poly[::-1]], M['white']); face((bw, d0), (bw, 0), z0_, z1_, fd) if d0 > 0 else None
            if z0_ < 5: face((pw, bk), (c_, d0), 2.85, z0_, M['white']); face((c_, d0), (bw, d0), 2.85, z0_, M['white']); mb.face([P(t, 2.85, d) for t, d in poly], M['white'])
        q = P(bw - 1.5, 0, -.5); mb.box(q[0] - .22, q[0] + .22, q[1] - .22, q[1] + .22, 0, 2.9, W)
    c.bld('ScienceA_South', SOUTH, HS, [even(3), south, even(3), even(3), even(1)], stuff=2, lean=False, reg=False, par=.6)
    m = MB('ScienceA_SouthDucts'); P, L = line(SOUTH[1], SOUTH[2]); duct(m, M, P, 6.75, 0.3, HS); duct(m, M, P, 9.65, 3.0, HS, jog=(7.9, .95)); [vent(m, M, *P(t, 0, -.9)[:2], HS - .3, 1) for t in (7.9, 10.8)]
    P2, L2 = line(SOUTH[0], SOUTH[1]); [duct(m, M, P2, t, 3.4, HS) for t in (4.2, 7.0)]; [duct(m, M, P, t, 10.35, HS) for t in (5.2 + 11.4, )] if False else None; m.build(coll)
    # ---- white service shaft
    m = MB('ScienceA_Shaft'); x0, x1, y0, y1 = -46.6, -42.9, 81.75, YE + .05
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))):
        P, L = line(a, b); facade(m, P, 0, L, 0, HN, M['white'], [], fd); [pbox(m, P, 0, L, z, z + .025, 0, .006, M['louv']) for z in np.arange(1.7, 15.5, 2.05)]; pbox(m, P, L * .46, L * .46 + .025, 0, HN, 0, .006, M['louv'])
    m.box(x0 - .22, x1 + .28, y0 - .22, y1 + .1, HN, HN + .14, M['louv'], bottom=True); m.build(coll)
    m = MB('ScienceA_LinkRoof'); m.box(-53., -46.6, 80.2, YE, 3.1, 3.4, M['white'], M['gt'], bottom=True); m.box(-52.9, -46.7, YE - .3, YE - .02, 0, 3.1, M['gd']); m.build(coll)      # low blue roof between the wings (satellite)
    # ---- east wing: windows every 2.92 m, a duct over almost every bay
    ew = lambda mb, P, L, z0, z1: facade(mb, P, 0, L, z0, z1, W, [o for h in fl(3) for i in range(9) for o in win(M, 4.70 + 2.92 * i, h)], fd)
    c.bld('ScienceA_East', EAST, HE, [even(3), ew, even(3), even(3, 3.2, 'white', .3)], stuff=3, lean=False, reg=False, par=.6)
    m = MB('ScienceA_EastDucts'); P, L = line(EAST[1], EAST[2])
    for t in (4.2, 7.2, 10.3, 14.2, 16.4, 19.0, 21.9): duct(m, M, P, t, 10.35, HE); vent(m, M, *P(t + .85, 0, -1.1)[:2], HE - .3, 2 if t > 5 else 0)
    for t in (5.95, 18.3): m.tube(P(t, 0, .12), P(t, 11.95, .12), .055, M['duct'], 8); pbox(m, P, t - .13, t + .13, 11.9, 12.15, .02, .24, M['duct'])
    arcp = lambda pts, rad: [m.tube(P(a[0], a[1], .38), P(b[0], b[1], .38), rad, M['duct'], 16) for a, b in zip(pts, pts[1:])]
    arcp([(24.4, 13.1), (24.4, 12.2), (24.6, 11.75), (25.0, 11.5), (25.5, 11.4), (25.9, 11.15), (26.05, 10.7), (26.05, 9.6)], .33); arcp([(24.6, 13.2), (27.4, 13.25), (27.9, 13.0), (28.1, 12.5), (28.1, 9.6)], .33)      # round pipes at the north end
    rail(m, M, [(XE - .25, YE + .3), (XE - .25, 108.2)], HE); P4, L4 = line(EAST[3], EAST[0]); [duct(m, M, P4, t, z, HE) for t, z in zip(np.arange(4.6, L4 - 2, 3.2), (8.4, 4.6, 10.3, 8.4, 10.3, 4.6, 8.4, 10.3))]
    for y, h in ((90., 1.5), (97.5, 1.9), (104.5, 1.5)): m.box(-52.4, -49.2, y - 1.9, y + 1.9, HE - .6, HE + h, M['duct'], bottom=False)
    for x, y in ((-46.2, 88.4), (-46.2, 94.6), (-46.2, 101.), (-55.3, 92.), (-55.3, 100.)): m.box(x - .45, x + .45, y - 1.5, y + 1.5, HE - .4, HE + .75, M['duct']); m.tube((x, y, HE + .3), (-50.8, y, HE + .3), .24, M['duct'], 12)
    m.build(coll)
    # ---- north-east wing: storey more, sloped roof plane down to the east wing with a stair on it
    def ne(mb, P, L, z0, z1):
        e = ENT[1] - YNE; ops = [o for j, h in enumerate(fl(4)) for i in range(8) if (j < 3 or i > 1) and not (j == 0 and abs(1.9 + 2.92 * i - e) < 3.2) for o in win(M, 1.9 + 2.92 * i, h)]; facade(mb, P, 0, L, z0, z1, W, ops, fd)
    c.bld('ScienceA_NorthEast', NE, HN, [even(4), ne, even(4, 3.0), even(4, 3.2, 'white')], stuff=2, lean=False, reg=False, par=.6)
    m = MB('ScienceA_NorthEastDetails'); ys = 108.45; m.face([(XE, ys, HE), (XE, YNE, HE), (XE, YNE, HN)], W, [(ys, HE), (YNE, HE), (YNE, HN)]); m.face([(-56.5, ys, HE), (-56.5, YNE, HN), (-56.5, YNE, HE)], M['white']); m.face([(-56.5, ys, HE), (XE, ys, HE), (XE, YNE, HN), (-56.5, YNE, HN)], M['white'])
    f = lambda y: HE + (HN - HE) * (y - ys) / (YNE - ys)
    for x in (XE - .3, XE - 1.5):
        m.tube((x, ys - .6, HE + .95), (x, YNE, HN + .95), .025, M['duct'], 6); m.tube((x, ys - .6, HE + .5), (x, YNE, HN + .5), .018, M['duct'], 6); [m.tube((x, y, f(y)), (x, y, f(y) + .95), .022, M['duct'], 6) for y in np.linspace(ys, YNE, 5)]
    for y in np.linspace(ys + .15, YNE - .1, 14): m.box(XE - 1.5, XE - .3, y - .12, y + .12, f(y) + .05, f(y) + .09, M['louv'], bottom=True)
    P, L = line(NE[1], NE[2]); duct(m, M, P, 1.3, 11.6, HN); duct(m, M, P, 4.1, 11.1, HN); duct(m, M, P, 5.75, 7.7, HN); [duct(m, M, P, t, 11.1, HN) for t in (9.9, 18.6)]; [vent(m, M, *P(t, 0, -1.2)[:2], HN - .3, 2) for t in (3.0, 7.6, 12.4)]; rail(m, M, [(XE - .25, YNE), (XE - .25, 138.1)], HN)
    t = ENT[1] - YNE; pbox(m, P, t - 3., t + 3., 3.45, 3.95, 0, 2.6, M['white']); [m.cyl(XE + 2.2, ENT[1] + s * 2.5, .20, .20, 0, 3.45, M['white'], 18) for s in (-1, 1)]; pbox(m, P, t - 2.2, t + 2.2, .15, 3.1, -.02, .05, fd); doors(m, P, t - 2.0, t + 2.0, .16, 2.5, .10, 2, fd, G, E.silver); pbox(m, P, t - 2.0, t + 2.0, 2.58, 3.0, .05, .08, M['gd']); pbox(m, P, t - 3., t + 3., -.06, .15, 0, 2.8, E.granite); m.build(coll)
    # ---- west and north wings, link and the small stair block in the court corner
    c.bld('ScienceA_West', WEST, 15.6, even(4, 3.3, 'white', .35, 2.0), stuff=5, lean=False, reg=False, rods=True); c.bld('ScienceA_WestEnd', rc(-97., -87.2, 86., 91.4), 11.6, even(3, 3.3, 'white', 0., 2.0), stuff=0, lean=False, reg=False)
    c.bld('ScienceA_North', NORTH, 15.3, even(4, 3.3, 'white', .35, 2.0), stuff=4, lean=False, reg=False)
    c.bld('ScienceA_Link', rc(-62.5, -58.95, 114., 133.), 11.8, c.curt('white', glass='gt'), stuff=0, lean=False, reg=False); c.bld('ScienceA_CourtStair', rc(-62., -57.55, 107.4, 114.), 12.2, even(3, 2.6, 'white', 0., 1.5), stuff=0, lean=False, reg=False)
    m = MB('ScienceA_CourtSides'); P, L = line(WEST[1], WEST[2]); [duct(m, M, P, t, z, 15.6, .6) for t, z in ((3.2, 7.2), (6.4, 11.), (9.6, 7.2), (12.8, 11.), (16.1, 3.4), (19.3, 11.))]; P, L = line(WEST[3], WEST[0]); [duct(m, M, P, t, z, 15.6, .6) for t, z in ((10.5, 11.), (20., 11.), (23.2, 7.2), (26.4, 11.), (29.6, 3.4), (33., 11.), (36.3, 7.2))]
    P, L = line(NORTH[0], NORTH[1]); [duct(m, M, P, t, 11., 15.3, .6) for t in (11.6, 17.8, 21.2)]; g = [(-66.4, 111.6), (-62.05, 111.6), (-62.05, 117.4), (-66.4, 117.4)]
    [c.curt('fd', 4., 1.4, .1, .1, .2, glass='gt')(m, *line(g[i], g[(i + 1) % 4]), 0, 3.9) for i in (0, 3)]; m.face([(*p, 3.9) for p in g], M['sky']); m.build(coll)


def site(E, cS, cV):
    """clear planting out of the corrected footprints"""
    n = 0
    for o in list(cV.objects):
        if o.type != 'MESH' or o.data.users < 2: continue
        p = o.location[:2]
        if -106 < p[0] < -38 and 63 < p[1] < 141 and any(inside(p, inset(q, -(1.5 if o.data.name[:2] in ('CG', 'CB', 'CP', 'CC', 'CM') else .5))) for q in (SOUTH, EAST, NE, WEST, NORTH, rc(-97., -87.2, 86., 91.4), rc(-62.5, -57.5, 107.4, 133.), rc(-66.4, -62., 111.6, 117.4), FOOT[0])): bpy.data.objects.remove(o); n += 1
    print('science A: %d plants removed from the walls' % n)


def cameras(E):
    E.look('Campus_ScienceA', (-26., 58., 7.), (-50.6, 89.5, 8.4), 24, (1600, 1000)); E.look('Campus_ScienceAir', (-22., 38., 42.), (-70., 92., 4.), 28, (1600, 1000))
