# 化工楼 B 座与提高采收率研究院 Chemistry building B and the oil recovery institute: two square blocks at 45 degrees joined by a round hall; ribbon windows, glass pyramids, stair boxes, exhaust ducts. TRUE metres, ground z = 0.
# Plan: Esri Wayback 2022-2026, moved (+1.5, +2 + LEAN x height). Which half is B: official map (B = north-east, institute = south-west).
# South-west side: official drone film BV16G4y1Z7oD, 79.5 s: four rows of dark ribbon windows, high plain band on top, bands running round the hall, white ribs on the pyramids, two small windows in the stair box of B, large bent duct.
# South-east side and the glazed east half of the hall: official 3D map (a drawing), checked with the oblique Esri image of 2025-04 (bands, dark glass).
# Heights: storey 4.0 m, coping 17.6 +-1 m (film camera of campus_ew / campus_pe with the same correction), pyramid tops 20.4, stair boxes 21.0 / 21.3.
# 推测: 底层、门、西侧两处圆头雨篷的高度和用途（影像里只见轮廓）、北立面、圆厅东侧的门和花池。
import bpy, math, numpy as np
from kit2 import *
from kit import line, arc
from campus_b import rc, rr, inside, inset
H, FL, PAR = 17.6, 4.0, .9
B_ = [(187.4, 76.4), (204., 59.8), (220.6, 76.4), (204., 93.)]      # W, S, E, N corners
R_ = [(187., 42.65), (204., 25.7), (221., 42.65), (204., 59.6)]
DC, DR = (203.5, 60.9), 7.3
def _cut(q, k, d):
    """polygon with corner k cut off, d metres along both edges: the round hall covers the corner"""
    p = np.array(q[k], float); f = lambda j: tuple(p + (np.array(q[j % 4]) - p) / math.dist(q[j % 4], p) * d); return [v for i, c in enumerate(q) for v in ((f(k - 1), f(k + 1)) if i == k else (c,))]
BB, RR = _cut(B_, 1, 8.), _cut(R_, 3, 6.4)
DISC = [(DC[0] + DR * math.cos(t), DC[1] + DR * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
FOOT = [B_, R_, DISC]
PLANTER = (218., 59., 2.6)


def _arcs():
    """angle ranges (from south, east positive) of the hall that are not covered by the blocks: east, west"""
    a = np.linspace(-math.pi, math.pi, 1441); f = [not inside((DC[0] + (DR + .02) * math.sin(u), DC[1] - (DR + .02) * math.cos(u)), BB) and not inside((DC[0] + (DR + .02) * math.sin(u), DC[1] - (DR + .02) * math.cos(u)), RR) for u in a]
    e = [u for u, k in zip(a, f) if k and u > 0]; w = [u for u, k in zip(a, f) if k and u < 0]; return (min(e), max(e)), (min(w), max(w))


def build(c, E):
    M, coll = c.M, c.coll; W, fd, D = M['white'], M['fd'], M['duct']; r = np.random.default_rng(3119); zs = [1.75 + FL * k for k in range(4)]; zr = H - PAR
    def rib(t0, t1, z, g='gd'): return dict(t=(t0 + t1) / 2, z=z, w=t1 - t0, h=1.8, glass=M[g], frame=fd, deep=.16, fw=.06, mull=(max(1, round((t1 - t0) / 1.25)), 1), zs=[0, .66, 1])
    def wall(m, P, L, ops, p=.22):
        facade(m, P, 0, L, 0, H, W, ops, fd); pbox(m, P, 0, L, 0, .45, 0, .05, M['grey'])
        for z in zs: pbox(m, P, 0, L, z - .98, z - .90, 0, .07, M['grey']); pbox(m, P, 0, L, z + .92, z + .98, 0, .05, M['grey'])
        for z in zs[1:]:
            for t in np.arange(1.6, L - 1.2, 3.75):
                if r.random() < p: c.acunit(m, P, t, z - 1.95)
    def coping(m, P, a, b, seg=0):
        pbox(m, P, a, b, zr, H, -.28, -.002, W, seg=seg); pbox(m, P, a, b, H, H + .1, -.34, .06, M['cop'], seg=seg)
    def block(name, q, plain, doors_at):
        m = MB(name); n = len(q)
        for i in range(n):
            P, L = line(q[i], q[(i + 1) % n])
            if i == plain: continue      # inside the round hall
            t = doors_at.get(i); ops = []
            for k, z in enumerate(zs):
                if k == 0 and t: ops += [rib(.5, t - 2.2, z), dict(t=t, z=1.35, w=3.0, h=2.5, glass=M['gd'], frame=fd, deep=.2, fw=.08, mull=(4, 1), zs=[0, .82, 1]), rib(t + 2.2, L - .5, z)] if t > 3.4 else [dict(t=t, z=1.35, w=3.0, h=2.5, glass=M['gd'], frame=fd, deep=.2, fw=.08, mull=(4, 1), zs=[0, .82, 1]), rib(t + 2.2, L - .5, z)]
                else: ops.append(rib(.5, L - .5, z))
            wall(m, P, L, ops); coping(m, P, 0, L)
        m.prism(q, zr - .25, zr, M['cop'], M['rg'], bottom=False); return m
    iB, iR = BB.index(_cut(B_, 1, 8.)[1]), 3
    mB = block('ChemB_Block', BB, iB, {0: 7.6}); mR = block('ChemB_Recovery', RR, iR, {4: 14.0})      # 20.4 m from the uncut corner, as the canopy
    # ---- round hall: bands of windows on the west, glass on the east, plain band on top of both
    m = MB('ChemB_Hall'); A = arc(*DC, DR); (e0, e1), (w0, w1) = _arcs(); seg = .55
    a, b = w0 * DR, w1 * DR; facade(m, A, a, b, 0, H, W, [rib(a + .15, b - .15, z) for z in zs], fd, seg=seg)
    for z in zs: pbox(m, A, a, b, z - .98, z - .90, 0, .06, M['grey'], seg=seg)
    coping(m, A, a, b, seg)
    a, b = e0 * DR, e1 * DR; k = max(4, round((b - a) / 1.3)); facade(m, A, a, b, 0, H, W, [dict(t=(a + b) / 2, z=7.75, w=b - a - .3, h=14.5, glass=M['gb'], frame=M['fr'], deep=.1, fw=.06, mull=(k, 8))], M['fr'], seg=seg); coping(m, A, a, b, seg)
    mid = (a + b) / 2; pbox(m, A, mid - 1.7, mid + 1.7, 0, 2.9, -.05, .12, fd, seg=seg); pbox(m, A, mid - 1.5, mid + 1.5, .1, 2.6, .12, .16, M['gd'], seg=seg); pbox(m, A, mid - 2.3, mid + 2.3, 3.0, 3.25, 0, 1.5, W, seg=seg); pbox(m, A, mid - 2.1, mid + 2.1, 0, .12, 0, 1.6, E.granite, seg=seg)
    m.prism(DISC, zr - .22, zr + .02, M['cop'], M['rg']); m.build(coll)
    # ---- glass pyramids on kerbs, white ribs on every face
    for m, cx, cy in ((mB, 203.5, 75.5), (mR, 203.5, 42.1)):
        q = rr(cx, cy, 11.4, 11.4, 45); zb, zt = H + .3, 20.4; ap = np.array([cx, cy, zt]); m.prism(q, zr, zb, W); m.prism(inset(q, .12), zb, zb + .02, M['sky'])
        for i in range(4):
            u, v = np.array([*q[i], zb + .02]), np.array([*q[(i + 1) % 4], zb + .02]); m.face([tuple(u), tuple(v), tuple(ap)], M['sky']); m.tube(tuple(u), tuple(ap), .09, D, 6); m.tube(tuple(u), tuple(v), .07, D, 6); o = (u + v) / 2
            for s in np.linspace(0, 1, 15)[1:-1]: p = u + (v - u) * s; f = 1 - abs(2 * s - 1); e = p + (ap - o) * f; m.tube(tuple(p + [0, 0, .03]), tuple(e + [0, 0, .03]), .035, D, 5)
    # ---- stair boxes
    for m, cx, cy, zt, wn in ((mB, 210.8, 72.6, 21.0, True), (mR, 210.7, 45.7, 21.3, False)):
        q = rr(cx, cy, 5.4, 5.4, 45); q = q[min(range(4), key=lambda i: q[i][0]):] + q[:min(range(4), key=lambda i: q[i][0])]
        for i in range(4):
            P, L = line(q[i], q[(i + 1) % 4]); ops = [dict(t=L * f, z=zt - 1.75, w=1.0, h=1.3, glass=M['gd'], frame=fd, deep=.12, fw=.06, mull=(1, 1)) for f in (.3, .66)] if wn and i == 0 else [dict(t=L / 2, z=zr + 1.1, w=1.0, h=2.1, glass=M['gd'], frame=fd, deep=.1, fw=.07, mull=(1, 1))] if i == 3 else []
            facade(m, P, 0, L, zr, zt, W, ops, fd)
        m.prism(inset(q, -.12), zt, zt + .15, M['cop'], M['rg'], bottom=True)
    # ---- ducts over the parapets, fans, the large bent duct beside the west corner of B
    P, L = line(R_[1], R_[2]); c.ducts(mR, P, (4.5, 9.4, 13.2, 18.), 14.9, H, .28, 2.4); P, L = line(R_[0], R_[1]); c.ducts(mR, P, (13.8,), 14.9, H, .3, 2.); P, L = line(B_[1], B_[2]); c.ducts(mB, P, (L - 2.2,), 14.9, H, .3, 2.)
    P, L = line(B_[0], B_[1]); t = 4.; pts = [P(t, .2, .62), P(t, H - .6, .62), P(t, H + .35, .45), P(t, H + .85, -.3), P(t, H + .85, -2.4)]; [mB.tube(u, v, .42, D, 14) for u, v in zip(pts, pts[1:])]; [mB.ball(*p, .42, D, 12) for p in pts[1:4]]; pbox(mB, P, t - .8, t + .8, zr, H + 1.5, -4.2, -2.4, D); [pbox(mB, P, t - .5, t + .5, z, z + .1, 0, .7, fd) for z in np.arange(2., H - 1, 4.)]
    for m, cx, cy in ((mB, 195., 79.5), (mB, 204., 86.5), (mR, 196., 47.5), (mR, 214.5, 38.)): m.box(cx - .7, cx + .7, cy - .7, cy + .7, zr, zr + 1.1, D)
    mB.build(coll); mR.build(coll)
    # ---- round-ended canopies on the west side, one for each block
    m = MB('ChemB_Canopies')
    def canopy(q0, q1, t, w, d1, z=3.9):
        P, L = line(q0, q1); hw = w / 2; O = [(t - hw, 0.), (t + hw, 0.)] + [(t + hw * math.cos(a), d1 - hw + hw * math.sin(a)) for a in np.linspace(0, math.pi, 17)]; pt = lambda p, z: P(p[0], z, p[1])
        m.face([pt(p, z + .3) for p in O][::-1], D); m.face([pt(p, z) for p in O], W); n = len(O)
        for i in range(n): m.face([pt(O[(i + 1) % n], z), pt(O[i], z), pt(O[i], z + .42), pt(O[(i + 1) % n], z + .42)], W); m.face([pt(O[i], z), pt(O[(i + 1) % n], z), pt(O[(i + 1) % n], z + .42), pt(O[i], z + .42)], W)
        for d in np.arange(.9, d1 - hw, .9): m.tube(P(t - hw, z + .36, d), P(t + hw, z + .36, d), .05, W, 5)
        for u, d in ((t - hw + .3, d1 - hw), (t + hw - .3, d1 - hw), (t - hw + .3, .8), (t + hw - .3, .8)): x, y, _ = P(u, 0, d); m.cyl(x, y, .14, .14, 0, z, W, 16)
        pbox(m, P, t - hw, t + hw, 0, .15, 0, d1 - hw, E.granite)
    canopy(B_[0], B_[1], 7.6, 3.8, 7.6); canopy(R_[3], R_[0], 20.4, 2.8, 4.6); m.build(coll)


def site(E, cS, cV):
    from kit import inst
    big = ('CG', 'CB', 'CP', 'CC', 'CM'); n = 0; walls = [(inset(q, -.6), inset(q, -1.9)) for q in (B_, R_)]; can = [[(188.3, 62.5), (194.9, 69.1), (191.6, 72.4), (184.9, 65.8)], [(186.5, 45.8), (190.6, 49.6), (187.6, 53.2), (183.2, 49.2)]]
    for o in list(cV.objects):
        if o.type != 'MESH' or o.data.users < 2: continue
        p, k = o.location[:2], o.data.name; b = k[:2] in big
        if 178 < p[0] < 232 and 18 < p[1] < 100 and (any(inside(p, w[1] if b else w[0]) for w in walls) or math.dist(p, DC) < DR + (2.2 if b else .8) or any(inside(p, inset(q, -1.2 if b else 0)) for q in can) or math.dist(p, PLANTER[:2]) < PLANTER[2] + (1.2 if b else .3)): bpy.data.objects.remove(o); n += 1
    g = MB('ChemB_Planter'); x, y, q = PLANTER; ker = bpy.data.materials['CapPale']; cir = lambda r, z: [(x + r * math.cos(t), y + r * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    a, b, c_, d = cir(q, .45), cir(q - .32, .45), cir(q, -.06), cir(q - .32, .2)
    for i in range(40): j = (i + 1) % 40; g.face([a[i], a[j], b[j], b[i]], ker); g.face([c_[i], c_[j], a[j], a[i]], ker); g.face([b[i], b[j], d[j], d[i]], ker)
    g.face(cir(q - .32, .25), bpy.data.materials['LawnGreen']); g.build(cS)
    low = sorted({o.data.name for o in cV.objects if o.data and o.data.name.startswith('Shrub')}); r = np.random.default_rng(3120)
    for u in np.linspace(0, 2 * math.pi, 7, endpoint=False) if low else (): inst(bpy.data.meshes[low[int(r.integers(len(low)))]], cV, x + 1.35 * math.cos(u), y + 1.35 * math.sin(u), .22, rz=r.uniform(0, 6.28), sc=(.6, .6, .6))
    print('chemistry B: %d plants removed from the walls' % n)


def cameras(E):
    E.look('Campus_ChemB', (229., 45.5, 2.2), (205.5, 64., 7.5), 18, (1600, 1000)); E.look('Campus_ChemBWest', (172., 57.5, 1.8), (199., 61.5, 8.), 18, (1600, 1000)); E.look('Campus_ChemBAir', (247., 12., 48.), (205., 60., 7.), 30, (1600, 1000))
