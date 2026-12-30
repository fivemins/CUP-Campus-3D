# 化工楼 C 座 Chemistry building C: long four-storey slab at 45 degrees, ribbon windows, hipped glass skylight, blue-roofed stair box on the link to building A, rows of exhaust ducts. TRUE metres, ground z = 0.
# Plan: Esri Wayback 2022-2026, moved (+1.5, +2 + LEAN x height). Film BV16G4y1Z7oD 79.5 s: south-east side (rows of windows with pale blinds, high plain band), south-west end (dark ribbons), skylight, stair box, round duct elbows on the north-west edge.
# Heights: same storey (4.0) and coping (17.6 +-1 m) as building B: both rows of windows and the coping give the same readings in the film. Skylight ridge 19.5, stair box 19.2.
# Glass canopy on the south-east side near the east corner: Esri image 2022-06. The road west of the building runs between it and the science college (Esri), so the old line was moved about 6 m west.
# 推测: 底层、门、西北立面、连接体的高度和窗、风管伸到墙外的长度。
import bpy, math, numpy as np
from kit2 import *
from kit import line
from campus_b import inside, inset
H, FL, PAR = 17.6, 4.0, .9
C_ = [(111., 41.4), (144.3, 75.4), (126.5, 92.4), (93.2, 58.4)]      # S, E, N, W corners
_sd = lambda s, d: ((s - d) / 2, (s + d) / 2)      # s = x + y, d = y - x: axes along the short and the long side
LINK = [_sd(219., -57.), _sd(230.4, -57.), _sd(230.4, -44.6), _sd(219., -44.6)]; HL = 13.6
BOX = [_sd(215.6, -56.), _sd(225.6, -56.), _sd(225.6, -46.5), _sd(215.6, -46.5)]
FOOT = [C_, LINK]
ROAD = [(101, 19), (87, 46), (85, 57), (104, 76), (110, 85.75)]
GEO = dict(chem=[ROAD])
_e, _n = np.array([33.3, 34.]) / math.hypot(33.3, 34.), np.array([-34., 33.3]) / math.hypot(33.3, 34.)
uv = lambda u, v: tuple(np.array(C_[0]) + _e * u + _n * v)      # u from the south corner along the south-east wall, v inwards


def build(c, E):
    M, coll = c.M, c.coll; W, fd, D = M['white'], M['fd'], M['duct']; r = np.random.default_rng(3131); zs = [1.75 + FL * k for k in range(4)]; zr = H - PAR; m = MB('ChemC_Block')
    blind = mat_plain('CC_Blind', (.58, .59, .58), .6, var=.05); blue = mat_plain('CC_BlueRoof', (.10, .20, .46), .45, .1, var=.06); n = len(C_); DOOR = 42.
    def rib(t0, t1, z, p):
        k = max(1, round((t1 - t0) / 1.25)); on = r.random(k) < p; o = dict(t=(t0 + t1) / 2, z=z, w=t1 - t0, h=1.8, glass=M['gd'], frame=fd, deep=.16, fw=.06, mull=(k, 1), zs=[0, .66, 1])
        o['alt'] = lambda a, b: blind if on[min(k - 1, max(0, int((a - t0) / (t1 - t0) * k + .5)))] else None; return o
    def wall(P, L, top, rows, p, door=None, ac=.2):
        ops = []
        for k, z in enumerate(rows):
            if k == 0 and door: ops += [rib(.5, door - 2.2, z, p), dict(t=door, z=1.35, w=3., h=2.5, glass=M['gd'], frame=fd, deep=.2, fw=.08, mull=(4, 1), zs=[0, .82, 1]), rib(door + 2.2, L - .5, z, p)]
            else: ops.append(rib(.5, L - .5, z, p))
        facade(m, P, 0, L, 0, top, W, ops, fd); pbox(m, P, 0, L, 0, .45, 0, .05, M['grey'])
        for z in rows: pbox(m, P, 0, L, z - .98, z - .90, 0, .07, M['grey']); pbox(m, P, 0, L, z + .92, z + .98, 0, .05, M['grey'])
        for z in rows[1:]:
            for t in np.arange(1.6, L - 1.2, 3.75):
                if r.random() < ac: c.acunit(m, P, t, z - 1.95)
    def coping(P, L, z0, z): pbox(m, P, 0, L, z0, z, -.28, -.002, W); pbox(m, P, 0, L, z, z + .1, -.34, .06, M['cop'])
    for i in range(4):
        P, L = line(C_[i], C_[(i + 1) % 4]); wall(P, L, H, zs, .5 if i == 0 else .15, DOOR if i == 0 else None); coping(P, L, zr, H)
    m.prism(C_, zr - .25, zr, M['cop'], M['rg'], bottom=False)
    # expansion joint across the roof
    a, b = uv(11.8, .3), uv(11.8, 24.3); P, L = line(a, b); pbox(m, P, 0, L, zr, zr + .3, -.18, .18, M['cop'])
    # ---- glass canopy and steps at the door
    P, L = line(C_[0], C_[1]); pbox(m, P, DOOR - 3, DOOR + 3, 3.1, 3.16, .02, 2., M['sky']); pbox(m, P, DOOR - 2.2, DOOR + 2.2, 0, .12, 0, 1.6, E.granite)
    for t in np.linspace(DOOR - 3, DOOR + 3, 5): m.tube(P(t, 3.06, 0), P(t, 3.06, 2.), .04, D, 6); m.tube(P(t, 4.05, 0), P(t, 3.1, 1.7), .02, D, 5)
    # ---- skylight: kerb, hipped glass, white ribs
    q = [uv(16.7, 7.6), uv(41., 7.6), uv(41., 18.), uv(16.7, 18.)]; zb, zt = H + .2, 19.5; m.prism(q, zr, zb, W); R0, R1 = np.array([*uv(21.9, 12.8), zt]), np.array([*uv(35.8, 12.8), zt]); B = [np.array([*p, zb + .02]) for p in q]; T = [R0, R1, R1, R0]
    for i in range(4):
        j = (i + 1) % 4; f = [B[i], B[j]] + ([T[j], T[i]] if i in (0, 2) else [T[i]]); m.face([tuple(p) for p in f], M['sky']); m.tube(tuple(B[i]), tuple(T[i]), .09, D, 6); m.tube(tuple(B[i]), tuple(B[j]), .07, D, 6); k = max(8, round(np.linalg.norm(B[j] - B[i]) / .8)); up = np.array([0, 0, .03])
        o = (T[i] + T[j]) / 2 - (B[i] + B[j]) / 2; hip = np.linalg.norm(T[i][:2] - (B[i] + (B[j] - B[i]) * (np.dot((T[i] - B[i])[:2], (B[j] - B[i])[:2]) / np.dot((B[j] - B[i])[:2], (B[j] - B[i])[:2])))[:2]); s0 = np.dot((T[i] - B[i])[:2], (B[j] - B[i])[:2]) / np.dot((B[j] - B[i])[:2], (B[j] - B[i])[:2]); s0 = min(s0, .5)
        for s in np.linspace(0, 1, k + 1)[1:-1]: p = B[i] + (B[j] - B[i]) * s; g = min(1., s / s0, (1 - s) / s0); m.tube(tuple(p + up), tuple(p + o * g + up), .035, D, 5)
    m.tube(tuple(R0), tuple(R1), .1, D, 6)
    # ---- link to building A, and the stair box with a blue sheet roof that stands on both
    for i in (0, 2): P, L = line(LINK[i], LINK[(i + 1) % 4]); wall(P, L, HL, zs[:3], .1, None, 0.); coping(P, L, HL - .5, HL)
    m.prism(LINK, HL - .7, HL - .5, M['cop'], M['rg'], bottom=False); zt = 19.2
    for i in range(4):
        P, L = line(BOX[i], BOX[(i + 1) % 4]); facade(m, P, 0, L, 12.9, zt, W, [dict(t=L * .4, z=18.1, w=2.4, h=1.2, glass=M['gb'], frame=fd, deep=.12, fw=.06, mull=(2, 1))] if i == 3 else [dict(t=L / 2, z=16., w=1.5, h=1.6, glass=M['gd'], frame=fd, deep=.12, fw=.06, mull=(2, 1))] if i == 0 else [], fd)
    o = inset(BOX, -.35); hi = [(*o[k], zt + (.75 if k in (2, 3) else .1)) for k in range(4)]; m.face(hi, blue); m.face([(*o[k], zt + (.63 if k in (2, 3) else -.02)) for k in range(4)][::-1], D)
    for k in range(4): j = (k + 1) % 4; lo = lambda p: (p[0], p[1], p[2] - .12); m.face([lo(hi[k]), lo(hi[j]), hi[j], hi[k]], blue)
    P, L = line(BOX[2], BOX[3]); m.face([P(0, zt, 0), P(L, zt, 0), P(L, zt + .66, 0), P(0, zt + .66, 0)], W)
    for i, f in ((1, 0), (3, 1)):
        P, L = line(BOX[i], BOX[(i + 1) % 4]); t = [P(0, zt, 0), P(L, zt, 0), P(L, zt + .66, 0)] if i == 1 else [P(0, zt, 0), P(L, zt, 0), P(0, zt + .66, 0)]; m.face(t, W)
    m.build(coll)
    # ---- roof plant: round elbows on the north-west edge, flat ducts that stop at the parapet on the south-east edge, fans at the south-west end
    m = MB('ChemC_Ducts'); P, L = line(C_[2], C_[3])
    for t in (3.6, 8.2, 11.6, 14.6, 19.8, 25., 35.2, 38.4, 41.4, 44.):
        q = [P(t, 13.4, .45), P(t, H + .5, .45), P(t, H + .95, .1), P(t, H + .95, -2.2)]; [m.tube(a, b, .3, D, 12) for a, b in zip(q, q[1:])]; [m.ball(*p, .3, D, 10) for p in q[1:3]]; pbox(m, P, t - .55, t + .55, zr, H + 1.35, -3.5, -2.2, D)
        for z in (14.2, 16.6): pbox(m, P, t - .36, t + .36, z, z + .08, 0, .76, fd)
    P, L = line(C_[0], C_[1])
    for t in (13.6, 17.4, 21., 24.4, 28., 31.2, 34.6, 38.6, 44.): pbox(m, P, t - .3, t + .3, H - .3, H + .3, -3.6, -.4, D); pbox(m, P, t - .36, t + .36, H + .15, H + .62, -.5, .25, D); pbox(m, P, t - .6, t + .6, zr, H + .75, -5.2, -3.6, D)
    for u, v, w in ((3.2, 3.4, 1.1), (5.4, 3.4, 1.1), (7.6, 3.4, 1.1), (3., 9.6, 1.3), (3., 15.2, 1.1), (3.4, 21.8, 1.2), (6.2, 21.8, 1.2)): x, y = uv(u, v); m.prism([uv(u - w, v - w), uv(u + w, v - w), uv(u + w, v + w), uv(u - w, v + w)], zr, zr + 1.15, D); m.cyl(x, y, .55, .55, zr + 1.15, zr + 1.55, D, 16)
    m.build(coll)


def site(E, cS, cV):
    big = ('CG', 'CB', 'CP', 'CC', 'CM'); n = 0; w = [(inset(q, -.6), inset(q, -1.9)) for q in FOOT]
    seg = [(np.array(a, float), np.array(b, float)) for a, b in zip(ROAD, ROAD[1:])]
    def near(p): return min(np.linalg.norm(np.array(p) - a - (b - a) * min(1, max(0, (np.array(p) - a) @ (b - a) / ((b - a) @ (b - a))))) for a, b in seg)
    P, L = line(C_[3], C_[0]); ap = [P(-.5, 0, 0)[:2], P(-.5, 0, 3.2)[:2], P(L + .5, 0, 3.2)[:2], P(L + .5, 0, 0)[:2]]
    for o in list(cV.objects):
        if o.type != 'MESH' or o.data.users < 2: continue
        p, k = o.location[:2], o.data.name; b = k[:2] in big
        if not (78 < p[0] < 150 and 15 < p[1] < 100): continue
        if any(inside(p, x[1] if b else x[0]) for x in w) or near(p) < (4.0 if b else 3.1) or inside(p, ap): bpy.data.objects.remove(o); n += 1
    g = MB('ChemC_Paving'); g.prism(ap, -.05, .05, bpy.data.materials['CapPale'], bottom=False); g.build(cS)
    for o in cS.objects:      # street lamps that would stand between the moved road and the wall go to the far side
        if o.type == 'MESH' and o.data.name == 'LampStreet' and any(inside(o.location[:2], inset(q, -2.)) for q in FOOT): o.location.x += _n[0] * 7.; o.location.y += _n[1] * 7.; o.rotation_euler.z += math.pi; print('lamp moved to', [round(v, 1) for v in o.location[:2]])
    print('chemistry C: %d plants removed' % n)


def cameras(E):
    E.look('Campus_ChemC', (84.5, 36.5, 1.8), (106., 57., 8.5), 20, (1600, 1000)); E.look('Campus_ChemCAir', (112., 2., 46.), (121., 66., 9.), 28, (1600, 1000))
