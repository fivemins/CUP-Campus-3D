# North side of the library and the lawn in front of it.
# Evidence: four drone frames (218-236 s of the aerial film) solved together with satellite ground points (median residual .45 px),
# close views from the 24-solar-terms clips, official photo p01_10. Heights: 0 = south plaza, FL = library floor, ZG = north forecourt.
import bpy, math
import numpy as np
from kit2 import *
from campus_b import inset, inside
import campus_w
K = 1.1826; FL = 1.18; ZG = -.85      # K: true metres -> legacy units
# Ground levels along the axis: the land falls from south to north. Between y 0 and 24 it drops by .85 m (drone solve); between the library steps and the lawn
# with the rock it rises by .9 m (kerbs in photo p06_01), stays level up to the flower bed, and drops back to the pool walks by a flight of steps.
UP = .90; YS1, YF = -107.8, -113.9      # steps moved 5 m north on 2026-12-27: the clip shows the second and third channel of the north basin, not the first two
_sm = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1))
def _prof(y): y = np.asarray(y, float); return ZG * _sm(y / 24) + .8 * _sm((-55.3 - y) / 14.7) + .1 * _sm((-70 - y) / 6) - UP * _sm((-104.5 - y) / 9.4)
YN = np.r_[YF, np.linspace(YF, -104.5, 10)[1:], np.linspace(-76, -55.3, 13), np.linspace(0, 24, 13)]; ZN = _prof(YN); XN = np.linspace(24, 44, 9); WN = 1 - _sm((XN - 24) / 20)
DC = .859 * 4.9 - .511 * 109.7      # splayed side of the stair recess: .859 |x| + .511 y = DC
CX, CY = .5, 110.4      # emblem bed
FX, FY = .35, 86.4      # flame sculpture
RN = np.random.default_rng(909)
def dzv(x, y):
    """ground level at many points: piecewise linear between the cut lines YN / XN, so that thin layers cut there keep their order"""
    x, y = np.abs(np.asarray(x, float)), np.asarray(y, float); z = np.interp(y, YN, ZN); z = np.where(y < 0, z * np.interp(x, XN, WN), z); Z = (x < 16.6) & (y > YF) & (y < -104.5)
    d = np.minimum(np.maximum(y + 109.7, .859 * x + .511 * y - DC), y - YF); return np.where(Z, np.where(d > 0, .15 * np.clip(np.floor(d / .38) + 1, 0, 6), 0.), z)      # inside the stair zone: the step the point stands on
def dz(x, y): return float(dzv(x, y))
NA, NU, NN = np.array([5.2, 44.8]), np.array([.7111, -.7031]), np.array([.7031, .7111])      # wing: corner at the glass drum, direction along the wall, outward normal
def wp(sg, a, o): p = NA + NU * a + NN * o; return (sg * p[0], p[1])

# ---------------------------------------------------------------- building (legacy units, joined to the Library mesh)
def library_north(B):
    L, RL, libw, brf, alu, roof, soff, colw, silver, base, brown, wing_g, seal, stL, spl, IM, CLEAR = (getattr(B, k) for k in 'L RL libw brf alu roof soff colw silver base brown wing_g seal stL spl IM CLEAR'.split())
    yk, zP, Hk, bronze = B.yk, B.zP, B.Hk, B.bronze; AX, AY = 5.2 * K, 44.8 * K; ZT = Hk + .62; ZA, ZB, ZS, ZF = 19.0, 14.04, 3.1, 25.7; S1, S2, ST, SR = 5.32, 8.87, 65.3, 56.0; dR = 2.6; WD = B.WD
    brown = mat_glass('BrownGlassN', (.0050, .0038, .0032), (.016, .011, .007), .22, .05, .0, .42); brown.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .10      # north side: near-black in every drone frame
    pale = mat_plain('ConduitPale', (.50, .49, .46), .5, var=.08); ac, acg = mat_plain('LibAC', (.50, .50, .48), .5, var=.1), mat_plain('LibACGrille', (.10, .10, .10), .6)
    for sg in (1, -1):
        P, Ln = line((58.6, yk), (AX, AY)) if sg > 0 else line((-AX, AY), (-58.6, yk)); f = (lambda s, Ln=Ln: Ln - s) if sg > 0 else (lambda s: s); iv = lambda a, b: tuple(sorted((f(a), f(b)))); uv = lambda t, z, f=f: (f(t), z); V = lambda x, y, z, P=P, f=f: P(f(x), z, y)
        wn = lambda s, z: dict(t=f(s), z=z, w=2.80, h=2.0, glass=wing_g, style='T3', deep=.36, reveal=libw)
        W = sorted([13.75 + 8.87 * k for k in range(5)] + [17.48 + 8.87 * k for k in range(5)])
        hol = [dict(t=f(s), z=22.9, w=1.75, h=1.9, glass=wing_g, hole=True, deep=.45, reveal=libw) for s in (58.1, 62.2, 67.8, 70.8)]
        facade(L, P, *iv(0, Ln), ZA, ZT, libw, [wn(s, 22.95) for s in [8.75] + W] + hol, brf, uvf=uv, rooms=RL, dirt=stL)
        facade(L, P, *iv(S1, ST), ZB, ZA, libw, [wn(s, 17.93) for s in W], brf, uvf=uv, rooms=RL, dirt=stL); facade(L, P, *iv(ST, Ln), 18.0, ZA, libw, [], brf, uvf=uv)
        facade(L, P, *iv(S2, ST), ZS, ZB, libw, [wn(s, z) for s in W[1:] for z in (12.95, 8.0)], brf, uvf=uv, rooms=RL, dirt=stL)
        for z in (21.95, 16.93, 11.95, 7.0): band(L, P, *iv(S2 if z < ZB else S1 if z < ZA else .1, ST), z - .012, z + .012, 0, .006, seal)
        stain(L, P, *iv(.1, Ln), ZT, 2.0, stL); stain(L, P, *iv(S2, ST), ZS + .8, .8, spl)
        # free-standing parapet round the roof terrace of the tip, roof, court side
        q = iv(SR, Ln); inner = lambda t, z, d, P=P, q=q: P(q[0] + q[1] - t, z, -.45 - d); facade(L, inner, *q, 20.9, ZT, libw, [dict(h, t=q[0] + q[1] - h['t'], deep=0.) for h in hol], alu)
        a, b = iv(0, Ln); band(L, P, a, b, ZT - .02, ZT + .06, -.5, .06, alu)
        c, d = iv(0, SR); L.face([P(c, ZF, 0), P(d, ZF, 0), P(d, ZF, -WD), P(c, ZF, -WD)], roof, [(c, 0), (d, 0), (d, -WD), (c, -WD)]); c, d = iv(SR, Ln); L.face([P(c, 21.6, 0), P(d, 21.6, 0), P(d, 21.6, -WD), P(c, 21.6, -WD)], roof, [(c, 0), (d, 0), (d, -WD), (c, -WD)])
        L.box(SR - .3, SR, -WD, -.4, 21.6, ZF + .1, libw, X=V); inn = lambda t, z, d, P=P, a=a, b=b: P(a + b - t, z, -WD - d)
        facade(L, inn, *sorted((a + b - f(0), a + b - f(SR))), -2.3, ZT, libw, [dict(t=a + b - f(s), z=z, w=2.35, h=2, glass=wing_g, deep=.2) for z in (22.95, 17.95, 12.95, 8, 2.2) for s in np.arange(26, 54, 4.21)], alu); facade(L, inn, *sorted((a + b - f(SR), a + b - f(Ln))), -2.3, 22.2, libw, [], alu)
        # stepped openings beside the drum, brown glazing set back behind them
        bk = lambda t, z, d, P=P: P(t, z, d - dR); lo, hi = iv(0, S2 + .05); facade(L, bk, lo, hi, zP, ZA + .1, brf, [dict(t=(lo + hi) / 2, z=(zP + ZA) / 2 + .05, w=hi - lo - .02, h=ZA - zP, glass=brown, mull=(8, 14), deep=.06, fw=.055, room='none')], bronze, rooms=RL)
        for z0, z1 in ((zP + .02, 5.2), (5.3, 9.6), (9.7, 14.1), (14.2, 18.9)): RL.hall(bk, lo, hi, z0, z1, -.12, 5., wall=IM['wall'][int(RN.integers(3))], lit=RN.random() < .4)
        L.box(0, S1, -dR, -.003, ZA, ZA + .1, soff, X=V, bottom=True); L.box(S1, S2, -dR, -.003, ZB, ZB + .1, soff, X=V, bottom=True)
        L.face([V(S1, 0, ZB), V(S1, -dR, ZB), V(S1, -dR, ZA), V(S1, 0, ZA)], libw); L.face([V(S2, 0, zP), V(S2, -dR, zP), V(S2, -dR, ZB), V(S2, 0, ZB)], libw)
        # rain pipes in pale casings, air conditioners under many windows
        for s in (12.2, 29.2): pbox(L, P, f(s) - .13, f(s) + .13, ZS, ZT + .1, 0, .24, pale)
        for s in W:
            for z in (22.95, 17.93, 12.95, 8.0):
                if RN.random() < .42 and not (z < 13 and s < 17): t = f(s) + RN.uniform(-.9, .5); z0 = z - 1.0 - .78; pbox(L, P, t - .48, t + .48, z0, z0 + .66, .07, .44, ac); L.face([P(t - .14 + .25 * math.cos(u), z0 + .33 + .25 * math.sin(u), .446) for u in np.linspace(0, 6.283, 12, endpoint=False)], acg); L.tube(P(t + .4, z0 + .3, .1), P(t + .4, z - .95, .05), .03, pale, 5)
        # ground floor: set back behind round columns, like the south side
        rec = lambda t, z, d, P=P: P(t, z, d - 2.3); COL = [s for s in 12.4 + 7.485 * np.arange(8) if s < ST - 1]; facade(L, rec, *iv(S2, ST), zP, ZS, base, [dict(t=f((p + q_) / 2), z=1.94, w=5.2, h=2.0, glass=wing_g, mull=(4, 2), zs=[0, .72, 1], deep=.15, stain=False, room=dict(sill=.68, rw=6.6, depth=6.)) for p, q_ in zip(COL, COL[1:])], brf, rooms=RL)
        L.box(S2, ST, -2.3, -.004, ZS, ZS + .1, soff, X=V, bottom=True)
        for s in COL: x, y, _ = V(s, -.95, 0); L.cyl(x, y, .56, .56, zP, ZS, colw, 96, cap=False); L.cyl(x, y, .60, .60, zP, zP + .16, base, 36)
        # wall beside the open corner under the tip and its tall column
        Q, qn = line(V(ST, 0, 0)[:2], V(ST, -WD, 0)[:2]) if sg < 0 else line(V(ST, -WD, 0)[:2], V(ST, 0, 0)[:2]); facade(L, Q, 0, qn, zP, 18, libw, [dict(t=qn - 5 if sg > 0 else 5, z=z, w=2.4, h=2, glass=wing_g, deep=.25) for z in (15.4, 11, 7)], alu)
        x, y = sg * 54.48, 2 * yk + .62; L.cyl(x, y, .55, .55, zP, 18, silver, 96, cap=False)
        tip = np.array([sg * 58.6, yk]); q1, q2 = np.array(V(ST, 0, 0)[:2]), np.array([sg * (21.7 + .7211 * 42.7), -34.33 + .6928 * 42.7]); q3 = q1 + q2 - tip; ring = [tip, q1, q3, q2][::1 if sg > 0 else -1]
        L.face([(*p, 18.0) for p in ring], libw); L.face([(*p, 17.92) for p in ring[::-1]], libw); L.face([(*p, zP - .003) for p in ring], B.terr)
    # convex glass drum between the wings
    r, yn = 8.07 * K, 38.63 * K; A = lambda t, z, d: (-(r + d) * math.sin(t / r), yn + (r + d) * math.cos(t / r), z); T = r * math.asin(5.2 / 8.07); Ai = lambda t, z, d: A(t, z, d - 1.25)
    facade(L, A, -T, T, 19.0, ZT - .3, brf, [dict(t=0, z=(19.2 + ZT - .32) / 2, w=2 * T - .02, h=ZT - .32 - 19.2, glass=brown, mull=(16, 8), deep=.08, fw=.045, fd=.07, room='none')], bronze, seg=.85, rooms=RL)
    facade(L, Ai, -T, T, zP, 19.0, brf, [dict(t=0, z=(12.30 + 18.98) / 2, w=2 * T - .02, h=6.68, glass=brown, mull=(16, 7), deep=.08, fw=.045, fd=.07, room='none'), dict(t=0, z=(zP + 5.0) / 2, w=2 * T - .02, h=5.0 - zP, glass=brown, mull=(12, 2), zs=[0, .55, 1], deep=.08, fw=.055, room='none')], bronze, seg=.85, rooms=RL)
    for z0, z1, P in ((19.6, 22.6, A), (22.8, 25.6, A), (11.0, 14.6, Ai), (14.8, 18.6, Ai), (zP + .01, 5.0, Ai)): RL.hall(P, -T, T, z0, z1, -.2, 5.5 if z0 > 5 else 4., seg=1.6, lit=z0 < 5)
    band(L, A, -T, T, 19.0, 19.24, -1.3, .02, bronze, seg=.85); band(L, A, -T, T, 19.12, 19.2, -.2, .035, alu, seg=.85); band(L, A, -T, T, ZT - .3, ZT + .1, -.5, .12, alu, seg=.85); tt = np.linspace(-T, T, 17)
    for a, b in zip(tt, tt[1:]): L.face([A(a, 18.99, 0), A(b, 18.99, 0), A(b, 18.99, -1.4), A(a, 18.99, -1.4)], soff)
    L.face([A(t, ZF + .02, -.3) for t in tt[::-1]] + [(0., 45.06, ZF + .02)], roof)
    for sg in (1, -1): x, y, _ = Ai(-sg * T, 0, 0); L.face([(x, y, zP), (x, 49.8, zP), (x, 49.8, 19.), (x, y, 19.)], brown); L.cyl(sg * 5.04 * K, 44.35 * K, .58, .58, zP, 19.04, colw, 96, cap=False)
    doors(L, Ai, -3.0, 3.0, zP, zP + 2.55, .02, 3, brf, CLEAR['BrownGlass'], silver)
    # stone block that carries the dome on the north side: two shoulders with a recessed face between them
    k = lambda *q: [(x * K, y * K) for x, y in q]; zt = 34.5; blk = k((5.5, 14.6), (5.5, 18.5), (12.6, 25.5), (10.6, 27.6), (6.2, 24.95), (6.0, 22.8), (4.45, 22.8), (4.4, 24.2), (-4.4, 24.2), (-4.45, 22.8), (-6.0, 22.8), (-6.2, 24.95), (-10.6, 27.6), (-12.6, 25.5), (-5.5, 18.5), (-5.5, 14.6)); L.prism(blk, -2.3, zt, libw, roof); b2 = inset(blk, -.12)
    for p, q, a, b in zip(blk, blk[1:] + blk[:1], b2, b2[1:] + b2[:1]): L.face([(*a, zt - .25), (*b, zt - .25), (*b, zt + .06), (*a, zt + .06)], alu); L.face([(*a, zt + .06), (*b, zt + .06), (*q, zt + .06), (*p, zt + .06)], alu); L.face([(*p, zt - .25), (*q, zt - .25), (*b, zt - .25), (*a, zt - .25)], alu)
    for x0, x1, y0, y1, z0, z1 in ((7.2, 9.3, 22.0, 24.2, 29.8, 31.6), (-9.3, -7.2, 22.0, 24.2, 29.8, 31.45), (-1.7, 4.2, 6.6, 9.6, 30.0, 31.75), (.0, 2.9, 7.0, 9.2, 31.7, 32.65)): L.box(x0 * K, x1 * K, y0 * K, y1 * K, z0 * K - 1.1, z1 * K - 1.1, libw if z0 < 30 else ac, roof)
    P, n = line((4.3 * K, 24.2 * K), (-4.3 * K, 24.2 * K)); facade(L, lambda t, z, d: P(t, z, d + .02), 0, n, 26.3, 27.6, alu, [dict(t=n / 2, z=26.95, w=n - .3, h=1.05, glass=wing_g, mull=(8, 1), deep=.01)], alu)
    L.face([(x * K, y * K, 19.02) for x, y in ((10.6, 27.6), (0., 38.1), (-10.6, 27.6), (-6.2, 24.95), (-6.0, 22.8), (-4.45, 22.8), (-4.4, 24.2), (4.4, 24.2), (4.45, 22.8), (6.0, 22.8), (6.2, 24.95))], roof)      # sunk triangular light well between the wings and the dome block: floor 5.7 m below the wing roofs (drone frame 190 s)
    # rounded glass stair bays in the east and west corners of the courts (drone frames 187 and 192 s, official plan); radius read from the plan
    cx, rb = 33.2 * K, 5.0 * K; T = rb * 1.50
    for sg in (1, -1):
        C = lambda t, z, d, sg=sg: (sg * (cx - (rb + d) * math.cos(t / rb)), yk - sg * (rb + d) * math.sin(t / rb), z)
        facade(L, C, -T, T, -2.3, 21.0, brf, [dict(t=0, z=9.35, w=2 * T - .02, h=23.2, glass=brown, mull=(14, 13), deep=.06, fw=.05, room='none')], bronze, seg=.9); band(L, C, -T, T, 21.0, 22.2, -.4, .08, libw, seg=.9)
        L.face([C(t, 21.62, -.3) for t in np.linspace(-T, T, 21)[::1 if sg < 0 else -1]] + [(sg * 44.5, yk, 21.62)], roof)
    # square ring of glass pyramids under the dome (seen from above in the drone film)
    w = 2.04 * K; ys = B.ys; bl = B.blue; z = 35.42
    for i in range(5):
        for j in range(5):
            if 0 < i < 4 and 0 < j < 4: continue
            x, y = (i - 2) * w, ys + (j - 2) * w; h = w / 2 - .06; q = [(x - h, y - h, z), (x + h, y - h, z), (x + h, y + h, z), (x - h, y + h, z)]; ap = (x, y, z + 1.15)
            for a, b in zip(q, q[1:] + q[:1]): L.face([a, b, ap], bl); L.tube(a, ap, .035, alu, 4); L.tube(a, b, .04, alu, 4)

# ---------------------------------------------------------------- porch, steps, ramps, terraces (true metres, building datum; not lowered with the ground)
def front(E, cN, M):
    gran, terr, ris, colst, soff, alu, colw = E.granite, E.terr, E.riserm, E.colst, E.soff, E.alu, E.colw; T = lambda n, *a, **k: mat_tile(n, *a, **k)
    st = T('PorchStone', (.385, .378, .352), (.350, .343, .320), (.105, .098, .085), 14.84 / 12, .738, .014, .42, streak=.10, v0=5.67, blotch=.06); stb = T('PorchStoneB', (.385, .378, .352), (.350, .343, .320), (.105, .098, .085), 1.2, .785, .014, .42, streak=.10, v0=4.1); pcol = T('PorchColumn', (.300, .285, .262), (.275, .262, .24), (.12, .11, .10), 1.34, .98, .006, .45, streak=.04, speck=.16)
    vault = mat_plain('VaultWhite', (.60, .62, .64), .32, .0, var=.06, coat=.3); vr = mat_plain('VaultRib', (.42, .43, .44), .5); wall = T('CheekGranite', (.285, .272, .25), (.255, .243, .223), (.10, .09, .08), 1.05, .45, .008, .7, .5, streak=.12, blotch=.22, speck=.12); cap = bpy.data.materials['CapPale']
    m = MB('LibraryNorthPorch'); xw, yf, yb = 7.42, 58.8, 43.6; zt, zu, zb = 10.1, 5.67, 4.1
    for a, b in (((xw, yf), (-xw, yf)), ((xw, yb), (xw, yf)), ((-xw, yf), (-xw, yb))): P, n = line(a, b); facade(m, P, 0, n, zu, zt, st, [], st); stain(m, P, 0, n, zt, 1.3, E.stL)
    m.box(-xw + .01, xw - .01, yb, yf - .01, zt - .25, zt, st, E.roof); m.box(-3.83, 3.83, yb, yf - .02, zu, zu + .06, soff, bottom=True); m.face([(-xw, yf, zu), (xw, yf, zu), (xw, yb, zu), (-xw, yb, zu)], soff)
    for sg in (-1, 1):
        a, b = sorted((sg * 3.83, sg * xw)); m.box(a, b, yf - 3.6, yf, zb, zu + .01, stb, bottom=True); m.box(a, b, 45.2, 48.8, zb, zu + .01, stb, bottom=True)
        for y in (yf - 1.9, 47.2): m.cyl(sg * 5.04, y, .85, .85, FL, zb, pcol, 96, cap=False); m.cyl(sg * 5.04, y, .92, .92, FL, FL + .12, gran, 48)
    for x in (-2.4, 0, 2.4):
        for y in (50, 53, 56): m.face([(x + .16 * math.cos(q), y + .16 * math.sin(q), zu - .012) for q in np.linspace(0, -6.283, 14, endpoint=False)], E.IM['on'])
    ci = .75; zc = zt + .26      # parapet frame, measured from the drone frames at 222 s (from above) and 236 s (from below)
    m.box(-xw - .05, xw + .05, yf - ci, yf + .05, zt - .09, zc, cap, bottom=True); [m.box(*sorted((sg * (xw + .05), sg * (xw - ci + .05))), yb, yf - ci, zt - .09, zc, cap, bottom=True) for sg in (-1, 1)]
    y0, y1, zk = 47.4, 55.2, zt + .38; m.box(-5.2, 5.2, y0 - .05, y1 + .16, zt, zk, vault); [m.box(*sorted((sg * 5.2, sg * 6.68)), y0 - .05, y1 + .16, zt, zk, vault) for sg in (-1, 1)]
    for c, hw, h in ((-5.95, .72, .45), (-3.44, 1.62, .90), (0., 1.62, .90), (3.44, 1.62, .90), (5.95, .72, .45)):      # three translucent barrel vaults and a cut one on each side
        R_ = (hw * hw + h * h) / 2 / h; th = math.asin(hw / R_); pts = [(c + R_ * math.sin(a), zk + h - R_ * (1 - math.cos(a))) for a in np.linspace(th, -th, 29)]
        for (xa, za), (xb, zb_) in zip(pts, pts[1:]):
            m.face([(xa, y0, za), (xa, y1 - .10, za), (xb, y1 - .10, zb_), (xb, y0, zb_)], vault); ea, eb = [(c + (x - c) * .955, zk + (z - zk) * .93) for x, z in ((xa, za), (xb, zb_))]; m.face([(xa, y1 - .10, za), (ea[0], y1, ea[1]), (eb[0], y1, eb[1]), (xb, y1 - .10, zb_)], vault)
        e = [(c + (x - c) * .955, y1, zk + (z - zk) * .93) for x, z in pts]; m.face(e[::-1], vault); m.face([(x, y0, z) for x, z in pts], vault)
        for y in np.linspace(y0 + .9, y1 - 1., 7): [m.tube((xa, y, za + .004), (xb, y, zb_ + .004), .014, vr, 4) for (xa, za), (xb, zb_) in zip(pts, pts[1:])]
    m.box(-4.72, 4.72, 44.2, 46.1, zt, 11.36, cap)      # sill the drum glazing stands on, between the two columns
    # terrace, three flights of four steps, stepped cheek walls
    m.prism([(-8.7, 42.4), (8.7, 42.4), (8.7, 61.2), (-8.7, 61.2)], ZG - .1, FL - .003, wall, terr); r = (FL - ZG) / 12
    X = lambda x, y, z: (-x, -y, z); fl = ((FL, -61.2, 0), (FL - 4 * r, -64.05, 1), (FL - 8 * r, -66.8, 2))
    for z, y, _ in fl:
        for k in range(4):      # nosing, riser
            yb = y - .475 * k; zt_ = z - r * k; m.box(-7., 7., yb - .02, yb + (.50 if k else .6), zt_ - .04, zt_ + .001, gran, X=X, bottom=True); m.face([X(-7., yb, zt_ - r), X(7., yb, zt_ - r), X(7., yb, zt_ - .04), X(-7., yb, zt_ - .04)], ris)
    m.box(-7, 7, 62.6, 64.1, ZG - .1, FL - 4 * r, gran, terr); m.box(-7, 7, 65.4, 66.84, ZG - .1, FL - 8 * r, gran, terr); m.box(-7, 7, 61., 62.7, ZG - .1, FL - 4 * r - .01, gran); m.box(-7, 7, 64., 65.5, ZG - .1, FL - 8 * r - .01, gran)
    for sg in (-1, 1):
        for y0, y1, zt_ in ((66.35, 68.7, ZG + .90), (63.55, 66.35, ZG + 1.58), (60.7, 63.55, FL + .24)): a, b = sorted((sg * 7., sg * 8.7)); m.box(a, b, y0, y1, ZG - .1, zt_ - .12, wall); m.box(a - .04, b + .04, y0 - .03, y1 + .04, zt_ - .12, zt_, cap, bottom=True)
        # curved ramp round (0, 69), inner planter, outer retaining wall
        rz = lambda q: ZG + .02 + (FL - ZG - .02) * min(1., max(0., (q - .165) / .80)); C = lambda r_, q, z: (sg * r_ * math.cos(q), 69 - r_ * math.sin(q), z); qq = np.linspace(.03, 1.30, 44); o = -sg; F = lambda p, mt, uv=None: m.face(p[::o], mt, uv and uv[::o])
        for a, b in zip(qq, qq[1:]):
            za, zb_ = rz(a), rz(b)
            for r0, r1 in ((14.1, 16.1), (16.1, 18.15), (18.15, 20.2)):
                if C(r0, b, 0)[0] * sg > 0: F([C(r0, a, za), C(r1, a, za), C(r1, b, zb_), C(r0, b, zb_)], terr, [(a * 17, r0), (a * 17, r1), (b * 17, r1), (b * 17, r0)])
            if b < 1.12:      # outer wall with pale cap
                wa, wb = za + .50, zb_ + .50; F([C(20.2, a, za - .3), C(20.2, a, wa), C(20.2, b, wb), C(20.2, b, zb_ - .3)], wall, [(a * 20, za - .3), (a * 20, wa), (b * 20, wb), (b * 20, zb_ - .3)]); F([C(20.62, a, ZG - .1), C(20.62, b, ZG - .1), C(20.62, b, wb), C(20.62, a, wa)], wall, [(a * 20, 0), (b * 20, 0), (b * 20, wb - ZG), (a * 20, wa - ZG)])
                F([C(20.13, a, wa + .10), C(20.69, a, wa + .10), C(20.69, b, wb + .10), C(20.13, b, wb + .10)], cap); F([C(20.13, a, wa), C(20.13, a, wa + .10), C(20.13, b, wb + .10), C(20.13, b, wb)], cap); F([C(20.69, a, wa), C(20.69, b, wb), C(20.69, b, wb + .10), C(20.69, a, wa + .10)], cap)
            if b < .86: F([C(14.1, a, za - .3), C(14.1, a, za + .13), C(14.1, b, zb_ + .13), C(14.1, b, zb_ - .3)][::-1], wall); F([C(13.82, a, za + .13), C(14.1, a, za + .13), C(14.1, b, zb_ + .13), C(13.82, b, zb_ + .13)], cap)
        e = C(20.41, .03, 0); a, b = sorted((sg * 20.0, sg * 22.6)); m.box(a, b, e[1] - .25, e[1] + .25, ZG - .1, ZG + .52, wall, cap)      # return at the foot of the wall
        P, n = line((14.35, 68.7), (7., 68.7)) if sg > 0 else line((-7., 68.7), (-14.35, 68.7)); pbox(m, P, 0, n, ZG - .1, ZG + .78, -.42, 0, wall, skip='B'); pbox(m, P, -.05 if sg > 0 else 0, n if sg > 0 else n + .05, ZG + .78, ZG + .90, -.46, .04, cap)
        # soil of the wedge between cheek and ramp, rising with the ramp
        qs = np.linspace(.03, .86, 24)
        for a, b in zip(qs, qs[1:]): pa, pb = C(13.85, a, rz(a) + .05), C(13.85, b, rz(b) + .05); xa = 8.7; F([(sg * xa, pa[1], max(pa[2], ZG + .8)), (pa[0], pa[1], max(pa[2], ZG + .6)), (pb[0], pb[1], max(pb[2], ZG + .6)), (sg * xa, pb[1], max(pb[2], ZG + .8))], E.soil) if abs(pb[0]) > xa else None
        # tree bed beside the ramp
        q = [(sg * x, y) for x, y in ((21.2, 68.3), (27.2, 68.3), (28.0, 62.), (27.6, 57.4), (22.0, 57.0), (21.0, 60.8))][::1 if sg < 0 else -1]; i_ = inset(q, .28)
        for j in range(6): k = (j + 1) % 6; m.face([(*q[j], ZG + .34), (*q[k], ZG + .34), (*i_[k], ZG + .34), (*i_[j], ZG + .34)], cap); m.face([(*q[j], ZG - .1), (*q[k], ZG - .1), (*q[k], ZG + .34), (*q[j], ZG + .34)], wall); m.face([(*i_[k], ZG), (*i_[j], ZG), (*i_[j], ZG + .34), (*i_[k], ZG + .34)], wall)
        m.face([(*p, ZG + .22) for p in i_], E.litter)
        # terrace in front of the wing and three planted tiers stepping down to the garden
        W = lambda a, o_, z: (*wp(sg, a, o_), z); Q = lambda p, mt: m.face(p[::-sg], mt); L_ = 57.5
        Q([W(-4.8, -3.0, FL - .006), W(L_, -3.0, FL - .006), W(L_, 6.2, FL - .006), W(-.9, 6.2, FL - .006), W(-4.8, 6.2, FL - .006)], terr); Q([W(L_, -3, ZG - .3), W(L_, 6.2, ZG - .3), W(L_, 6.2, FL), W(L_, -3, FL)][::-1], wall)
        gaps = [(17.6, 20.4), (37.2, 40.0)]; secs = [(-.2, 17.6), (20.4, 37.2), (40.0, L_)]
        for a, b in secs:
            for o0, o1, z0, z1 in ((5.85, 6.2, FL - .1, FL + .42), (6.2, 8.2, ZG - .3, FL - .43), (8.2, 10.2, ZG - .3, FL - .95), (10.2, 12.2, ZG - .3, FL - 1.46)):
                a_ = a if a > 5 or o0 < 6.1 else a + (o1 - 6.2) * .12; m.box(a_, b, o0, o1, z0, z1, wall, wall if o0 < 6 else E.soil, X=lambda x, y, z: W(x, y, z)); m.box(a_, b, o1 - .30 if o0 > 6 else o0 - .05, o1 + .04, z1 - .001, z1 + .09, cap, X=lambda x, y, z: W(x, y, z), bottom=True); [m.box(*u, o0, o1, z1 - .001, z1 + .09, cap, X=lambda x, y, z: W(x, y, z)) for u in ((a_, a_ + .25), (b - .25, b)) if o0 > 6]
        for a, b in gaps:
            for k_ in range(12): z = FL - r * (k_ + 1); m.box(a + .02, b - .02, 6.2 + .42 * k_, 6.2 + .42 * (k_ + 1), ZG - .2, z, wall, gran, X=lambda x, y, z_: W(x, y, z_))
    ob = m.build(cN)
    font = bpy.data.fonts.load(r'C:\Windows\Fonts\simkai.ttf'); gold = mat_plain('LetterGold', (.72, .50, .17), .32, .85, var=.06)
    for ch, x, s in (('圖', 3.72, 1.72), ('書', .55, 1.72), ('館', -3.05, 1.72)):
        cu = bpy.data.curves.new('PorchLetter_' + ch, 'FONT'); cu.body = ch; cu.font = font; cu.size = s; cu.extrude = .05; cu.bevel_depth = .008; cu.offset = .018; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.materials.append(gold); t = bpy.data.objects.new('PorchLetter_' + ch, cu); cN.objects.link(t); t.location = (x, yf + .10, 7.95); t.rotation_euler = (math.pi / 2, 0, math.pi)

def _spline(P, n):
    """Catmull-Rom through the points, uniform in chord length"""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .5)]; m = len(P); T = np.zeros_like(P)
    for i in range(m): a, b = max(0, i - 1), min(m - 1, i + 1); T[i] = (P[b] - P[a]) / (d[b] - d[a])
    out = []
    for s in np.linspace(0, d[-1], n): i = min(m - 2, int(np.searchsorted(d, s, 'right') - 1)); h = d[i + 1] - d[i]; t = (s - d[i]) / h; out.append((2 * t ** 3 - 3 * t * t + 1) * P[i] + (t ** 3 - 2 * t * t + t) * h * T[i] + (-2 * t ** 3 + 3 * t * t) * P[i + 1] + (t ** 3 - t * t) * h * T[i + 1])
    return np.array(out)
def weld(o):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-4); bm.to_mesh(o.data); bm.free(); return o
def leaf(name, coll, A, B, M, mat, loc, nu=70, nv=28, th=.03):
    """skin between edge curves A and B through the middle curve M (quadratic across)"""
    a, b, c = (_spline(np.array(q, float), nu) for q in (A, B, M)); m = MB(name); V = np.zeros((nu, nv, 3)); t = np.linspace(0, 1, nv)[:, None]
    for i in range(nu): k = 2 * c[i] - (a[i] + b[i]) / 2; V[i] = (1 - t) ** 2 * a[i] + 2 * t * (1 - t) * k + t * t * b[i]
    for i in range(nu - 1):
        for j in range(nv - 1): m.face([V[i, j], V[i, j + 1], V[i + 1, j + 1], V[i + 1, j]], mat)
    return weld(m.build(coll, loc, smooth=True))
def flame(E, cS, x=FX, y=FY, z=.15):
    # two wrapped leaves; geometry solved from p01_10 (seen from the east) and the July clip (seen from the south)
    st = mat_plain('BrushedSteel', (.50, .485, .46), .30, 1., var=.07, scale=3.); rg = mat_tile('RedGranite', (.190, .122, .102), (.172, .110, .092), (.05, .035, .03), 4., .535, .006, .28, streak=.03, speck=.20); dk = mat_tile('DarkGranite', (.040, .043, .047), (.034, .037, .041), (.02, .02, .02), 1.07, 1.07, .004, .16, streak=0, speck=.12)
    m = MB('SoulSculpture'); h = 1.511; m.prism([(x, y - h), (x + h, y), (x, y + h), (x - h, y)], z - .02, z + .14, dk)
    for cx, zt in ((-.30, 1.344), (.305, 1.660)): m.cyl(x + cx, y - .02, .268, .268, z + .13, z + zt, rg, 48)
    m.build(cS)
    # coordinates relative to the slab centre at ground level
    Sf = [(.20, -.16, 1.62), (.12, -.50, 1.84), (.02, -.74, 2.14), (.16, -.74, 2.52), (.56, -.64, 2.92), (.76, -.50, 3.28), (.74, -.46, 3.68)]      # free edge of the south flap, in front of the sphere
    Rd = [(.34, -.16, 1.62), (.66, -.40, 1.84), (1.06, -.58, 2.20), (1.36, -.66, 2.64), (1.50, -.64, 3.05), (1.53, -.58, 3.53)]                   # ridge up to the shoulder
    Mf = [(.27, -.19, 1.62), (.42, -.54, 1.84), (.58, -.78, 2.17), (.80, -.82, 2.58), (1.10, -.74, 3.00), (1.18, -.60, 3.60)]
    leaf('FlameA', cS, Sf, Rd, Mf, st, (x, y, z))
    U = Rd[:-1] + [(1.53, -.58, 3.53), (1.02, -.50, 3.70), (.60, -.40, 4.00), (.25, -.27, 4.55), (.0, -.17, 5.10), (-.16, -.11, 5.72)]            # shoulder and upper edge
    W_ = [(.36, .10, 1.62), (.62, .28, 1.95), (.90, .30, 2.45), (.94, .22, 2.85), (.72, .16, 3.35), (.34, .13, 3.80), (.02, .10, 4.30), (-.16, .06, 4.80), (-.21, -.02, 5.30), (-.16, -.11, 5.72)]      # north / west free edge
    Mb = [(.42, -.02, 1.62), (.84, .02, 1.90), (1.22, .04, 2.30), (1.40, .0, 2.75), (1.36, -.08, 3.20), (1.04, -.08, 3.62), (.56, -.06, 4.02), (.18, -.05, 4.50), (-.05, -.06, 5.05), (-.16, -.11, 5.72)]
    leaf('FlameB', cS, U, W_, Mb, st, (x, y, z), 90, 30)
    Se = [(-.24, -.14, 1.30), (-.02, -.42, 1.62), (.157, -.78, 2.10), (-.10, -.80, 2.03), (-.42, -.76, 2.16), (-.72, -.62, 2.44), (-.95, -.40, 2.84), (-1.05, -.16, 3.28), (-1.06, 0., 3.72)]      # small leaf: south edge with its corner
    Wr = [(-.36, -.02, 1.30), (-.62, -.10, 1.60), (-.88, -.16, 1.98), (-1.06, -.18, 2.36), (-1.15, -.14, 2.72), (-1.17, -.08, 3.05), (-1.12, -.02, 3.42), (-1.06, 0., 3.72)]
    Ms = [(-.30, -.13, 1.30), (-.36, -.34, 1.60), (-.42, -.60, 1.92), (-.66, -.62, 2.18), (-.88, -.48, 2.50), (-1.04, -.32, 2.86), (-1.09, -.12, 3.30), (-1.06, 0., 3.72)]
    leaf('FlameC', cS, Se, Wr, Ms, st, (x, y, z), 70, 24)
    No = [(-.28, .12, 1.30), (-.24, .40, 1.62), (-.30, .60, 1.95), (-.55, .62, 2.22), (-.84, .42, 2.56), (-1.02, .20, 2.95), (-1.08, .08, 3.35), (-1.06, 0., 3.72)]
    Mn = [(-.34, .06, 1.30), (-.54, .20, 1.60), (-.72, .34, 1.94), (-.92, .30, 2.28), (-1.06, .16, 2.64), (-1.12, .07, 3.00), (-1.11, .03, 3.40), (-1.06, 0., 3.72)]
    leaf('FlameD', cS, Wr, No, Mn, st, (x, y, z), 70, 24)
    m = MB('SoulSphere'); m.ball(x + .024, y + .024, z + 2.486, .652, st, 72); weld(m.build(cS, smooth=True))

# ---------------------------------------------------------------- lawn, emblem hedges, flag pole (levels of the flat ground; lowered with it afterwards)
LAWN = [(11.9, 87), (11.9, 129.8), (11., 129.8), (11., 131.9), (5.2, 131.9), (5.2, 133.3), (2.8, 133.3), (2.8, 130.2), (-.8, 130.2), (-.8, 133.3), (-3.6, 133.3), (-3.6, 131.9), (-9.8, 131.9), (-9.8, 129.8), (-10.7, 129.8), (-10.7, 87), (-2.25, 87), (.35, 89.6), (2.95, 87)]
PAVED = [(-13., 78.6), (13.9, 78.6), (13.9, 131.), (12.2, 131.), (12.2, 133.8), (6.8, 133.8), (6.8, 135.6), (-5.5, 135.6), (-5.5, 133.8), (-10.8, 133.8), (-10.8, 131.), (-13., 131.)]
def lawn(E, cS, cV, M, GP):
    m = MB('NorthLawn'); z = .15; pk = bpy.data.materials['PavingPinkPale']; cap = bpy.data.materials['CapPale']; blk = E.gdark; pale = E.pave
    q = inset(PAVED, .38); n = len(PAVED)
    for i in range(n): j = (i + 1) % n; m.face([(*PAVED[i], z + .001), (*PAVED[j], z + .001), (*q[j], z + .001), (*q[i], z + .001)], cap); m.face([(*PAVED[i], -.05), (*PAVED[j], -.05), (*PAVED[j], z), (*PAVED[i], z)], E.riserm)
    m.face([(*p, z) for p in PAVED], pk); q = inset(LAWN, .16); n = len(LAWN)
    for i in range(n): j = (i + 1) % n; m.face([(*LAWN[i], z + .05), (*LAWN[j], z + .05), (*q[j], z + .05), (*q[i], z + .05)], cap); m.face([(*LAWN[i], z), (*LAWN[j], z), (*LAWN[j], z + .05), (*LAWN[i], z + .05)], cap)
    m.face([(*p, z + .03) for p in q], E.lawn)
    # slot drains in the paving south of the lawn: a long rectangle (p01_10, June clip)
    def slot(x0, x1, y0, y1):
        m.face([(x0, y0, z + .003), (x1, y0, z + .003), (x1, y1, z + .003), (x0, y1, z + .003)], pale); h = x1 - x0 > y1 - y0; a, b = (x0, x1) if h else (y0, y1); c = (y0 + y1) / 2 if h else (x0 + x1) / 2
        for u in np.arange(a + .1, b - .15, .34): r = (u, u + .2, c - .06, c + .06) if h else (c - .06, c + .06, u, u + .2); m.face([(r[0], r[2], z + .005), (r[1], r[2], z + .005), (r[1], r[3], z + .005), (r[0], r[3], z + .005)], blk)
    for y in (81.2, 83.4): slot(-8., 8.8, y - .18, y + .18)
    for x in (-8.18, 8.62): slot(x, x + .36, 81.38, 83.22)
    for x, y in ((-3.6, 84.9), (4.3, 84.9), (-3.6, 79.8), (4.3, 79.8)): m.face([(x - .45, y - .45, z + .004), (x + .45, y - .45, z + .004), (x + .45, y + .45, z + .004), (x - .45, y + .45, z + .004)], E.grate)
    mh = bpy.data.materials['Manhole']; [m.face([(x + .42 * math.cos(t), y + .42 * math.sin(t), z + .062) for t in np.linspace(0, 6.283, 22, endpoint=False)], mh) for x, y in ((9.4, 88.2), (9.6, 98.), (6.6, 122.6), (-8.6, 121.))]
    # flag pole on a black cube
    px, py = .65, 132.6; dk = bpy.data.materials['DarkGranite']; m.box(px - 1.05, px + 1.05, py - 1.05, py + 1.05, z, z + .16, dk); m.box(px - .42, px + .42, py - .42, py + .42, z + .16, z + 1.45, dk); m.cyl(px, py, .085, .042, z + 1.45, z + 13.3, E.silver, 16); m.ball(px, py, z + 13.36, .10, E.gold, 14)
    # stone ball on a tapering pedestal, information board
    bx, by = .6, 118.6; w = E.colst; m.cyl(bx, by, .46, .46, z, z + .10, w, 24); m.cyl(bx, by, .36, .20, z + .10, z + 1.02, w, 24); m.cyl(bx, by, .30, .34, z + 1.02, z + 1.14, w, 24); m.build(cS); m = MB('LawnBall'); m.ball(bx, by, z + 1.60, .50, mat_plain('StoneBall', (.215, .21, .20), .55, var=.3, scale=4, bump=.3), 40); weld(m.build(cS, smooth=True))
    m = MB('LawnBoard'); P, n = line((10.4, 129.0), (8.6, 129.0)); [m.tube(P(t, z, 0), P(t, z + 1.55, 0), .035, M['fr'], 8) for t in (.08, n - .08)]; m.box(0, n, -.03, .03, .55, 1.5, M['ac'], X=lambda x, y, z_: P(x, z + z_, y + (z_ - .55) * -.35), bottom=True); m.box(.08, n - .08, .03, .035, .62, 1.43, M['white'], X=lambda x, y, z_: P(x, z + z_, y + (z_ - .55) * -.35)); m.build(cS)
    # emblem bed: two green crescents and two golden commas, point-symmetric about the centre
    Lb = mat_leaf('LeafGoldBox', (.33, .30, .015), (.62, .56, .050), .2); GB = make_bush('GoldHedge', 27, 3600, .085, Lb, True); Lg = mat_leaf('LeafBoxDeep', (.020, .060, .008), (.075, .150, .018), .2); HG = make_bush('EmblemHedge', 29, 4200, .080, Lg, True)
    def ribbon(Q, h, me, sg, zz, u0=.46):
        Q = np.array(Q, float); P = _spline(Q, 300); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))]; k = max(2, int(s[-1] / u0)); u = (np.arange(k) + .5) * s[-1] / k; p = np.c_[[np.interp(u, s, P[:, a]) for a in range(3)]].T; d = np.gradient(p[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
        for q, t in zip(p, d):
            w_ = max(.35, q[2]); c = max(1, round(w_ / .5)); nn = np.array([-t[1], t[0]])
            for i in range(c): e = q[:2] + nn * (w_ / c * (i + .5) - w_ / 2); inst(me, cV, CX + sg * e[0], CY + sg * e[1], zz, 1, rz=math.atan2(sg * t[1], sg * t[0]) + int(RN.integers(2)) * math.pi, sc=(u0 * 1.35, w_ / c * 1.18, h * RN.uniform(.96, 1.04)))
    for sg in (1, -1):      # x, y, width of the hedge
        ribbon([(-2.9, -4.7, .4), (-3.9, -4.75, 1.5), (-5.2, -4.55, 2.2), (-6.9, -3.6, 2.4), (-8.2, -1.9, 2.4), (-8.6, 0, 2.3), (-8.3, 2.2, 2.3), (-7., 4.1, 2.3), (-5., 5.5, 2.1), (-3., 6.2, 1.7), (-2., 6.45, 1.1), (-1.5, 6.52, .5)], .95, HG, sg, z + .02)
        ribbon([(2.2, 1.95, .6), (2.32, 1.65, 1.9), (2.5, 1.15, 3.0), (2.75, .2, 3.9), (2.85, -.9, 4.1), (2.75, -2.0, 3.9), (2.3, -3.3, 3.3), (1.3, -4.7, 2.6), (-.2, -5.9, 2.), (-2.2, -6.7, 1.5), (-4.4, -6.85, 1.1), (-6.5, -6.2, .9), (-8., -5., .6)], .78, GB, sg, z + .02)
    Lp = mat_leaf('LeafPhlox', (.075, .105, .045), (.25, .21, .15), .3); PH = make_bush('PhloxClump', 31, 6000, .05, Lp)
    for x, y in [(RN.uniform(-6.5, -1.2), RN.uniform(119.0, 120.8)) for _ in range(9)] + [(RN.uniform(2.2, 7.4), RN.uniform(119.0, 120.8)) for _ in range(9)]: inst(PH, cV, x, y, z, 1, sc=(.5, .5, .34))
    ok = lambda x, y: inside((x, y), inset(LAWN, .2)); bed = lambda x, y: ((x - CX) / 9.2) ** 2 + ((y - CY) / 7.2) ** 2 < 1.
    for x in np.arange(-9.5, 11.9, 2):
        for y in np.arange(88.2, 133., 2):
            if all(ok(x + a, y + b) for a, b in ((-.95, -.95), (.95, -.95), (.95, .95), (-.95, .95))): inst(GP[int(RN.integers(len(GP)))], cV, x, y, z + .03, 1, rz=int(RN.integers(4)) * math.pi / 2, sc=(1., 1., RN.uniform(.5, .75)))
            else: [inst(GP[int(RN.integers(len(GP)))], cV, x + a, y + b, z + .03, 1, rz=int(RN.integers(4)) * math.pi / 2, sc=(.5, .5, .6)) for a in (-.5, .5) for b in (-.5, .5) if all(ok(x + a + c, y + b + d) for c, d in ((-.47, -.47), (.47, -.47), (.47, .47), (-.47, .47)))]

def west_edge(E, cS, cV, protos):
    """tall evergreen shrubs and cedars west of the lawn as in p01_10 (bearings from the solved camera) instead of the street ginkgos"""
    Ls = mat_leaf('LeafTallShrub', (.045, .085, .020), (.13, .19, .055), .2); E.shrub = make_bush('TallShrub', 41, 52000, .026, Ls); k = 0
    for o in list(cV.objects):
        x, y = o.location[:2]
        if -62 < x < -27 and 58 < y < 85 and o.type == 'MESH' and o.data.name.startswith('CGinkgo'): bpy.data.objects.remove(o); k += 1
    for x, y, a, h in ((-40.3, 74.4, 5.2, 5.9), (-43.6, 76.6, 5.6, 6.3), (-39.6, 78.6, 4.2, 4.9), (-46.5, 73.0, 4.4, 5.0)): inst(E.shrub, cV, x, y, -.1, 1, rz=RN.uniform(0, 6), sc=(a, a, h))
    for x, y, s in ((-33.6, 58.6, 1.05), (-36.6, 60.6, .98), (-48.5, 80.5, .85)): inst(protos['CO'][int(RN.integers(len(protos['CO'])))], cV, x, y, -.05, s, rz=RN.uniform(0, 6))
    print('west edge: %d ginkgos replaced' % k)

def garden(E, cN, protos):
    """planting on the terraces, wedges and tree beds; cN is not lowered with the ground, so z is the building datum"""
    HE, SH, BU, GP = E.HE, E.SH, E.BU, E.GP; gy = bpy.data.meshes['GoldHedge']; hg = bpy.data.meshes['EmblemHedge']; pick = lambda a: a[int(RN.integers(len(a)))]
    BR, GG, CO, PL, GK, MP = (protos[k] for k in ('BR', 'GG', 'CO', 'PL', 'GK', 'MP')); rz = lambda q: ZG + .02 + (FL - ZG - .02) * min(1., max(0., (q - .165) / .80))
    for sg in (1, -1):
        for q in np.linspace(.07, .82, 30):      # clipped wedge along the ramp, lower planting by the stair
            r1 = 13.72; x1 = r1 * math.cos(q); w = min(2.4, max(.5, (x1 - 8.8) * .62)); z = max(rz(q) - .14, ZG + .46); c = max(1, round(w / .55)); [inst(gy if sg > 0 else hg, cN, sg * (r1 - w / c * (i + .5)) * math.cos(q), 69 - (r1 - w / c * (i + .5)) * math.sin(q), z, 1, rz=sg * -q + (0 if sg > 0 else math.pi), sc=(w / c * 1.12, .50, .72)) for i in range(c)]
        for x, y in [(RN.uniform(9.2, 11.4), RN.uniform(64.6, 67.8)) for _ in range(9)]: inst(pick(SH), cN, sg * x, y, ZG + .78, RN.uniform(.38, .62))
        for o0, z, me, h in ((6.2, FL - .43, HE, .55), (8.2, FL - .95, hg, .50), (10.2, FL - 1.46, HE, .55)):
            for a, b in ((.6, 17.2), (20.8, 36.8), (40.4, 57.)):
                n = max(1, round((b - a) / 1.2)); an = math.atan2(NU[1], sg * NU[0])
                for i in range(n):
                    if RN.random() < .04: continue
                    p = wp(sg, a + (b - a) * (i + .5) / n, o0 + .92); inst(me, cN, *p, z - .02, 1, rz=an, sc=((b - a) / n * 1.05, 1.25, h * RN.uniform(.9, 1.1)))
        for x, y in [(RN.uniform(22.4, 26.6), RN.uniform(58.4, 67.2)) for _ in range(10)]: inst(pick(BU), cN, sg * x, y, ZG + .2, RN.uniform(.5, 1.1))
        if sg > 0: inst(pick(GG), cN, 24.2, 62.6, ZG + .15, .52)
        else: inst(E.shrub, cN, -25.4, 61.6, ZG + .1, 1, sc=(5.0, 5.4, 6.0))
        # garden between terraces and ring road: dense broadleaf crowns on both sides (drone film)
        T = ((9., 15.2, 'BR', .62), (15.5, 17.5, 'GG', .70), (23.5, 15.6, 'BR', .85), (30., 18.0, 'PL', .85), (35.5, 14.6, 'GG', .8), (42., 17.2, 'BR', .85), (49.5, 15.0, 'GG', .8), (4.5, 20.5, 'CO', .7), (21., 22.0, 'PL', .8)) if sg > 0 else ((6.5, 15.5, 'BR', 1.02), (13., 18.6, 'BR', 1.1), (17.5, 14.4, 'GG', .95), (25., 16.4, 'BR', 1.05), (33., 15.0, 'PL', .95), (41., 17., 'BR', .95), (49.5, 14.8, 'GG', .9), (9.5, 23.5, 'CO', .9), (21., 23.0, 'PL', .95))
        for a, o, k, s in T: p = wp(sg, a, o); inst(pick(protos[k]), cN, *p, dz(*p) - .08, s * RN.uniform(.95, 1.05))
        for a in np.arange(1, 56, 2.):
            for o in np.arange(13.2, 25., 2.): p = wp(sg, a, o); inst(pick(GP), cN, *p, dz(*p) - .055, 1, rz=0, sc=(1.02, 1.02, .8)) if abs(p[0]) > 21.5 or p[1] < 56 else None

# ---------------------------------------------------------------- lowering of the northern ground
def lower(colls, rigid=(), skip=()):
    """lift or drop everything that stands on the ground by dz(x, y): large single meshes are cut along the nodes of the profile first"""
    import bmesh
    from mathutils import Vector
    bpy.context.view_layer.update(); n = 0
    for c in colls:
        for o in c.objects:
            if o.name in skip or o.type == 'CAMERA': continue
            w = o.matrix_world
            if o.type != 'MESH' or o.data.users > 1 or c.name in rigid:
                b = [w @ Vector(q) for q in o.bound_box] if c.name in rigid and o.type == 'MESH' else None; x, y = ((min(p[a] for p in b) + max(p[a] for p in b)) / 2 for a in (0, 1)) if b else w.translation[:2]; d = dz(x, y)
                if d: o.location.z += d; n += 1
                continue
            me = o.data; mw = np.array(w); iv = np.linalg.inv(mw)
            def world(): k = len(me.vertices); co = np.empty(k * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); return co, co @ mw[:3, :3].T + mw[:3, 3]
            co, W = world()
            if not len(W) or not (np.any(np.abs(dzv(W[:, 0], W[:, 1])) > 1e-6) or (W[:, 1].min() < -76 and W[:, 1].max() > -55)): continue
            lo, hi = W.min(0), W.max(0); south = lo[1] < -55.3 and hi[1] > YF and lo[0] < 44 and hi[0] > -44; cuts = [(1, y) for y in YN if lo[1] < y < hi[1] and (y > -1 or south)]
            if south: cuts += [(0, sg * x) for x in XN for sg in (-1, 1) if lo[0] < sg * x < hi[0]]
            if cuts:
                bm = bmesh.new(); bm.from_mesh(me); M = mw[:3, :3]
                for ax, v in cuts:
                    F = bm.faces[:] if v > -1 and ax == 1 else [f for f in bm.faces if (lambda q: min(p[1] for p in q) < -55.2 and max(p[1] for p in q) > YF - .1 and min(p[0] for p in q) < 44.1 and max(p[0] for p in q) > -44.1)([w @ v_.co for v_ in f.verts])]
                    Es = {e for f in F for e in f.edges}; Vs = {v_ for f in F for v_ in f.verts}; pt = [0, 0, 0, 1]; pt[ax] = v; bmesh.ops.bisect_plane(bm, geom=[*Vs, *Es, *F], dist=1e-5, plane_co=Vector((iv @ np.array(pt))[:3]), plane_no=Vector(mw[ax, :3]).normalized())
                bm.to_mesh(me); bm.free(); co, W = world()
            co += np.outer(dzv(W[:, 0], W[:, 1]), iv[:3, 2]).astype(np.float32); me.vertices.foreach_set('co', co.ravel()); me.update(); n += 1
    return n

# ---------------------------------------------------------------- south side: steps between the flower bed and the pool, sculpture surroundings, slogan
def pool_north(E, cN, M):
    """recess with splayed sides, six steps, striped tile floor with two gratings (March and December clips, p13_00, p13_02); building datum"""
    HW, NY = campus_w.HW, campus_w.YNE; m = MB('PoolSteps'); ppk = bpy.data.materials['PavingPinkPale']; pw = bpy.data.materials['PavingPale']; tl = mat_tile('PoolFloorTile', (.43, .44, .43), (.39, .40, .39), (.20, .20, .19), .096, .096, .009, .45, streak=0, blotch=.16, speck=.05); bl = mat_tile('PoolFloorBlue', (.20, .32, .43), (.17, .28, .39), (.20, .20, .19), .096, .096, .009, .4, streak=0, blotch=.14); tr = mat_tile('StepTread', (.40, .385, .355), (.37, .355, .325), (.16, .15, .14), 1.2, 5., .006, .65, streak=0, blotch=.2, speck=.08); rs = mat_tile('StepRiser', (.27, .262, .245), (.24, .232, .215), (.075, .070, .065), .096, .096, .013, .6, streak=0, blotch=.2)
    def off(d): xc, xs = (DC + d + .511 * (109.7 - d)) / .859, (DC + d + .511 * (113.9 - d)) / .859; return [(16.6, YF + d), (xs, YF + d), (xc, -109.7 + d), (-xc, -109.7 + d), (-xs, YF + d), (-16.6, YF + d)]
    for k in range(1, 7):
        A, B = off(.38 * (k - 1)), off(.38 * k); A_ = off(.38 * (k - 1) - .015); z = .15 * k
        for i in range(5):
            L_ = math.dist(A[i], A[i + 1]); m.face([(*A[i + 1], z - .15), (*A[i], z - .15), (*A[i], z - .035), (*A[i + 1], z - .035)], rs, [(0, z - .15), (L_, z - .15), (L_, z - .035), (0, z - .035)]); m.face([(*A_[i + 1], z - .035), (*A_[i], z - .035), (*A_[i], z), (*A_[i + 1], z)], tr)
            if k < 6: m.face([(*B[i], z), (*B[i + 1], z), (*A_[i + 1], z), (*A_[i], z)], tr)
    e, f = off(1.885), off(2.4); [m.face([(*f[i], UP + .002), (*f[i + 1], UP + .002), (*e[i + 1], UP + .002), (*e[i], UP + .002)], tr) for i in range(5)]; m.face([(*p, UP - .001) for p in off(1.9)[::-1]] + [(16.6, -104.5, UP - .001), (-16.6, -104.5, UP - .001)], ppk)
    m.face([(*p, -.010) for p in off(-.0)[::-1]] + [(16.6, NY, -.010), (-16.6, NY, -.010)], pw); [m.face([(x, y, -.010) for x, y in ((a, -128.), (b, -128.), (b, NY), (a, NY))], pw) for a, b in ((-16.6, -HW), (HW, 16.6))]
    yt = lambda x: -109.7 if abs(x) < 4.9 else (DC - .859 * abs(x)) / .511
    m.face([(x, y, -.004) for x, y in ((-6, NY + .28), (6, NY + .28), (6, yt(6)), (4.9, -109.7), (-4.9, -109.7), (-6, yt(6)))], tl)
    for x in np.arange(-5.76, 5.8, .48): m.face([(x - .048, NY + .28, -.001), (x + .048, NY + .28, -.001), (x + .048, yt(x + .048), -.001), (x - .048, yt(x - .048), -.001)], bl)
    wall, cap = bpy.data.materials['CheekGranite'], bpy.data.materials['CapPale']
    for sg in (-1, 1): a, b = sorted((sg * 16.6, sg * 16.92)); m.box(a, b, YF, -104.5, -.15, UP + .14, wall); m.box(a - .04, b + .04, YF - .04, -104.5, UP + .14, UP + .24, cap, bottom=True)
    m.build(cN); lg = bpy.data.objects['LampGarden'].data; [inst(lg, cN, sg * 15.9, y, UP, 1) for sg in (-1, 1) for y in (-106.0, -110.5)]

def key_area(E, cS, cV, M, protos):
    """slab with brick kerb, plaque, pink brick paving, asphalt road and two trees in square stone planters south of it (December clip, p13_00)"""
    import campus_sp; from campus_s import KC; kx, ky = KC; m = MB('KeySurround'); mat_tile('KerbBrick', (.23, .115, .085), (.20, .10, .075), (.12, .10, .09), .24, .07, .008, .8, streak=.05)      # plinth, road and planters: campus_sp
    ss_pl = mat_plain('KeyPlaqueSteel', (.56, .58, .60), .24, .88, var=.04)
    ss_et = mat_plain('KeyPlaqueEtch', (.13, .14, .15), .45, .32, var=.04)
    # Flush ground-level brushed stainless-steel plaque (replaces protruding 0.34m stone wedge)
    m.box(-.58, .58, ky - 4.66, ky - 3.76, -.004, .005, ss_pl)
    for a, b, c, d in ((-.52, .52, ky - 4.60, ky - 4.585), (-.52, .52, ky - 3.835, ky - 3.82),
                       (-.52, -.505, ky - 4.585, ky - 3.835), (.505, .52, ky - 4.585, ky - 3.835)):
        m.face([(a, c, .006), (b, c, .006), (b, d, .006), (a, d, .006)], ss_et)
    for row_i, (hw_l, y_l) in enumerate(((.24, ky - 3.96), (.42, ky - 4.10), (.42, ky - 4.21), (.42, ky - 4.32), (.36, ky - 4.43))):
        ht_l = .018 if row_i == 0 else .010
        m.face([(-hw_l, y_l - ht_l, .0062), (hw_l, y_l - ht_l, .0062), (hw_l, y_l + ht_l, .0062), (-hw_l, y_l + ht_l, .0062)], ss_et)
    for sx in (-.53, .53):
        for sy in (ky - 4.61, ky - 3.81):
            m.cyl(sx, sy, .010, .010, .005, .007, ss_et, 8)
    n = 0
    for o in list(cV.objects) + list(cS.objects):      # nothing may stand on the road
        x, y = o.location[:2]
        if -39.5 < x < 35.2 and -212.8 < y < -204.4 and o.type == 'MESH' and o.data.users > 1:
            if o.data.name.startswith('LampGold'): o.location.y = -213.6
            else: bpy.data.objects.remove(o); n += 1
    print('road south of the sculpture: %d plants removed' % n); PL = protos['PL']
    import random
    for i in range(4): RN.uniform(.72, .82); RN.uniform(0, 6); random.uniform(.93, 1.07)      # four trees now in campus_sp; keeps the random stream
    m.build(cS).data.transform(campus_sp.key_matrix(KC))

def slogan(cN):
    """red free-standing characters on the south terrace (February clip); arc of the top step"""
    red = mat_plain('SloganRed', (.50, .012, .012), .35, .0, var=.05, coat=.3); w = mat_plain('SloganBase', (.45, .45, .44), .5); font = bpy.data.fonts.load(r'C:\Windows\Fonts\simhei.ttf'); r = 48.84 / K - .75; cy = -13.33 / K; tx = '勇担时代使命 谱写强国华章'; p = 1.62; m = MB('SloganBase'); u = -(len(tx) - 1) / 2 * p
    for ch in tx:
        a = u / r; x, y = r * math.sin(a), cy - r * math.cos(a); u += p
        if ch == ' ': continue
        cu = bpy.data.curves.new('Slogan_' + ch, 'FONT'); cu.body = ch; cu.font = font; cu.size = 1.5; cu.extrude = .05; cu.offset = .012; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.materials.append(red); t = bpy.data.objects.new('Slogan_' + ch, cu); cN.objects.link(t); t.location = (x, y, FL + .98); t.rotation_euler = (math.pi / 2, 0, a)
        X = lambda s, d, z, a=a, x=x, y=y: (x + s * math.cos(a) - d * math.sin(a), y + s * math.sin(a) + d * math.cos(a), z); m.box(-.72, .72, -.14, .20, FL, FL + .16, w, X=X)
    m.build(cN)
