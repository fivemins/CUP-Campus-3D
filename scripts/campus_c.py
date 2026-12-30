# Canteen no. 1, canteen no. 2 and the Heyuan restaurant in the west wing of no. 2. TRUE metres, scene frame.
# Evidence: two photos of the school's own article (thepaper.cn 31974266, 2025-11-15: no. 26 front of canteen 1, no. 27 north corner of
# canteen 2; both cameras solved), the mirrored second entrance of canteen 1 (baijiahao 1842169842773802508), the Heyuan photo on
# cup.edu.cn/culture, drone clip BV16G4y1Z7oD at 79.5 s (camera solved) for heights and the court side, satellite mosaic for the plans.
import bpy, math
import numpy as np
from kit2 import *
from kit import inst, line
from campus_b import rc, inset, inside
RC = np.random.default_rng(2025)
RH, LH, N0 = np.array([-.690, -.724]), np.array([.724, -.690]), np.array([83., -69.1])      # canteen 2: axes along the two street fronts, from their corner
def W(r, l): return tuple(N0 + RH * r + LH * l)
CAN = [(112, -159.8), (129.4, -172.4), (146.2, -155.6), (146.2, -125.2), (129.4, -108.4), (112, -121), (106, -128), (106, -152.8)]      # canteen 1, mirror-symmetric about y = -140.4
A0, A1 = 3.9, 13.9; TC = 8.9; ZL, ZS, H1 = 1.95, 9.75, 20.6; DC, DB = -3.0, -6.7; FL1 = [1.95 + 4.35 * k for k in range(4)]; ZR1 = 19.75
HM = 15.9; G = [(.35, 9.85), (1.9, 7.75), (1.95, 5.85), (5.85, 1.95), (7.75, 1.9), (9.85, .35)]      # canteen 2: height of the main block, glass bay under the corner
WW = [(49.8, -105.2), (42.8, -110.8), (42.8, -130.8), (53.5, -130.8), (53.5, -109.0)]
KIT = [(53.4, -120.5), (70, -120.5), (70, -116.6), (94, -116.6), (98, -99), (80, -97), (60, -103), (53.4, -109.)]
_P_SW, _ = line(CAN[0], CAN[1])
CAN1_ANNEX = [_P_SW(1.0, 0, 4.3)[:2], _P_SW(17.8, 0, 4.3)[:2], _P_SW(17.8, 0, 0)[:2], _P_SW(1.0, 0, 0)[:2]]      # 1-storey white-roofed lean-to along SW wall (Photo 1, CCW)
FOOT = [CAN, CAN1_ANNEX, [W(*p) for p in ((0, 0), (48.7, 0), (48.7, 6.1), (24.1, 6.1), (24.1, 18.2), (14.5, 28.3), (9.6, 30), (0, 30))], WW, rc(43.5, 53.5, -140.3, -130.8), KIT, [W(*p) for p in ((0, 30), (8.4, 30), (8.4, 48), (0, 48))]]

def mats(c):
    M = c.M
    if 'pa' in M: return M
    import campus_t; campus_t.mats(c); big = lambda n, col, r=.42, s=.07, b=.10: mat_tile(n, col, col, col, 80, 80, .001, r, streak=s, blotch=b, bump=.05, speck=.03, grime=0, u0=-31.3, v0=-27.7)
    M['pa'], M['pb'], M['pc'] = big('CanteenPanelA', (.405, .415, .425)), big('CanteenPanelB', (.380, .390, .400)), big('CanteenPanelC', (.428, .437, .445))      # canteen 1: smooth blue-grey panels
    M['ca'], M['cb'], M['cc'], M['cd'] = big('CementPanelA', (.335, .328, .312), .7, .12, .16), big('CementPanelB', (.300, .295, .282), .7, .13, .18), big('CementPanelC', (.368, .360, .343), .7, .10, .14), big('CementPanelD', (.420, .413, .395), .7, .06, .08)      # canteen 2: cement boards, a few newer ones
    M['jo'] = mat_plain('PanelJoint', (.095, .098, .100), .8, var=.05); M['jod'] = mat_plain('PanelJointWide', (.085, .088, .092), .7, var=.08); M['alu'] = mat_plain('AluPostGrey', (.40, .41, .415), .42, .35, var=.06); M['rail'] = mat_plain('RailSteel', (.34, .35, .36), .32, .75, var=.06)
    M['gca'] = mat_glass('GlassCanteen', (.010, .018, .018), (.150, .165, .125), .30, .03, 0., .7); M['gsp'] = mat_glass('GlassSpandrelGreen', (.150, .255, .235), (.20, .31, .285), .4, .16, 0., .5); M['sof'] = mat_plain('SoffitDark', (.040, .050, .056), .38, .3, var=.08); M['sofp'] = mat_plain('SoffitGrey', (.285, .285, .28), .8, var=.08, scale=.4)
    M['sbl'] = mat_plain('SignBlue', (.012, .115, .43), .32, var=.05); M['steel'] = mat_plain('DuctSteel', (.45, .455, .46), .34, .75, var=.18, scale=2.2); M['quilt'] = mat_plain('DoorQuilt', (.40, .41, .42), .36, .55, var=.28, scale=3.2, bump=.7, bscale=11); M['teal'] = mat_plain('NoticeTeal', (.03, .33, .36), .5, var=.04); M['logog'] = mat_plain('LogoGreen', (.10, .36, .08), .5, var=.05); M['redp'] = mat_plain('PosterRed', (.50, .025, .02), .45, var=.06); M['orp'] = mat_plain('PosterFood', (.62, .27, .06), .5, var=.5, scale=9)
    M['pinkst'] = mat_tile('PlinthPinkBeige', (.420, .375, .335), (.395, .350, .312), (.20, .18, .16), 1.0, .85, .008, .6, streak=.06, blotch=.12, speck=.08); M['brn'] = mat_tile('SignBrownRib', (.088, .050, .036), (.078, .045, .033), (.24, .17, .13), 60., .10, .007, .5, streak=.02); M['orb'] = mat_plain('BandOrange', (.80, .17, .02), .45, var=.05); M['navy'] = mat_plain('SignNavy', (.018, .045, .20), .4, var=.05); M['slitb'] = mat_plain('SlitBack', (.105, .108, .112), .6, var=.05); M['plantb'] = mat_plain('PlantDarkBlue', (.030, .048, .095), .5, var=.10); M['binG'] = mat_plain('BinGreen', (.022, .085, .035), .5, var=.10); M['lamp'] = mat_emit('CanteenLamps', (1., .95, .84), 1.5); M['alg'] = mat_plain('WinFrameGrey', (.300, .310, .315), .42, .3, var=.05); M['gran'] = mat_plain('BollardGranite', (.42, .42, .41), .75, var=.16, scale=9., bump=.15, bscale=60); M['curt'] = mat_plain('CurtainGreen', (.10, .16, .11), .9, var=.3, scale=6)
    return M

# ---------------------------------------------------------------- panelled wall
def clad(mb, P, t0, t1, z0, z1, ts, zs, ops, pal, M, frame='fd', jw=.018, dirt=None, light=None, pal2=None):
    """large panels with open joints: ts / zs = joint positions, pal = panel materials, ops = openings (kit2.facade dictionaries).
    light: chance that a panel is a newer, paler replacement (pal2)"""
    e = 1e-3; box = [(o['t'] - o['w'] / 2, o['t'] + o['w'] / 2, o['z'] - o['h'] / 2, o['z'] + o['h'] / 2) for o in ops]
    ts = sorted(t for t in ts if t0 + .05 < t < t1 - .05); zs = sorted(z for z in zs if z0 + .05 < z < z1 - .05)
    uq = lambda v: [x for i, x in enumerate(v) if i == 0 or x - v[i - 1] > e]
    T = uq(sorted({t0, t1, *ts, *(min(max(x, t0), t1) for b in box for x in b[:2])})); Z = uq(sorted({z0, z1, *zs, *(min(max(x, z0), z1) for b in box for x in b[2:])}))
    of = float(RC.uniform(-9, 9)); tone = {}
    hit = lambda t, z: any(b[0] < t < b[1] and b[2] < z < b[3] for b in box)
    for a, b in zip(T, T[1:]):
        for c, d in zip(Z, Z[1:]):
            tm, zm = (a + b) / 2, (c + d) / 2
            if hit(tm, zm): continue
            k = (sum(t < tm for t in ts), sum(z < zm for z in zs))
            if k not in tone: tone[k] = M[pal2 if light and RC.random() < light else pal[int(RC.integers(len(pal)))]]
            mb.face([P(a, c, 0), P(b, c, 0), P(b, d, 0), P(a, d, 0)], tone[k], [(a + of, c), (b + of, c), (b + of, d), (a + of, d)])
    w = jw / 2
    for t in ts:
        for c, d in zip(Z, Z[1:]):
            if not hit(t, (c + d) / 2): mb.face([P(t - w, c, .004), P(t + w, c, .004), P(t + w, d, .004), P(t - w, d, .004)], M['jo'])
    for z in zs:
        for a, b in zip(T, T[1:]):
            if not hit((a + b) / 2, z): mb.face([P(a, z - w, .0045), P(b, z - w, .0045), P(b, z + w, .0045), P(a, z + w, .0045)], M['jo'])
    for o, b in zip(ops, box): facade(mb, P, b[0], b[1], b[2], b[3], M[pal[0]], [o], M[frame], dirt=dirt)

def slit(t, z0, z1, M, w=.14): return dict(t=t, z=(z0 + z1) / 2, w=w, h=z1 - z0, glass=M['jod' if w > .2 else 'slitb'], frame=M['jod' if w > .2 else 'slitb'], mull=(1, 1), deep=.14, lite=True, stain=False)
def win(M, t, z0, z1, w, mull=(1, 3), glass='gd', frame='fd', deep=.20, **k): return dict(t=t, z=(z0 + z1) / 2, w=w, h=z1 - z0, glass=M[glass], frame=M[frame], mull=mull, deep=deep, **k)

def lettering(E, P, t, z, d, text, size, mat, coll, font='STXINGKA.TTF', space=1., ext=.02):
    a, b = np.array(P(0, 0, 0)), np.array(P(1, 0, 0)); an = math.atan2(*(b - a)[:2][::-1]); o = E.text(text, size, mat, coll, ext); o.data.bevel_depth = .004; o.data.space_character = space
    f = 'C:\\Windows\\Fonts\\' + font
    if __import__('os').path.exists(f): o.data.font = bpy.data.fonts.load(f, check_existing=True)
    o.location = P(t, z, d); o.rotation_euler = (math.pi / 2, 0, an); return o

def lamps(m, M, P, t0, t1, z, d=.014, p=.30, rows=3):
    """rows of ceiling lamps behind a pane, drawn on the glass; rows get closer together with depth"""
    for k in range(rows):
        zz, w = z - .16 - .22 * k + .03 * k * k, .20 - .045 * k; n = int((t1 - t0) / (.62 - .10 * k))
        for i in range(n):
            t = t0 + (t1 - t0) * (i + .5) / n + RC.normal(0, .12); zz_ = zz + RC.normal(0, .03)
            if RC.random() < p and t - w / 2 > t0 and t + w / 2 < t1: m.face([P(t - w / 2, zz_ - .013, d), P(t + w / 2, zz_ - .013, d), P(t + w / 2, zz_ + .013, d), P(t - w / 2, zz_ + .013, d)], M['lamp'])

def disc(m, P, t, z, d, r, mat, n=32): m.face([P(t + r * math.cos(u), z + r * math.sin(u), d) for u in np.linspace(0, 2 * math.pi, n, endpoint=False)], mat)

def board(E, m, M, P, t0, t1, z0, z1, d0, d1, text, coll):
    """blue name board with a pale frame, the round emblem on the left and white brush lettering"""
    w, h = t1 - t0, z1 - z0; pbox(m, P, t0, t1, z0, z1, d0, d1, M['sbl'])
    for a, b, c, d in ((t0, t1, z0, z0 + .05), (t0, t1, z1 - .05, z1), (t0, t0 + .05, z0, z1), (t1 - .05, t1, z0, z1)): pbox(m, P, a, b, c, d, d1 - .01, d1 + .025, M['fr'])
    tl, zm, r = t0 + .112 * w, (z0 + z1) / 2, .40 * h; disc(m, P, tl, zm, d1 + .008, r, M['fr']); disc(m, P, tl, zm, d1 + .012, r * .90, M['logog']); disc(m, P, tl, zm, d1 + .016, r * .70, M['fr']); disc(m, P, tl - .06 * h, zm - .10 * h, d1 + .020, r * .42, M['logog']); disc(m, P, tl + .08 * h, zm + .12 * h, d1 + .020, r * .20, M['redp'])
    n = len(text); size = .72 * h; o = lettering(E, P, t0 + .575 * w, zm - size * .40, d1 + .02, text, size, M['fr'], coll); bpy.context.view_layer.update(); x = o.dimensions[0]
    if x > .1: o.data.space_character = 1 + (.745 * w - x) / (x * (n - 1) / n)      # stretch to the width seen on the photo

# ================================================================ canteen no. 1
ZF = 2.13      # landing: the 14 risers on photo no. 26 measure .152 each with the solved camera
def lift(P):
    """the elevations below were measured from a landing at 1.95; seen from the real one (2.13) they sit .30 higher, the eaves stay at 20.6"""
    zm = lambda z: float(np.interp(z, (0, 1.2, 1.95, 3.77, 19.35, H1), (0, 1.35, ZF, 4.07, 19.65, H1))) if 0 < z < H1 else z
    return lambda t, z, d: P(t, zm(z), d)

def entrance1(c, E, m, P0, L, flip):
    """recessed entrance. t runs from the pointed end of the building; flip = the mirrored one on the north-east side"""
    M, coll = mats(c), c.coll; U = (lambda t, z, d: P0(L - t, z, d)) if flip else P0; P0 = lift(P0); P = lift(U); gr = E.granite;      # U = true heights, P = lifted
    zj = [1.2] + [f + k for f in FL1 for k in (0, 1.82, 3.65)] + [19.35]
    # front walls: free-standing screens on both sides of the opening
    left = [slit(.6, 1.95, 5.6, M), slit(2.35, 5.6, 8.12, M), slit(.6, 9.95, 14.3, M), slit(2.35, 14.3, 16.82, M)]; right = [slit(A1 + 1.75, 8.12, 12.47, M), slit(A1 + 3.5, 6.30, 10.65, M), slit(A1 + 3.5, 1.95, 5.6, M), slit(A1 + 3.5, 14.3, 16.82, M), slit(A1 + 7., 3.77, 8.12, M), slit(A1 + 7., 12.47, 16.82, M)]      # up to 3.5 m from the corner as on photo no. 26, the rest continues the pattern
    clad(m, P, 0, A0, 0, H1, (.6, 2.35), zj, left, ('pa', 'pb', 'pc'), M); clad(m, P, A1, L, 0, H1, [A1 + 1.75 * k for k in range(1, 6)], zj, right, ('pa', 'pb', 'pc'), M)
    # reveals: splayed panels with two louvres on the one side, glass with pale transoms on the other
    sp = .5; RL = lambda u, z, e: P(A0 + sp * u / -DB + e, z, -u); RR = lambda u, z, e: P(A1 - e, z, -u); lou = lambda z: dict(t=2.35, z=z, w=1.15, h=.36, glass=M['jod'], frame=M['jo'], mull=(1, 5), deep=.06, fw=.03, fd=.03, stain=False)
    clad(m, RL, 0, -DC, 0, H1, (1.35,), zj, [lou(5.05), lou(9.35)], ('pa', 'pb'), M); clad(m, RL, -DC, -DB, 0, ZS, (4.9,), zj, [], ('pa', 'pb'), M)
    rows = [1.95, 3.1, 4.2, 5.2, 6.3, 7.5, 8.75, 9.75]; fz = lambda v: [(x - v[0]) / (v[-1] - v[0]) for x in v]; pbox(m, P, A1 - .02, A1, 0, H1, -.42, 0, M['pa'], skip='F')
    facade(m, RR, .4, -DB, 0, ZL, M['pa'], [], M['pa']); op = lambda t0, t1, v, gl, nx, al, **k: dict(t=(t0 + t1) / 2, z=(v[0] + v[-1]) / 2, w=t1 - t0, h=v[-1] - v[0], glass=M[gl], frame=M['fr'], mull=(nx, len(v) - 1), zs=fz(v), deep=.03, fw=.06, fd=.08, alt=al, **k)
    fro = lambda p, z: M['gsp'] if 5.1 < z < 5.3 else None
    facade(m, RR, .4, -DB, ZL, ZS, M['fr'], [op(.4, -DB, rows, 'gca', 4, fro)], M['fr']); up = [9.75, 10.3, 13.35, 14.4, 15.0, 18.0, 19.4]; spa = lambda p, z: M['gsp'] if z < 9.9 or 14.3 < z < 14.5 else None
    facade(m, RR, .4, -DC, ZS, 19.4, M['fr'], [op(.4, -DC, up, 'gb', 2, spa)], M['fr']); facade(m, RR, .4, -DC, 19.4, H1, M['pa'], [], M['pa'])
    # back wall of the porch
    Q = lambda t, z, d: P(t, z, d + DB); a, b = A0 + sp, A1; facade(m, Q, a, TC - .33, ZL, ZS, M['fr'], [op(a, TC - .33, rows, 'gca', 2, fro)], M['fr']); xs = [0, .17, .37, .74, .92, 1.]; facade(m, Q, TC - .33, b, ZL, ZS, M['fr'], [op(TC - .33, b, rows, 'gca', 5, fro, xs=xs)], M['fr'])
    for t0, t1 in ((a + .1, TC - .5), (TC + .5, b - .1)):      # railing of the upper floor, seen through the glass
        pbox(m, Q, t0, t1, 7.28, 7.32, .0, .012, M['rail'], skip='LRB'); [m.face([Q(t, 6.35, .010), Q(t + .02, 6.35, .010), Q(t + .02, 7.3, .010), Q(t, 7.3, .010)], M['rail']) for t in np.arange(t0, t1, .14)]
    for t0, t1 in ((a + .15, TC - .4), (TC + .4, b - .15)): lamps(m, M, Q, t0, t1, 5.1, .012, .22); lamps(m, M, Q, t0, t1, 9.7, .012, .25)
    if not flip:      # round green stickers on the panes left of the column
        for q, z in ((.205, 3.80), (.667, 3.80), (.667, 7.95)): t = a + q * (TC - .33 - a); disc(m, Q, t, z, .014, .27, M['logog']); disc(m, Q, t, z, .016, .20, M['teal']); disc(m, Q, t, z, .018, .10, M['logog'])
    # projecting curtain wall of the upper floors
    K = lambda t, z, d: P(t, z, d + DC); ka = A0 + sp * DC / DB; facade(m, K, ka, A1, ZS, 19.4, M['fr'], [op(ka, A1, up, 'gb', 10, spa)], M['fr']); clad(m, K, ka, A1, 19.4, ZR1 + .55, np.arange(ka + 2, A1, 2.), [], [], ('pa',), M); pbox(m, K, ka, A1, ZR1 + .45, ZR1 + .55, -.3, .04, M['cop'])
    for z in (10.3, 15.0): pbox(m, K, ka + .1, A1 - .1, z + 1.03, z + 1.07, .0, .010, M['rail'], skip='LRB'); [m.face([K(t, z, .008), K(t + .018, z, .008), K(t + .018, z + 1.05, .008), K(t, z + 1.05, .008)], M['rail']) for t in np.arange(ka + .12, A1 - .1, .125)]
    # soffit: dark panels with joints and down-lights
    f = lambda t, d, z=ZS: P(t, z, d); q = [f(ka, DC), f(A1, DC), f(A1, DB), f(a, DB)]; m.face(q, M['sof'])
    for t in np.arange(ka + 1.25, A1, 1.25): m.face([f(t - .012, DC, ZS - .004), f(t + .012, DC, ZS - .004), f(t + .012, DB, ZS - .004), f(t - .012, DB, ZS - .004)], M['jo'])
    for t in np.arange(ka + .62, A1, 1.25): [m.face([f(t + .09 * math.cos(u), d + .09 * math.sin(u), ZS - .007) for u in np.linspace(0, 6.283, 14, endpoint=False)], M['fr']) for d in (-4.1, -5.7)]
    # column, notices, name board
    pbox(m, P, TC - .33, TC + .33, ZL, ZS, DC - .66, DC, M['pc']); [pbox(m, P, TC - .335, TC + .335, z - .009, z + .009, DC - .66, DC + .004, M['jo'], skip='LR') for z in (4.2, 6.3, 8.0)]
    tt = lambda t0, t1: (t0, t1) if not flip else (L - t1, L - t0); board(E, m, M, P0, *tt(A0 + .12, A1 + .06), 5.0, 6.1, DC + .06, DC + .30, '中国石油大学第一食堂', coll)
    pbox(m, P, TC - .27, TC + .27, 3.15, 3.95, DC, DC + .025, M['teal']); [pbox(m, P, TC - .20, TC + .06 + .1 * (k % 2), 3.72 - .16 * k, 3.77 - .16 * k, DC + .025, DC + .028, M['fr'], skip='LRTB') for k in range(4)]; pbox(m, P, TC - .13, TC + .13, 4.12, 4.36, DC, DC + .02, M['fr']); pbox(m, P, TC - .26, TC + .26, 4.48, 4.80, DC, DC + .02, M['cc'])
    pbox(m, P, TC + .42, TC + 1.02, ZL + .06, ZL + 1.10, DC + .30, DC + .34, M['redp']); pbox(m, P, TC + .47, TC + .97, ZL + .12, ZL + .52, DC + .34, DC + .345, M['orp'], skip='TBLR'); pbox(m, P, TC + .50, TC + .94, ZL + .70, ZL + .94, DC + .34, DC + .345, M['fr'], skip='TBLR'); [m.tube(P(t, ZL, DC + .10), P(t, ZL + .4, DC + .32), .012, M['fd'], 5) for t in (TC + .47, TC + .97)]
    # doors: silver quilted winter curtains between open glass leaves
    d0, d1 = DB + .10, DB + .55; pbox(m, P, TC + .86, TC + 4.42, 4.16, 4.28, DB, d1 + .05, M['alu']); pbox(m, P, TC + .92, TC + 4.36, ZL, 4.16, DB, DB + .06, M['fd'], skip='LRTB')
    for t in (TC + .86, TC + 2.52, TC + 4.36): pbox(m, P, t, t + .07, ZL, 4.16, DB, d1 + .05, M['alu'])
    for t0, t1 in ((TC + 1.25, TC + 2.44), (TC + 2.66, TC + 4.28)):
        pbox(m, P, t0, t1, ZL + .03, 4.12, d0 + .12, d1 - .10, M['quilt']); k = 2 if t1 - t0 < 1.4 else 3
        for i in range(k): t = t0 + (t1 - t0) * (i + .5) / k; pbox(m, P, t - .15, t + .15, ZL + 1.18, ZL + 1.68, d1 - .10, d1 - .09, M['gd'], skip='TBLR'); pbox(m, P, t0 + (t1 - t0) * i / k - .01, t0 + (t1 - t0) * i / k + .01, ZL + .03, 4.12, d1 - .10, d1 - .085, M['jo'], skip='TB')
    def leaf(u, v, w):      # open glass door leaf from hinge u to v
        X = lambda s, z, e: P(u[0] + (v[0] - u[0]) * s / w + (v[1] - u[1]) / w * e, z, u[1] + (v[1] - u[1]) * s / w - (v[0] - u[0]) / w * e); m.face([X(0, ZL + .05, 0), X(w, ZL + .05, 0), X(w, 4.1, 0), X(0, 4.1, 0)], M['gd'])
        for s0, s1, z0, z1 in ((0, .07, ZL + .03, 4.14), (w - .07, w, ZL + .03, 4.14), (0, w, ZL + .03, ZL + .13), (0, w, 4.04, 4.14), (0, w, ZL + 1.0, ZL + 1.06)): pbox(m, X, s0, s1, z0, z1, -.022, .022, M['alu'])
    leaf((TC + .90, d1), (TC + .55, d1 + .72), .80); leaf((A1 - .10, DB + 2.6), (A1 - .62, DB + 2.0), .80); leaf((TC + 4.40, d1), (TC + 4.62, d1 + .76), .80)
    # landing and flight: 14 risers, rails on both sides and in the middle, no side walls
    s0, s1, dl, nr, run = A0 - .35, A1 + .5, 1.5, 14, .30; ri = ZF / nr; pbox(m, U, A0, A1, 0, ZF, DB, 0, gr, skip='B')
    for k in range(nr): d = dl + run * k; pbox(m, U, s0, s1, 0, ZF - ri * k, 0 if k == 0 else d - run - .02, d, gr, skip='B'); pbox(m, U, s0, s1, ZF - ri * k - .012, ZF - ri * k - .004, d - .001, d + .004, M['jo'], skip='LRTB')
    zt = lambda d: ZF if d <= dl else ZF - ri * (d - dl) / run
    for s, d_ in ((s0 + .12, .1), (s1 - .12, .1), (TC - .55, .9)):
        e = dl + run * (nr - 1) + .25; pts = [(d_, ZF + 1.0), (dl, ZF + 1.0), (e, zt(e) + 1.0)]
        for h, r in ((0., .030), (-.12, .018)) if d_ < .5 else ((0., .030),): [m.tube(U(s, z_ + h, d), U(s, z2 + h, d2), r, M['rail'], 8) for (d, z_), (d2, z2) in zip(pts, pts[1:])]
        m.ball(*U(s, zt(e) + 1.0, e), .032, M['rail'], 8)
        for d in np.linspace(d_, e, 22 if d_ < .5 else 7): m.tube(U(s, max(0, zt(d) - .15), d), U(s, zt(d) + 1.0, d), .020 if d_ < .5 else .026, M['rail'], 6)

def canteen1(c, E):
    M, coll = mats(c), c.coll; m = MB('Canteen1'); n = len(CAN); zj = [1.2] + [f + k for f in FL1 for k in (0, 1.82, 3.65)] + [19.35]; F0 = [line(CAN[i], CAN[(i + 1) % n]) for i in range(n)]; F = [(lift(P), L) for P, L in F0]
    sw2, sw1, we = [2.5, 4.72, 8.15, 10.31, 13.81, 15.87], [1.02, 3.14, 8.38], [4.99, 6.97, 9.04, 12.31, 14.38, 17.65, 19.77, 21.64]      # window axes from the drone frame; mirrored for the sides it does not show
    ea = [3.2, 5.3, 7.4, 10.6, 12.7, 17.7, 19.8, 23.0, 25.1, 27.2]; wins = {0: sw2, 2: ea, 4: [F[4][1] - t for t in sw2], 5: [F[5][1] - t for t in sw1], 6: we, 7: sw1}
    for i, (P, L) in enumerate(F):
        if i in (1, 3): entrance1(c, E, m, F0[i][0], L, i == 3); continue
        ops = [win(M, t, f + .65, f + 3.70, .68, sill=M['cop']) for f in FL1 for t in wins[i]]; k = max(1, round(L / 2.05)); ts = [(a + b) / 2 for a, b in zip([0] + wins[i], wins[i] + [L]) if b - a > 1.7]
        clad(m, P, 0, L, 0, H1, ts, zj, ops, ('pa', 'pb', 'pc'), M, dirt=c.E.stM); pbox(m, P, 0, L, -.1, .45, 0, .05, M['plinth'], skip='B')
    # roof: outline with the two notches, parapet, pale coping
    n1 = lambda P, L, f: [P(L - t if f else t, 0, d)[:2] for t, d in ((A0, 0), (A0 + .5 * DC / DB, DC), (A1, DC), (A1, 0))]; o = [CAN[0], CAN[1], *n1(*F[1], False), CAN[2], CAN[3], *n1(*F[3], True)[::-1], CAN[4], CAN[5], CAN[6], CAN[7]]; q = inset(o, .30); N = len(o); m.face([(*p, ZR1) for p in q], M['rfd'])
    for i in range(N): j = (i + 1) % N; z = F[0][0](0, ZR1 + .55, 0)[2] if i in (3, 9) else H1; m.face([(*o[i], z), (*o[j], z), (*q[j], z), (*q[i], z)], M['cop']); m.face([(*q[j], ZR1), (*q[i], ZR1), (*q[i], z), (*q[j], z)], M['pb'])
    P, L = F[7]; pbox(m, P, 4.6, L - .02, H1 - .02, 21.4, -3., 0., M['pc'])      # stair head above the south-west corner
    m.box(125.3, 137., -151, -134, ZR1, 23.1, M['pa'], M['rg']); m.box(125.15, 137.15, -151.15, -133.85, 23.1, 23.25, M['cop'], M['rg']); m.box(123., 131.2, -128.6, -122.3, ZR1, 21.9, M['plantb'], M['dkm'])      # roof hall, dark blue plant box
    m.box(143.2, 144.9, -150, -131.5, ZR1, 21.2, M['fr'], M['fr'])
    for x0, y0, nx in ((110, -153.4, 4), (113.5, -156.2, 4), (117., -159.0, 4), (108.4, -137.6, 3), (109.6, -133.2, 3)): [(m.box(x0 + 1.9 * k, x0 + 1.9 * k + 1.5, y0, y0 + 1.5, ZR1 + .3, ZR1 + 2., M['duct'], bottom=True), m.face([(x0 + 1.9 * k + .75 + .58 * math.cos(t), y0 + .75 + .58 * math.sin(t), ZR1 + 2.01) for t in np.linspace(0, 6.283, 14, endpoint=False)], M['acg'])) for k in range(nx)]
    for x0, x1, y0, y1 in ((138.6, 139.4, -152, -133), (140.8, 141.6, -152, -133), (128, 128.8, -161.5, -151), (131.5, 132.3, -160, -151)): m.box(x0, x1, y0, y1, ZR1 + .4, ZR1 + 1.2, M['duct'], bottom=True); [m.box(x0 + .1, x1 - .1, y, y + .1, ZR1, ZR1 + .4, M['fd']) for y in np.arange(y0 + .5, y1, 3.)]
    # 1-storey white-roofed lean-to annex along the SW facade (Photo 1), zero RNG draws
    Pa, _ = F0[0]; ta0, ta1, da, zh, zl = 1.0, 17.8, 4.2, 3.85, 3.35
    pbox(m, Pa, ta0, ta1, 0, zl, 0, da - .18, M['pa'], skip='T')      # main enclosure wall
    for t_ in (4.0, 9.2, 14.4): pbox(m, Pa, t_ - .9, t_ + .9, .1, 2.35, da - .18, da - .12, M['fd']); pbox(m, Pa, t_ - .82, t_ + .82, .15, 2.28, da - .12, da - .10, M['gd'], skip='TBLR')
    m.face([Pa(ta0 - .08, zh, 0), Pa(ta0 - .08, zl, da + .18), Pa(ta1 + .08, zl, da + .18), Pa(ta1 + .08, zh, 0)], M['fr'])      # clean white sloped roof (+Z normal)
    m.face([Pa(ta0 - .08, zh - .14, 0), Pa(ta1 + .08, zh - .14, 0), Pa(ta1 + .08, zl - .14, da + .18), Pa(ta0 - .08, zl - .14, da + .18)], M['sof'])      # underside eave (-Z normal)
    pbox(m, Pa, ta0 - .08, ta1 + .08, zl - .16, zl + .02, da + .12, da + .20, M['fr'])      # white fascia edge
    for t_, s_ in ((ta0 - .08, -1), (ta1 + .08, 1)): m.face([Pa(t_, zl - .14, da + .18), Pa(t_, zl + .02, da + .18), Pa(t_, zh + .02, 0), Pa(t_, zh - .14, 0)][::s_], M['fr']); m.face([Pa(t_, zl, da - .18), Pa(t_, zh, 0), Pa(t_, zl, 0)][::s_], M['pa'])
    m.build(coll)

# ================================================================ canteen no. 2
def canteen2(c, E):
    M, coll, B = mats(c), c.coll, c.bld; m = MB('Canteen2'); pal = ('ca', 'cb', 'ca', 'cc'); zj = [1.25, 3.5, 4.55, 5.7, 8.1, 9.9, 13.2]; J = (12.675, 18.275, 24.35)
    wide = lambda t, z0, z1, g='gca', w=4.85: win(M, t, z0, z1, w, (4, 2), g, 'alg', .24, xs=[0, .16, .5, .84, 1], zs=[0, .55, 1], fw=.075, sill=M['cop'])
    def low(ts, L):      # openings of the two lower floors
        o = []
        for z0, z1 in ((1.25, 3.5), (5.7, 8.02)): o += [win(M, 11.1, z0, z1, 1.3, (1, 2), 'gca', 'alg', .24, zs=[0, .55, 1], sill=M['cop'])] + [wide(t, z0, z1, 'gca', w) for t, w in ts if t + w / 2 + .2 < L]
        return o
    # ---- the two street fronts, symmetric about the corner
    def front(P, L):
        cen = [(15.55, 4.85), (21.6, 4.85), (27.35, 4.3)]; js = [t for t in (*J, 30.4) if t < L - .2]; tj = [t for t in np.arange(1.25, L, 1.26) if min(abs(t - j) for j in js) > .5]
        top = [win(M, 6.45, 9.9, 13.2, 11.5, (8, 2), 'gb', 'alg', .22, xs=[0, .066, .228, .388, .467, .626, .789, .874, 1.], zs=[0, .43, 1.], fw=.08, sill=M['cop'])] + [wide(t, 9.9, 13.2, 'gb', w) for t, w in cen if t + w / 2 + .2 < L] + [slit(j, 8.1, HM, M, .30) for j in js]
        clad(m, P, 0, L, 8.1, HM, tj, [9.9, 13.2, 14.6], top, pal, M, 'fr', .022, E.stM, .07, 'cd'); clad(m, P, 10., L, 0, 8.1, [t for t in tj if t > 10.4], zj, low(cen, L) + [slit(j, 0, 8.1, M, .30) for j in js], pal, M, 'fr', .022, E.stM, .07, 'cd')
        for o in low(cen, L): lamps(m, M, lambda t, z, d: P(t, z, d - .24), o['t'] - o['w'] / 2 + .1, o['t'] + o['w'] / 2 - .1, o['z'] + o['h'] / 2, .02, .28)
        pbox(m, P, 10., 10.36, 0, 8.1, -.55, .03, M['cb']); pbox(m, P, 10.36, L, -.1, .42, 0, .05, M['plinth'], skip='B')
    P1, L1 = line(W(0, 0), W(24.1, 0)); Pe, L2 = line(W(0, 30), W(0, 0)); P2 = lambda s, z, d: Pe(L2 - s, z, d); front(P1, L1); front(P2, L2)
    for s in (12.95, 24.85): m.tube(P2(s, .1, .10), P2(s, HM - .5, .10), .055, M['fr'], 8); [m.tube(P2(s, z, .0), P2(s, z, .12), .02, M['fr'], 4) for z in np.arange(1, HM, 2.)]
    out = [W(*p) for p in ((0, 0), (24.1, 0), (24.1, 18.2), (14.5, 28.3), (9.6, 30), (0, 30))]
    for i in (1, 2, 3, 4): P, L = line(out[i], out[i + 1]); clad(m, P, 0, L, 0, HM, np.arange(1.6, L, 1.9), zj + [14.6], [], pal, M, 'fr', .02, None, .05, 'cd')
    q, ob = inset(out, .30), inset(out, -.05); zr = HM - .75; nn = len(out); m.face([(*p, zr) for p in q], M['rg'])
    for i in range(nn): j = (i + 1) % nn; m.face([(*ob[i], HM), (*ob[j], HM), (*q[j], HM), (*q[i], HM)], M['cop']); m.face([(*ob[i], HM - .12), (*ob[j], HM - .12), (*ob[j], HM), (*ob[i], HM)], M['cop']); m.face([(*q[j], zr), (*q[i], zr), (*q[i], HM), (*q[j], HM)], M['cb'])
    m.face([(*W(*p), 8.1) for p in [(0, 0), (0, 10)] + G + [(10, 0)]], M['sofp'])
    m.prism([W(*p) for p in ((0, 0), (.72, 0), (.72, .72), (0, .72))], 0, 8.1, M['cc'])
    for z in np.arange(1.25, 8.1, .98): m.prism([W(*p) for p in ((-.004, -.004), (.724, -.004), (.724, .724), (-.004, .724))], z - .009, z + .009, M['jo'], bottom=True)
    # ---- glass bay under the corner: five planes, heavy pale posts, name board over the doors
    rows = [1.25, 2.55, 3.3, 4.3, 5.2, 6.15, 7.1, 8.1]; full = [.45, 1.45] + rows[1:]; al = lambda p, z: M['gsp'] if 4.2 < z < 4.4 else None; fz = lambda v: [(x - v[0]) / (v[-1] - v[0]) for x in v]
    for k in range(5):
        Q, L = line(W(*G[k]), W(*G[k + 1])); v = full if k == 2 else rows; facade(m, Q, 0, L, v[0], 8.1, M['alu'], [dict(t=L / 2, z=(v[0] + 8.1) / 2, w=L, h=8.1 - v[0], glass=M['gca'], frame=M['alu'], mull=(6 if k == 2 else 2, len(v) - 1), zs=fz(v), deep=.02, fw=.055, fd=.07, alt=al)], M['alu'])
        for t in np.arange(.12, L - .08, .13): m.face([Q(t, 5.22, .012), Q(t + .018, 5.22, .012), Q(t + .018, 6.2, .012), Q(t, 6.2, .012)], M['rail'])
        lamps(m, M, Q, .1, L - .1, 8.1); lamps(m, M, Q, .1, L - .1, 4.2 if k != 2 else 3.2)
        pbox(m, Q, .05, L - .05, 6.18, 6.22, .0, .015, M['rail'], skip='LRB')
        if k != 2: pbox(m, Q, 0, L, 0, 1.25, -.05, .30, M['pinkst'], skip='B')
        else:
            for t in (L / 3, 2 * L / 3): pbox(m, Q, t - .06, t + .06, .45, 8.1, 0, .13, M['alu'])
            board(E, m, M, Q, .02, L - .02, 3.2, 4.2, .14, .30, '中国石油大学第二食堂', coll); w = L / 3
            pbox(m, Q, 2 * w + .10, L - .16, .47, 2.95, .10, .24, M['quilt']); a, b = 2 * w + .10, L - .16      # quilted door on the right
            for i in range(3): t = a + (b - a) * (i + .5) / 3; pbox(m, Q, t - .16, t + .16, 1.75, 2.35, .24, .25, M['gd'], skip='TBLR'); pbox(m, Q, a + (b - a) * i / 3 - .01, a + (b - a) * i / 3 + .01, .47, 2.95, .24, .252, M['jo'], skip='TB')
            pbox(m, Q, .16, w - .12, .47, 2.75, .0, .10, M['fd']); X = lambda s, z, e: Q(w - .14 + .25 * s + e * .97, z, .12 + .97 * s - e * .25); m.face([X(0, .5, 0), X(.9, .5, 0), X(.9, 2.75, 0), X(0, 2.75, 0)], M['gd']); [pbox(m, X, *r, -.02, .02, M['alu']) for r in ((0, .07, .48, 2.78), (.83, .9, .48, 2.78), (0, .9, .48, .58), (0, .9, 2.68, 2.78))]
            pbox(m, Q, w + .35, w + .75, 1.75, 2.25, .075, .085, M['fr'], skip='TBLR'); disc(m, Q, w + 1.25, 1.95, .078, .16, M['logog'])
    for p in G: m.cyl(*W(*p), .125, .125, .3, 8.1, M['alu'], 10)
    # ---- three granite steps around the corner, ramp with a steel rail
    for k in range(3):
        o, e = .12 + .33 * k, 10.35 + .33 * k; er = 9.2 + .33 * k; m.prism([W(*p) for p in ((-o, -o), (er, -o), (er, .0), (10., .0), (10., .35), (7.75, 2.1), (5.95, 2.1), (2.1, 5.95), (2.1, 7.75), (.35, 10.), (0., 10.), (0., e), (-o, e))], -.05, .45 - .15 * k, E.granite, E.paveg if k == 0 else E.granite)
    q = [(9.2, -1.42, .44), (13.6, -1.42, .0), (13.6, -.06, .0), (9.2, -.06, .44)]; m.face([(*W(r, l), z) for r, l, z in q[::-1]][::-1], E.paveg); m.face([(*W(9.2, -1.42), -.05), (*W(13.6, -1.42), -.05), (*W(13.6, -1.42), .0), (*W(9.2, -1.42), .44)], E.granite); m.face([(*W(9.2, -1.42), -.05), (*W(9.2, -.06), -.05), (*W(9.2, -.06), .44), (*W(9.2, -1.42), .44)], E.granite)
    for h in (.95, .55): m.tube((*W(9.3, -1.36), .43 + h), (*W(13.5, -1.36), h), .024, M['rail'], 8)
    for u in np.linspace(0, 1, 5): r = 9.3 + 4.2 * u; z = .43 * (1 - u); m.tube((*W(r, -1.36), max(-.02, z - .1)), (*W(r, -1.36), z + .95), .022, M['rail'], 6)
    # ---- outdoor units along the north-west front, one split unit beside the ramp
    for r in (15.0, 18.0, 21.0):
        X = lambda a, b, z, r=r: (*W(r + a, -1.75 + b), z); m.box(0, 2.45, 0, .95, -.05, .18, M['conc2'], X=X); m.box(0, 2.45, 0, .95, .22, 1.92, M['ac'], X=X, bottom=True); m.box(-.012, 0, .06, .89, .34, 1.80, M['acg'], X=X)
        for a in np.arange(.40, 2.4, .60): m.box(a, a + .012, -.006, 0, .24, 1.90, M['acg'], X=X)
        for a in (.62, 1.83): m.cyl(*X(a, .475, 0)[:2], .36, .36, 1.92, 2.02, M['acg'], 20)
        [m.box(-.02, -.012, .06, .89, z, z + .03, M['ac'], X=X) for z in np.arange(.40, 1.8, .11)]
    c.acunit(m, P1, 11.6, .55); c.acunit(m, P1, 14.2, .3)
    # ---- glazed vestibule with a dark blue roof and a projecting sign box on the north-east front (its lettering cannot be read on the photo)
    a, b = 26.1, 29.7; Pv = lambda s, z, d: P2(s, z, d); pbox(m, P2, a - .25, b + .25, 3.0, 3.35, 0, 2.9, M['navy']); pbox(m, P2, a + .1, b - .1, 3.35, 4.45, 2.35, 2.75, M['navy'])
    for A_, B_, n in ((P2(b, 0, 2.6)[:2], P2(a, 0, 2.6)[:2], 4), (P2(a, 0, 2.6)[:2], P2(a, 0, 0)[:2], 3), (P2(b, 0, 0)[:2], P2(b, 0, 2.6)[:2], 3)): Q, L = line(A_, B_); facade(m, Q, 0, L, .1, 3.0, M['fd'], [dict(t=L / 2, z=1.55, w=L, h=2.9, glass=M['gd'], frame=M['fd'], mull=(n, 2), zs=[0, .74, 1], deep=.02)], M['fd'])
    pbox(m, P2, a - .3, b + .3, -.05, .10, 0, 3.4, E.granite, skip='B')
    # ---- north-west range
    st = [W(24.1, .5), W(48.7, .5), W(48.7, 6.1), W(24.1, 6.1)]; zs2 = [1.25, 3.5, 4.55, 5.7, 8.1, 9.9, 12.2]
    def range_(mb, P, L, z0, z1):
        o = []
        for t in (3.65, 9.75, 15.85, 21.7): o += [wide(t, 1.25, 3.5), wide(t, 5.7, 8.02), wide(t, 9.9, 12.2, 'gb')]
        js = [.35, 6.7, 12.8, 18.9]; clad(mb, P, 0, L, z0, z1, [t for t in np.arange(1.0, L, 1.3) if min(abs(t - j) for j in js) > .4], zs2, o + [slit(j, z0, z1, M, .30) for j in js], pal, M, 'fr', .022, E.stM, .06, 'cd'); pbox(mb, P, 0, L, -.1, .42, 0, .05, M['plinth'], skip='B')
    def plain(ops=None, zz=zs2, step=1.9): return lambda mb, P, L, z0, z1: clad(mb, P, 0, L, z0, z1, np.arange(step * .8, L, step), zz, ops(L) if ops else [], pal, M, 'fd', .02, None, .05, 'cd')
    B('Canteen2_NW', st, 13.6, [range_, plain(), plain(lambda L: [win(M, t, 10.2, 11.35, 2.2, (2, 1)) for t in (4.6, 10.4)]), plain()], lean=False, reg=False, stuff=0, par=.5, top='rfd')
    B('Canteen2_Link', [W(*p) for p in ((24.0, 5.9), (28.2, 5.9), (28.2, 12.6), (24.0, 12.6))], 13.2, plain(), lean=False, reg=False, stuff=0, par=.3, top='rg')
    # ---- court side: two tall slabs, stair and service blocks behind them, blue-roofed shed
    for l in (13., 18.1): B('Canteen2_Slab%d' % l, [W(*p) for p in ((31.3, l), (33.9, l), (33.9, l + 4.1), (31.3, l + 4.1))], 14.6, plain(lambda L: [win(M, L / 2 + .4, 11.6, 12.2, .55, (1, 1))] if L > 4 else [], step=2.05), lean=False, reg=False, stuff=0, par=.45, top='rfd', cop='jod')
    B('Canteen2_Service', [W(*p) for p in ((24.0, 6.0), (31.2, 6.0), (31.2, 18.6), (24.0, 18.6))], 8.4, plain(lambda L: [win(M, t, 5.6, 7.1, 1.1, (2, 1)) for t in np.arange(1.6, L - 1, 2.6)]), lean=False, reg=False, stuff=0, par=.4, top='rfd')
    sh = [W(*p) for p in ((31.2, 19.6), (31.2, 24.8), (25.8, 24.8), (25.8, 19.6))]; m.prism(sh, 0, 7.4, M['ac']); c.gable(m, sh, 7.4, 1.3, 'bmet', .35, 'ac')
    # ---- east block with small square windows, box towards the court, lower end piece
    def small(L): return [win(M, t, z, z + 1.2, 1.2, (2, 1)) for z in (2.2, 6.3, 9.6) for t in np.arange(1.7, L - 1, 2.4)]
    B('Canteen2_E', [W(*p) for p in ((.2, 30), (4.8, 30), (4.8, 45.6), (.2, 45.6))], 12.3, [plain(), plain(lambda L: [win(M, 3.4, 8.9, 9.9, 1.0, (1, 1)), win(M, 6.2, 8.9, 9.9, 1.7, (2, 1))]), plain(small), plain(small)], lean=False, reg=False, stuff=0, par=.6, top='rg')
    B('Canteen2_EBox', [W(*p) for p in ((4.7, 39.8), (8.3, 39.8), (8.3, 45.6), (4.7, 45.6))], 12.25, plain(lambda L: [win(M, t, z, z + .95, .95, (1, 1)) for z in (2.3, 6.6, 9.2) for t in ((1.7, 3.6) if L > 4 else ())]), lean=False, reg=False, stuff=0, par=.5, top='rfd')
    B('Canteen2_EEnd', [W(*p) for p in ((1.0, 45.5), (6.2, 45.5), (6.2, 48.), (1.0, 48.))], 9.4, plain(lambda L: [win(M, L / 2, z, z + 1., 1.2, (2, 1)) for z in (2.2, 6.2)] if L > 3 else []), lean=False, reg=False, stuff=0, par=.4, top='rfd')
    # ---- single-storey kitchen filling the north half of the court, with its ducts
    kd = lambda L: [win(M, t, 1.3, 2.9, 1.6, (2, 1), sill=M['cop']) for t in np.arange(2.2, L - 1.2, 3.2)]; B('Canteen2_Kitchen', KIT, 5.0, plain(kd, [1.3, 2.9, 4.3], 1.6), lean=False, reg=False, stuff=0, par=.42, top='rd')
    P, L = line(KIT[2], KIT[3]); S = M['steel']
    for t in (3.8, 13.4): pbox(m, P, t - .75, t + .75, 0, 2.35, .0, .05, M['alu']); pbox(m, P, t - .02, t + .02, 0, 2.35, .05, .06, M['jo'], skip='TB')
    def trunk(pts, r=.34, n=14):      # round spiral duct with ball elbows
        for a, b in zip(pts, pts[1:]): m.tube(a, b, r, S, n)
        for p in pts[1:-1]: m.ball(*p, r * 1.02, S, n)
    zk = 4.6
    for i, (x, y, h, dy, w) in enumerate(((80.4, -113.6, .9, 3.8, .8), (82.6, -112.8, 1.7, 3.1, 1.), (85.2, -113.4, 2.4, 14.0, 1.2), (87.6, -112.7, 1.5, 2.9, .9), (89.7, -113.3, 2.0, 3.5, 1.), (91.9, -112.6, 1.2, 2.8, .8), (75.4, -114.2, 2.2, 5.4, 1.))):
        m.box(x - .6 * w, x + .6 * w, y - .6, y + .6, zk + .25, zk + .55 + .7 * w, S, bottom=True); [m.box(x + u, x + u + .1, y - .5, y + .5, zk, zk + .25, M['fd']) for u in (-.5 * w, .5 * w - .1)]; z1 = zk + .55 + h; trunk([(x, y, zk + .5 + .7 * w), (x, y, z1 + .7 * w), (x, y + dy, z1 + .7 * w)], .24 + .10 * w)
        m.cyl(x + .1, y - 1.25, .26, .26, zk + .4, zk + .95, M['acg'], 14)
        for q in np.arange(z1 - .3, z1 + .5 * w, .45): m.cyl(x, y, .262 + .10 * w, .262 + .10 * w, q, q + .04, M['alu'], 14)      # flanges
    trunk([(85.2, -99.62, zk + 3.6), (85.2, -99.62, HM + .9), (85.2, -97.6, HM + .9)], .36); m.box(84.5, 85.9, -97.8, -96.2, zr, HM + 1.5, S, bottom=True); [m.box(84.75, 85.65, -99.98, -99.1, q, q + .07, M['alu']) for q in np.arange(9.4, HM, 2.2)]
    for x, y, a_, b_, h in ((66.8, -109.6, 2.6, 1.8, 1.9), (73.0, -112.4, 1.6, 1.1, 1.3), (94.6, -108.4, 1.6, 2.4, 1.6)): m.box(x, x + a_, y, y + b_, zk, zk + h, M['cb'], M['rd'])
    for y0_, x0_, x1_, r_ in ((-111.2, 70.5, 92.4, .07), (-111.45, 70.5, 92.4, .05), (-110.6, 56., 73., .05), (-115.9, 71., 93., .06)): m.tube((x0_, y0_, zk + .35), (x1_, y0_, zk + .35), r_, M['duct'], 8); [m.box(x, x + .08, y0_ - .12, y0_ + .12, zk, zk + .30, M['fd']) for x in np.arange(x0_ + .5, x1_, 2.6)]
    m.box(74.2, 91.6, -110.1, -109.3, zk + .5, zk + 1.2, S, bottom=True); m.box(92.3, 93.1, -109.4, -99.0, zk + .5, zk + 1.2, S, bottom=True); m.box(57, 66.5, -113.4, -112.8, zk + .4, zk + .9, S, bottom=True); [m.box(x, x + 1.5, -118.4, -117.0, zk + .2, zk + 1.7, M['ac'], M['acg'], bottom=True) for x in (59.5, 61.6, 63.7)]
    for x, y in ((62.6, -115.4), (64.4, -115.4), (66.2, -115.4)): m.box(x, x + 1.2, y, y + .9, zk + .15, zk + 1.2, M['ac'], bottom=True)
    # ---- west wing with the Heyuan restaurant in its bevelled corner
    ww = [1.35, 3.3, 4.75, 6.35, 8.05]; two = lambda pitch=4.1, w=2.5, t0=2.2: (lambda L: [win(M, t, z0, z1, w, (2, 2), 'gca', 'fd', .26, zs=[0, .70, 1], sill=M['cop']) for z0, z1 in ((1.35, 3.3), (6.35, 8.05)) for t in np.arange(t0, L - w / 2 - .4, pitch)])
    hy = lambda L: [win(M, .65 + .1, 1.35, 3.3, 1.2, (1, 2), 'gca', 'fd', .26, zs=[0, .7, 1], sill=M['cop']), win(M, 7.62, 1.35, 3.3, 1.75, (3, 2), 'gca', 'fd', .26, zs=[0, .7, 1], sill=M['cop'])] + [win(M, t, 6.35, 8.05, 2.3, (2, 2), 'gca', 'fd', .26, zs=[0, .7, 1], sill=M['cop']) for t in (1.7, 4.5, 7.3)]
    B('Canteen2_W', WW, 9.2, [plain(hy, ww, 1.75), plain(two(), ww, 2.05), plain(None, ww), plain(two(5.2, 2.0, 3.), ww), plain(None, ww)], lean=False, reg=False, stuff=0, par=.6, top='rfd'); B('Canteen2_SW', rc(43.5, 53.5, -140.3, -130.7), 7.8, [plain(two(4.4, 2.2, 2.6), ww), plain(two(5.0, 1.8, 2.6), ww), plain(None, ww), plain(two(4.4, 2.2, 2.4), ww)], lean=False, reg=False, stuff=0, par=.5, top='rfd')
    for i in (0, 1): P, L = line(WW[i], WW[i + 1]); pbox(m, P, -.03, L + .03, 3.38, 3.52, 0, .11, M['cop'])      # moulding over the ground-floor windows, blank wall up to the first floor as on the photo
    P, L = line(WW[0], WW[1]); t0, t1, dv = 2.1, 6.45, 1.9; Q = lambda t, z, d: P(t, z, d + dv); pbox(m, P, t0 - .1, t1 + .1, -.05, .12, 0, dv + .5, E.granite, skip='B')
    fw = dict(glass=M['gca'], frame=M['fr'], deep=.02, fw=.075, fd=.07); facade(m, Q, t0, t1, .12, 3.36, M['fr'], [dict(t=(t0 + t1) / 2, z=1.74, w=t1 - t0, h=3.24, mull=(4, 2), zs=[0, .59, 1], **fw)], M['fr'])
    for t, s in ((t0, -1), (t1, 1)): X = (lambda u, z, e, t=t: P(t - e, z, u)) if s < 0 else (lambda u, z, e, t=t: P(t + e, z, dv - u)); facade(m, X, 0, dv, .12, 3.36, M['fr'], [dict(t=dv / 2, z=1.74, w=dv, h=3.24, mull=(2, 2), zs=[0, .59, 1], **fw)], M['fr'])
    for i in range(14): q = t0 + (t1 - t0) * .25 + .14 + .058 * i; pbox(m, Q, q, q + .05, .2, 1.96, .004, .008 + .006 * (i % 2), M['curt'], skip='TB')      # curtain behind the second pane
    pbox(m, Q, t1 - 1.05, t1 - .09, .16, 2.10, .05, .09, M['fr']); pbox(m, Q, t1 - .97, t1 - .17, .26, 2.0, .09, .094, M['gd'], skip='TBLR'); pbox(m, Q, t1 - .30, t1 - .24, .9, 1.35, .09, .14, M['rail'])
    s0, s1 = 1.35, 6.85; pbox(m, P, t0 - .15, t1 + .15, 3.36, 3.48, 0, dv + .1, M['cop']); pbox(m, Q, s0, s1, 3.37, 3.74, .04, .16, M['orb']); pbox(m, Q, s0, s1, 3.74, 4.93, .0, .16, M['brn']); [pbox(m, Q, t, t + .06, 3.48, 4.8, -1.0, .0, M['fd']) for t in (s0 + .5, s1 - .56)]
    lettering(E, Q, (s0 + s1) / 2 - .30, 3.98, .20, '禾苑餐厅', .98, M['redp'], coll, 'STXINWEI.TTF', 1.06, .05); lettering(E, Q, (s0 + s1) / 2, 3.455, .165, '小吃小炒  盖饭   营业时间 早6:30 晚9:00', .22, M['fr'], coll, 'simkai.ttf', 1., .003)
    pbox(m, Q, s1 - .42, s1 - .14, 3.98, 4.46, .16, .18, M['fr']); [lettering(E, Q, s1 - .28, z, .185, ch, .20, M['redp'], coll, 'STXINWEI.TTF', 1., .003) for ch, z in (('风', 4.22), ('味', 4.0))]
    X = lambda a, b, z: P(.35 + a, z, .35 + b); m.box(0, .95, 0, .36, .12, 1.45, M['ac'], X=X, bottom=True); [m.face([P(.35 + .40 + .30 * math.cos(u), z + .30 * math.sin(u), .715) for u in np.linspace(0, 6.283, 18, endpoint=False)], M['acg']) for z in (.45, 1.10)]      # two-fan outdoor unit
    m.cyl(*P(6.95, 0, 2.6)[:2], .03, .03, 0, 1.75, M['rail'], 8); pbox(m, P, 6.70, 7.20, .95, 1.70, 2.63, 2.66, M['sbl']); disc(m, P, 6.95, 1.42, 2.665, .19, M['redp']); disc(m, P, 6.95, 1.42, 2.668, .145, M['fr']); pbox(m, P, 6.77, 7.13, 1.02, 1.12, 2.66, 2.664, M['fr'], skip='TBLR')
    for q in (-.062, .062): [m.tube(P(6.95 + q + .038 * math.cos(v), 1.40 + .038 * math.sin(v), 2.672), P(6.95 + q + .038 * math.cos(v + .53), 1.40 + .038 * math.sin(v + .53), 2.672), .005, M['fd'], 4) for v in np.arange(0, 6.2, .5236)]      # no bicycle parking
    for (a_, b_), (c_, d_) in (((-.062, 1.40), (-.022, 1.465)), ((-.022, 1.465), (.05, 1.465)), ((.05, 1.465), (.062, 1.40)), ((-.022, 1.465), (.0, 1.40)), ((.0, 1.40), (.05, 1.465)), ((-.062, 1.40), (.0, 1.40)), ((.05, 1.465), (.042, 1.495))): m.tube(P(6.95 + a_, b_, 2.672), P(6.95 + c_, d_, 2.672), .005, M['fd'], 4)
    m.tube(P(6.95 - .105, 1.42 + .105, 2.674), P(6.95 + .105, 1.42 - .105, 2.674), .011, M['redp'], 4)
    # roof of the west wing: white ducts and plant, canopy frame on the court side
    z = 8.6; D = M['duct']; m.box(48.0, 48.7, -128.6, -112.6, z + .5, z + 1.2, D, bottom=True); m.box(48.0, 53.3, -118.2, -117.5, z + .5, z + 1.2, D, bottom=True); trunk([(50.6, -112.2, z), (50.6, -112.2, z + 2.1), (52.6, -110.6, z + 2.1)], .36)
    for x, y in ((49.6, -121.6), (49.6, -124.4), (51.4, -121.6), (51.4, -124.4), (49.6, -115.6)): m.box(x, x + 1.3, y, y + 1.9, z + .2, z + 1.75, M['ac'], M['acg'], bottom=True)
    m.box(48.6, 52.2, -138.6, -133., 7.3, 9.2, M['fr'], M['rg']); [m.box(x, x + 1.2, -139.4, -138.7, 7.5, 8.6, M['ac'], bottom=True) for x in (45, 46.6)]
    for x in (53.7, 56.1): [m.box(x, x + .14, y, y + .14, 0, 4.5, M['fr']) for y in (-127.2, -123.2, -119.2)]; m.box(x, x + .14, -127.2, -119.06, 4.5, 4.7, M['fr'], bottom=True)
    for y in np.arange(-127.2, -119., .9): m.box(53.7, 56.24, y, y + .08, 4.62, 4.72, M['fr'], bottom=True)
    # court: white canopy and the long gabled shed south of the kitchen
    a = rc(70.6, 76., -124.4, -120.4); m.prism(a, 3.15, 3.3, M['fr'], M['fr'], bottom=True); [m.cyl(x, y, .06, .06, 0, 3.15, M['fr'], 8) for x in (70.9, 75.7) for y in (-124.1, -120.8)]
    y0, y1, yr, x0, x1 = -124., -116.8, -120.3, 81.5, 98.5
    m.face([(x0, y0, 3.1), (x1, y0, 3.1), (x1, yr, 4.3), (x0, yr, 4.3)], M['fr'], [(0, 0), (17, 0), (17, 3.7), (0, 3.7)]); m.face([(x1, y1, 3.1), (x0, y1, 3.1), (x0, yr, 4.3), (x1, yr, 4.3)], M['lbm'], [(0, 0), (17, 0), (17, 3.7), (0, 3.7)]); [m.face([(x, y0, 3.1), (x, y1, 3.1), (x, yr, 4.3)], M['fr']) for x in (x0, x1)]; m.box(x0, x1, y0 - .02, y0 + .08, 2.9, 3.12, M['fr'], bottom=True)
    for x in np.linspace(81.8, 98.2, 6): m.cyl(x, y0 + .15, .05, .05, 0, 3.1, M['fr'], 8); m.cyl(x, y1 - .1, .05, .05, 0, 3.1, M['fr'], 8)
    m.build(coll)

def buildings(c, E):
    """called right after the student centre. The stains of the old canteen drew 200 numbers from the shared stream: skip them, so that every later building stays as it was"""
    import kit2; g = kit2.RG.bit_generator; s = g.state; canteen1(c, E); canteen2(c, E); g.state = s; g.advance(OLD_STAINS); g.state = dict(g.state, has_uint32=s['has_uint32'], uinteger=s['uinteger'])
OLD_STAINS = 200

# ================================================================ ground, planting, furniture
FORE = [W(*p) for p in ((11.4, -9.2), (11.4, 0), (0, 0), (0, 15.9), (-6.6, 15.9), (-6.6, 25), (-12.6, 25), (-13.2, -7.0), (-6.7, -9.0))]      # asphalt in front of the north corner
LANE = [(106., -45.), (106.4, -52.), (110.2, -61.), (120.8, -73.9), (139.0, -96.7), (152.5, -113.5), (158.8, -124.), (160.4, -129.), (160.4, -132.05)]
PASS = [(98.6, -149.2), (98.6, -116.4), (100.6, -108.2), (104.2, -103.8), (107.9, -104.9), (112.9, -106.4), (119.6, -103.2), (121.6, -98.9), (126.8, -92.6), (137.8, -92.4), (152.2, -110.4), (158., -121.8), (157.4, -127.8), (146., -127.2), (129.4, -108.0), (112, -120.6), (105.8, -127.8), (105.8, -149.2)]
HYF = [(41.15, -141.5), (43.6, -141.5), (43.6, -110.6), (49.6, -105.), (47.4, -100.8), (43.9, -98.3), (42.3, -103.), (41.2, -109.)]
YARD = [(53.4, -148.), (53.4, -109.), (62, -103.5), (71, -110), (94, -112), (98.7, -112), (98.7, -120.05), (56.1, -120.05), (56.1, -148.)]
def open_(p): return any(inside(p, q) for q in (FORE, PASS)) or math.dist(p, LANE[0]) < 4.4 or math.dist(p, (160.2, -133.)) < 3.2 or (40.4 < p[0] < 45.2 and -111.4 < p[1] < -99.4)

def site(E, camp, cS, cV, protos, cars):
    from campus_s import fillet, resample, normals, hedge, dist; import campus_s
    M = mats(camp); asp, gran, soil = E.asphalt, E.granite, E.soil; ker, pw, lawnm = (bpy.data.materials[n] for n in ('Kerb', 'PavingPale', 'LawnGreen')); m = MB('CanteenGround'); u = RC.uniform
    ccw = lambda P: P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1]
    def flat(P, z, mat): P = ccw([tuple(map(float, p)) for p in P]); m.face([(*p, z) for p in P], mat, P)
    def bed(P, mat, z=.05, k=.15, zk=.09, skip=()):
        P = ccw([tuple(map(float, p)) for p in P]); q = inset(P, k); flat(q, z, mat); n = len(P)
        for i in range(n):
            if i in skip: continue
            j = (i + 1) % n; L = math.dist(P[i], P[j]); m.face([(*P[i], zk), (*P[j], zk), (*q[j], zk), (*q[i], zk)], ker, [(0, 0), (L, 0), (L, k), (0, k)]); m.face([(*P[i], -.08), (*P[j], -.08), (*P[j], zk), (*P[i], zk)], ker, [(0, 0), (L, 0), (L, .16), (0, .16)]); m.face([(*q[j], z), (*q[i], z), (*q[i], zk), (*q[j], zk)], ker)
    # ---- take away what the general pass left on the new surfaces
    zones = [FORE, PASS, HYF, YARD]; Pl, sl = resample(fillet(LANE, 9.), 1.5); near = [inset(f, -3.0) for f in FOOT]; tight = [inset(f, -.5) for f in FOOT]; n = 0; bedN = [W(*p) for p in ((-6.6, 15.9), (0, 15.9), (0, 25.6), (-6.6, 25.6))]; ent = [W(*p) for p in ((-3.8, 25.6), (0, 25.6), (0, 30), (-3.8, 30))]
    strip = [W(*p) for p in ((13.8, -3.4), (49, -3.4), (49, .4), (13.8, .4))]; view = [W(*p) for p in ((-8.6, -14.5), (-2, -14.5), (12, -3), (12, 3), (-3, 12), (-8, 8))]
    for o in list(cV.objects) + list(cS.objects):
        if o.type != 'MESH' or o.data.users < 2: continue
        x, y = o.location[:2]
        if not (30 < x < 172 and -182 < y < -38): continue
        tree = o.data.name[0] == 'C' and o.data.name[1:2].isupper()
        if any(inside((x, y), q) for q in zones + [bedN, ent, strip]) and not (56.05 < x < 98.65 and -148. < y < -120.1) or any(inside((x, y), f) for f in (near if tree else tight)) or dist(np.array([x, y]), Pl) < (3.6 if tree else 2.8) or (tree and inside((x, y), view)):
            if o.data.name.startswith('LampStreet') and x < 43: continue
            bpy.data.objects.remove(o); n += 1
        elif o.data.name.startswith('Bicycle') and 126 < x < 137.5 and -179.5 < y < -170: bpy.data.objects.remove(o); n += 1      # rows of the earlier stage beside the flight
    print('canteens: %d general instances replaced' % n)
    # ---- surfaces
    flat(FORE, -.0175, asp); flat(PASS, -.023, asp); flat(YARD, -.027, asp); flat(HYF, -.016, pw)
    N, _ = normals(Pl); A, B = Pl + N * 2.6, Pl - N * 2.6
    for i in range(len(Pl) - 1):
        m.face([(*A[i + 1], -.0165), (*B[i + 1], -.0165), (*B[i], -.0165), (*A[i], -.0165)], asp, [(5.2, sl[i + 1]), (0, sl[i + 1]), (0, sl[i]), (5.2, sl[i])])
        for Q, s in ((A, 1), (B, -1)):
            c = (Q[i] + Q[i + 1]) / 2
            if inside(c, PASS) or i < 3 or i > len(Pl) - 5 or campus_s.OPEN and any(inside(c, campus_s.OPEN[k]) for k in ('towerN',)): continue
            a, b, na, nb = Q[i], Q[i + 1], N[i] * s * .15, N[i + 1] * s * .15; q = [a, b, b + nb, a + na]; m.face([(*v, .075) for v in (q if s < 0 else q[::-1])], ker, [(sl[i], 0), (sl[i + 1], 0), (sl[i + 1], .15), (sl[i], .15)]); [m.face([(*v, -.06), (*w, -.06), (*w, .075), (*v, .075)], ker) for v, w in ((q[0], q[1]), (q[3], q[2]))]
    # planted strip along the north-west front, bed with hedge along the north-east front
    bed([W(*p) for p in ((13.9, -3.5), (48.4, -3.5), (48.4, .4), (13.9, .0))], lawnm); bed([W(*p) for p in ((0, 16.0), (0, 25.3), (-6.5, 25.3), (-6.5, 16.0))], soil, .06); bed([W(*p) for p in ((0, 30.6), (0, 46.), (-6.5, 46.), (-6.5, 30.6))], lawnm); flat([W(*p) for p in ((0, 25.3), (0, 30.6), (-12.4, 30.6), (-12.4, 25.0))], -.0185, asp)
    for r in np.arange(14.5, 48, 1.):      # grass on the strip
        for l in (-3.0, -2.0, -1.0): inst(E.GP[int(RC.integers(len(E.GP)))], cV, *W(r, l), .05, 1, rz=math.atan2(RH[1], RH[0]) + int(RC.integers(4)) * math.pi / 2, sc=(.5, .5, u(.55, .85)))
    hd = lambda r0, l0, r1, l1, w, h: hedge(E, cV, *W(r0, l0), *W(r1, l1), w, h, None, .05)
    s = campus_s.RS.bit_generator.state; hd(-.5, 16.75, -6.1, 16.75, 1.1, .95); hd(-5.9, 17.6, -5.9, 25.0, .9, .85); hd(14.4, -2.9, 48., -2.9, .8, .6); hd(-5.9, 31.2, -5.9, 45.6, .9, .85); campus_s.RS.bit_generator.state = s
    tree = lambda me, x, y, sc, z=.0: inst(me, cV, x, y, z, 1, rz=u(0, 6.28), sc=(sc, sc, sc * u(.95, 1.06))); bush = lambda x, y, sc: inst(E.BU[int(RC.integers(len(E.BU)))], cV, x, y, .05, 1, rz=u(0, 6.28), sc=(sc, sc, sc)); PL, GK, BR, NK = (protos[k] for k in ('PL', 'GK', 'BR', 'NK'))
    for r, l, sc, k in ((-3.6, 19.0, .92, 0), (-3.4, 36.5, .80, 1), (-3.6, 43., .72, 0)): tree(PL[k % len(PL)], *W(r, l), sc)
    for l in np.arange(18.6, 25, 1.7): bush(*W(u(-4.6, -1.2), l), u(.7, 1.05))
    for l in np.arange(31.6, 45.5, 2.1): bush(*W(u(-4.4, -1.2), l), u(.6, 1.))
    for r in np.arange(24.6, 48, 3.1): bush(*W(r, -1.5), u(.5, .8))
    # ---- granite ball bollards, orange post, bicycles in front of the steps
    for r, l in [(3.7 + 1.85 * k, -3.52) for k in range(4)] + [(-4.7, 2.6 + 1.9 * k) for k in range(6)]: x, y = W(r, l); m.cyl(x, y, .15, .15, -.03, .10, M['gran'], 16); m.ball(x, y, .30, .235, M['gran'], 18)
    x, y = W(-8.0, 19.6); X = lambda a, b, z: (*(np.array([x, y]) + RH * a + LH * b), z); m.box(-.55, .55, -.4, .4, -.03, 2.05, M['orb'], X=X); m.box(-.75, .75, -.65, .65, 2.05, 2.22, M['orb'], X=X, bottom=True); m.box(-.42, .42, -.408, -.40, .9, 1.75, M['gd'], X=X)
    BK = [o for o in bpy.data.meshes if o.name.startswith('Bicycle')]
    def bike(x, y, a, z=0.): o = inst(BK[int(RC.integers(len(BK)))], cS, x, y, z, 1, rz=a, sc=(1, 1, 1)); o.rotation_euler[0] = .10 + RC.normal(0, .02)
    ar = math.atan2(RH[1], RH[0])
    for r, a in ((4.0, .28), (5.5, .5), (6.5, .38), (8.6, .1)): bike(*W(r, -1.62 - .1 * u(0, 1)), ar + a)
    # canteen 1: rows left of the flight (photo) and at the mirrored entrance
    Pf, Lf = line(CAN[1], CAN[2]); Pn, Ln = line(CAN[3], CAN[4])
    for P, L, f in ((Pf, Lf, 0), (Pn, Ln, 1)):
        a = math.atan2(*(np.array(P(1, 0, 0)) - P(0, 0, 0))[:2][::-1])
        for t0, d0, k in ((.55, 1.3, 9), (2.45, 1.5, 8)):
            for i in range(k):
                if RC.random() < .16: continue
                x, y, _ = P(L - t0 if f else t0, 0, d0 + .5 * i); bike(x, y, a + .14 + RC.normal(0, .06), .06 if not f else -.02)
    # apron of the mirrored entrance; court: cars, bins
    flat([Pn(Ln - 15.2, 0, 0)[:2], Pn(Ln + .6, 0, 0)[:2], Pn(Ln + .6, 0, 8.6)[:2], Pn(Ln - 15.2, 0, 8.6)[:2]], -.0195, pw)
    P, L = line(WW[0], WW[1]); a = math.atan2(*(np.array(P(1, 0, 0)) - P(0, 0, 0))[:2][::-1]); [bike(*P(t, 0, 2.75)[:2], a + .12 + RC.normal(0, .08), .0) for t in (2.8, 3.9, 5.6)]
    k_ = lambda k, x, y, r: inst(cars[k], cS, x, y, -.02, 1, rz=r, sc=(1, 1, 1))
    for k, x, y, r in ((5, 64.6, -126.4, 1.57), (3, 67.8, -126.8, 1.57), (0, 71.2, -128.4, 1.57), (4, 90.6, -132.6, 3.10)): k_(k, x, y, r)
    # three wheeled 240L municipal waste bins with body ribs, side handles and hinged curved lids
    bin_bl = bpy.data.materials.get('BinBlue') or mat_plain('BinBlue2', (.04, .18, .44), .42)
    bin_dk = bpy.data.materials.get('BinDark') or mat_plain('BinDark2', (.08, .08, .085), .48)
    for i, x in enumerate((77.4, 78.35, 79.3)):
        bm_ = (bin_bl, M['binG'], bin_dk)[i]
        m.box(x + .04, x + .68, -118.02, -117.42, .08, .92, bm_, bottom=True)          # tapered-feel main body above wheel axle
        m.box(x + .02, x + .70, -118.05, -117.39, .88, .95, bm_, bottom=True)          # upper rim collar
        m.box(x + .01, x + .71, -118.07, -117.37, .95, 1.03, bin_dk if i == 2 else bm_, bottom=True)  # hinged lid
        m.box(x + .06, x + .66, -118.02, -117.42, 1.03, 1.06, bin_dk if i == 2 else bm_)              # crowned lid top
        for rx_ in (x + .16, x + .36, x + .56): m.box(rx_ - .015, rx_ + .015, -118.04, -118.02, .14, .86, bm_)  # vertical stiffener ribs
        for wx_ in (x + .10, x + .62):                                                   # rear rubber wheels
            m.tube((wx_, -117.40, .08), (wx_ + .04, -117.40, .08), .095, bin_dk, 10)
        m.tube((x + .08, -117.38, .92), (x + .64, -117.38, .92), .020, bin_dk, 6)       # push handle bar
    m.build(cS); me = bpy.data.meshes
    for (x, y), r in ((W(-13.0, 9.), 0.), ((117.0, -72.6), 2.45), ((136.6, -97.6), 2.45), ((104.2, -146.), 0.)): inst(me['LampStreet'], cS, x, y, 0, 1, rz=r, sc=(1, 1, 1))
    for _ in range(420):      # fallen plane leaves on the forecourt and in front of the steps
        r, l = u(-12, 12), u(-8, 15); p = W(r, l)
        if inside(p, FORE) and not (r > -1 and l > -1.4 and l < 11 and r < 14): inst(E.LS[int(RC.integers(len(E.LS)))], cV, *p, -.010, 1, rz=u(0, 6.28), sc=(1, 1, 1))

def cameras(E):
    look = E.look; C = bpy.data.objects
    P, L = line(CAN[1], CAN[2]); t = np.array(P(1, 0, 0)) - P(0, 0, 0); d = np.array(P(0, 0, 1)) - P(0, 0, 0)
    def ray(n, p, h, pitch, lens, size, roll=0.):
        from mathutils import Matrix
        f = np.array([h[0], h[1], 0.]); f /= np.linalg.norm(f); q = np.array(p) + f * math.cos(pitch) + np.array([0, 0, math.sin(pitch)]); o = look(n, tuple(p), tuple(q), lens, size)
        if roll: o.rotation_euler = (o.rotation_euler.to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler()
        return o
    ray('Campus_Canteen1', P(TC + 2.08, 1.75, 19.3), -d * math.cos(-.113) + t * math.sin(-.113), .1723, 1300.74 / 1211 * 36, (1500, 998), -.0107)      # solved from photo no. 26
    a = math.pi / 4 + .217; ray('Campus_Canteen2', (*W(-6.645, -12.256), 1.46), (*(RH * math.cos(a) + LH * math.sin(a)), 0), .295, 865.63 / 1211 * 36, (1500, 998), .0078)      # solved from photo no. 27
    P, L = line(WW[0], WW[1]); look('Campus_Heyuan', P(3.2, 1.6, 9.2), P(4.6, 2.75, 0), 34, (1500, 1000)); look('Campus_CanteenCourt', (60.5, -146.5, 11.5), (84, -108, 6.2), 24, (1600, 1000)); look('Campus_Canteen1NE', (147.2, -104.9, 1.65), (134.9, -115.2, 6.2), 20, (1500, 1000)); look('Campus_CanteensAir', (42, -178, 52), (101, -112, 4), 30, (1600, 1000)); look('Campus_Canteen2NE', (102.4, -71.9, 1.65), (86.4, -73.6, 6.3), 21, (1500, 1000))
    for k, v in (('Campus_Canteen1', 1.75), ('Campus_Canteen2', 1.65), ('Campus_Heyuan', 2.15), ('Campus_CanteenCourt', .4), ('Campus_Canteen1NE', .3), ('Campus_CanteensAir', .1), ('Campus_Canteen2NE', .3)): C[k]['ev'] = v
