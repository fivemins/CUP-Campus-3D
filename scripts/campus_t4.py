# 第四教学楼 Fourth Teaching Building. TRUE metres, scene frame, flat ground z = 0.
# Plan and heights: satellite outline + drone frames BV16G4y1Z7oD_0140/_0146 (corners meet within about 1 m). West side: p01_08, read window by window.
# North block: 5 storeys to a ledge at 19.4 m, set-back sixth storey to 23.2 m. South wing + strip along the east side: 5 storeys, 20.0 m.
# Seen: whole west side, both roofs, east face from above (top-floor band under a slab, groups of three narrow lights below).
# 推测: 北立面、南立面的窗，北块东面，首层以内的样子。
import bpy, math, numpy as np
from kit2 import *
from kit import line
from campus_b import rc, inset
FL, ZC = 3.75, 2.15          # storey height, window centre above the storey line
HN, HL, HS = 23.2, 19.4, 20.0
N_POLY = rc(11.9, 43.8, -336.5, -316.)
S_POLY = [(30.5, -370.3), (52.6, -370.3), (52.6, -315.5), (43.8, -315.5), (43.8, -336.5), (30.5, -336.5)]
LODGE = rc(6.2, 11.9, -321.4, -317.)          # one-storey room in front of the north-west corner
STEPS_S = rc(27.0, 30.5, -350.6, -338.6)
WEST_BED = [(5.6, -339.3), (27.0, -339.3), (27.0, -336.5), (11.9, -336.5), (11.9, -327.2), (5.6, -327.2)]      # hedge bed round the south-west corner of the north block
SOUTH_BED = [(25.4, -351.6), (30.4, -351.6), (30.4, -367.6), (27.6, -367.6), (26.2, -366.9), (25.4, -365.4)]   # hedge bed under the class-room windows
FOOT = [N_POLY, S_POLY, LODGE]


def build(c, E):
    from campus_t3 import mats, _flat_roof, _lettering
    M, coll = mats(c), c.coll; wall = M['t4wall']
    if 't4pan' not in M: M['t4pan'] = mat_plain('T4Panel', (.60, .60, .585), .5, var=.05); M['t4teal'] = mat_plain('T4SpandrelTeal', (.045, .150, .165), .22, .10, var=.05); M['t4roof'] = mat_plain('T4RoofPale', (.50, .50, .495), .8, var=.10, scale=.6)
    if 't4rose' not in M: M['t4rose'] = mat_plain('T4RoseCurtain', (.34, .032, .19), .22, var=.05)          # drawn rose curtains behind the glass: one even colour
    mag, gw, teal, fr = M['t4rose'], M['gw'], M['t4teal'], M['fd']
    zf = lambda k: ZC + FL * k

    def lights(t0, t1, n, k, pat='', h=1.95):       # n separate narrow casements; pat marks the panes with the rose curtain
        g = .20; w = (t1 - t0 - g * (n - 1)) / n
        return [dict(t=t0 + w / 2 + i * (w + g), z=zf(k), w=w, h=h, glass=mag if i < len(pat) and pat[i] == 'm' else gw, frame=fr, mull=(1, 2), zs=[0, .72, 1], deep=.26, fw=.055) for i in range(n)]

    def aprons(m, P, ops):       # pale panel under every light
        for o in ops:
            if o['w'] < 1.3 and o['z'] - 1.7 > .3: pbox(m, P, o['t'] - o['w'] / 2, o['t'] + o['w'] / 2, o['z'] - o['h'] / 2 - .62, o['z'] - o['h'] / 2 - .03, 0, .02, M['t4pan'])

    def strip(t0, t1, z0, z1, n, deep=.3, rose=(), g=None):       # storey-high glazing with teal spandrels
        zz = [z0] + sorted({z0 + .02 + .9} | {v for k in range(1, 7) for v in (FL * k - .55, FL * k + .65, FL * k + 1.55) if z0 + 1.2 < v < z1 - .3}) + [z1]; H = z1 - z0; bands = [(FL * k - .55, FL * k + .65) for k in range(1, 7)]
        rose = set(rose); storey = lambda z: int((z + .55) // FL)
        return dict(t=(t0 + t1) / 2, z=(z0 + z1) / 2, w=t1 - t0, h=H, glass=g or gw, frame=M['t4mull'], mull=(n, len(zz) - 1), zs=[(z - z0) / H for z in zz], deep=deep, fw=.06, fd=.08, alt=lambda p, z: teal if any(a < z < b for a, b in bands) else mag if storey(z) in rose else None)

    def ribbon(t0, t1, piers, k, rose=()):       # top-floor band: lights between white piers
        e = [t0] + [v for p in piers for v in p] + [t1]; out = []
        for i in range(0, len(e), 2): w = e[i + 1] - e[i]; out.append(dict(t=(e[i] + e[i + 1]) / 2, z=zf(k), w=w, h=2.05, glass=mag if i // 2 in rose else gw, frame=fr, mull=(max(1, round(w / .95)), 2), zs=[0, .70, 1], deep=.34, fw=.055))
        return out

    def slab(m, P, t0, t1, z, d=.75): pbox(m, P, t0, t1, z, z + .26, 0, d, wall)

    def wall_(m, P, L, z0, z1, ops): facade(m, P, 0, L, z0, z1, wall, ops, wall, dirt=E.stM); aprons(m, P, ops); z0 < .1 and pbox(m, P, 0, L, -.2, .55, 0, .05, M['plinth'], skip='B')

    # ---- north block ------------------------------------------------------------------------------------------------
    m = MB('Teaching4_N'); q = N_POLY; up = inset(q, .5)
    P, L = line(q[3], q[0])          # west face, north -> south (p01_08)
    ops = [strip(2.0, 3.8, 3.4, 17.6, 2)]
    for k, pat in ((3, ('  m', '', ' m')), (2, ('  m', '', 'mm')), (1, ('', '', ''))): ops += lights(4.9, 8.0, 3, k, pat[0]) + lights(9.0, 11.0, 2, k, pat[1]) + lights(12.2, 14.2, 2, k, pat[2])
    ops += ribbon(3.95, 15.1, ((4.75, 5.15), (8.1, 8.95), (11.5, 12.25)), 4, (3,))[1:]
    ops += lights(6.0, 8.0, 2, 0) + [dict(t=10.0, z=1.75, w=2.1, h=2.6, glass=M['gd'], frame=fr, mull=(2, 2), zs=[0, .80, 1], deep=.45), dict(t=13.6, z=2.05, w=2.8, h=2.0, glass=gw, frame=fr, mull=(3, 2), zs=[0, .72, 1], deep=.26), dict(t=18.3, z=2.05, w=1.8, h=2.0, glass=gw, frame=fr, mull=(2, 2), zs=[0, .72, 1], deep=.26)]
    wall_(m, P, L, 0, HL, ops); slab(m, P, 1.7, 15.3, 17.75); pbox(m, P, 8.4, 11.7, 3.35, 3.52, 0, 1.25, M['t4pan'])
    c.steps(m, P, 8.7, 11.4, 3, rise=.15, run=.32, landing=1.2)
    _lettering(E, P, 17.6, 16.75, .12, '第四教学楼', 1.62, M['sred'], coll, 'simhei.ttf', 1., .09, vert=True, gap=1.22)
    P, L = line(q[0], q[1])          # south face; east of x = 30.5 it is the south wing
    ops = []; [ops.extend(lights(t, t + 2.9, 3, k, 'mmm' if (k * 3 + i) % 7 == 2 else '')) for k in range(5) for i, t in enumerate((3.4, 8.4, 13.4))]; wall_(m, P, 18.6, 0, HL, ops)
    P, L = line(q[2], q[3])          # north face 推测
    ops = []; [ops.extend(lights(t, t + 2.9, 3, k)) for k in range(5) for t in np.arange(2.2, L - 4., 4.35)]; wall_(m, P, L, 0, HL, ops)
    # ledge, then the set-back sixth storey: narrow lights between blind pale bars
    for i in range(4): j = (i + 1) % 4; m.face([(*q[i], HL), (*q[j], HL), (*up[j], HL), (*up[i], HL)], M['cop'])
    zt = 20.75; bar = lambda t, w=.52, g=None: dict(t=t, z=zt, w=w, h=1.75, glass=g or gw, frame=fr, mull=(1, 1), deep=.26, fw=.05); PAN = M['t4pan']
    blind = lambda a, b: [dict(t=t, z=zt, w=.50, h=1.75, glass=PAN, frame=PAN, mull=(1, 1), deep=.10, fw=.02) for t in np.arange(a + .25, b - .24, .61)]
    for i in range(4):
        P, L = line(up[i], up[(i + 1) % 4])
        if i == 3: ops = [bar(1.35), bar(6.35), bar(7.2, g=mag), dict(t=9.7, z=21.35, w=2.4, h=2.95, glass=teal, frame=M['t4mull'], mull=(1, 4), zs=[0, .28, .40, .70, 1], deep=.12, fw=.06, alt=lambda p, z: gw if z < 20.75 else None)] + blind(1.8, 5.9) + blind(11.9, 18.6)
        else: ops = [o for t in np.arange(1.4, L - 6.6, 6.7) for o in ([bar(t), bar(t + .75)] + blind(t + 1.2, t + 5.6))]
        facade(m, P, 0, L, HL, HN, wall, ops, wall)
    zr = _flat_roof(m, up, HN, .55, wall, M['cop'], M['rg'])
    m.box(12.38, 14.3, -327.4, -325., zr, HN + .10, M['t4mull'], teal)                                   # glazed strip folding over the parapet
    m.box(31.7, 40., -325.5, -317., zr, 26.5, wall, M['rg']); m.box(31.58, 40.12, -325.62, -316.88, 26.35, 26.6, M['cop'], M['rg'])      # stair head
    Pp, _ = line((31.7, -325.5), (40., -325.5)); [pbox(m, Pp, t, t + .45, 23.6, 25.5, 0, .03, gw) for t in (2.2, 3.0, 3.8, 5.4, 6.2)]; pbox(m, Pp, .7, 1.6, zr, 24.8, 0, .04, M['acg']); pbox(m, Pp, .5, 1.8, 24.95, 25.07, 0, .8, PAN)
    for y in (-330.6, -334.9):          # two white chillers
        m.box(34.9, 39.5, y, y + 3.3, zr + .5, zr + 2.7, M['ac'], bottom=True); [m.box(x, x + .2, y + .1, y + 3.2, zr, zr + .5, fr) for x in (35.3, 38.9)]
        for x in (36.1, 38.3): m.cyl(x, y + 1.65, .82, .82, zr + 2.7, zr + 2.95, M['acg'], 20)
        for x in np.arange(35.2, 39.3, .5): m.box(x, x + .3, y - .02, y, zr + .8, zr + 2.4, M['acg'])
    m.build(coll)

    # ---- south wing and the strip along the east side ----------------------------------------------------------------
    m = MB('Teaching4_S'); q = S_POLY; P, L = line(q[5], q[0])          # west face, north -> south (p01_08)
    ops = [strip(.15, 1.25, .6, 17.3, 1, .75, (2, 3)), strip(14.4, 16.2, .6, 17.3, 2, .75, (2, 3, 4)), strip(3.5, 12.2, 4.6, 17.2, 8, .30, (2, 3, 4)),
           dict(t=5.45, z=2.05, w=3.9, h=3.1, glass=M['gd'], frame=PAN, mull=(4, 2), zs=[0, .74, 1], deep=.5, fw=.07), dict(t=10.25, z=2.05, w=3.9, h=3.1, glass=M['gd'], frame=PAN, mull=(4, 2), zs=[0, .74, 1], deep=.5, fw=.07)]
    for k, pat in ((3, ('', 'mmm', '')), (2, ('', 'mmm', 'mm')), (1, ('', '', ''))): ops += lights(17.5, 20.6, 3, k, pat[0]) + lights(21.7, 24.7, 3, k, pat[1]) + lights(25.9, 27.7, 2, k, pat[2])
    ops += ribbon(17.3, 28.5, ((20.7, 21.5), (24.7, 25.3)), 4) + [dict(t=t, z=2.05, w=w, h=1.9, glass=gw, frame=fr, mull=(n, 2), zs=[0, .72, 1], deep=.26) for t, w, n in ((19.0, 3.1, 3), (23.2, 3.0, 3), (26.8, 1.8, 2))]
    ops.append(strip(31.4, L - .02, .5, 18.5, 2, .5, (3,))); wall_(m, P, L, 0, HS, ops); slab(m, P, 14.2, 28.7, 17.55); slab(m, P, 3.3, 12.4, 17.4, .85)
    for a, b in ((1.35, 3.4), (12.3, 14.3)): pbox(m, P, a, b, 0, 17.3, 0, .55, wall)          # stone piers beside the big window
    pbox(m, P, 7.7, 8.0, 4.6, 17.2, -.28, .02, M['t4mull'])
    arc = [(3.4 + 8.9 * u, 1.35 + .95 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 15)]          # bowed glass canopy
    for (t0, d0), (t1, d1) in zip(arc, arc[1:]):
        m.face([P(t0, 5.15, .02), P(t0, 4.45, d0), P(t1, 4.45, d1), P(t1, 5.15, .02)], M['gt']); m.face([P(t0, 4.33, d0), P(t1, 4.33, d1), P(t1, 4.47, d1), P(t0, 4.47, d0)], PAN); m.face([P(t0, 5.13, .02), P(t1, 5.13, .02), P(t1, 4.43, d1), P(t0, 4.43, d0)], M['gt'])
    for t, d in arc[::2]: m.tube(P(t, 5.13, .02), P(t, 4.42, d), .035, fr, 6)
    for k in range(3): pbox(m, P, 2.1, 14.1, 0, .45 - .15 * k, 0, 2.5 + .34 * k, E.granite, skip='B')          # broad steps
    # south face 推测: glazed corner, three vertical slots
    P, L = line(q[0], q[1]); ops = [strip(.02, 1.5, .5, 18.5, 1, .5, (3,)), strip(7.2, 8.4, .6, 17.3, 1), strip(13.6, 14.8, .6, 17.3, 1)]; [ops.extend(lights(t, t + 2.9, 3, k)) for k in range(5) for t in (3.2, 9.6, 17.)]; wall_(m, P, L, 0, HS, ops)
    # east face (seen from above): band and slab on top, triple lights below
    P, L = line(q[1], q[2]); top = np.arange(2.0, L - 4., 4.6); ops = [o for t in top for o in lights(t, t + 2.9, 3, 3 if t < 0 else 0)]
    for k in (1, 2, 3): ops += [o for i, t in enumerate(top) for o in lights(t, t + 2.9, 3, k, 'mmm' if (i * 2 + k) % 9 == 3 else '')]
    ops += ribbon(1.8, L - 1.8, [(t, t + .7) for t in np.arange(6.0, L - 4., 4.6)], 4, (3, 8)); wall_(m, P, L, 0, HS, ops); slab(m, P, 1.4, L - 1.4, 17.55, .85)
    P, L = line(q[2], q[3]); ops = [o for k in range(5) for o in lights(2.9, 5.9, 3, k)]; wall_(m, P, L, 0, HS, ops)          # north end 推测
    # north block above the pale roof is drawn with that block; the strip's own west side only shows above nothing
    zr = _flat_roof(m, q, HS, .75, wall, M['cop'], M['t4roof'])
    iq = inset(q, .75)
    for i in range(6):          # lightning-protection tape on short posts, vent pipes
        a, b = iq[i], iq[(i + 1) % 6]; m.tube((*a, zr + .35), (*b, zr + .35), .012, fr, 4); n = max(1, int(math.dist(a, b) / 2.))
        for k in range(n): x, y = (a[j] + (b[j] - a[j]) * k / n for j in (0, 1)); m.tube((x, y, zr), (x, y, zr + .35), .012, fr, 4)
    for y in (-345., -353., -361.): m.cyl(34.2, y, .07, .07, zr, zr + .8, PAN, 8)
    m.build(coll)

    # ---- small room at the north-west corner ---------------------------------------------------------------------------
    m = MB('Teaching4_Lodge'); q = LODGE
    for i in range(4):
        if i == 1: continue
        P, L = line(q[i], q[(i + 1) % 4]); ops = [dict(t=L / 2, z=1.75, w=1.5, h=1.3, glass=gw, frame=fr, mull=(2, 1), deep=.14)] if i != 0 else [dict(t=2.8, z=1.2, w=1.0, h=2.1, glass=M['gd'], frame=fr, mull=(1, 2), deep=.14)]; facade(m, P, 0, L, 0, 3.3, wall, ops, wall)
    o = inset(q, -.18); m.box(o[0][0], 11.88, o[0][1], o[2][1], 3.12, 3.45, M['cop'], M['rg'], bottom=True); m.build(coll)
