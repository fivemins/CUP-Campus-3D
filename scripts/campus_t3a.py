# 第三教学楼 Third Teaching Building. TRUE metres, scene frame, flat ground z = 0.
# Plan and heights: satellite outline + three solved drone frames (BV16G4y1Z7oD_0130/_0140/_0146, BV1Ke4y1s7Bp_0062; corners meet within 0.1-0.4 m).
# p07_02 was solved against the finished plan (residual a few px) and gave the hall front, sign, doors, struts, steps and the edge of the car park.
# Storeys are 4.16 m from an entrance level of +1.5 m: north wing 8, south wing 5, hall 2, gallery 3 + open white pergola on the roof terrace.
# Seen: everything facing east, both roofs, the east half of the south face of the north wing, the terrace (BV16G4y1Z7oD 01:58-02:09).
# 推测: 北翼北立面、南翼南立面、西侧各面的窗，西院两座平顶楼的立面，两道带圆孔挑板下面的样子。
import bpy, math, numpy as np
from kit2 import *
from kit import line
from campus_b import rc, inset
Z0, FL = 1.5, 4.16
Lv = lambda k: Z0 + FL * k
N_POLY = [(-157.2, -350.), (-149., -350.), (-149., -346.5), (-131., -346.5), (-131., -353.5), (-74.3, -353.5), (-73.5, -342.9), (-65.2, -339.4), (-65.2, -334.7), (-157.2, -334.7)]
N_LOW = rc(-149., -66., -334.7, -331.5)
S_POLY = [(-156.9, -431.6), (-81.3, -431.6), (-81.3, -428.), (-76.9, -428.), (-76.9, -412.5), (-131.5, -412.5), (-131.5, -419.5), (-149.3, -419.5), (-149.3, -414.5), (-156.9, -414.5)]
S_LOW = rc(-149., -89., -434.8, -431.6)
GLASS = [(-111.5, -412.5), (-111.5, -392.), (-110.9, -385.), (-109.3, -378.5), (-107.0, -372.4), (-105.2, -369.)]          # hall front, south to north
BRIDGE = [(-105.2, -369.), (-103., -365.6), (-98.6, -359.4), (-93., -353.5)]                                               # the glass band goes on to the north wing above an open passage
GAL = (-131.3, -125.7, -412.5, -353.5)
B1, B2, B3 = rc(-149., -131.3, -373.4, -357.5), rc(-149., -131.3, -402.8, -388.9), rc(-137.5, -131.3, -388.9, -373.4)
FOOT_XY = [(-99.4, -411.6), (-99.2, -400.), (-99.0, -390.), (-98.8, -381.), (-98.4, -373.5)]                               # lowest riser
LAND_XY = [(-108.3, -411.6), (-108.1, -400.), (-106.8, -390.), (-104.6, -381.), (-102.4, -373.5)]                          # edge of the landing
PWALL = [(-95.4, -373.1), (-95.4, -371.5), (-104.8, -367.9), (-104.8, -369.6)]                                             # stepped planter north of the steps
HALL = GLASS + [(-125.7, -366.8), (-125.7, -412.5)]
FOOT = [N_POLY, N_LOW, S_POLY, S_LOW, HALL, rc(*GAL), B1, B2, B3, FOOT_XY + LAND_XY[::-1], PWALL]


def _path(P, step=1.4):
    out = []
    for a, b in zip(P, P[1:]):
        n = max(1, round(math.dist(a, b) / step)); out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return out + [P[-1]]


def _norm(P):       # outward = right-hand side of the path
    N = []
    for i in range(len(P)):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; L = math.dist(a, b); N.append(((b[1] - a[1]) / L, -(b[0] - a[0]) / L))
    return N


def _mats(M):
    if 't3drum' in M: return
    M['t3hall'] = mat_glass('T3HallBlack', (.005, .008, .013), (.022, .032, .046), .22, .022, .10, .95)
    M['t3teal'] = mat_glass('T3Teal', (.010, .105, .125), (.040, .235, .255), .35, .03)
    M['t3drum'] = mat_tile('T3DrumTile', (.40, .375, .345), (.37, .345, .315), (.23, .215, .20), .30, .10, .008, .5, .5, streak=.06, blotch=.07)
    M['t3deck'] = mat_tile('T3Deck', (.36, .345, .32), (.32, .305, .285), (.22, .21, .20), .25, .25, .006, .85, streak=0, blotch=.18, speck=.08)
    M['t3white'] = mat_plain('T3WhitePaint', (.66, .66, .64), .55, var=.06)


def build(c, E):
    from campus_t3 import mats, _flat_roof, _lettering
    M, coll = mats(c), c.coll; _mats(M); R = np.random.default_rng(20261228); wall, wh = M['t3wall'], M['t3white']
    pair = lambda t, k, w=2.35: [dict(t=t + s * (w / 2 + .22), z=Lv(k) + 2.4, w=w, h=1.95, glass=M['t3win'], frame=M['t3frame'], mull=(3, 2), zs=[0, .72, 1], deep=.18, fw=.06, sill=M['cop']) for s in (-1, 1)]
    one = lambda t, k, w, h=1.95, z=2.4, **q: dict(t=t, z=Lv(k) + z, w=w, h=h, glass=q.pop('glass', M['t3win']), frame=q.pop('frame', M['t3frame']), **{**dict(mull=(3, 2), zs=[0, .72, 1], deep=.18, fw=.06, sill=M['cop']), **q})

    def face(m, A, B, z0, z1, ops=(), mat=None, bands=True, ac=True):
        P, L = line(A, B); facade(m, P, 0, L, z0, z1, mat or wall, list(ops), mat or wall, dirt=E.stM if mat is None else None)
        if z0 < .1: pbox(m, P, 0, L, -.2, .75, 0, .05, M['plinth'], skip='B')
        if bands:
            for k in range(1, 9):
                if z0 + .3 < Lv(k) < z1 - .2 and not any(o['z'] - o['h'] / 2 < Lv(k) < o['z'] + o['h'] / 2 and o['w'] > 2.6 for o in ops): pbox(m, P, 0, L, Lv(k) - .12, Lv(k) + .12, 0, .05, M['t3band'], skip='B')
        if ac:
            for o in ops:
                if o['w'] == 2.35 and R.random() < .22: t = o['t'] + R.uniform(-.5, .5); pbox(m, P, t - .42, t + .42, o['z'] - 1.75, o['z'] - 1.15, .08, .42, M['ac'])
        return P, L

    def diag(m, P, t0, t1, tops, dz=2.1, h=1.65):       # raking stair windows; t0 is the high end
        for zt in tops:
            q = lambda u, v, d: P(t0 + (t1 - t0) * u, zt - dz * u - h * v, d); f = [q(0, 1, .015), q(1, 1, .015), q(1, 0, .015), q(0, 0, .015)]; m.face(f if t1 > t0 else f[::-1], M['t3win'])
            for v in (0, .5, 1): m.tube(q(0, v, .03), q(1, v, .03), .035, M['t3alu'], 5)
            for u in np.linspace(0, 1, 8): m.tube(q(u, 0, .03), q(u, 1, .03), .028, M['t3alu'], 5)

    def box(m, poly, z0, z1, mat=None, top=None):
        for i in range(len(poly)): face(m, poly[i], poly[(i + 1) % len(poly)], z0, z1, (), mat, False, False)
        _flat_roof(m, poly, z1, .35, mat or wall, M['cop'], top or M['rg'])

    def pergola(m, x0, x1, y0, y1, zt, step=2.45, wide=.26, dp=.62):
        for y in (y0, y1): m.box(x0, x1, y - .3, y + .3, zt - .75, zt, wh, bottom=True)
        for x in np.arange(x0 + .15, x1, step): m.box(x - wide / 2, x + wide / 2, y0, y1, zt - dp, zt - .02, wh, bottom=True)

    def holed(m, x0, x1, y0, y1, z, n=8):               # projecting slab with a row of round openings (BV16G4y1Z7oD_0146)
        p = (x1 - x0) / n; r = min(p, y1 - y0) * .34; yc = (y0 + y1) / 2; K = 24
        for i in range(n):
            a, b, xc = x0 + p * i, x0 + p * (i + 1), x0 + p * (i + .5); ring = [(xc + r * math.cos(2 * math.pi * k / K), yc + r * math.sin(2 * math.pi * k / K)) for k in range(K)]
            def rim(q): dx, dy = q[0] - xc, q[1] - yc; s = min((b - xc) / max(abs(dx), 1e-6), (y1 - yc) / max(abs(dy), 1e-6)); return (xc + dx * s, yc + dy * s)
            for k in range(K):
                u, v = ring[k], ring[(k + 1) % K]; U, V = rim(u), rim(v); m.face([(*u, z), (*U, z), (*V, z), (*v, z)], M['cop'])
                if abs(U[0] - V[0]) > 1e-4 and abs(U[1] - V[1]) > 1e-4: m.face([(*U, z), (b if U[0] > xc and V[0] > xc else a, y1 if U[1] > yc else y0, z), (*V, z)], M['cop'])
                m.face([(*u, z), (*v, z), (*v, z - .6), (*u, z - .6)], wall)
            m.face([(a, y0, z - .6), (b, y0, z - .6), (b, y1, z - .6), (a, y1, z - .6)], M['rg'])

    # ------------------------------------------------ north wing, 8 storeys
    m = MB('Teaching3_N'); H = 36.5; p = N_POLY; f8 = range(8)
    face(m, p[0], p[1], 0, H, [one(4.1, k, 2.4) for k in f8]); face(m, p[1], p[2], 0, H)
    P, L = face(m, p[2], p[3], 0, H, [o for k in f8 for t in (3.6,) for o in pair(t, k)] + [one(9.4, k, 2.2) for k in f8]); diag(m, P, 17.4, 12.2, [Lv(k) + 4.0 for k in range(3, 8)])
    face(m, p[3], p[4], 0, H)
    bays = (23.7, 31.2, 38.3, 45.7, 53.)
    ops = [o for t in bays for k in f8 if not (t in (31.2, 38.3) and k in (1, 2)) for o in pair(t, k)] + [o for k in range(4, 9) for o in pair(8.2, k, 1.45)] + [dict(t=2.75, z=15.6, w=4.4, h=3.1, glass=M['t3win'], frame=wh, mull=(5, 3), deep=.12, fw=.05)]
    P, L = line(p[4], p[5]); facade(m, P, 0, 21.4, 0, 40.4, wall, [o for o in ops if o['t'] < 21.], wall, dirt=E.stM); facade(m, P, 21.4, L, 0, H, wall, [o for o in ops if o['t'] > 21.], wall, dirt=E.stM)
    for k in range(1, 9): pbox(m, P, 0, L, Lv(k) - .12, Lv(k) + .12, 0, .05, M['t3band'], skip='B')
    pbox(m, P, 0, L, -.2, .75, 0, .05, M['plinth'], skip='B'); diag(m, P, 20.6, 15.4, [Lv(k) + 4.0 for k in range(4, 8)])
    for o in ops:
        if o['w'] == 2.35 and R.random() < .3: pbox(m, P, o['t'] - .42, o['t'] + .42, o['z'] - 1.75, o['z'] - 1.15, .08, .42, M['ac'])
    # east end: blank wall with small windows, open three-storey base with a white frame, raking black glass behind it
    zb = Lv(3); face(m, p[5], p[6], zb, H, [one(9., k, 2.2, 1.35, mull=(3, 2)) for k in range(3, 8)], ac=False)
    P, L = line(p[5], p[6]); facade(m, P, 0, 2.7, 0, zb, wall, [], wall); pbox(m, P, 0, 2.7, -.2, .75, 0, .05, M['plinth'], skip='B')
    for k in (1, 2): pbox(m, P, 0, 2.7, Lv(k) - .12, Lv(k) + .12, 0, .05, M['t3band'], skip='B'); pbox(m, P, 2.7, L + .3, Lv(k) - .35, Lv(k) + .25, -.6, .0, wh)
    for t in (6.8, L - .05): pbox(m, P, t - .3, t + .3, -.05, zb, -.6, .0, wh)
    a, b = (-84.5, -350.8), (-65.5, -339.75); Q, LQ = line(a, b); m.face([Q(0, 0, 0), Q(LQ, 0, 0), Q(LQ, zb, 0), Q(0, zb, 0)], M['t3hall'])
    for z in np.arange(1.1, zb, 1.05): pbox(m, Q, 0, LQ, z - .035, z + .035, 0, .06, M['t3alu'])
    m.face([(-84.5, -350.8, zb), (-65.2, -339.4, zb), (-73.5, -342.9, zb), (-74.1, -350.8, zb)], wh); m.face([(-84.5, -350.8, 0), (-74.1, -350.8, 0), (-74.1, -350.8, zb), (-84.5, -350.8, zb)][::-1], wall)
    P, L = line(p[6], p[7]); teal = [dict(t=L / 2, z=39.8 - FL * i - 1.85, w=7.7, h=3.7, glass=M['t3teal'], frame=M['t3alu'], mull=(7, 2), zs=[0, .42, 1], deep=.95, fw=.05, reveal=wh) for i in range(6)]
    facade(m, P, 0, L, zb, 40., wh, teal, wh)
    for o in teal: z = o['z'] - 1.85; handrail(m, [P(o['t'] - 3.8, z, -.12), P(o['t'] + 3.8, z, -.12)], wh, 1.15, .035, 3)
    P, L = face(m, p[7], p[8], 0, 41.9, [dict(t=2.4, z=40.1 - FL * i - 1.8, w=2.75, h=3.6, glass=M['t3win'], frame=M['t3alu'], mull=(4, 4), deep=.2, fw=.05) for i in range(9)], wh, False, False)
    for t in (.35, L - .3): pbox(m, P, t - .3, t + .3, 0, 41.9, 0, .28, wh)
    face(m, p[8], p[9], 26.5, H, [o for t in np.arange(12., 88., 7.5) for k in (6, 7) for o in pair(float(t), k)]); face(m, p[9], p[0], 0, H, [one(t, k, 2.4) for t in (4.2, 11.) for k in f8])
    face(m, (-149., -334.7), (-157.2, -334.7), 0, 26.5, [one(4.1, k, 2.4) for k in range(6)])
    zr = _flat_roof(m, p, H, 1.6, wall, M['cop'], M['rg'])
    box(m, rc(-131., -109.6, -353.5, -345.9)[1:] + rc(-131., -109.6, -353.5, -345.9)[:1], zr, 40.4); box(m, [(-82.2, -342.3), (-73.4, -342.3), (-65.2, -339.1), (-65.2, -334.7), (-82.2, -334.7)], zr, 41.9, wh)
    m.prism([(-82.3, -347.), (-81.6, -347.5), (-64.9, -339.7), (-65.2, -338.6), (-73.4, -341.9), (-82.2, -341.9)], 39.8, 40.3, wh, M['rg'], bottom=True); m.box(-82.6, -81.9, -346.9, -346.2, zr, 39.8, wh)     # canopy over the glazed bay
    pergola(m, -134.6, -82.2, -345.9, -335.3, 39.9)
    for x in np.arange(-82.4 - 7.5, -110., -7.5): m.box(x - .35, x + .35, -346.25, -345.55, zr, 39.3, wh)
    for x in np.arange(-82.4, -135., -7.5): m.box(x - .35, x + .35, -335.65, -334.95, zr, 39.3, wh)
    for x, y, h in ((-104., -350., 1.7), (-92., -349.6, 1.2), (-88., -351.6, 2.2)): m.tube((x, y, zr), (x, y, zr + h), .06, M['fr'], 8)
    q = N_LOW; zt = 29.1; bx = [float(t) for t in np.arange(6., 80., 7.5)]
    face(m, q[1], q[2], 0, zt); face(m, q[2], q[3], 0, zt, [o for t in bx for k in range(6) for o in pair(t, k)]); face(m, q[3], q[0], 0, zt); holed(m, -149., -66., -334.7, -331.5, zt, 11)
    m.build(coll)

    # ------------------------------------------------ south wing, 5 storeys (p07_02)
    m = MB('Teaching3_S'); H = 24.3; p = S_POLY; f5 = range(5); sx = lambda x: x + 156.9
    face(m, p[0], p[1], 18.1, H, [o for x in np.arange(-145., -90., 7.5) for o in pair(sx(float(x)), 4)]); face(m, (-156.9, -431.6), (-149., -431.6), 0, 18.1, [one(4., k, 2.4) for k in range(4)]); face(m, (-89., -431.6), (-81.3, -431.6), 0, 18.1)
    face(m, p[1], p[2], 0, H); face(m, p[2], p[3], 0, H)
    face(m, p[3], p[4], 0, H, [one(6.5, k, 2.6, 2.2) for k in f5])
    ops = [o for t in (7.6, 15.3, 23., 30.6, 38.3) for k in f5 if not (t > 35. and k < 2) for o in pair(t, k)] + [dict(t=2.05, z=Lv(k) + 2.05, w=3., h=3.3, glass=M['t3win'], frame=M['t3frame'], mull=(4, 4), deep=.18, fw=.055) for k in range(1, 5)]
    ops += [dict(t=2.05, z=1.4, w=2.6, h=2.6, glass=M['gd'], frame=M['t3alu'], mull=(2, 1), deep=.4, fw=.07)] + [dict(t=52., z=15.6, w=4.0, h=3.1, glass=M['t3win'], frame=wh, mull=(5, 3), deep=.12, fw=.05)]
    P, L = face(m, p[4], p[5], 0, H, ops); diag(m, P, 43.2, 48.9, [Lv(k) + 5.45 for k in (4, 3, 2)]); pbox(m, P, .3, 3.9, 2.95, 3.2, 0, 1.3, wh)       # door canopy; the board above it is not legible
    facade(m, P, 41.4, 49.8, H, 28.6, wall, [dict(t=48.6, z=26.2, w=.8, h=1.3, glass=M['t3win'], frame=M['t3frame'], mull=(1, 2), deep=.15)], wall)
    face(m, p[5], p[6], 0, H, [one(3.5, k, 2.) for k in f5]); face(m, p[6], p[7], 0, H, [o for t in (4.5, 12.5) for k in f5 for o in pair(t, k)]); face(m, p[7], p[8], 0, H)
    face(m, p[8], p[9], 0, H, [one(3.8, k, 4.6, 1.8) for k in f5]); face(m, p[9], p[0], 0, H, [one(t, k, 2.4) for t in (4.3, 12.6) for k in f5])
    zr = _flat_roof(m, p, H, 1.6, wall, M['cop'], M['rg'])
    q = rc(-126.7, -118.3, -419.8, -412.5); box(m, q, zr, 28.6)
    pergola(m, -149., -81.3, -431.3, -423.2, 27.5); face(m, (-81.3, -431.6), (-81.3, -422.9), H, 27.5, (), None, False, False); face(m, (-81.75, -422.9), (-81.75, -431.6), zr, 27.5, (), None, False, False)
    for x in np.arange(-88.8, -149.5, -7.5):
        for y in (-431.3, -423.2): m.box(x - .35, x + .35, y - .32, y + .32, zr, 26.9, wh)
    for x, h in ((-80., 5.0), (-104., 4.4)):       # aerials (p07_02)
        m.tube((x, -414., zr), (x, -414., zr + h), .035, M['fr'], 6)
        for z in (.4, .9, 1.4): m.tube((x - .7, -414., zr + h - z), (x + .7, -414., zr + h - z), .016, M['fr'], 4)
    q = S_LOW; face(m, q[0], q[1], 0, 20.2, [o for i in range(8) for k in range(4) for o in pair(3.75 + 7.5 * i, k)]); face(m, q[1], q[2], 0, 20.2); face(m, q[3], q[0], 0, 20.2); holed(m, -149., -89., -434.8, -431.6, 20.2)
    m.build(coll)

    # ------------------------------------------------ entrance hall: black glass, bent in plan, going on as a bridge to the north wing
    m = MB('Teaching3_Hall'); zt = 11.6; rows = [2.6, 3.9, 7.75, 9.1, 10.35]; ys = lambda y: next(s for s in np.arange(0, 60, .05) if at(s)[1] >= y)
    def at(s, W=GLASS):
        for a, b in zip(W, W[1:]):
            l = math.dist(a, b)
            if s <= l or b == W[-1]: u = s / l; return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
            s -= l
    def skin(W, z0, bands, back=0.):
        D = _path(W); N = _norm(D); T = lambda i, z, d=0.: (D[i][0] + N[i][0] * d, D[i][1] + N[i][1] * d, z)
        for i in range(len(D) - 1):
            zz = [z0] + [z for z in bands if z > z0 + .3] + [zt]
            for a, b in zip(zz, zz[1:]): m.face([T(i, a), T(i + 1, a), T(i + 1, b), T(i, b)], M['t3hall'])
            for z in zz[1:]: e = .10 if z == zt else .04; m.face([T(i, z - e, .06), T(i + 1, z - e, .06), T(i + 1, z + e, .06), T(i, z + e, .06)], M['t3alu']); m.face([T(i, z + e, .06), T(i + 1, z + e, .06), T(i + 1, z + e, -.3 if z == zt else 0), T(i, z + e, -.3 if z == zt else 0)], M['t3alu']); m.face([T(i + 1, z - e, .06), T(i, z - e, .06), T(i, z - e, 0), T(i + 1, z - e, 0)], M['t3alu'])
            m.tube(T(i, z0, .01), T(i, zt, .01), .022, M['fd'], 4); m.face([T(i + 1, 10.4, -.3), T(i, 10.4, -.3), T(i, zt, -.3), T(i + 1, zt, -.3)], wh)
            if back: m.face([T(i + 1, z0, -back), T(i, z0, -back), T(i, zt, -back), T(i + 1, zt, -back)], M['t3hall']); m.face([T(i, 10.4, 0), T(i + 1, 10.4, 0), T(i + 1, 10.4, -back), T(i, 10.4, -back)], M['rfd']); m.face([T(i + 1, z0, 0), T(i, z0, 0), T(i, z0, -back), T(i + 1, z0, -back)], wh)
        return D, N, T
    D, N, T = skin(GLASS, Z0, rows); m.face([(*q, 10.4) for q in GLASS] + [(-125.7, -366.8, 10.4), (-125.7, -412.5, 10.4)], M['rfd'])
    for i in range(len(D) - 1): m.face([T(i, 0), T(i + 1, 0), T(i + 1, Z0), T(i, Z0)], M['plinth'])
    skin(BRIDGE, 5.3, rows, 5.); q = at(7.5, BRIDGE), at(14.5, BRIDGE)
    for x, y in q: m.cyl(x - 1.2, y + .7, .28, .28, -.05, 5.3, wh, 20)
    P, L = line(GLASS[-1], (-125.7, -366.8)); facade(m, P, 0, L, 0, zt, wall, [dict(t=3.6, z=2.7, w=6., h=4.8, glass=M['t3win'], frame=wh, mull=(5, 3), deep=.12), dict(t=13., z=3.9, w=8., h=2., glass=M['t3win'], frame=M['t3frame'], mull=(6, 2), deep=.15), dict(t=13., z=8., w=8., h=2., glass=M['t3win'], frame=M['t3frame'], mull=(6, 2), deep=.15)], wall)
    # canopy hung from raking steel struts
    dc = 2.6
    for i in range(len(D) - 1):
        m.face([T(i, 5.85, 0), T(i, 5.85, dc), T(i + 1, 5.85, dc), T(i + 1, 5.85, 0)], M['t3alu']); m.face([T(i, 5.62, dc), T(i, 5.55, 0), T(i + 1, 5.55, 0), T(i + 1, 5.62, dc)], M['t3can']); m.face([T(i, 5.62, dc), T(i + 1, 5.62, dc), T(i + 1, 5.85, dc), T(i, 5.85, dc)], M['t3alu'])
    for i in (0, len(D) - 1): f = [T(i, 5.55, 0), T(i, 5.62, dc), T(i, 5.85, dc), T(i, 5.85, 0)]; m.face(f if i else f[::-1], M['t3alu'])
    def off(y, z, d, dy=0.):
        s = ys(y); (x0, y0), (x1, y1) = at(max(s - .3, 0)), at(s + .3); l = math.dist((x0, y0), (x1, y1)); tx, ty = (x1 - x0) / l, (y1 - y0) / l; x, yy = at(s); return (x + ty * d + tx * dy, yy - tx * d + ty * dy, z)
    for y in (-407., -399.6, -391.9, -384.6, -377.6, -371.2):
        for s in (-1.05, 1.05): m.tube(off(y, 5.85, 2.25, s), off(y, 8.35, .05), .055, M['t3alu'], 8)
    # two doors, LED strip above the left one, red letters standing on the canopy
    Pw, _ = line(GLASS[0], GLASS[1]); tw = lambda y: y + 412.5
    for y in (-402.1, -387.6):
        s = ys(y); a, b = at(s - 1.8), at(s + 1.8); Pd, Ld = line(a, b)
        for u, v, z0, z1 in ((0, .28, Z0, 4.3), (Ld - .28, Ld, Z0, 4.3), (.28, Ld - .28, 4.0, 4.3)): pbox(m, Pd, u, v, z0, z1, .02, .45, M['t3band'])
        pbox(m, Pd, .28, Ld - .28, Z0, 4., .02, .07, M['fd'])
        for i in range(4): w = (Ld - .56) / 4; pbox(m, Pd, .28 + w * i + .05, .28 + w * (i + 1) - .05, Z0 + .1, 3.85, .07, .09, M['gd']); m.tube(Pd(.28 + w * (i + (.85 if i % 2 == 0 else .15)), Z0 + .9, .14), Pd(.28 + w * (i + (.85 if i % 2 == 0 else .15)), Z0 + 1.6, .14), .018, M['t3alu'], 6)
    pbox(m, Pw, tw(-405.7), tw(-399.3), 4.62, 5.32, .02, .22, M['t3ledbg']); _lettering(E, Pw, tw(-402.5), 4.80, .235, '中国石油大学（北京）第三教学楼', .38, M['t3led'], coll, 'simhei.ttf', 1.03, .012)
    _lettering(E, Pw, tw(-397.4), 5.98, 2.3, '第三教学楼', 1.15, M['mottored'], coll, 'simhei.ttf', 1.12, .08)
    m.build(coll)
    m = MB('Teaching3Terrace'); n = 16; lerp = lambda W, u: (lambda s: at(s, W))(u * sum(math.dist(a, b) for a, b in zip(W, W[1:]))); C = [lerp(GLASS, i / n) for i in range(n + 1)]; A = [lerp(LAND_XY, i / n) for i in range(n + 1)]; B = [lerp(FOOT_XY, i / n) for i in range(n + 1)]
    st = 10; mix = lambda a, b, u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u); ris = Z0 / st
    for i in range(n):
        m.face([(*C[i], Z0), (*A[i], Z0), (*A[i + 1], Z0), (*C[i + 1], Z0)], E.paveg)
        for k in range(st):
            u, v = k / (st - 1), (k + 1) / (st - 1); z = Z0 - ris * k; a, b = mix(A[i], B[i], u), mix(A[i + 1], B[i + 1], u); m.face([(*a, z - ris if k < st - 1 else -.1), (*b, z - ris if k < st - 1 else -.1), (*b, z), (*a, z)], E.granite)
            if k < st - 1: c_, d = mix(A[i], B[i], v), mix(A[i + 1], B[i + 1], v); m.face([(*a, z - ris), (*c_, z - ris), (*d, z - ris), (*b, z - ris)], E.paveg)
    m.prism([(-111.5, -412.45), (-99.3, -412.45), (-99.4, -411.6), (-111.5, -411.6)], -.1, .5, E.granite, E.soil); m.prism([(-111.5, -412.45), (-108.3, -412.45), (-108.3, -411.6), (-111.5, -411.6)], .5, Z0, E.granite, E.paveg)
    for i, (z, z1) in enumerate(((1.15, 1.75), (1.75, 2.35), (2.35, 3.0))):       # planter stepping up along the north end of the steps
        u, v = i / 3, (i + 1) / 3; q = [mix(PWALL[0], PWALL[3], u), mix(PWALL[1], PWALL[2], u), mix(PWALL[1], PWALL[2], v), mix(PWALL[0], PWALL[3], v)]; q = q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]; m.prism(q, -.1, z, M['cop'], E.soil)
    for y in (-396.6, -392.4, -382.6, -377.4):
        x, yy, _ = off(y, 0, 1.1); m.box(x - .32, x + .32, yy - .85, yy + .85, Z0, Z0 + .55, M['t3planter'], E.soil)
    m.build(coll)

    # ------------------------------------------------ gallery with the roof terrace and white pergola, glazed stair drum, west blocks
    m = MB('Teaching3_Gallery'); x0, x1, y0, y1 = GAL; zf = Lv(3); cy = [y0 + .7 + (y1 - y0 - 1.4) * i / 8 for i in range(9)]; mid = [(a + b) / 2 for a, b in zip(cy, cy[1:])]
    face(m, (x1, y0), (x1, y1), 0, zf, [dict(t=y - y0, z=12.05, w=6.1, h=2.6, glass=M['t3win'], frame=wh, mull=(7, 2), zs=[0, .72, 1], deep=.2, fw=.05) for y in mid if not -367. < y < -360.] + [dict(t=mid[-1] - y0, z=Lv(k) + 2.2, w=6.1, h=2.4, glass=M['t3win'], frame=wh, mull=(5, 2), deep=.2) for k in (0, 1)], wh, False, False)
    face(m, (x0, y1), (x0, y0), 0, zf, [dict(t=y1 - y, z=Lv(k) + 2.2, w=4.4, h=2.2, glass=M['t3win'], frame=wh, mull=(5, 2), deep=.2) for y in (mid[0], mid[-1]) for k in range(3) if abs(y1 - y - 4) < 60], wh, False, False)
    m.face([(x0, y0, zf), (x1, y0, zf), (x1, y1, zf), (x0, y1, zf)], M['t3deck'])
    for y in cy:
        for x in (x0 + .35, x1 - .35): m.box(x - .33, x + .33, y - .33, y + .33, zf, 18.6, wh); m.box(x - .42, x + .42, y - .42, y + .42, zf, zf + .5, M['cop'])
        m.box(x1, x1 + .12, y - .33, y + .33, 10.4, zf, wh)
    for x in (x0 + .35, x1 - .35): m.box(x - .25, x + .25, y0, y1, 18.5, 19.2, wh, bottom=True)
    for y in np.arange(y0 + .7, y1, (y1 - y0 - 1.4) / 24): m.box(x0 + .1, x1 + .1, y - .13, y + .13, 18.75, 19.4, wh, bottom=True)
    m.box(x1 - .22, x1, y0, y1, zf, zf + .4, wh, M['cop'])
    for a, b in zip(cy, cy[1:]): handrail(m, [(x1 - .11, a + .4, zf + .4), (x1 - .11, b - .4, zf + .4)], wh, .8, .028, 2)
    # drum: straight tiled flank to the east, glazed round nose to the south (BV1vf4y1q7s8_0105, BV16G4y1Z7oD_0119)
    xa, xb, yn, r = -120.9, -116.3, -375.3, 2.3; xc = (xa + xb) / 2; zd = 19.4; dr = M['t3drum']
    P, L = line((xb, yn), (xb, -364.5)); facade(m, P, 0, L, 10.4, zd, dr, [dict(t=4.3, z=z, w=2.4, h=1.9, glass=M['t3win'], frame=wh, mull=(3, 2), deep=.15) for z in (12.2, 16.9)], dr); face(m, (xb, -364.5), (xa, -364.5), 10.4, zd, (), dr, False, False); face(m, (xa, -364.5), (xa, yn), 10.4, zd, (), dr, False, False)
    ang = np.linspace(math.pi, 2 * math.pi, 19); q = [(xc + r * math.cos(a), yn + r * math.sin(a)) for a in ang]
    for i, (a, b) in enumerate(zip(q, q[1:])):
        g = i < 13; zs = [10.4, 10.75, 12.0, 13.25, 14.5, 15.75, 17.0, 18.3, zd] if g else [10.4, zd]
        for j, (u, v) in enumerate(zip(zs, zs[1:])): m.face([(*a, u), (*b, u), (*b, v), (*a, v)], dr if not g or j in (0, 7) else M['t3win'])
        if g:
            m.tube((*a, 10.75), (*a, 18.3), .03, M['t3alu'], 5)
            for z in zs[1:8]: m.tube((*a, z), (*b, z), .03, M['t3alu'], 5)
    cap = q + [(xb, -364.5), (xa, -364.5)]; m.prism([(x, y) for x, y in cap], zd, zd + .22, M['cop'], M['rg'])
    q = rc(-125.7, -117., -366.8, -360.5)
    for i in (0, 1, 2):
        a, b = q[i], q[(i + 1) % 4]; P, L = line(a, b); facade(m, P, 0, L, 0, zf, wh, [dict(t=L / 2, z=Lv(k) + 2.05, w=L - .8, h=3.5, glass=M['t3win'], frame=wh, mull=(max(3, round(L / 1.2)), 3), deep=.15, fw=.05) for k in range(3) if i or k > 1], wh)
    m.face([(*v, zf) for v in q], M['rg'])
    for B_ in (B1, B2):                                 # flat-roofed blocks round the west court, roofs paved at terrace level
        for i in range(4):
            a, b = B_[i], B_[(i + 1) % 4]; L = math.dist(a, b); nn = int((L - 2.) // 6.4)
            if i != 1: face(m, a, b, 0, zf + 1., [o for j in range(nn) for k in range(3) for o in pair(L / 2 + (j - (nn - 1) / 2) * 6.4, k, 1.9)], wh, False, False)
        m.face([(*v, zf) for v in B_], M['t3deck']); w = inset(B_, .25)
        for i in (0, 2, 3): j = (i + 1) % 4; m.face([(*w[j], zf), (*w[i], zf), (*w[i], zf + 1.), (*w[j], zf + 1.)], wh); m.face([(*B_[i], zf + 1.), (*B_[j], zf + 1.), (*w[j], zf + 1.), (*w[i], zf + 1.)], M['cop'])
        for i in range(3): x = B_[0][0] + 4. + 4.6 * i; m.cyl(x, B_[0][1] + 5., .09, .09, zf, zf + 1.6, M['fd'], 10)
    face(m, B3[3], B3[0], 0, zf + .3, [one(t, k, 2.4) for t in (4., 11.) for k in range(3)], wh, False, False); m.face([(*v, zf + .02) for v in B3], M['t3deck'])
    for y in np.arange(-402.4, -357.4, 7.45): m.box(-152.6, -152.1, y - .25, y + .25, -.05, zf, wh); m.box(-152.4, -149., y - .15, y + .15, zf - .6, zf, wh, bottom=True)
    m.box(-152.6, -152.1, -402.65, -357.45, zf - .7, zf, wh, bottom=True)
    m.build(coll)
