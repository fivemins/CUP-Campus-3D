"""East campus, second pass: buildings, courts, roads and pond re-traced against the satellite image of 2026-08-05,
the official 45-degree map and photographs p11_03 (canteen), p08_00 (Huicai 7), p02_10, p00_08.
campus_e.py still builds its first version (same random numbers as before); buildings() here deletes those pieces and puts these in place.
Plan: image coordinates -> ground: x - 2.5, y - 2.5 + 0.28 * height, fixed on the Fifth Teaching Building."""
import bpy, math, os, random
import numpy as np
import kit2
from kit2 import *
from kit import inst, line
from campus_b import rc, inset, inside

R2 = np.random.default_rng(202627)
# ---------------------------------------------------------------- plans (metres, scene axes)
CANTEEN = rc(433.5, 476.5, -398.6, -350.5)                       # Third Canteen
CAN_BACK = rc(436., 473., -350.5, -322.)                         # low kitchen yard buildings behind it
DORM_L = [(364.5, -404.), (415.5, -404.), (415.5, -289.8), (394.5, -289.8), (394.5, -386.), (364.5, -386.)]
DORM_LN = rc(374.5, 394.7, -314., -295.)
HC7 = rc(404.5, 448.5, -609.5, -594.5); HC7_LOW = rc(388.5, 408.5, -626., -612.5)
SHOP = rc(397.5, 424.5, -454.5, -442.5)
YARD = [('E2_OfficeRound', [(311.5, -322.)] + [(328.5, -322.), (328.5, -304.)] + [(316.5 + 5 * math.cos(t), -309. + 5 * math.sin(t)) for t in np.linspace(math.pi / 2, math.pi, 7)], 11.4, 3),
        ('E2_OfficeLink', rc(321.5, 330.5, -353., -322.1), 7.8, 2), ('E2_OfficeN', rc(330.7, 365.5, -329., -312.), 11.2, 3),
        ('E2_OfficeS', rc(305.5, 338.5, -374.5, -361.), 7.9, 2), ('E2_OfficeE', rc(338.7, 358.5, -370., -355.), 7.7, 2), ('E2_OfficeW', rc(322., 330., -361., -353.1), 7.6, 2)]
HALL_N = rc(378.5, 416.5, -518., -498.)
HALL_S1 = rc(400.8, 417.5, -553., -535.); HALL_S2 = rc(380.5, 400.6, -563., -546.)
HALL_COURT = [rc(372.6, 385., -540., -517.), rc(394.4, 400.2, -541.9, -517.), rc(410.8, 417.5, -532., -517.), rc(380.5, 400.6, -546.2, -541.6), rc(400.6, 417.6, -535.2, -531.)]      # galleries, stairs and links between the halls
ANNEX = [(496., -514.1), (516., -514.1), (516., -500.), (521.5, -500.), (521.5, -473.), (496., -473.)]; ANNEX_S = rc(516.2, 523., -514.1, -500.2)
LAB = rc(613.5, 670., -509.5, -491.5)
EXPRESS = (479.5, 501.5, -336.5, -331.8)
SHED = rc(694.5, 774.5, -497.5, -462.)
COURTS = (688.8, 793.5, -642.0, -515.0)
FENCE = (688., 796., -650.4, -500.5)          # the fence now goes round the courts
FOOT = [CANTEEN, CAN_BACK, DORM_L, DORM_LN, HC7, HC7_LOW, rc(425.9, 435.1, -613.7, -609.5), rc(383., 388.5, -626., -611.5), SHOP, *[y[1] for y in YARD], HALL_N, HALL_S1, HALL_S2, *HALL_COURT, ANNEX, ANNEX_S, LAB, rc(608.7, 613.5, -503.4, -497.2), rc(*EXPRESS), SHED]
BASKET = [(cx, cy) for cy in (-533., -567.) for cx in (700., 718.5, 737., 755.5)]
BADMIN = [(cx, cy) for cy in (-525., -541., -557., -573.) for cx in (770.8, 779.6, 788.4)]
VOLLEY = [(766., -599.), (780., -599.)]; TENNIS = [(702.5, -610.), (719.5, -610.)]
ROADS = [rc(283.6, 366., -430., -418.), rc(638., 686., -430., -418.), rc(678.5, 685.6, -646., -430.), rc(678.5, 685.6, -430., -289.), rc(595., 601.6, -574., -430.), rc(640., 678.5, -582., -574.5),
         rc(500., 678.5, -649.5, -641.5), rc(685.6, 792., -513., -504.5), rc(420., 428., -418., -289.),
         rc(367., 531., -469., -463.5), rc(465., 470.5, -463.5, -430.), rc(505., 678.5, -321., -315.8), rc(505., 678.5, -372.6, -368.6)]      # behind the main building, to its back door, between the dormitories (image 2025-04-24)
RIVER = [(473.5, -590.5), (472.6, -599.), (478.6, -604.), (478.2, -612.), (471.2, -619.), (469., -627.), (474.4, -636.), (474.2, -641.)]; RIVER = [(x + 4., y + 4.5) for x, y in RIVER]      # with the avenue, see campus_t5.shift
_p = [(559., -485.), (568., -482.5), (576.5, -487.), (580., -500.), (577., -512.), (581., -526.), (583., -545.), (578., -561.), (567., -567.), (558.6, -560.), (560., -543.), (557.8, -523.), (560.4, -503.)]
def _smooth(p, k=6):
    out = []; n = len(p); p = [np.array(q, float) for q in p]
    for i in range(n):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % n], p[(i + 2) % n]
        for t in np.arange(k) / k: out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out
POND = _smooth(_p)
OLD = ('E_Canteen3', 'E_Dorm_N', 'E_Express', 'E_EastWingAnnex', 'E_Supermarket', 'E_EastLabCenter', 'E_WestHall')
_X = {}
def mats():
    if _X: return _X
    t, p = mat_tile, mat_plain
    _X.update(rose=t('E2_Rose', (.335, .098, .095), (.310, .090, .088), (.24, .075, .072), .30, .10, .010, .60, streak=.06, blotch=.08), pale=t('E2_Pale', (.440, .300, .275), (.410, .280, .256), (.32, .22, .20), .30, .10, .010, .60, streak=.07, blotch=.08),
        line=p('E2_Line', (.68, .665, .63), .55, var=.10), red=t('E2_Red', (.44, .095, .078), (.41, .088, .072), (.31, .07, .06), 1.2, .6, .008, .6, streak=.05), salmon=t('E2_Salmon', (.50, .235, .185), (.47, .22, .174), (.37, .18, .145), 1.2, .6, .008, .6, streak=.05), white=p('E2_White', (.56, .56, .545), .55, var=.08),
        coral=t('E2_Coral', (.44, .200, .130), (.41, .186, .120), (.31, .145, .095), 1.2, .6, .008, .62, streak=.07, blotch=.08), grey=t('E2_Grey', (.44, .445, .44), (.41, .415, .41), (.28, .28, .28), 1.2, .6, .008, .6, streak=.09, blotch=.08), blue=t('E2_BlueGrey', (.21, .26, .31), (.195, .24, .29), (.12, .15, .18), 1.2, .6, .008, .5, streak=.05), light=t('E2_Light', (.47, .475, .47), (.445, .45, .445), (.36, .36, .36), 1.2, .6, .008, .55, streak=.07, blotch=.06),
        finb=p('E2_FinBlue', (.20, .27, .34), .45, var=.08), fing=p('E2_FinGrey', (.50, .51, .51), .5, var=.08), metal=p('E2_MetalRoof', (.36, .43, .50), .42, .45, var=.14), roofg=p('E2_ShopRoof', (.20, .205, .21), .8, var=.2), river=t('E2_River', (.60, .565, .50), (.55, .52, .46), (.36, .34, .30), .30, .30, .012, .7, blotch=.10), slab=t('E2_Slab', (.40, .395, .375), (.37, .365, .35), (.20, .20, .19), .6, .3, .010, .75, blotch=.15), bridge=p('E2_Bridge', (.46, .235, .19), .6, var=.10), block=p('E2_Block', (.50, .495, .47), .8, var=.2, bump=.3), ncol=p('E2_NetGreen', (.03, .16, .075), .5, .3))
    return _X
def _roof(mb, poly, h, par, top, cop, wall):
    zr = h - par; q = inset(poly, .28); n = len(poly); mb.face([(*p, zr) for p in q], top)
    for i in range(n): j = (i + 1) % n; mb.face([(*poly[i], h), (*poly[j], h), (*q[j], h), (*q[i], h)], cop); mb.face([(*q[j], zr), (*q[i], zr), (*q[i], h), (*q[j], h)], wall)
    return zr
def _slab(name, poly, h, nf, wall, M, coll, pitch=3.6, w=1.9, wh=1.75, mu=(2, 2), bands=None, sill=.95, par=.8, glass='gl_b', pair=0., top='rf_d', acs=0., extra=None, blind=(), z0=0., narrow=()):
    """plain slab block with one window rhythm on every side; pair = half distance of coupled windows"""
    X = mats(); mb = MB(name); fh = (h - par) / nf
    for i in range(len(poly)):
        P, L = line(poly[i], poly[(i + 1) % len(poly)])
        if L < 3.2 or i in blind: ts = []
        elif i in narrow: ts = [L / 2]
        else: n = max(1, int((L - 1.4) / pitch)); ts = [L / 2 + (k - (n - 1) / 2) * pitch for k in range(n)]
        if pair and i not in narrow: ts = [t + s for t in ts for s in (-pair, pair)]
        ops = [dict(t=t, z=z0 + f * fh + sill + wh / 2, w=w if i not in narrow else 1.2, h=wh, glass=M[glass], frame=M['fr_w'], mull=mu, zs=[0, .70, 1] if mu[1] == 2 else None, deep=.14, sill=X['line']) for t in ts for f in range(nf)]
        for o in ops:
            if o['zs'] is None: o.pop('zs')
        facade(mb, P, 0, L, z0, h, wall, ops, M['fr_w'])
        if bands:
            for f in range(nf): [pbox(mb, P, -.03, L + .03, z0 + f * fh + z - .06, z0 + f * fh + z + .06, 0, .06, X[bands], skip='B') for z in (sill - .10, sill + wh + .08)]
        pbox(mb, P, -.08, L + .08, h - .16, h + .02, 0, .12, X['line']); pbox(mb, P, 0, L, -.1, .42, 0, .05, M['plinth_d'], skip='B')
        if acs: [pbox(mb, P, t + w / 2 + .15, t + w / 2 + .95, z0 + f * fh + .25, z0 + f * fh + .80, .02, .34, M['ac_w']) for t in ts for f in range(nf) if R2.random() < acs]
    zr = _roof(mb, poly, h, par, M[top], X['line'], wall)
    if extra: extra(mb, zr)
    mb.build(coll); return zr

# ---------------------------------------------------------------- Third Canteen (p11_03)
def _canteen(E, M, coll):
    X = mats(); mb = MB('E2_Canteen3'); h, fh = 14.2, 4.2; W = lambda t, f, w, n, hh=2.25, **k: dict(t=t, z=f * fh + 1.0 + hh / 2, w=w, h=hh, glass=M['gl_c'], frame=M['fr_w'], mull=(n, 1), zs=[0, .72, 1], deep=.16, **k)
    P, L = line(CANTEEN[0], CANTEEN[1])
    def bay(a, b, w0, w1, n):      # pale bay: white frame round the window strip, piers with paired white lines
        ops = [W((w0 + w1) / 2, f, w1 - w0 - .3, n * 2) for f in (1, 2)]
        if a > 10 and b < 33: ops.append(dict(t=(w0 + w1) / 2, z=1.62, w=w1 - w0 - .3, h=3.1, glass=M['gl_c'], frame=M['fr_d'], mull=(6, 1), zs=[0, .74, 1], deep=.9))
        else: ops.append(W((w0 + w1) / 2, 0, w1 - w0 - .3, n * 2))
        facade(mb, P, a, b, 0, h, X['pale'], ops, M['fr_w'])
        for t in (w0, w1): pbox(mb, P, t - .16, t + .16, 3.3, h, 0, .20, X['line'])
        for f in (1, 2):
            z = f * fh + 1.0
            for c in (z - .10, z + 2.25 + .12): pbox(mb, P, w0 + .16, w1 - .16, c - .09, c + .09, 0, .17, X['line'])
            for p, q in ((a, w0 - .16), (w1 + .16, b)):
                if q - p > .3: [pbox(mb, P, p, q, c - .06, c + .06, 0, .12, X['line']) for c in (z - .1, z + .75, z + 1.4, z + 2.4)]
            [pbox(mb, P, w0 + (w1 - w0) * k / n - .07, w0 + (w1 - w0) * k / n + .07, z, z + 2.25, -.15, .06, X['line']) for k in range(1, n)]
    bay(14.3, 28.7, 16.4, 26.6, 6); bay(0, 4.3, .6, 3.8, 2); bay(38.7, L, 39.2, 42.4, 2)
    for a, b, sg in ((28.7, 32.0, 1), (11.0, 14.3, -1)):      # rose piece with two windows
        facade(mb, P, a, b, 0, h - .9, X['rose'], [W((a + b) / 2, f, 2.9, 2) for f in range(3)], M['fr_w'])
        for f in range(3): [pbox(mb, P, a, b, c - .07, c + .07, 0, .12, X['line']) for c in (f * fh + .9, f * fh + 3.38)]
        pbox(mb, P, a, b, h - 1.05, h - .85, -.3, .12, X['line'])
    for a, b, pa, pb in ((32.0, 38.7, 35.9, 38.2), (4.3, 11.0, 4.8, 7.1)):      # projecting stair tower with the pale window strip
        d = 1.5; Q = lambda t, z, e, d=d: P(t, z, e + d); facade(mb, Q, a, b, 0, h + .8, X['rose'], [dict(t=(pa + pb) / 2, z=z, w=pb - pa, h=2.45, glass=M['gl_c'], frame=M['fr_w'], mull=(2, 1), zs=[0, .62, 1], deep=.10) for z in (2.2, 6.4, 10.6)], M['fr_w'])
        for z0, z1 in ((.0, .95), (3.45, 5.15), (7.65, 9.35), (11.85, h + .8)): mb.face([Q(pa, z0, .01), Q(pb, z0, .01), Q(pb, z1, .01), Q(pa, z1, .01)], X['pale'], [(pa, z0), (pb, z0), (pb, z1), (pa, z1)])
        zc, zt = 10.6 - 1.225 + .62 * 2.45, 10.6 + 1.2; [mb.tube(Q((pa + pb) / 2, zc, -.05), Q(t, zt, -.05), .045, M['fr_w'], 6) for t in (pa + .05, pb - .05)]      # Y-shaped bars of the top window
        for z in (8.1, 8.45, 8.8): [mb.tube(Q(pa - .15, z, .10), Q(pb + .15, z, .10), .035, X['line'], 6)]
        for t, k in ((a, 0), (b, 1)): q = [P(t, 0, 0), P(t, 0, d), P(t, h + .8, d), P(t, h + .8, 0)]; mb.face(q if k == 0 else q[::-1], X['rose'], [(0, 0), (d, 0), (d, h + .8), (0, h + .8)][::1 if k == 0 else -1])
        mb.face([Q(a, h + .8, 0), Q(b, h + .8, 0), P(b, h + .8, -2.5), P(a, h + .8, -2.5)], M['rf_d']); mb.face([P(b, h - .8, -2.5), P(a, h - .8, -2.5), P(a, h + .8, -2.5), P(b, h + .8, -2.5)], X['rose'])
        for t, k in ((a, 1), (b, 0)): q = [P(t, h - .8, 0), P(t, h - .8, -2.5), P(t, h + .8, -2.5), P(t, h + .8, 0)]; mb.face(q if k else q[::-1], X['rose'])
        n = 14; cv = lambda i: (a - .5 + (b - a + 1.) * i / n, .55 + 1.25 * math.sin(math.pi * i / n))      # bowed white eave
        for i in range(n):
            (t0, d0), (t1, d1) = cv(i), cv(i + 1)
            mb.face([Q(t0, h + .8, d0), Q(t1, h + .8, d1), Q(t1, h + 1.35, d1), Q(t0, h + 1.35, d0)], X['line']); mb.face([Q(t0, h + 1.35, d0), Q(t1, h + 1.35, d1), Q(t1, h + 1.35, -2.), Q(t0, h + 1.35, -2.)], X['line']); mb.face([Q(t1, h + .8, d1), Q(t0, h + .8, d0), Q(t0, h + .8, -.02), Q(t1, h + .8, -.02)], X['line'])
    # blue board under the first-floor windows; entrance below
    pbox(mb, P, 16.5, 26.5, 3.62, 4.98, .05, .26, M['sign_blue']); [pbox(mb, P, 16.4, 26.6, z, z + .09, .05, .30, X['line']) for z in (3.55, 4.97)]
    for t in (19.4, 23.6): pbox(mb, P, t - .25, t + .25, 0, 3.3, -.35, .02, X['pale'])
    for k in range(2): pbox(mb, P, 15.6 - .4 * k, 27.4 + .4 * k, 0, .30 - .15 * k, 0, 1.6 + .36 * k, E.granite, skip='B')
    for i in (1, 2, 3):
        Q, l = line(CANTEEN[i], CANTEEN[(i + 1) % 4]); n = int((l - 1.5) / 5.6); p = (l - 1.5) / n; ts = [.75 + p * (k + .5) for k in range(n)]
        facade(mb, Q, 0, l, 0, h, X['pale'], [W(t, f, 3.6, 4) for t in ts for f in range(3)], M['fr_w'])
        for f in range(3): [pbox(mb, Q, -.03, l + .03, c - .07, c + .07, 0, .10, X['line'], skip='B') for c in (f * fh + .9, f * fh + 3.38)]
    for i in range(4): Q, l = line(CANTEEN[i], CANTEEN[(i + 1) % 4]); i and pbox(mb, Q, 0, l, -.1, .45, 0, .05, M['plinth_d'], skip='B')
    pb = [(433.5, -398.6), (476.5, -398.6), (476.5, -350.5), (459.5, -350.5), (459.5, -362.), (450., -362.), (450., -350.5), (433.5, -350.5)]; zr = _roof(mb, CANTEEN, h, .7, M['rf_d'], X['line'], X['pale'])
    # three roof strips with their joints, ventilation plant
    for x in (442.5, 464.5): mb.box(x - .35, x + .35, -396., -352.5, zr, zr + .55, X['line'])
    for x0, x1 in ((435.5, 441.), (444., 463.), (466., 475.)):
        for y in np.arange(-392., -354., 7.6): mb.box((x0 + x1) / 2 - 1.1, (x0 + x1) / 2 + 1.1, y - .9, y + .9, zr, zr + .75, M['rf_g'], M['sky_w'])
    mb.box(467., 474.5, -371., -363., zr, zr + 2.9, X['white'], X['line'])
    for x in (449.4, 452.6): mb.box(x - .5, x + .5, -396.6, -394., zr, zr + 1.5, M['galv']); mb.box(x - .45, x + .45, -394., -384., zr + .5, zr + 1.3, M['galv'])
    mb.build(coll)
    import campus_e as ce; ce._text(E, '中国石油大学第三食堂', .82, M['fr_w'], coll, (CANTEEN[0][0] + 21.5, CANTEEN[0][1] - .285, 3.93), (math.pi / 2, 0, 0), font='STXINGKA.TTF', ext=.03, space=1.16)
    # kitchen yard: low sheds and the blue-white roofs of the image
    k = MB('E2_CanteenBack')
    for q, z, m, r in ((rc(436., 473., -350.4, -337.), 5.6, X['pale'], M['rf_d']), (rc(440., 452., -334.5, -329.), 3.4, X['white'], X['metal']), (rc(455., 466., -333., -326.), 3.4, X['white'], X['metal'])):
        for i in range(4):
            Q, l = line(q[i], q[(i + 1) % 4]); n = max(1, int(l / 4.4)); facade(k, Q, 0, l, 0, z, m, [dict(t=l * (j + .5) / n, z=1.75, w=1.7, h=1.4, glass=M['gl_c'], frame=M['fr_w'], mull=(2, 1), deep=.1) for j in range(n)], M['fr_w'])
        a = inset(q, -.3); k.prism(a, z, z + .16, X['line'], r)
    k.build(coll)

# ---------------------------------------------------------------- Huicai 7 (p08_00)
HC7_PORCH = rc(426.6, 434.4, -613.7, -609.5)
def _huicai7(E, M, coll):
    """four storeys. p08_00: roof band, corner, gable; drone film 00:33-00:47, walking past its east end: red spandrel bands, 2 m windows with a transom, pale brick panels with white joints, rough stone base, tiled porch"""
    X = mats(); mb = MB('E2_Huicai7'); h, fh, zb, wh = 15.45, 3.55, .95, 2.0; fr, gl = M['fr_w'], M['gl_c']
    stone, pipe, tile = mat_tile('E2_H7Stone', (.40, .40, .385), (.32, .32, .31), (.20, .20, .19), .62, .32, .018, .8, streak=.10, blotch=.16), mat_plain('E2_H7Pipe', (.20, .085, .07), .5), mat_tile('E2_H7Tile', (.47, .50, .50), (.44, .47, .47), (.20, .22, .22), .60, .20, .010, .4, streak=.08, blotch=.06)
    joint = lambda P, a, b, z0, z1: (pbox(mb, P, (a + b) / 2 - .025, (a + b) / 2 + .025, z0, z1, 0, .012, X['line']), pbox(mb, P, a, b, (z0 + z1) / 2 - .025, (z0 + z1) / 2 + .025, 0, .012, X['line']))
    for i in range(4):
        P, L = line(HC7[i], HC7[(i + 1) % 4])
        if i in (0, 2):
            n, w = 13, 2.0; p = (L - 2.0 - w) / (n - 1); ts = [1. + w / 2 + p * k for k in range(n)]
            ops = [dict(t=t, z=zb + f * fh + wh / 2, w=w, h=wh, glass=gl, frame=fr, mull=(2, 2), zs=[0, .64, 1], deep=.12) for t in ts for f in range(4) if not (i == 0 and f == 0 and HC7[0][0] + t > 426.8 and HC7[0][0] + t < 434.2)]
            facade(mb, P, 0, L, 0, h, X['pale'], ops, fr)
            for f in range(3): pbox(mb, P, 0, L, zb + f * fh + wh, zb + (f + 1) * fh, 0, .05, X['red'], skip='LR')      # spandrel bands
            for f in range(4):
                z0 = zb + f * fh
                for a, b in ((0, 1.), (L - 1., L)): pbox(mb, P, a, b, z0, z0 + wh, 0, .05, X['red'], skip='TB')
                for k in range(n - 1): joint(P, ts[k] + w / 2, ts[k + 1] - w / 2, z0, z0 + wh)
                for t in ts: pbox(mb, P, t - w / 2 - .05, t + w / 2 + .05, z0 - .05, z0 + .02, 0, .10, X['line'], skip='B')
            zt = zb + 3 * fh + wh; pbox(mb, P, 0, L, zt, h, 0, .04, X['white'], skip='LR')
            for t in [.5] + [(ts[k] + ts[k + 1]) / 2 for k in range(n - 1)] + [L - .5]: v = .5 if t in (.5, L - .5) else .31; pbox(mb, P, t - v, t + v, zt, h, 0, .09, X['red'], skip='B')
            for k in (2, 6, 10): t = ts[k] + w / 2 + .22; mb.tube(P(t, .5, .13), P(t, zt, .13), .055, pipe, 8)
        else:
            c = L / 2; zt = zb + 3 * fh + wh + .05
            facade(mb, P, 0, L, 0, h, X['salmon'], [dict(t=c, z=zb + f * fh + 1.1, w=1.25, h=2.2, glass=gl, frame=fr, mull=(2, 2), zs=[0, .64, 1], deep=.14) for f in range(4)], fr)
            for a, b in ((0, 1.), (L - .7, L)): pbox(mb, P, a, b, zb, h, 0, .05, X['red'], skip='B')
            for a, b in ((1., c - 1.1), (c + 1.1, L - .7)):
                m = (a + b) / 2; pbox(mb, P, a, b, zt, h, 0, .04, X['white'], skip='LR'); pbox(mb, P, m - .28, m + .28, zt, h, 0, .09, X['red'], skip='B'); pbox(mb, P, a, b, zt - .06, zt, 0, .06, X['line'])
            for f in range(3): z0 = zb + f * fh + 2.2; pbox(mb, P, c - .66, c + .66, z0, z0 + fh - 2.2, 0, .015, X['pale']); joint(P, c - .62, c + .62, z0 + .02, z0 + fh - 2.22)
            for t in (c - 1.05, c + .95): pbox(mb, P, t - .04, t + .04, zb, h, 0, .05, pipe)
            mb.tube(P(c + .82, .4, .12), P(c + .82, h - .6, .12), .06, pipe, 8)
            if i == 1:       # grey steel cabinet and a small plate on the east end
                pbox(mb, P, c + 2.7, c + 4.3, zb, zb + 2.3, 0, .32, M['galv']); pbox(mb, P, c + 3.47, c + 3.53, zb + .05, zb + 2.25, .32, .335, X['line']); pbox(mb, P, 3.6, 3.9, 1.7, 2.1, 0, .02, X['line'])
        pbox(mb, P, -.10, L + .10, -.1, zb - .08, 0, .10, stone, skip='BLR'); pbox(mb, P, -.13, L + .13, zb - .08, zb, 0, .13, X['line'], skip='LR')
        pbox(mb, P, -.10, L + .10, h, h + .10, -.3, .13, X['line'])
    zr = _roof(mb, HC7, h, .8, M['rf_d'], X['line'], X['white']); q = rc(410., 415.6, -606.2, -601.)      # stair house, vents (satellite)
    for i in range(4): P, L = line(q[i], q[(i + 1) % 4]); facade(mb, P, 0, L, zr, zr + 2.9, X['white'], [dict(t=L / 2, z=zr + 1.15, w=.95, h=2.0, glass=M['gl_d'], frame=fr, mull=(1, 1), deep=.08)] if i == 1 else [], fr); pbox(mb, P, -.15, L + .15, zr + 2.9, zr + 3.1, -.1, .15, X['line'])
    mb.prism(q, zr + 2.9, zr + 3.0, X['white'], X['white'])
    for x in np.arange(420., 446., 5.2):
        for y in (-603.6, -600.2): mb.box(x - .3, x + .3, y - .3, y + .3, zr, zr + .7, X['line']); mb.box(x - .42, x + .42, y - .42, y + .42, zr + .7, zr + .8, X['line'])
    for x in (443.6, 445.4): mb.tube((x, -608.6, h), (x, -608.6, h + 5.), .03, M['galv'], 5); [mb.tube((x - .6, -608.6, h + z), (x + .6, -608.6, h + z), .015, M['galv'], 4) for z in (3.2, 3.9, 4.6)]      # aerials
    # tiled porch: closed side walls, deep fascia
    (x0, y0), (x1, y1) = HC7_PORCH[0], HC7_PORCH[2]
    for a, b in ((x0, x0 + 1.5), (x1 - 1.5, x1)): mb.box(a, b, y0 + .8, y1, 0, 3.4, tile)
    mb.box(x0 - .7, x1 + .7, y0, y1, 3.4, 4.45, tile, M['rf_d'], bottom=True); mb.box(x0 - .75, x1 + .75, y0 - .05, y1, 4.45, 4.55, X['line'])
    P, L = line((x0 + 1.5, y1), (x1 - 1.5, y1)); pbox(mb, P, 0, L, .32, 3.4, .06, .12, gl); [pbox(mb, P, t - .05, t + .05, .32, 3.4, .12, .20, fr) for t in np.linspace(0, L, 5)]; pbox(mb, P, 0, L, 2.55, 2.65, .12, .20, fr)
    mb.box(x1 - 1.05, x1 - .45, y0 + .78, y0 + .8, 1.75, 1.88, X['red'])
    for k in range(2): mb.box(x0 + 1.5 - .0, x1 - 1.5, y0 + .5 - .34 * k, y1, 0, .32 - .16 * k, E.granite)
    mb.build(coll)
    # two-storey annex with the raised terrace and steps on its west side, low walls in the yard (satellite image only)
    _slab('E2_Huicai7Low', HC7_LOW, 7.4, 2, X['salmon'], M, coll, pitch=3.33, w=2.0, wh=1.9, mu=(2, 2), bands='white', par=.6)
    k = MB('E2_Huicai7Yard'); k.box(383., 388.4, -618.2, -611.5, 0, 1.1, X['slab']); k.box(386., 388.4, -624., -618.2, 0, 1.1, X['slab'])
    for n in range(6): k.box(386., 388.4, -624.3 - .3 * n, -624. - .3 * n, 0, 1.1 - .18 * (n + 1) + .001, X['slab'])
    for a, b in (((383., -611.5), (383., -618.2)), ((383., -618.2), (386., -618.2)), ((386., -618.2), (386., -624.)), ((388.4, -611.5), (383., -611.5))):
        for z in (1.6, 2.1): k.tube((*a, z), (*b, z), .03, M['rail_w'], 6)
        l = math.dist(a, b); [k.tube((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 1.1), (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 2.1), .025, M['rail_w'], 6) for t in np.linspace(0, 1, max(2, int(l / 1.4) + 1))]
    for q in ((426.6, 430., -625.2, -624.9), (426.3, 426.6, -625.2, -622.2), (426.3, 434.6, -622.2, -621.9), (434.3, 434.6, -626.6, -622.2), (430.3, 434.3, -626.6, -626.3), (430., 430.3, -626.6, -624.9)): k.box(*q, 0, .95, X['slab'], X['line'])
    k.build(coll)

# ---------------------------------------------------------------- halls west of the Fifth Teaching Building
FL = 3.6      # storey height of the halls; galleries at 3.6, 7.2 (and 10.8)
def _pt(P, z): return (float(P[0]), float(P[1]), z)

def _deck(mb, q, z, white, par, th=.32, h=1.05):
    """gallery slab on a counter-clockwise rectangle; par: indices of the edges with a white parapet"""
    mb.prism(q, z - th, z, white, white, bottom=True)
    for i in par: P, L = line(q[i], q[(i + 1) % 4]); pbox(mb, P, 0, L, z - th - .12, z + h, -.16, .02, white)

def _hall(mb, q, h, nf, X, M, dark, gal=()):
    """lecture block (drone film 00:23-00:26, campus film 01:14-01:25): window bands between dark columns on the long sides, bowed ends of two white panels with a dark slot, dark overhanging roof.
    gal: sides (0 south, 2 north) with an open gallery"""
    (x0, y0), (x1, y1) = q[0], q[2]; W = y1 - y0; b = 1.1; S = np.linspace(0, 1, 13); bow = lambda s: b * (1 - (2 * s - 1) ** 2)
    east = [(x1 + bow(s), y0 + W * s) for s in S]; west = [(x0 - bow(s), y1 - W * s) for s in S]; ring = east + west
    for i in (0, 2):
        P, L = line(*((q[0], q[1]) if i == 0 else (q[2], q[3]))); n = int(round(L / 5.2)); p = L / n
        facade(mb, P, 0, L, 0, h, X['white'], [dict(t=p * (k + .5), z=f * FL + 2.1, w=p - .55, h=1.75, glass=M['gl_b'], frame=M['fr_d'], mull=(4, 1), deep=.35) for k in range(n) for f in range(nf)], M['fr_d'])
        for k in range(n + 1): pbox(mb, P, p * k - .24, p * k + .24, 0, h - .05, 0, .32 if i in gal else .55, dark)
    for E_ in (east, west):
        for k in range(12):
            P, L = line(E_[k], E_[k + 1]); mid = k in (5, 6); u = [(k + v) * W / 12 for v in (0, 1)]; mb.face([P(0, 0, 0), P(L, 0, 0), P(L, h, 0), P(0, h, 0)], dark, [(u[0], 0), (u[1], 0), (u[1], h), (u[0], h)])
            if mid: pbox(mb, P, .12, L - .12, .3, h - .4, .01, .05, M['gl_b'])
            elif k not in (0, 11): pbox(mb, P, 0, L, 1.0, h - .25, 0, .30, X['white'], skip={1: 'R', 4: 'L', 7: 'R', 10: 'L'}.get(k, 'LR'))
    c = np.mean(ring, 0); o = [tuple(c + (np.array(v) - c) * (1 + .75 / np.linalg.norm(np.array(v) - c))) for v in ring]
    mb.prism(o, h, h + .38, dark, M['rf_d'], bottom=True)
    for x in np.arange(x0 + 2.6, x1 - 1, 5.2): [mb.box(x - .35, x + .35, y - .25, y + .25, h + .38, h + .62, dark) for y in (y0 + .2, y1 - .2)]

def _halls(E, M, coll):
    X = mats(); dark = mat_plain('E2_HallDark', (.105, .110, .115), .65, var=.12); W = X['white']
    N = rc(HALL_N[0][0], HALL_N[1][0], -514., HALL_N[2][1])
    for nm, q, nf, gal in (('E2_HallN', N, 4, (0,)), ('E2_HallS1', HALL_S1, 3, (2,)), ('E2_HallS2', HALL_S2, 3, (2,))): mb = MB(nm); _hall(mb, q, nf * FL + (.22 if nm == 'E2_HallS2' else .3), nf, X, M, dark, gal); mb.build(coll)
    mb = MB('E2_HallCourt'); post = lambda x, y, z: mb.box(x - .2, x + .2, y - .2, y + .2, 0, z - .06, dark)
    # galleries of the three blocks on the court side
    for (x0, x1, y0, y1), lv, side in (((378.5, 416.5, -517.8, -514.), (1, 2, 3), 0), ((400.8, 417.5, -535., -531.2), (1, 2), 2), ((380.5, 400.6, -546., -541.8), (1, 2), 2)):
        for k in lv: _deck(mb, rc(x0, x1, y0, y1), k * FL, W, (side, 1, 3))
        ye = y0 - .12 if side == 0 else y1 + .12
        for x in np.linspace(x0 + .2, x1 - .2, int(round((x1 - x0) / 5.2)) + 1): post(x, ye, lv[-1] * FL + (1.9 if side == 0 else 1.05))
        if side == 0: mb.box(x0, x1, y0, y0 + .4, 3 * FL + 1.9, 3 * FL + 2.35, W, bottom=True)      # white beam in front of the set-back top storey
    # east link on two levels and the bridge to the Fifth Teaching Building
    for k in (1, 2): _deck(mb, rc(411., 417.3, -531.4, -517.6), k * FL, W, (1, 3))
    for y in (-530.8, -526.5, -522.2): [post(x, y, 2 * FL) for x in (411.3, 417.)]
    _deck(mb, rc(417.3, 433.2, -525.6, -520.2), 2 * FL, W, (0,)); _deck(mb, rc(417.3, 431.3, -520.2, -514.6), 2 * FL, W, (1, 2)); mb.box(431.3, 433.2, -520.36, -520.2, 2 * FL - .44, 2 * FL + 1.05, W)
    for x in (420.2, 422.4, 426.8, 430.6): [post(x, y, 2 * FL) for y in (-525.2, -520.4)]
    # stair tower in the middle: two lanes between tall slabs, rounded half landings
    xa, xm, xb = 394.9, 397.3, 399.7; ya, yb = -527.2, -520.4
    for k in range(3):
        z = k * FL
        for f, (u0, u1) in enumerate(((xa, xm - .06), (xm + .06, xb))):
            n = 11; y = lambda i: yb + (ya - yb) * (i / n if f == 0 else 1 - i / n); z0 = z + f * FL / 2
            for i in range(n): a, b = sorted((y(i), y(i + 1))); zt = z0 + (i + 1) * FL / 2 / n; mb.box(u0, u1, a, b, max(0, zt - .42), zt, X['light'], bottom=True)
            for x in (u0, u1 - .12):
                q = [(y(0), z0 - .3), (y(n), z0 + FL / 2 - .3), (y(n), z0 + FL / 2 + 1.), (y(0), z0 + 1.)]
                for v, sg in ((x, 1), (x + .12, -1)): t = [(v, a, max(0, c)) for a, c in q]; mb.face(t if (sg > 0) != (f == 1) else t[::-1], W)
                mb.face([(x, q[2][0], q[2][1]), (x + .12, q[2][0], q[2][1]), (x + .12, q[3][0], q[3][1]), (x, q[3][0], q[3][1])][::1 if f == 1 else -1], W)
        th = np.linspace(math.pi, 2 * math.pi, 13); r = (xb - xa) / 2; ar = [(xm + r * math.cos(t), ya + r * .95 * math.sin(t)) for t in th]; mb.prism(ar, z + FL / 2 - .3, z + FL / 2, W, X['light'], bottom=True)
        for a, b in zip(ar, ar[1:]): P, L = line(a, b); pbox(mb, P, 0, L, z + FL / 2 - .4, z + FL / 2 + 1.05, -.14, .0, W, skip='LR')
        _deck(mb, rc(xa, xb, yb, -517.7), z + FL, W, (1, 3))
    mb.box(xb + .05, xb + .40, -531., -524.6, 0, 13.2, X['light']); mb.box(xa - .40, xa - .05, -528., -521.8, 0, 11.9, X['light'])
    _deck(mb, rc(394.9, 398.6, -541.9, -529.3), FL, W, (1, 3)); [post(x, y, FL) for x in (395.2, 398.3) for y in (-540.5, -535.4, -530.4)]
    # curved outside stair on the west, two flights with a landing, from the second gallery down to the ground
    t = np.radians(np.linspace(118., 238., 61)); C = np.array([384.6, -527.7]); ro, ri = 11.6, 9.2; at = lambda k, r: C + r * np.array([math.cos(t[k]), math.sin(t[k])]) * (1, .98)
    def zs(k): u = k / 60; return 2 * FL * (1 - .5 * min(1, u / .42)) if u < .56 else FL * max(0., 1 - (u - .56) / .42)
    for k in range(60):
        a, b = at(k, ro), at(k + 1, ro); c, d = at(k + 1, ri), at(k, ri); z, zn = zs(k), zs(k + 1); mb.face([_pt(a, z), _pt(b, z), _pt(c, z), _pt(d, z)], X['light']); lo = lambda v: max(0., v - .45)
        if z - zn > .001: mb.face([_pt(b, zn), _pt(c, zn), _pt(c, z), _pt(b, z)][::-1], X['light'])
        mb.face([_pt(d, lo(z)), _pt(c, lo(zn)), _pt(b, lo(zn)), _pt(a, lo(z))], X['light'])
        for r0, r1 in ((ro, ro - .16), (ri + .16, ri)):
            A, B, G, D = at(k, r0), at(k + 1, r0), at(k + 1, r1), at(k, r1)
            mb.face([_pt(A, lo(z)), _pt(A, z + 1.), _pt(B, zn + 1.), _pt(B, lo(zn))][::-1], W); mb.face([_pt(D, lo(z)), _pt(G, lo(zn)), _pt(G, zn + 1.), _pt(D, z + 1.)][::-1], W); mb.face([_pt(A, z + 1.), _pt(B, zn + 1.), _pt(G, zn + 1.), _pt(D, z + 1.)], W)
        if k in (4, 14, 26, 33, 42): m = (at(k, ro) + at(k, ri)) / 2; mb.cyl(m[0], m[1], .24, .24, 0, z - .3, dark, 12)
    a, b = at(0, ro), at(0, ri); mb.prism([tuple(v) for v in (b, (b[0], -517.6), (min(a[0], 378.6), -517.6), a)][::-1], 2 * FL - .32, 2 * FL, W, W, bottom=True)
    _deck(mb, rc(379.4, 384.6, -535., -521.6), FL, W, (0, 1, 2)); [post(x, y, FL) for x in (379.8, 384.2) for y in (-534.5, -528.3, -522.1)]
    for y in (-556.4, -554.7, -553.): mb.box(402.6, 403.9, y - .65, y + .65, .1, 1.75, M['ac_w'])      # condensers at the foot of the south-west block
    mb.build(coll)

# ---------------------------------------------------------------- Teaching & Experiment Centre (p00_08, campus film)
PORCH = rc(608.7, 613.5, -503.4, -497.2)          # west door
def _lab(E, M, coll):
    """six storeys; between the windows of both long sides stand deep square piers clad in horizontal grey slats (campus film 01:43-01:52, p00_08)"""
    X = mats(); mb = MB('E2_EastLab'); fh, zg, zt, zc, zp = 3.9, 3.75, 19.65, 23.55, 25.3; (x0, y0), (x1, y1) = LAB[0], LAB[2]
    lite, mid, dark, stone = mat_plain('E2_LabLight', (.355, .358, .352), .6, var=.06), mat_plain('E2_LabGrey', (.262, .264, .268), .6, var=.06), mat_plain('E2_LabDark', (.165, .17, .178), .6, var=.07), mat_plain('E2_LabStone', (.21, .205, .20), .8, var=.25, scale=2.5)
    slat, slatd = mat_plain('E2_LabSlat', (.300, .303, .302), .55, var=.06), mat_plain('E2_LabSlatDark', (.135, .15, .16), .55, var=.06)
    win = lambda t, f, w, mu=(2, 1): dict(t=t, z=f * fh + 2.25, w=w, h=2.15, glass=M['gl_b'], frame=M['fr_d'], mull=mu, deep=.22)
    n = 17
    for i in range(4):
        P, L = line(LAB[i], LAB[(i + 1) % 4])
        if i % 2 == 0:
            p = (L - .5) / n; ts = [.25 + p * (k + .5) for k in range(n)]; door = lambda k: i == 0 and k in (8, 9)
            facade(mb, P, 0, L, 0, zc, lite, [win(t, f, 1.15) for k, t in enumerate(ts) for f in range(6) if not (f == 0 and door(k))] + [dict(t=ts[k], z=1.5, w=1.7, h=2.9, glass=M['gl_c'], frame=M['fr_w'], mull=(2, 1), deep=.25) for k in range(n) if door(k)], M['fr_d'])
            for k in range(1, n):
                t = .25 + p * k; a, b, d = t - .80, t + .80, 1.40; z = 0.
                pbox(mb, P, a + .03, b - .03, 0, zc, 0, d - .05, lite, skip='TB')
                pbox(mb, P, a, b, 0, .55, 0, d + .02, stone, skip='B')
                z = .55
                while z < zc - .02:      # slats
                    m = slatd if z < zg or z > zt - .05 else slat; pbox(mb, P, a, b, z, min(zc, z + .125), 0, d, m); z += .185
                for q in (zg, zg + fh, zg + 2 * fh, zg + 3 * fh, zt): pbox(mb, P, a - .01, b + .01, q - .04, q + .04, 0, d + .012, slat)
        else:
            q = [(0, zg, dark), (zg, zt, mid), (zt, zc, dark)]; c = L * (.47 if i == 3 else .53)
            for za, zb, m in q: facade(mb, P, 0, L, za, zb, m, [win(c, f, 1.25) for f in range(6) if za - .2 <= f * fh < zb - .3 and not (i == 3 and f == 0)], M['fr_d'])
            for f in range(6):       # light strip between the windows
                a, b = max(0, f * fh - .60), f * fh + 1.175
                if f: pbox(mb, P, c - .64, c + .64, a, b, 0, .03, lite)
            for z in (zg, zt): pbox(mb, P, -.12, L + .12, z - .16, z + .16, 0, .16, lite); pbox(mb, P, -.18, L + .18, z + .16, z + .24, 0, .22, lite)
            for t in (c - 4.2, c + 4.2): pbox(mb, P, t - .02, t + .02, zg + .3, zt - .2, 0, .008, dark)
            for f in range(2, 5): pbox(mb, P, .1, L - .1, f * fh - .17, f * fh - .13, 0, .008, dark)
        pbox(mb, P, 0, L, -.1, .75, 0, .10, stone, skip='B')
        pbox(mb, P, -1.7, L + 1.7, zc, zc + .38, 0, 1.7, lite)          # eaves slab over the piers
        m = 15 if i % 2 == 0 else 5; pbox(mb, P, -1.0, L + 1.0, zc + .38, zp, .72, 1.0, mid)
        for k in range(m + 1): t = -1. + (L + 2.) * k / m; pbox(mb, P, max(-1.02, t - .2), min(L + 1.02, t + .2), zc + .38, zp + .02, .70, 1.05, lite)
        pbox(mb, P, -1.05, L + 1.05, zp, zp + .10, .66, 1.08, lite)
    zr = zc + .38; mb.prism(rc(x0 - .75, x1 + .75, y0 - .75, y1 + .75), zr - .06, zr + .02, M['rf_d'], M['rf_d'])
    # roof plant: two rows of fans with stacks and capped cones, filters and flat ducts (satellite image, film)
    grn, brn, wh, gv = mat_plain('E2_LabGreen', (.02, .20, .10), .5), mat_plain('E2_LabBrown', (.10, .045, .035), .6), M['ac_w'], M['galv']; R = np.random.default_rng(202628)
    for y, s, xs in ((y0 + 3.0, 1, (614.8, 618.4, 621.8, 623.6, 629.6, 636.4, 639.2, 641.2, 645.2, 648., 654.6, 656.6, 659.8, 666.)), (y1 - 4.2, -1, (622.6, 624.4, 631., 637.6, 640.2, 641.8, 649., 654.6, 656.2, 658.2, 659.8))):
        for x in xs:
            h = R.uniform(1.5, 2.3); mb.box(x - .5, x + .5, y - .45, y + .45, zr, zr + .25, gv); mb.tube((x - .32, y, zr + .85), (x + .32, y, zr + .85), .58, wh, 14); mb.cyl(x, y, .30, .30, zr + .9, zr + h, wh, 12); mb.cyl(x, y, .58, .06, zr + h + .12, zr + h + .42, wh, 14); mb.cyl(x, y, .03, .03, zr + h, zr + h + .2, gv, 6)
            if R.random() < .6:
                q = zr + .75; y2 = y + s * .5; mb.tube((x, y2, q), (x, y2 + s * .7, q), .34, wh, 12)
                for m, a, b in ((brn, .7, 1.4), (grn, 1.4, 1.75), (brn, 1.75, 2.5)): mb.tube((x, y2 + s * a, q), (x, y2 + s * b, q), .42, m, 12)
    for a, b, y in ((616.8, 623.2, -503.2), (628., 630.4, -502.8), (636., 641.6, -504.2), (636.4, 642.6, -500.8), (653.6, 660.4, -502.8)): mb.box(a, b, y - .9, y + .9, zr + .65, zr + 1.25, gv); [mb.box(x, x + .1, y - .8, y + .8, zr, zr + .65, gv) for x in np.arange(a + .3, b, 2.)]
    # stair house, with its small window and condenser
    q = rc(661.6, 669.2, -499.4, -492.4)
    for i in range(4): P, L = line(q[i], q[(i + 1) % 4]); facade(mb, P, 0, L, zr, zr + 4.2, dark, [dict(t=L * .62, z=zr + 2.6, w=1.1, h=.9, glass=M['gl_b'], frame=M['fr_w'], mull=(2, 1), deep=.12)] if i in (0, 3) else [], M['fr_w']); pbox(mb, P, -.2, L + .2, zr + 4.2, zr + 4.45, -.1, .2, lite)
    mb.prism(q, zr + 4.2, zr + 4.35, M['rf_d'], M['rf_d']); mb.box(661.2, 661.6, -496.4, -495.5, zr + 1.7, zr + 2.4, wh)
    # south door: level glass canopy hung on white rods
    P, L = line(LAB[0], LAB[1]); a, b, d0, d1, z = 24.0, 34.6, 1.45, 8.0, 3.5; fr = M['fr_w']
    mb.face([P(a, z, d0), P(a, z, d1), P(b, z, d1), P(b, z, d0)], M['gl_c']); mb.face([P(b, z - .03, d0), P(b, z - .03, d1), P(a, z - .03, d1), P(a, z - .03, d0)], M['gl_c'])
    for t in np.linspace(a, b, 7): pbox(mb, P, t - .04, t + .04, z - .19, z - .04, d0, d1, fr)
    for d in np.linspace(d0, d1, 5): pbox(mb, P, a, b, z - .12, z - .04, d - .035, d + .035, fr)
    for k in (8, 9): t = .25 + (L - .5) / n * k + (-.0 if k == 8 else 0); [mb.tube(P(t, 9.2, 1.42), P(t + s, z, d), .06, fr, 8) for s, d in ((-1.2 if k == 8 else 1.2, 4.4), (-3.4 if k == 8 else 3.4, 7.7))]
    for k in range(2): pbox(mb, P, 25.5 - .3 * k, 33.1 + .3 * k, 0, .30 - .15 * k, 0, 4.2 + .34 * k, E.granite, skip='B')
    # west door: porch with two rusticated stone piers and a balcony front
    P, L = line(PORCH[3], PORCH[0]); pbox(mb, P, 0, L, 3.0, 3.4, -4.8, 0, lite); pbox(mb, P, .9, L - .9, 3.4, 4.3, -.25, 0, mid); pbox(mb, P, .9, L - .9, 4.3, 4.42, -.3, .05, lite); [pbox(mb, P, t, t + .2, 3.4, 4.3, -4.8, -.5, mid) for t in (.4, L - .6)]
    for t in (0, L - .95):
        for k in range(9): pbox(mb, P, t + .03 * (k % 2), t + .95 - .03 * (k % 2), .5 * k, .5 * k + .47, -.95 + .03 * (k % 2), -.03 * (k % 2), stone)
        pbox(mb, P, t + .06, t + .89, 0, 4.5, -.89, -.06, dark)
    P, L = line((x0, PORCH[2][1]), (x0, PORCH[0][1])); pbox(mb, P, L / 2 - 1.4, L / 2 + 1.4, .1, 2.8, .11, .16, M['gl_c']); [pbox(mb, P, L / 2 + s - .05, L / 2 + s + .05, .1, 2.8, .16, .22, fr) for s in (-1.4, 0, 1.4)]; pbox(mb, P, 0, L, -.03, .1, 0, 4.8, E.granite, skip='B')
    mb.build(coll)
    y = LAB[0][1]                # the first version drew its roof plant from R2; same draws, so that what follows stays as it was
    for _ in range(2):
        x = LAB[0][0] + 3.
        while x < LAB[2][0] - 5.:
            w = R2.uniform(.9, 1.5); R2.uniform(1.2, 2.0)
            if R2.random() < .7: R2.uniform(3., 5.); R2.uniform(2.6, 3.4)
            x += w + R2.uniform(.8, 3.4)

def _shop(E, M, coll):
    """low supermarket shed; the front (film 09:49) has white tile, a red-letter board and steps"""
    X = mats(); mb = MB('E2_Shop'); (x0, y0), (x1, y1) = SHOP[0], SHOP[2]; z = 3.9; ym = (y0 + y1) / 2
    for i in range(4):
        P, L = line(SHOP[i], SHOP[(i + 1) % 4])
        ops = [dict(t=t, z=1.75, w=2.4, h=1.7, glass=M['gl_c'], frame=M['fr_w'], mull=(3, 1), deep=.12) for t in ((4.2, 8.4, 18.6, 22.8) if i == 0 else (4., 9., 14., 19., 24.) if i == 2 else (L / 2,))]
        if i == 0: ops.append(dict(t=13.5, z=1.65, w=3.6, h=2.7, glass=M['gl_c'], frame=M['fr_w'], mull=(4, 1), zs=[0, .78, 1], deep=.25))
        facade(mb, P, 0, L, 0, z, X['white'], ops, M['fr_w']); pbox(mb, P, 0, L, -.1, .35, 0, .05, M['plinth_d'], skip='B')
        if i == 0: pbox(mb, P, 9.6, 17.4, 3.15, 4.25, .0, .35, X['line']); [pbox(mb, P, 11., 16., 0, .28 - .14 * k, 0, 1.3 + .32 * k, E.granite, skip='B') for k in range(2)]
        if i % 2: mb.face([P(0, z, 0), P(L, z, 0), P(L / 2, z + 2.0, 0)], X['white'])
    for ya, yb, s in ((y0 - .5, ym, 1), (y1 + .5, ym, -1)):
        q = [(x0 - .5, ya, z - .10), (x1 + .5, ya, z - .10), (x1 + .5, yb, z + 2.06), (x0 - .5, yb, z + 2.06)]; mb.face(q[::s], X['roofg']); mb.face([(a, b, c - .05) for a, b, c in q][::-s], X['line'])
    mb.build(coll); import campus_e as ce
    ce._text(E, '石大年华超市', .72, M['exp_red'], coll, ((x0 + x1) / 2, y0 - .37, 3.42), (math.pi / 2, 0, 0), ext=.03, space=1.2)

def buildings(c, E):
    import campus_e as ce
    M = ce.mats(c); X = mats(); coll = c.coll; st = kit2.RG.bit_generator.state; rs = random.getstate(); n = 0
    for o in list(coll.objects):
        if o.name.startswith(OLD): bpy.data.objects.remove(o); n += 1
    _canteen(E, M, coll)
    def vents(mb, zr):
        for y in np.arange(-398., -294., 8.): mb.box(404.4, 405.6, y - .6, y + .6, zr, zr + 1., X['line'])
        mb.box(397., 402., -350., -342., zr, zr + 2.8, X['coral'], X['line']); mb.box(406., 413., -302., -294., zr, zr + 2.8, X['coral'], X['line'])
    _slab('E2_DormL', DORM_L, 21.6, 6, X['coral'], M, coll, pitch=3.9, w=1.45, wh=1.75, mu=(2, 2), pair=.86, bands='line', par=.9, extra=vents, acs=.30)
    _slab('E2_DormLN', DORM_LN, 20.2, 6, X['coral'], M, coll, pitch=3.9, w=1.45, wh=1.7, mu=(2, 2), pair=.86, bands='line', par=.9, blind=(1,), acs=.3)
    _huicai7(E, M, coll); _shop(E, M, coll)
    for nm, q, h, nf in YARD: _slab(nm, q, h, nf, X['light'], M, coll, pitch=3.6, w=2.2, wh=1.8, mu=(3, 1), par=.7, bands='line')
    _halls(E, M, coll)
    _slab('E2_Annex', ANNEX, 7.6, 2, mat_plain('E2_AnnexRed', (.235, .046, .034), .7, var=.14, bump=.04), M, coll, pitch=4.2, w=3.0, wh=1.9, mu=(4, 1), par=.7,      # deep red wall, pale coping, no bands: p02_10
          glass='gl_c', extra=lambda mb, zr: [mb.box(x - 1.2, x + 1.2, y - 1., y + 1., zr, zr + .8, X['line']) for x, y in ((503., -482.), (511., -482.), (503., -494.))])
    _slab('E2_AnnexS', ANNEX_S, 4.6, 1, X['light'], M, coll, pitch=3.8, w=2.6, wh=2., mu=(3, 1), par=.5, bands='line', glass='gl_c')
    _lab(E, M, coll)
    old = ce.EXPRESS_SHED; ce.EXPRESS_SHED = EXPRESS; ce._build_express_center(E, M, coll); ce.EXPRESS_SHED = old
    mb = MB('E2_BlueShed'); (x0, y0), (x1, y1) = SHED[0], SHED[2]; z = 7.2; ym = (y0 + y1) / 2      # big blue-grey shed north of the courts (outside the campus)
    for i in range(4):
        P, L = line(SHED[i], SHED[(i + 1) % 4]); k = int(L / 6.); facade(mb, P, 0, L, 0, z, X['light'], [dict(t=L * (j + .5) / k, z=5.2, w=3.6, h=1.3, glass=M['gl_b'], frame=M['fr_w'], mull=(3, 1), deep=.1) for j in range(k)], M['fr_w']); pbox(mb, P, 0, L, 0, 1.1, 0, .05, X['blue'], skip='B')
        if i % 2: mb.face([P(0, z, 0), P(L, z, 0), P(L / 2, z + 2.6, 0)], X['light'])
    for ya, yb, s in ((y0 - .6, ym, 1), (y1 + .6, ym, -1)): q = [(x0 - .6, ya, z - .06), (x1 + .6, ya, z - .06), (x1 + .6, yb, z + 2.68), (x0 - .6, yb, z + 2.68)]; mb.face(q[::s], X['metal']); [mb.box(x - .05, x + .05, min(ya, yb), max(ya, yb), 0, .01, X['metal'], X=lambda a, b, d, ya=ya: (a, b, z - .02 + (b - ya) / (ym - ya) * 2.74 + d * 8)) for x in np.arange(x0, x1, 2.)]
    mb.build(coll)
    kit2.RG.bit_generator.state = st; random.setstate(rs); print('campus_e2: %d first-version buildings replaced' % n)

# ================================================================ roads, courts, pond, plaza
def _courts(E, M, cS):
    X = mats(); f = MB('E2_Courts'); x0, x1, y0, y1 = COURTS; red, gre, wh, net = M['ct_red'], M['ct_grn'], M['paint_w'], X['ncol']
    def fl(q, z, mt): a = sum(p[0] * s[1] - s[0] * p[1] for p, s in zip(q, q[1:] + q[:1])); f.face([(*p, z) for p in (q if a > 0 else q[::-1])], mt)
    def st(Q, z, close=False):
        Q = [np.array(p, float) for p in Q]; Q = Q + Q[:1] if close else Q
        for a, b in zip(Q, Q[1:]): d = (b - a) / (np.linalg.norm(b - a) + 1e-9); k = np.array([-d[1], d[0]]) * .03; fl([tuple(v) for v in (a - k, b - k, b + k, a + k)], z, wh)
    fl(rc(x0, x1, y0, y1), .012, red); H, W = 14., 7.5
    for cx, cy in BASKET:
        Y = lambda u, v: (cx + u, cy + v); fl(rc(cx - W, cx + W, cy - H, cy + H), .018, gre); st([Y(-W, -H), Y(W, -H), Y(W, H), Y(-W, H)], .026, True); st([Y(-W, 0), Y(W, 0)], .026); fl([Y(1.8 * math.cos(t), 1.8 * math.sin(t)) for t in np.linspace(0, 6.2832, 32, endpoint=False)], .024, red); st([Y(1.8 * math.cos(t), 1.8 * math.sin(t)) for t in np.linspace(0, 6.2832, 32)], .028)
        for s in (-1, 1):
            k = [Y(-2.45, s * H), Y(2.45, s * H), Y(2.45, s * (H - 5.8)), Y(-2.45, s * (H - 5.8))]; fl(k, .023, red); st(k, .029, True); st([Y(1.8 * math.cos(t), s * (H - 5.8 - 1.8 * math.sin(t))) for t in np.linspace(0, math.pi, 16)], .029); st([Y(6.6 * math.sin(t), s * (H - 1.6 - 6.6 * math.cos(t))) for t in np.linspace(-1.33, 1.33, 26)], .027); [st([Y(u * 6.41, s * H), Y(u * 6.41, s * (H - 3.17))], .027) for u in (-1, 1)]
            b, e, c = Y(0, s * (H + .75)), Y(0, s * (H - 1.15)), Y(0, s * (H - 1.55)); f.tube((*b, 0), (*b, 3.), .085, net, 8); f.tube((*b, 3.), (*e, 3.35), .06, net, 6); f.tube((*b, 2.2), (*Y(0, s * (H - .55)), 3.2), .04, net, 5)
            f.box(-.9, .9, -.02, .02, 2.9, 3.95, M['fr_w'], X=lambda a, d, z, s=s: (*Y(a, s * (H - 1.18) + d), z), bottom=True); R = [(c[0] + .23 * math.cos(t), c[1] + .23 * math.sin(t), 3.05) for t in np.linspace(0, 6.2832, 13)]; [f.tube(a, d, .012, M['hoop_org'], 4) for a, d in zip(R, R[1:])]
    def netc(cx, cy, w, l, h, inner):      # court with a net across the middle; long side north-south
        fl(rc(cx - w / 2 - .5, cx + w / 2 + .5, cy - l / 2 - .5, cy + l / 2 + .5), .018, gre); st([(cx - w / 2, cy - l / 2), (cx + w / 2, cy - l / 2), (cx + w / 2, cy + l / 2), (cx - w / 2, cy + l / 2)], .026, True)
        for u, v in inner: st([(cx + a * w, cy + b * l) for a, b in (u, v)], .027)
        for s in (-1, 1): f.tube((cx + s * (w / 2 + .1), cy, 0), (cx + s * (w / 2 + .1), cy, h), .04, net, 6)
        for z in np.arange(max(.05, h - .8), h, .16): f.tube((cx - w / 2 - .1, cy, z), (cx + w / 2 + .1, cy, z), .006, M['fence_dk'], 3)
        for x in np.arange(cx - w / 2, cx + w / 2, .3): f.tube((x, cy, max(.05, h - .8)), (x, cy, h), .005, M['fence_dk'], 3)
        f.box(cx - w / 2 - .1, cx + w / 2 + .1, cy - .012, cy + .012, h - .05, h + .02, wh, bottom=True)
    for c in BADMIN: netc(*c, 6.1, 13.4, 1.55, [((-.5, -.15), (.5, -.15)), ((-.5, .15), (.5, .15)), ((0, .15), (0, .5)), ((0, -.5), (0, -.15)), ((-.5, .44), (.5, .44)), ((-.5, -.44), (.5, -.44)), ((-.42, -.5), (-.42, .5)), ((.42, -.5), (.42, .5))])
    for c in VOLLEY: netc(*c, 9., 18., 2.4, [((-.5, 0), (.5, 0)), ((-.5, .167), (.5, .167)), ((-.5, -.167), (.5, -.167))])
    for c in TENNIS: netc(*c, 10.97, 23.8, 1.05, [((-.375, -.5), (-.375, .5)), ((.375, -.5), (.375, .5)), ((-.375, .269), (.375, .269)), ((-.375, -.269), (.375, -.269)), ((0, -.269), (0, .269))])
    # changing hut and tree yard in the south part
    q = rc(740.5, 751.5, -603.5, -594.5); P0 = [line(q[i], q[(i + 1) % 4]) for i in range(4)]; [facade(f, P, 0, L, 0, 3.2, X['light'], [dict(t=L / 2, z=1.7, w=2., h=1.4, glass=M['gl_c'], frame=M['fr_w'], mull=(2, 1), deep=.1)], M['fr_w']) for P, L in P0]; f.prism(inset(q, -.25), 3.2, 3.4, X['line'], M['rf_d'])
    def wire(a, b, h=4., gap=None):
        a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b - a); m = max(1, round(l / 3.)); d = (b - a) / l; seg = [(0, l)] if gap is None else [(0, gap), (gap + 3., l)]
        for u, v in seg:
            for t in np.linspace(u, v, max(2, round((v - u) / 3.) + 1)): f.tube((*(a + d * t), 0), (*(a + d * t), h), .035, net, 5)
            for z in np.arange(.1, h + .05, .39): f.tube((*(a + d * u), z), (*(a + d * v), z), .009, net, 3)
            for t in np.arange(u, v, .39): f.tube((*(a + d * t), .1), (*(a + d * t), h), .005, net, 3)
    wire((x0, y0), (x1, y0)); wire((x1, y0), (x1, y1)); wire((x1, y1), (x0, y1), gap=30.); wire((x0, y1), (x0, y0), gap=60.); wire((x0, -583.5), (x1, -583.5), gap=30.); wire((765.8, -583.5), (765.8, y1), gap=30.); wire((711., -583.5), (711., y0)); wire((728.5, -583.5), (728.5, y0), gap=20.)
    for x in (709.2, 746.2, 765.4):
        for y in (y1 + .1, -550., -583.6): f.tube((x, y, 0), (x, y, 9.), .09, M['galv'], 8); [f.box(x + s * .5 - .3, x + s * .5 + .3, y - .12, y + .12, 8.8, 9.2, M['galv'], bottom=True) for s in (-1, 1)]
    f.build(cS)

def _pond(E, M, cS):
    X = mats(); mb = MB('E2_Pond'); water = bpy.data.materials['Water']; n = len(POND); o = inset(POND, -.5); mb.face([(*p, .035) for p in POND], water)
    for i in range(n): j = (i + 1) % n; mb.face([(*POND[i], .13), (*o[i], .13), (*o[j], .13), (*POND[j], .13)][::1], M['pond_cop']); mb.face([(*o[i], -.05), (*o[j], -.05), (*o[j], .13), (*o[i], .13)], M['pond_cop']); mb.face([(*POND[j], .0), (*POND[i], .0), (*POND[i], .13), (*POND[j], .13)], M['pond_cop'])
    for y in np.arange(-566., -479., 1.5):      # white stepping slabs and the lattice path on the west shore
        [mb.box(x - .62, x + .62, y - .6, y + .6, -.02, .07, X['white']) for x in (549.6, 551.1)]; mb.box(554.2, 556.0, y - .70, y + .70, -.02, .06, X['slab'])
    for y in (-506., -535.5):                   # two pinkish footbridges
        a, b = 553.2, 586.; mb.box(a, b, y - 1.05, y + 1.05, .30, .46, X['bridge'], bottom=True)
        for x in np.linspace(a + 3, b - 3, 7): [mb.box(x - .13, x + .13, y + s * .85 - .13, y + s * .85 + .13, -.2, .30, M['cop']) for s in (-1, 1)]
        for s in (-1, 1):
            for x in np.arange(a + .2, b, 1.6): mb.box(x - .05, x + .05, y + s - .05, y + s + .05, .46, 1.45, X['bridge'])
            for z in (.95, 1.42): mb.box(a, b, y + s - .035, y + s + .035, z, z + .07, X['bridge'], bottom=True)
        for x, u in ((a, -1), (b, 1)): mb.box(min(x, x + u * .7), max(x, x + u * .7), y - 1.05, y + 1.05, 0, .26, X['bridge'])
    for cx, cy, rx, ry in ((569., -494., 2.6, 2.), (572., -520., 3., 2.4), (574., -550., 3.4, 2.6), (563.5, -557., 2.2, 2.8)):
        mb.prism([(cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in np.linspace(0, 6.2832, 16, endpoint=False)], -.1, .16, E.soil)
        for _ in range(170):
            a, r = R2.uniform(0, 6.28), math.sqrt(R2.random()) * .95; x, y, z = cx + rx * r * math.cos(a), cy + ry * r * math.sin(a), R2.uniform(.8, 1.7); d = R2.normal(0, .14, 2); w = .022
            mb.face([(x - w, y, .1), (x + w, y, .1), (x + d[0], y + d[1], z)], M['wisteria']); mb.face([(x, y - w, .1), (x, y + w, .1), (x + d[0], y + d[1], z)], M['wisteria'])
    mb.build(cS)

def _ground(E, M, cS, cV, P):
    X = mats(); mb = MB('E2_Roads')
    for i, q in enumerate(ROADS):
        mb.face([(*p, .004 + .0012 * i) for p in q], E.asphalt); (a, b), (c, d) = q[0], q[2]
    def curb(x0, x1, y0, y1): mb.box(x0, x1, y0, y1, -.05, .11, M['pond_cop'])
    for x0, x1, y in ((602.2, 678., -430.3), (602.2, 678., -573.9), (602.2, 678., -582.3), (505., 678., -641.2)): curb(x0, x1, y - .07, y + .07)
    for x, y0, y1 in ((601.8, -573.9, -430.3), (678.2, -573.9, -430.3), (678.2, -641.2, -582.3), (686., -640., -513.4), (686., -504., -290.), (594.7, -573., -431.)): curb(x - .07, x + .07, y0, y1)
    for y in np.arange(-638., -292., 6.): mb.face([(p[0], p[1], .020) for p in rc(682., 682.12, y, y + 3.)], M['paint_w'])
    # plaza of the south gate: pale winding strip across the grey squares, rows of stone blocks under the ginkgos
    Q = np.array(RIVER); t = np.linspace(0, len(Q) - 1, 90); k = np.arange(len(Q)); xs, ys = [np.convolve(np.pad(np.interp(t, k, Q[:, i]), 6, 'edge'), np.ones(13) / 13, 'valid') for i in (0, 1)]; S = np.stack([xs, ys], 1); T = np.gradient(S, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); w = 1.15
    for i in range(len(S) - 1): q = [S[i] - N[i] * w, S[i] + N[i] * w, S[i + 1] + N[i + 1] * w, S[i + 1] - N[i + 1] * w]; a = sum(p[0] * r[1] - r[0] * p[1] for p, r in zip(q, q[1:] + q[:1])); mb.face([(*p, .022) for p in (q if a > 0 else q[::-1])], X['river'], [tuple(p) for p in (q if a > 0 else q[::-1])])
    for i in (8, 20, 33, 45, 58, 70, 82): p = S[i] + N[i] * (1.9 if i % 2 else -1.9); r = R2.uniform(.28, .5); mb.box(p[0] - r, p[0] + r, p[1] - r * .8, p[1] + r * .8, 0, r * 1.1, X['block'])
    for x in (460., 497.):
        for y in np.arange(-631.5, -587.5, 5.4): [mb.box(x + s - .27, x + s + .27, y - .27, y + .27, 0, .45, X['block']) for s in (-.8, .8)]
    # hard yards: canteen forecourt, office yard, yard of Huicai 7
    for q, z in ((rc(431., 479.5, -418., -398.7), .010), (rc(288., 364., -408., -375.), .0085), (rc(300., 364., -355., -330.), .0085), (rc(407.8, 442.5, -634., -609.6), .0095)): mb.face([(*p, z) for p in q], X['slab'], [tuple(p) for p in q])
    mb.build(cS)
    # booth at the north-west entrance (label on the official map)
    b = MB('E2_Booth'); q = rc(286.6, 289.4, -417.2, -414.6)
    for i in range(4): F, L = line(q[i], q[(i + 1) % 4]); facade(b, F, 0, L, 0, 2.6, X['white'], [dict(t=L / 2, z=1.65, w=L - .9, h=1.2, glass=M['gl_c'], frame=M['fr_d'], mull=(2, 1), deep=.06)], M['fr_d'])
    b.prism(inset(q, -.35), 2.6, 2.85, M['exp_blue'], M['exp_blue'], bottom=True); b.tube((289.8, -418.5, 1.), (289.8, -423.6, 1.), .05, M['gd_w'], 8); b.tube((289.8, -424.4, 1.), (289.8, -429.5, 1.), .05, M['gd_w'], 8); [b.box(289.6, 290., y - .2, y + .2, 0, 1.15, M['gd_o']) for y in (-418.3, -429.7)]; b.build(cS)
    lm = bpy.data.meshes.get('LampStreet')
    if lm: [inst(lm, cS, x, y, 0, 1, rz=a, sc=(1, 1, 1)) for x, y, a in [(677.3, y, 0.) for y in (-460., -500., -545., -600.)] + [(602.8, y, math.pi) for y in (-460., -540.)] + [(686.9, y, math.pi) for y in (-330., -370., -480.)]]
    tr = []; lamps_ = [o for o in cS.objects if o.type == 'MESH' and o.data.name == 'LampStreet']
    def tree(k, x, y, s, d=4.):
        if any(math.dist((x, y), q[:2]) < d for q in tr) or any(o.type == 'MESH' and o.data.name == 'LampStreet' and math.dist((x, y), o.location[:2]) < 1.8 for o in lamps_) or any(inside((x, y), inset(f, -2.4)) for f in FOOT + ROADS + [POND]): return
        tr.append((x, y)); L = P[k]; o = inst(L[int(R2.integers(len(L)))], cV, x, y, -.02, 1, rz=R2.uniform(0, 6.283), sc=(s, s, s * R2.uniform(.94, 1.06)))
    for y in np.arange(-638., -584., 6.4): tree('GK', 675.4, y, .9)
    for y in np.arange(-568., -434., 6.8): tree('GK', 675.2 + R2.normal(0, .2), y, .85); tree('GK', 604.6 + R2.normal(0, .2), y, .82)
    for x in np.arange(609., 672., 6.6): tree('GK', x, -433.4, .88); tree('BR', x, -437.9 + R2.normal(0, .5), .72)
    for x in np.arange(504., 676., 6.8): tree('GK', x, -638.2, .85)
    for y in np.arange(-500., -292., 7.6): tree('BR', 673.2, y, .62) if y > -300 else None
    for x in np.arange(692., 790., 7.6): tree('BR', x, -501.8 - 0., .55)
    for _ in range(150): x, y = R2.uniform(608, 672), R2.uniform(-486, -442); tree(('BR', 'CO', 'PL', 'GG')[int(R2.integers(4))], x, y, R2.uniform(.55, .85), 6.2)
    for x, y in ((744., -589.), (751.5, -589.), (737., -606.), (754.8, -607.), (755., -598.)): tree('BR', x, y, .75)
    for x, y in ((587., -492.), (588., -517.), (588.5, -548.), (586., -566.), (556.6, -514.), (556.4, -551.), (571., -477.)): tree('NK' if False else 'BR', x, y, .75)
    for x in np.arange(431., 480., 6.6): tree('GK', x, -433., .9, 2.)
    for x, y in ((383., -606.), (383.5, -598.), (419.5, -631.5), (386., -632.)): tree('CO', x, y, .95)
    # round the Teaching & Experiment Centre: paths and the conifers at the foot of the south front (campus film 01:49)
    g = MB('E2_LabPaths')
    for q in (rc(601.6, 678.5, -519.8, -517.), rc(636.4, 649.2, -517., -509.5), rc(601.6, 609., -501.4, -499.2)): g.face([(*p, .009) for p in q], X['slab'], [tuple(p) for p in q])
    g.build(cS)
    for o in list(cV.objects):
        if math.dist(o.location[:2], (604.6, -500.3)) < 2.6 and o.data.name[:1] == 'C': bpy.data.objects.remove(o)
    for k, (x, y, w, z) in enumerate(((616.6, -513.6, .42, .62), (620.4, -513.9, .44, .70), (624.6, -513.7, .40, .58), (653.2, -513.6, .40, .60), (656.6, -514., .44, .68), (660.4, -513.8, .42, .60))): inst(P['CO'][k % len(P['CO'])], cV, x, y, -.02, 1, rz=1.7 * k, sc=(w, w, z))
    inst(P['BR'][0], cV, 630.6, -514.9, -.02, 1, rz=.8, sc=(.50, .50, .62))
    he = getattr(E, 'HE', None)
    if he is not None:
        for x0, x1, y in ((608., 674., -543.),): [inst(he, cV, x, y, 0, 1, rz=0., sc=(1.2, .8, .6)) for x in np.arange(x0, x1, 1.2)]
    bu = bpy.data.meshes.get('E_ForsythiaBush')      # the yellow bushes of p11_03 stand across the road from the canteen
    if bu: [inst(bu, cV, x, -435.8 + R2.normal(0, .3), 0, 1, rz=R2.uniform(0, 6.28), sc=(s, s, s)) for x in np.arange(438., 474., 1.9) for s in (R2.uniform(.8, 1.05),)]
    m = MB('E2_StoneBalls')
    for x in np.arange(445., 466., 2.6): m.box(x - .24, x + .24, -407.24, -406.76, 0, .10, X['block']); m.ball(x, -407., .36, .30, X['block'], 14)
    m.build(cS)

def site(E, camp, cS, cV, protos, cars):
    import campus_e as ce
    M = ce.mats(camp); st = kit2.RG.bit_generator.state; rs = random.getstate(); had = set(o.name for o in cS.objects) | set(o.name for o in cV.objects)
    for nm in ('E_HealthTrack',):      # no such loop path in the satellite image; it would cut through the new roads
        if nm in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nm])
    _ground(E, M, cS, cV, protos); _courts(E, M, cS); _pond(E, M, cS)
    for col in (cS, cV):
        for o in col.objects:
            if o.name not in had: o['e2'] = 1
    kit2.RG.bit_generator.state = st; random.setstate(rs)

def clear_east(cols):
    """after all transforms: earlier vegetation, filler blocks and the old pond where the new buildings, roads and courts are"""
    bx = [inset(f, -1.6) for f in FOOT] + [inset(r, -.6) for r in ROADS] + [inset(POND, -1.), rc(COURTS[0] - 4, COURTS[1] + 5, COURTS[2] - 4, -500.), rc(548.4, 556.8, -567., -479.), rc(608., 674., -540., -511.), rc(433., 478., -418., -399.), rc(289., 363., -408., -376.), rc(552., 588., -508., -504.), rc(552., 588., -537.5, -533.5)]; n = 0
    for col in cols:
        for o in list(col.objects):
            if o.type != 'MESH' or o.data.users < 2 or o.get('e2') or o.name.startswith(('E_', 'E2_')): continue
            p = o.matrix_world.translation
            if not (280 < p.x < 830 and -660 < p.y < -280): continue
            fil = o.name.startswith('Filler')
            if any(inside((p.x, p.y), q) for q in bx) or (fil and 676 < p.x < 822 and -662 < p.y < -450) or (o.name.startswith('CityRow') and 676 < p.x < 812 and -650 < p.y < -452): bpy.data.objects.remove(o); n += 1
    g = bpy.data.objects.get('Ground'); w = [i for i, m in enumerate(g.data.materials) if m and m.name.split('.')[0] == 'Water'] if g else []
    if w:
        import bmesh
        b = bmesh.new(); b.from_mesh(g.data); f = [q for q in b.faces if q.material_index in w]; bmesh.ops.delete(b, geom=f, context='FACES'); b.to_mesh(g.data); b.free(); n += len(f)
    print('campus_e2: %d earlier objects cleared' % n)

def cameras(E):
    look = E.look; C = bpy.data.objects
    for nm, a, b, l, r, ev in (
        ('Campus_EastCanteen3', (453.2, -424.9, 1.6), (460.7, -398.6, 4.9), 41, (1500, 1000), .2),      # near the viewpoint of p11_03
        ('Campus_Teach5Rear', (556., -432., 47.), (474., -520., 20.), 30, (1500, 1000), .25),      # drone film 00:24.7
        ('Campus_Teach5West', (366., -532., 47.), (450., -533., 22.), 32, (1500, 1000), .25),      # 00:26.0
        ('Campus_EastAir', (700., -712., 165.), (520., -455., 0.), 30, (1600, 1000), .05),
        ('Campus_EastHuicai7', (443.5, -634.5, 1.7), (424.5, -606., 6.6), 26, (1500, 1000), .2),
        ('Campus_EastHuicai7E', (455.5, -627., 1.7), (442., -605., 6.8), 24, (1500, 1000), .25),      # drone film 00:38, beside the ginkgo walk
        ('Campus_EastHalls', (352., -588., 38.), (400., -528., 3.), 30, (1500, 1000), .1),
        ('Campus_EastHallsSE', (478., -606., 44.), (403., -531., 5.), 34, (1500, 1000), .15),      # campus film 01:20
        ('Campus_EastHallsNE', (473., -452., 44.), (401., -514., 6.), 32, (1500, 1000), .25),      # drone film 00:24.7
        ('Campus_EastLab', (640., -567., 1.7), (643., -505., 12.), 26, (1500, 1000), .15),
        ('Campus_EastLabAir', (585., -545., 34.), (640., -500., 12.), 34, (1500, 1000), .1),      # campus film 01:49
        ('Campus_EastPlayground', (676., -662., 34.), (744., -560., 0.), 28, (1600, 1000), .1),
        ('Campus_EastPond', (590., -580., 16.), (566., -520., 0.), 28, (1500, 1000), .1),
        ('Campus_EastDorms', (352., -436., 40.), (402., -350., 6.), 28, (1500, 1000), .1)):
        if nm in C: bpy.data.objects.remove(C[nm])
        look(nm, a, b, l, r); C[nm]['ev'] = ev
