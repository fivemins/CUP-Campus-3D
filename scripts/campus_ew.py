# 工程西楼 Engineering West: five-storey block with an open stair, two workshop halls behind a two-storey street front, two flat-roofed blocks in the south-east. TRUE metres, ground z = 0.
# Extent: outline drawn by the user on the official 3D map. Plan: Esri Wayback images 2022-2026, moved (+1.5, +2 + LEAN x height).
# Heights and the south-west front: official drone film BV16G4y1Z7oD, 79.5 s; camera solved again for the far field with the roof corners of this building and one door height (2.6 m).
#   block eaves 19.6 m, top-floor window band 15.7-17.6; street front 10.0 m with a dark window band 6.3-8.1; halls 13.2 and 12.4 m. Error about +-0.7 m.
# Open stair, glazed band and small windows of the south-east blocks: official 3D map (a drawing). Their heights: ratio in the drawing, +-1.5 m.
# 推测: 被树挡住的下面几层、西北和东北立面、东南两段的北立面。西南面顶层有四个字的字牌，看不清，留空。
import bpy, math, numpy as np
from kit2 import *
from kit import line
from campus_b import rc, inside, inset
Q = lambda d, n: ((d + n) * .70711, (n - d) * .70711)      # along the street front (to the south-east), away from it
F, B = 36.6, 50.7                                           # street front and rear wall of the halls
HT, HF, H1, H2, HD, HE = 19.6, 10.0, 12.9, 12.0, 12.4, 8.6
TOWER = [Q(118.4, 36.9), Q(138.6, 36.9), Q(138.6, 52.3), Q(128.6, 52.3), Q(128.6, 60.), Q(118.4, 60.)]
STAIR = [Q(128.6, 52.3), Q(138.6, 52.3), Q(138.6, 60.), Q(128.6, 60.)]
HALL = [Q(138.6, F), (162.5, -110.7), (163.5, -110.7), (163.5, -99.5), (168.2, -99.5), (168.2, -96.5), Q(138.6, B)]
HALL1, HALL2 = [Q(138.6, F + .5), Q(150., F + .5), Q(150., B - .3), Q(138.6, B - .3)], [Q(155., F + 1.9), Q(180., F + 1.9), Q(180., B - .9), Q(155., B - .9)]
LINK = rc(163.6, 171.5, -111., -101.)
BLOCKD, BLOCKE, BLUE = rc(171.5, 202.7, -115.5, -94.), rc(202.7, 227., -113., -93.6), rc(209., 227., -93.6, -89.3)
FOOT = [TOWER, STAIR, HALL, LINK, BLOCKD, BLOCKE, BLUE]


def build(c, E):
    M, coll = c.M, c.coll; fd, fr, W, G = M['fd'], M['fr'], M['white'], E.CLEAR['WindowGlass']; r = np.random.default_rng(2207); D = M['duct']
    win = lambda t, z, w, h, g='gw', m=(2, 1), f=None: dict(t=t, z=z, w=w, h=h, glass=M[g], frame=f or fr, deep=.14, fw=.06, mull=m, zs=[0, .68, 1])
    def ac(mb, P, t, z, p):
        if r.random() < p: c.acunit(mb, P, t, z)
    # ---- five-storey block
    tops = [17.6 - 3.9 * k for k in range(5)]
    def strip(margin, pitch, p=.4, low=True):
        def f(mb, P, L, z0, z1):
            n = max(1, round((L - 2 * margin) / pitch)); w = (L - 2 * margin) / n; ops = [win(margin + w * (i + .5), t - .92, w - .42, 1.84, 'gw', (3, 1), fd) for t in tops[:4 if not low else 5] for i in range(n)]
            facade(mb, P, 0, L, z0, z1, W, ops, fd)
            for o in ops: pbox(mb, P, o['t'] - o['w'] / 2 - .1, o['t'] + o['w'] / 2 + .1, o['z'] - .99, o['z'] - .92, 0, .09, M['grey']); ac(mb, P, o['t'] - .3, o['z'] - 1.85, p)
        return f
    blank = lambda mb, P, L, z0, z1: facade(mb, P, 0, L, z0, z1, W, [], fd)
    decks = [3.9 * k + .05 for k in range(1, 5)]
    def inner(mb, P, L, z0, z1): facade(mb, P, 0, L, z0, z1, W, [dict(t=L * .5, z=z + 1.15, w=1.7, h=2.3, glass=M['gd'], frame=fd, deep=.1, fw=.07, mull=(2, 1)) for z in [.02] + decks], fd)
    c.bld('EngWest_Block', TOWER, HT, [strip(1.0, 4.4), blank, blank, inner, strip(1.2, 3.8), strip(1.3, 4.1)], stuff=0, lean=False, reg=False, par=.75)
    m = MB('EngWest_RoofGear'); P, L = line(Q(118.4, 36.9), Q(138.6, 36.9))      # placed by hand: random ducts reached over the parapet
    for t, d, w, l, h in ((5., 6., 1.2, 1.0, 1.3), (6.8, 6., 1.2, 1.0, 1.3), (11., 9.5, 2.2, 1.6, 1.5), (15.5, 5., 1.1, 1.0, 1.2), (6., 14., 1.8, 1.4, 1.2)): pbox(m, P, t, t + w, HT + .1, HT + h, -d - l, -d, M['ac'])
    m.tube(P(9., HT, -4.), P(9., HT + 5., -4.), .04, D, 8); m.build(coll)
    m = MB('EngWest_OpenStair'); d0, d1, n0, n1 = 128.6, 138.6, 52.3, 60.; z_ = lambda a, b, z: (*Q(a, b), z)
    def slab(a0, a1, b0, b1, z, t=.2, mat=None): m.prism([Q(a0, b0), Q(a1, b0), Q(a1, b1), Q(a0, b1)], z - t, z, mat or W)
    def bal(a, b, z):      # solid white parapet with a steel rail on top
        P, L = line(a, b); pbox(m, P, 0, L, z, z + .75, -.12, 0, W); m.tube(P(0, z + 1.02, -.06), P(L, z + 1.02, -.06), .03, D, 6); [m.tube(P(t, z + .75, -.06), P(t, z + 1.02, -.06), .02, D, 5) for t in np.linspace(.1, L - .1, max(2, round(L / 1.5)))]
    for z in decks:
        slab(d0, d0 + 2.0, n0, n1, z); slab(d0 + 2.0, d1, n0, n0 + 1.5, z); slab(d1 - 1.6, d1, n0 + 1.5, n1, z - 1.95); bal(Q(d1, n0), Q(d1, n0 + 1.5), z); bal(Q(d1, n0 + 1.5), Q(d1, n1), z - 1.95); bal(Q(d1, n1), Q(d1 - 1.6, n1), z - 1.95); bal(Q(d0 + 2., n1), Q(d0, n1), z)
        for up, b0, b1 in ((1, n0 + 1.6, n0 + 4.4), (0, n0 + 4.7, n1 - .12)):      # two flights, both rising from the block side to the outer landing or back
            a0, a1 = d0 + 2., d1 - 1.6; za, zb = (z - 3.9, z - 1.95) if up else (z, z - 1.95); k = 12
            for i in range(k): x0, x1 = a0 + (a1 - a0) * i / k, a0 + (a1 - a0) * (i + 1) / k; zt = za + (zb - za) * (i + (1 if up else 0)) / k; slab(x0, x1, b0, b1, zt, .3)
            for b in (b0, b1):
                m.tube(z_(a0, b, za + 1.), z_(a1, b, zb + 1.), .028, D, 6); m.face([z_(a0, b, za + .1), z_(a1, b, zb + .1), z_(a1, b, zb + .72), z_(a0, b, za + .72)], W); m.face([z_(a0, b + .06, za + .72), z_(a1, b + .06, zb + .72), z_(a1, b + .06, zb + .1), z_(a0, b + .06, za + .1)], W)
    slab(d0, d1, n0, n0 + 1.5, HT, .5); slab(d0, d0 + 2., n0 + 1.5, n1, HT, .5); slab(d1 - .45, d1, n0 + 1.5, n1, HT, .5); slab(d0 + 2., d1 - .45, n1 - .45, n1, HT, .5)
    for a, b in ((d1 - .25, n1 - .25), (d1 - .25, n0 + .25), (d0 + 2., n1 - .25), (d1 - .25, n0 + 4.)): m.prism([Q(a - .24, b - .24), Q(a + .24, b - .24), Q(a + .24, b + .24), Q(a - .24, b + .24)], 0, HT - .4, W)
    m.build(coll)
    # ---- street front with the halls behind it
    def front(mb, P, L, z0, z1):
        s = 11.4; ops = [win(t, 7.2, 2.3, 1.8, 'gw', (3, 1), fd) for t in (2.6, 7.2)] + [win(t, 2.2, 2.0, 1.7, 'gw', (3, 1), fd) for t in (2.6, 7.2)]; k = int((L - s - 1.) / 2.95); w = (L - s - .8) / k; dr = (3, 7, 12)      # glazed band 6.3-8.1, thin posts
        for i in range(k):
            t = s + w * (i + .5); ops.append(dict(t=t, z=7.2, w=w - .16, h=1.8, glass=M['gd'], frame=fd, deep=.42, fw=.06, mull=(3, 1)))
            if i in dr: ops.append(dict(t=t, z=1.3, w=2.0, h=2.6, glass=M['gd'], frame=fd, deep=.25, fw=.08, mull=(2, 1), zs=[0, .8, 1]))
            elif i % 2 == 0: ops.append(win(t, 2.2, 1.9, 1.6, 'gw', (3, 1), fd))
        facade(mb, P, 0, L, z0, z1, W, ops, fd); g = M['grey']; pbox(mb, P, s - .1, L, 4.15, 6.28, 0, .07, g); pbox(mb, P, s - .1, L, 8.12, z1, 0, .07, g)
        for i in range(k):
            t = s + w * (i + .5)
            if i in dr: pbox(mb, P, t - 1.7, t + 1.7, 2.85, 3.05, 0, 1.3, W); pbox(mb, P, t - 1.3, t + 1.3, 0, .12, 0, 1.0, E.granite)
            ac(mb, P, t - .4, 5.2, .5)
        for t in (s - .5, L * .62): mb.tube(P(t, .1, .12), P(t, z1 - .4, .12), .05, D, 8)
    def rear(mb, P, L, z0, z1): facade(mb, P, 0, L, z0, z1, W, [win(t, z, 2.2, 1.5, 'gw', (3, 1), fd) for t in np.arange(3., L - 1.8, 4.6) for z in (2.6, 7.2)], fd)
    c.bld('EngWest_Halls', HALL, HF, [front, blank, blank, blank, blank, rear, blank], stuff=0, lean=False, reg=False, par=.5)
    def gab(m, poly, h, rise):      # low gable, ridge along the first edge, white sheet metal
        P0, P1, P2, P3 = [np.array(p) for p in inset(poly, -.25)]; a, b = (P0 + P3) / 2, (P1 + P2) / 2; v = lambda p, z: (float(p[0]), float(p[1]), z); m.face([v(P0, h), v(P1, h), v(b, h + rise), v(a, h + rise)], D); m.face([v(P2, h), v(P3, h), v(a, h + rise), v(b, h + rise)], D)
        m.face([v(P1, h), v(P2, h), v(b, h + rise)], W); m.face([v(P3, h), v(P0, h), v(a, h + rise)], W); m.face([v(P0, h - .02), v(P3, h - .02), v(P2, h - .02), v(P1, h - .02)], W); u = (P1 - P0); L = np.linalg.norm(u); u = u / L
        for t in np.arange(.6, L, .9): m.tube(v(P0 + u * t, h + .02), v(a + u * t, h + rise + .02), .025, D, 4); m.tube(v(P3 + u * t, h + .02), v(a + u * t, h + rise + .02), .025, D, 4)
    m = MB('EngWest_Clerestories'); zb = HF - .5
    for poly, h, rise, ws in ((HALL1, H1, .35, ()), (HALL2, H2, .75, (3.1, 9.4, 15.7, 22.))):
        for i in range(4): P, L = line(poly[i], poly[(i + 1) % 4]); facade(m, P, 0, L, zb, h, W, [win(t, 10.9, 1.7, 1.3, 'gw', (2, 1), fd) for t in (ws if i in (0, 2) else ())], fd)
        gab(m, poly, h, rise)
    P, L = line(HALL[0], HALL[1]); pbox(m, P, 5.0, 9.6, zb, 11.6, -3.2, -.35, W); pbox(m, P, 4.9, 9.7, 11.6, 11.75, -3.3, -.25, D)      # small box and ducts between the halls
    pbox(m, P, 12.2, 13.1, zb, 10.8, -4.6, -3.7, D); m.tube(P(12.6, 10.6, -4.1), P(12.6, 10.6, -9.), .3, D, 12); pbox(m, P, 13.6, 15.2, zb, 10.9, -7.5, -5.8, M['ac']); m.build(coll)
    # ---- white canopy over the passage, the two south-east blocks, blue sheet roof along the last one
    m = MB('EngWest_Links'); x0, x1, y0, y1 = 163.6, 171.5, -111., -101.; m.face([(x0, y0, 5.0), (x1, y0, 5.6), (x1, y1, 5.6), (x0, y1, 5.0)], D); m.face([(x0, y1, 4.95), (x1, y1, 5.55), (x1, y0, 5.55), (x0, y0, 4.95)], D)
    for y in np.arange(y0, y1 + .01, 1.): m.tube((x0, y, 4.93), (x1, y, 5.53), .05, D, 6)
    for y in (y0 + .2, (y0 + y1) / 2, y1 - .2): m.cyl(x0 + .25, y, .09, .09, 0, 4.95, D, 12); m.cyl(x1 - .25, y, .09, .09, 0, 5.5, D, 12)
    bl = M['bmet']; x0, x1, y0, y1 = 209., 227., -93.6, -89.3
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): P, L = line(a, b); facade(m, P, 0, L, 0, 3.4, W, [win(t, 1.9, 1.6, 1.4) for t in (np.arange(2., L - 1., 3.6) if L > 6 else ())], fr)
    m.face([(x0 - .2, y0, 4.3), (x1 + .3, y0, 4.3), (x1 + .3, y1 + .3, 3.4), (x0 - .2, y1 + .3, 3.4)], bl); m.face([(x0 - .2, y1 + .3, 3.36), (x1 + .3, y1 + .3, 3.36), (x1 + .3, y0, 4.26), (x0 - .2, y0, 4.26)], bl); [m.tube((x, y0, 4.33), (x, y1 + .3, 3.43), .03, bl, 4) for x in np.arange(x0, x1 + .2, .75)]
    m.face([(x1, y0, 3.4), (x1, y1, 3.4), (x1, y0, 4.3)], W); m.box(x1, x1 + 2.2, y0 + .4, y1 - .6, 0, 2.7, W); m.box(x1 - .1, x1 + 2.5, y0 + .2, y1 - .4, 2.7, 2.85, bl, bottom=True); m.build(coll)
    def band(lo, hi, low, pitch, e0=0., e1=0., door=()):      # glazed band from corner to corner, separate windows below
        def f(mb, P, L, z0, z1):
            n = max(2, round((L - e0 - e1) / 1.5)); w = (L - e0 - e1) / n; ops = [dict(t=e0 + w * (i + .5), z=(lo + hi) / 2, w=w - .001, h=hi - lo, glass=M['gb'], frame=fr, deep=.12, fw=.05, mull=(1, 2)) for i in range(n)]
            for t in np.arange(1.9 + pitch / 4, L - 1.2, pitch):
                if any(abs(t - u) < 2.6 for u in door): continue
                ops += [win(t, z, 1.7, 1.6) for z in low]
            ops += [dict(t=u, z=1.45, w=2.6, h=2.7, glass=M['gd'], frame=fd, deep=.2, fw=.08, mull=(4, 1), zs=[0, .8, 1]) for u in door]; facade(mb, P, 0, L, z0, z1, M['grey'], ops, fr); pbox(mb, P, 0, L, lo - .35, lo - .12, 0, .10, W); pbox(mb, P, 0, L, hi + .10, hi + .32, 0, .10, W)
            for u in door: pbox(mb, P, u - 2.2, u + 2.2, 3.1, 3.4, 0, 2.2, W); [pbox(mb, P, u + s * 1.9 - .16, u + s * 1.9 + .16, 0, 3.1, 1.75, 2.05, W) for s in (-1, 1)]; pbox(mb, P, u - 2.2, u + 2.2, 0, .1, 0, 2.3, E.granite)
        return f
    pun = lambda zs, pitch=3.9: lambda mb, P, L, z0, z1: facade(mb, P, 0, L, z0, z1, M['grey'], [win(t, z, 1.8, 1.7) for t in np.arange(2.4, L - 1.4, pitch) for z in zs], fr)
    c.bld('EngWest_SouthD', BLOCKD, HD, [band(7.4, 10.9, (2.2,), 4.6, .5, .0, (9.2,)), band(8.9, 10.9, (), 4., .0, 18.), pun((2.2, 6., 9.8)), pun((2.2, 6.), 5.)], stuff=6, lean=False, reg=False, par=.8)
    c.bld('EngWest_SouthE', BLOCKE, HE, [band(5.4, 7.2, (2.2,), 3.9), band(5.4, 7.2, (2.2,), 4.2, 0., 4.5, (8.2,)), pun((6.2,)), pun((2.2,))], stuff=5, lean=False, reg=False, par=.7)


def site(E, cS, cV):
    big = ('CG', 'CB', 'CP', 'CC', 'CM'); n = 0; polys = [(inset(q, -.5), inset(q, -1.6)) for q in FOOT]
    for o in list(cV.objects):
        if o.type != 'MESH' or o.data.users < 2: continue
        p = o.location[:2]
        if 105 < p[0] < 233 and -122 < p[1] < -30 and any(inside(p, b if o.data.name[:2] in big else a) for a, b in polys): bpy.data.objects.remove(o); n += 1
    print('engineering west: %d plants removed from the walls' % n)


def cameras(E):
    E.look('Campus_EngWest', (150., -113., 1.7), (131., -83.7, 7.), 24, (1600, 1000)); E.look('Campus_EngWestAir', (196., -26., 58.), (158., -84., 4.), 28, (1600, 1000)); E.look('Campus_EngWestStair', (152., -50., 14.), (131.9, -64., 13.2), 20, (1600, 1000))
