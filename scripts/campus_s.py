# Site of the north campus: ground, roads, pool axis, north lawn, sports ground, furniture, cars, planting, cameras. TRUE metres.
# Positions read off the satellite mosaic (ground features) and checked against the official campus map.
import bpy, math, random
import numpy as np
from kit2 import *
from campus_b import rc, eg, rr, inset, inside, LEAN
import campus_w, campus_rd, campus_gd, campus_sp
RS = np.random.default_rng(808); KC = (0., -192.4); KC0 = (0., -199.3); K = 1 / 1.1826      # K: legacy model units -> true metres

def fillet(pts, r=9., n=7):
    """round the corners of a polyline"""
    P = [np.array(p, float) for p in pts]; out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = (a - b), (c - b); lu, lv = np.linalg.norm(u), np.linalg.norm(v); d = min(r, lu * .48, lv * .48); p, q = b + u / lu * d, b + v / lv * d
        out += [(1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q for t in np.linspace(0, 1, n)]
    return np.array(out + [P[-1]])
def resample(P, step):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; keep = np.r_[True, np.diff(s) > 1e-6]; s, P = s[keep], P[keep]; m = max(2, int(math.ceil(s[-1] / step)) + 1); t = np.linspace(0, s[-1], m); return np.c_[np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])], t
def normals(P): d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; return np.c_[d[:, 1], -d[:, 0]], d      # right-hand normal, tangent
def dist(p, P): a, b = P[:-1], P[1:]; ab = b - a; t = np.clip(((p - a) * ab).sum(1) / ((ab ** 2).sum(1) + 1e-9), 0, 1); return np.linalg.norm(a + ab * t[:, None] - p, axis=1).min()
def oval(cx, cy, a, r, n=40): t = np.linspace(0, math.pi, n); return [(cx + r * math.cos(u), cy + a + r * math.sin(u)) for u in t] + [(cx - r * math.cos(u), cy - a - r * math.sin(u)) for u in t]

ROADS = [      # name, centre line, width, surface, kerb
    ('ringW', [(-13, -65), (-24, -64.5), (-38, -53), (-58, -33), (-66, -16), (-66, 0), (-58, 22), (-53, 46), (-42, 64), (-27, 76)], 6.2, 'a', 1), ('ringE', [(13, -65), (24, -64.5), (38, -53), (58, -33), (67, -16), (67, 0), (56, 22), (45, 40), (38, 58), (27, 76)], 6.2, 'a', 1),
    ('west', [(-42.4, -283), (-42.4, -102), (-47, -84), (-58, -58), (-62, -26)], 5.6, 'a', 1), ('east', [(38.2, -283), (38.2, -113), (42, -97), (60, -77), (80, -57), (104, -44), (128, -35), (160, -33), (234, -33)], 5.8, 'a', 1), ('eastlink', [(58, -34), (66, -50), (77, -61)], 5.0, 'a', 1),
    ('gymroad', [(-112.6, -283), (-112.6, -140), (-124.5, -120), (-126, -98), (-117, -80), (-98, -69), (-80, -54), (-70, -36), (-66, -14)], 5.0, 'a', 1), ('fitness', [(-110, -196.8), (-45, -196.8)], 8.4, 'a', 1), ('canteen', [(38, -152), (104, -152), (152, -146), (234, -146)], 6.2, 'a', 1), ('student', [(38, -196.2), (112, -196.2), (140, -207), (160, -224), (172, -231)], 5.0, 'a', 1), ('dormE', [(112.4, -283), (112.4, -197)], 5.0, 'a', 1),
    ('staff', [(66, 4), (84, 16), (101, 19), (118, 5), (140, 1), (180, 1), (234, 1)], 6.0, 'a', 1), ('chem', [(101, 19), (91, 48), (104, 76), (120, 102), (140, 131), (160, 140)], 5.6, 'a', 1), ('northE', [(28, 92), (36, 100), (38, 145), (62, 156), (112, 158), (150, 148)], 6.0, 'a', 1), ('perim', [(234, -283), (234, 118), (216, 150), (170, 150)], 6.0, 'a', 1), ('petro', [(190, 1), (190, -96)], 4.6, 'a', 1),
    ('scienceB', [(-64, 11), (-100, 11), (-118, 23.5), (-195, 23.5), (-244, 23.5)], 5.6, 'a', 1), ('scienceW', [(-99.8, 11), (-99.8, 80)], 4.0, 'a', 1), ('northW', [(-26, 82), (-37.6, 92), (-38, 150)], 4.6, 'a', 1),
    ('octW', [(-17, -93.5), (-26, -93.5), (-30.2, -98), (-30.2, -108), (-21, -118), (-15, -127)], 1.6, 'p', 0), ('octE', [(17, -93.5), (26, -93.5), (30.4, -98), (30.4, -107), (21, -118), (15, -127)], 1.6, 'p', 0), ('sW', [(-9.8, -172), (-15, -178), (-24, -188), (-38, -198)], 2.4, 'p', 0), ('sE', [(9.8, -172), (15, -178), (24, -188), (36, -198)], 2.4, 'p', 0),
    ('southExitE', [(105.4, -267), (105.4, -290)], 5.2, 'a', 1), ('southExitSE', [(201.7, -267), (201.7, -290)], 3.8, 'p', 0)]
CITY = [('fuxue', [(-900, 180), (-300, 181), (320, 187), (900, 190)], 22., 6), ('yanping', [(-254, 1000), (-254, -284), (-258, -900)], 17., 4), ('kangshan', [(258, 1000), (258, -230), (243, -305), (236, -420)], 21., 6), ('south', [(-254, campus_rd.SY(-254)), (243, campus_rd.SY(243))], 9., 2)]
OPEN = dict(nplaza=[(-21, 58), (21, 58), (21, 144), (27, 150), (27, 169), (-26, 169), (-26, 150), (-21, 144)], nfore=rc(-34, 34, 60, 86), sfore=[(-21, -71), (21, -71), (24, -60), (17, -50), (-17, -50), (-24, -60)], splaza=[(-35, -268), (35.5, -268), (35.5, -201), (-35, -201)], sgate=rc(-20, 21, -284, -267), green=rc(-17, 17, -104.6, -70), pool=[(-16.6, -104.5), (16.6, -104.5), (16.6, -127), (12.2, -127), (10.6, -131), (10.2, -196), (24, -202), (-24, -202), (-10.2, -196), (-10.6, -131), (-15.6, -118)], towerN=rc(152, 233, -167, -132), park1=rc(38.5, 53, 98, 148), park2=[(116, 122), (187, 122), (187, 151), (116, 151)], court2=rc(56, 104, -148, -120), chemct=rr(166, 60, 40, 46, 0), egate=rc(230, 249, -176, -150), towerS=rc(160, 200, -238, -196), pet=rc(172, 206, -90, -40),
    gymap=[(-79.94 - .743 * t + .669 * d, -87.17 + .669 * t + .743 * d) for t, d in ((-9, 1.5), (6, 1.5), (6, 11), (-9, 11))][::-1], gympath=[(-79.94 - .743 * t + .669 * d, -87.17 + .669 * t + .743 * d) for t, d in ((6, 5.6), (11, 5.6), (11, 8.4), (6, 8.4))][::-1])      # apron and path at the gymnasium door

def build_site(E, camp):
    S = {k: bpy.data.collections.new(n) for k, n in (('site', '08_CampusSite'), ('veg', '09_CampusVegetation'))}; [E.S.collection.children.link(c) for c in S.values()]; cS, cV = S['site'], S['veg']; M, foot = camp.M, camp.foot
    asp, pav, pag, gran, lawn, litter = E.asphalt, E.pave, E.paveg, E.granite, E.lawn, E.litter; paint = E.paint
    pw = mat_tile('PavingPale', (.345, .330, .302), (.315, .300, .274), (.18, .17, .152), .6, .6, .005, .7, 0, streak=0, blotch=.20, speck=.08); pp = mat_tile('PavingPink', (.36, .255, .215), (.33, .235, .20), (.17, .125, .11), .6, .6, .006, .7, 0, streak=0, blotch=.18, speck=.08); kerb = mat_tile('Kerb', (.33, .325, .31), (.30, .295, .28), (.12, .12, .11), 1.0, 5., .012, .7, streak=.05, blotch=.2)
    mat_tile('CapPale', (.42, .405, .375), (.39, .375, .35), (.16, .15, .14), 1.4, 5., .006, .6, streak=.03, blotch=.12)
    grassg = mat_ground('CampusGrassGround', (.055, .078, .020), (.118, .094, .048), .07); cityg = mat_ground('CityGround', (.070, .080, .040), (.150, .138, .115), .020); lite = mat_ground('LawnGreen', (.052, .088, .018), (.075, .092, .025), .15); citya = mat_asphalt('AsphaltCity', (.105, .105, .108)); yel = mat_plain('PaintYellow', (.62, .42, .05), .7, var=.15)
    # ------------------------------------------------ ground
    g = MB('CampusGround'); HW, PB, PT = campus_w.HW, campus_w.YS, campus_w.YNE - 13.      # pool outline: satellite image and drone clips, see campus_w
    def poly(p, z, mat): g.face([(*q, z) for q in p], mat, [tuple(q) for q in p])
    def rect(x0, x1, y0, y1, z, mat): poly(rc(x0, x1, y0, y1), z, mat)
    BX0, BX1, BY0, BY1 = -245, 249, -297, 172
    for a in ((-38000, 38000, -38000, BY0), (-38000, 38000, BY1, 38000), (-38000, BX0, BY0, BY1), (BX1, 38000, BY0, BY1)): rect(*a, -.075, cityg)
    for a in ((BX0, BX1, BY0, PB), (BX0, BX1, -104.5, BY1), (BX0, -HW, PB, PT), (HW, BX1, PB, PT), (BX0, -16.6, PT, -104.5), (16.6, BX1, PT, -104.5)): rect(*a, -.06, grassg)
    zl = {'nfore': -.030, 'nplaza': -.022, 'sfore': -.030, 'splaza': -.026, 'sgate': -.020, 'green': -.014, 'towerN': -.030, 'park1': -.034, 'park2': -.034, 'court2': -.030, 'chemct': -.030, 'egate': -.030, 'towerS': -.034, 'pet': -.036, 'gymap': -.020, 'gympath': -.021}; ppk = mat_tile('PavingPinkPale', (.375, .312, .276), (.345, .288, .256), (.19, .16, .14), .6, .6, .005, .7, 0, streak=0, blotch=.20, speck=.08); ml = dict(nfore=pag, nplaza=ppk, sfore=pag, splaza=pw, sgate=pw, green=pw, towerN=pw, park1=asp, park2=asp, court2=pag, chemct=pag, egate=asp, towerS=asp, pet=asp, gymap=pag, gympath=pag)
    import campus_t, campus_c, campus_ne, campus_sb, campus_sa, campus_xz, campus_ew, campus_pe, campus_cb, campus_cc, campus_cd, campus_rd; GEO = {**campus_t.GEO, **campus_ne.GEO, **campus_pe.GEO, **campus_cc.GEO, **campus_rd.SURF}; [poly(OPEN[k], z, ml[k]) for k, z in zl.items() if k not in ('splaza', 'sgate') + campus_t.SKIP_OPEN + campus_ne.SKIP_OPEN + campus_pe.SKIP_OPEN]      # campus_t draws the court between the towers
    p = OPEN['pool']; L_ = [(-10.4, -196), (-HW, -196), (-HW, PT), (-12.2, PT), (-10.6, -131)]; poly(L_, -.010, pw); poly([(-x, y) for x, y in L_][::-1], -.010, pw); rect(-10.4, 10.4, campus_sp.YR1, -196, -.010, pw); rect(-HW, HW, -196, PB, -.010, pw)
    for sg in (-1, 1): a, b = sorted((sg * 10.7, sg * 12.3)); g.face([(a, -196, -.004), (b, -196, -.004), (b, -131, -.004), (a, -131, -.004)], pp)
    # plaza joints: darker granite bands
    for y in np.arange(-262, -203, 9.): pass
    for x in (-24, -12, 0, 12, 24): pass
    for y in np.arange(62, 150, 8.): [rect(a, b, y, y + .45, -.016, pp) for a, b in ((-21, -11.6), (13.1, 21))]
    for sg in (-13.6, 14.6): rect(sg - .22, sg + .22, 62, 150, -.013, pag); [rect(sg - .13, sg + .13, y, y + .16, -.011, M['fd']) for y in np.arange(62.2, 149.8, .34)]      # slotted drains
    # ------------------------------------------------ campus roads as ribbons with kerbs
    R = {}
    for i, (nm, pts, w, mt, kb) in enumerate(ROADS): P, s = resample(fillet(pts, 11. if mt == 'a' else 3.), 1.5); R[nm] = (P, s, w, mt, kb, -.046 + .0009 * i if mt == 'a' else -.008 + .0005 * i)
    BBR = [(k, v[0], v[2] / 2, *v[0].min(0), *v[0].max(0)) for k, v in R.items() if v[3] == 'a']
    def onroad(p, m=0., skip=None): x, y = float(p[0]), float(p[1]); return any(k != skip and a - w - m < x < c + w + m and b - w - m < y < d + w + m and dist(p, Q) < w + m for k, Q, w, a, b, c, d in BBR)
    WLK = [(v[0], v[2] / 2, *v[0].min(0), *v[0].max(0)) for v in R.values() if v[3] != 'a']
    def onwalk(p, d):
        """a footpath joins the road here (crosses the kerb line instead of running beside it)"""
        for Q, w, a, b, c, e in WLK:
            if a - w < p[0] < c + w and b - w < p[1] < e + w:
                i = int(np.argmin(((Q - p) ** 2).sum(1))); h = Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]
                if dist(p, Q) < w and abs(h[0] * d[1] - h[1] * d[0]) > .42 * np.linalg.norm(h) * np.linalg.norm(d): return True
        return False
    def walk(P, A, B, s, w, z):
        """footpath ribbon, cut off along the edge of every carriageway it meets"""
        for i in range(len(P) - 1):
            q = [np.array([*c, u, v]) for c, u, v in ((A[i + 1], w, s[i + 1]), (B[i + 1], 0, s[i + 1]), (B[i], 0, s[i]), (A[i], w, s[i]))]; o = (P[i] + P[i + 1]) / 2
            for k, Q, h, a, b, c, d in BBR:
                if not q or not (a - h - 3 < o[0] < c + h + 3 and b - h - 3 < o[1] < d + h + 3) or min(dist(c_[:2], Q) for c_ in q) >= h: continue
                far = max(q, key=lambda c_: dist(c_[:2], Q))[:2]
                if dist(far, Q) <= h: q = []; break
                j = min(range(len(Q) - 1), key=lambda j: dist(far, Q[j:j + 2])); e = Q[j + 1] - Q[j]; nn = np.array([-e[1], e[0]]) / np.linalg.norm(e); nn = nn if nn @ (far - Q[j]) > 0 else -nn; f = [nn @ (c_[:2] - Q[j]) - h for c_ in q]; r = []
                for a0, a1, f0, f1 in zip(q, q[1:] + q[:1], f, f[1:] + f[:1]):
                    if f0 >= 0: r.append(a0)
                    if f0 * f1 < 0: r.append(a0 + (a1 - a0) * f0 / (f0 - f1))
                q = r
            if len(q) > 2: g.face([(*c_[:2], z) for c_ in q], pag, [tuple(c_[2:]) for c_ in q])
    def inopen(p, names=None): return any(inside(p, q) for k, q in OPEN.items() if (names is None or k in names))
    DR = [(k, v) for k, v in R.items() if k not in GEO] + [(k, (*resample(fillet(q, 11.), 1.5), *R[k][2:])) for k, qs in GEO.items() for q in qs] + [(k, (*resample(fillet(q, 11.), 1.5), w, 'a', 1, -.048 - .0005 * i)) for i, (k, q, w) in enumerate(campus_rd.NEW)]; DB = [(i, v[0], v[2] / 2, *v[0].min(0), *v[0].max(0)) for i, (k, v) in enumerate(DR) if v[3] == 'a']      # drawn roads: the kerbs open where these meet
    for iR, (nm, (P, s, w, mt, kb, z)) in enumerate(DR):
        N, _ = normals(P); A, B = P + N * w / 2, P - N * w / 2; mat = asp if mt == 'a' else pag
        if mt != 'a': walk(P, A, B, s, w, z)
        for i in range(len(P) - 1) if mt == 'a' else (): g.face([(*A[i + 1], z), (*B[i + 1], z), (*B[i], z), (*A[i], z)], mat, [(w, s[i + 1]), (0, s[i + 1]), (0, s[i]), (w, s[i])])
        if kb:
            for Q, sg in ((A, 1), (B, -1)):
                run = []      # half-metre pieces, open where a road, a plaza or a footpath joins
                for i in range(len(P) - 1):
                    for u, v in ((0, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1)):
                        f = lambda X, r: X[i] + (X[i + 1] - X[i]) * r; a, b = f(Q, u), f(Q, v); m = (a + b) / 2; run.append(None if any(j != iR and x0 - h - .1 < m[0] < x1 + h + .1 and y0 - h - .1 < m[1] < y1 + h + .1 and dist(m, Q_) < h + .1 for j, Q_, h, x0, y0, x1, y1 in DB) or inopen(m) or onwalk(m, b - a) or campus_c.open_(m) or campus_sb.open_(m) or campus_gd.open_(m) else (a, b, f(N, u) * sg * .15, f(N, v) * sg * .15, f(s, u), f(s, v)))
                for k, c in enumerate(run):
                    if c is None: continue
                    a, b, na, nb, u, v = c; q = [a, b, b + nb, a + na]; zk = .075; e = 1 if sg < 0 else -1; side = lambda c0, c1, x0, x1: g.face([(*c0, -.06), (*c1, -.06), (*c1, zk), (*c0, zk)], kerb, [(x0, 0), (x1, 0), (x1, .13), (x0, .13)])
                    g.face([(*c_, zk) for c_ in q[::e]], kerb, [(u, 0), (v, 0), (v, .15), (u, .15)][::e]); side(q[0], q[1], u, v); side(q[3], q[2], u, v)
                    if k == 0 or run[k - 1] is None: side(q[0], q[3], .02, .17)
                    if k == len(run) - 1 or run[k + 1] is None: side(q[1], q[2], .02, .17)
    # manhole covers and drain slots
    mh = mat_tile('Manhole', (.13, .125, .12), (.11, .105, .10), (.03, .03, .03), .06, .06, .012, .6, streak=0, bump=1.)
    for nm in ('ringW', 'ringE', 'west', 'east', 'fitness', 'northE', 'canteen'):
        P = R[nm][0]; N, _ = normals(P)
        for i in range(8, len(P), 17): c = P[i] + N[i] * RS.uniform(-1.4, 1.4); any(dist(c, Q_) < h - .4 for j, Q_, h, x0, y0, x1, y1 in DB) and g.face([(c[0] + .36 * math.cos(t), c[1] + .36 * math.sin(t), -.012) for t in np.linspace(0, 6.283, 20, endpoint=False)], mh)
    # parking bays: white lines
    bays = []
    def bay(x0, y0, dx, dy, n, ln, side=1, fill=.75, z=-.018, draw=True):
        """n bays along direction (dx,dy), ln deep to the left"""
        d = np.array([dx, dy], float); d /= np.linalg.norm(d); nn = np.array([-d[1], d[0]]) * side; o = np.array([x0, y0], float)
        for i in range(n + 1) if draw else (): a = o + d * 2.5 * i; q = [a, a + d * .1, a + d * .1 + nn * ln, a + nn * ln]; g.face([(*v, z) for v in (q if side > 0 else q[::-1])], paint)
        q = [o, o + d * 2.5 * n, o + d * 2.5 * n + nn * .1, o + nn * .1]; draw and g.face([(*v, z) for v in (q if side > 0 else q[::-1])], paint)
        for i in range(n):
            if RS.random() < fill: c = o + d * (2.5 * i + 1.25) + nn * (ln / 2 + RS.normal(0, .15)); bays.append((c[0], c[1], math.atan2(nn[1], nn[0]) + (math.pi if RS.random() < .75 else 0)))
    # paved asphalt apron for the scienceB north parking bays so cars never sit on grass
    rect(-192.0, -118.0, 21.3, 32.6, -.034, asp)
    for k0, k1 in ((-192.0, -118.0),):
        g.box(k0, k1, 32.6, 32.78, -.06, .075, kerb)
    bay(41, 101, 0, 1, 18, 5, -1, .8); bay(118, 123.5, 1, 0, 26, 5, 1, .7, draw=False); bay(118, 142, 1, 0, 26, 5, 1, .5, draw=False); bay(-107, -200.8, 1, 0, 18, 4.6, 1, .5); bay(-190, 27.0, 1, 0, 28, 5, 1, .75); bay(62, -143.5, 1, 0, 14, 5, 1, .5); bay(159, -140, 1, 0, 26, 5, 1, .6); bay(174, -88, 0, 1, 16, 5, -1, .6, draw=False)
    # ------------------------------------------------ city roads
    for nm, pts, w, lanes in CITY:
        P, s = resample(fillet(pts, 30), 6.); N, _ = normals(P); z = {'fuxue': -.05, 'yanping': -.046, 'kangshan': -.043, 'south': -.022}[nm]; strip = lambda a, b, zz, mat, on=None: [g.face([(*(P[i + 1] + N[i + 1] * b), zz), (*(P[i + 1] + N[i + 1] * a), zz), (*(P[i] + N[i] * a), zz), (*(P[i] + N[i] * b), zz)], mat, [(b, s[i + 1]), (a, s[i + 1]), (a, s[i]), (b, s[i])]) for i in range(len(P) - 1) if on is None or on(i)]
        strip(-w / 2, w / 2, z, asp if nm == 'south' else citya); nm != 'south' and (strip(-w / 2 - 4.6, -w / 2, z - .004, pag), strip(w / 2, w / 2 + 4.6, z - .004, pag)); [strip(o - .07, o + .07, z + .012, yel) for o in ((-.22, .22) if lanes > 3 else (0,))]
        for k in range(1, lanes): o = -w / 2 + .5 + (w - 1.) * k / lanes; abs(o) > .8 and strip(o - .07, o + .07, z + .012, paint, lambda i: i % 2 == 0)
        [strip(o - .07, o + .07, z + .012, paint) for o in (-w / 2 + .5, w / 2 - .5)]
        if nm == 'south':
            for zy in np.arange(-4., 4.1, 1.): rect(-6., 2., campus_rd.SY(-2) + zy - .22, campus_rd.SY(-2) + zy + .22, z + .015, paint)      # bars lie along the road (image 2025-04-24)
            xs = np.linspace(-244, 236, 81); SY, WN, WS = campus_rd.SY, campus_rd.WN, campus_rd.WS      # pavements reach the walls on both sides
            for a, b in zip(xs, xs[1:]):
                for q in ([(a, SY(a) + w / 2), (b, SY(b) + w / 2), (b, WN(b)), (a, WN(a))], [(a, WS(a)), (b, WS(b)), (b, SY(b) - w / 2), (a, SY(a) - w / 2)]): g.face([(*v, z - .004) for v in q], pag, q)
            for a, b in campus_rd.SGATES: g.face([(*v, z - .0025) for v in ((a, WS(a) - .3), (b, WS(b) - .3), (b, SY(b) - w / 2 + .1), (a, SY(a) - w / 2 + .1))], asp)
            g.face([(*v, z - .0025) for v in ((102.8, SY(102.8) + w / 2 - .1), (108., SY(108) + w / 2 - .1), (108., WN(108)), (102.8, WN(102.8)))], asp)      # vehicle exit between the dormitories
        for sg in (-1, 1):
            for i in range(len(P) - 1):
                a, b = P[i] + N[i] * sg * w / 2, P[i + 1] + N[i + 1] * sg * w / 2
                if (abs(a[0]) < 18 and -300 < a[1] < 200) or (nm == 'kangshan' and -151 < a[1] < -133) or (nm == 'south' and (not -244 < a[0] < 236 or (sg < 0 and (99 < a[0] < 112 or 197 < a[0] < 206)) or (sg > 0 and any(u - 4 < a[0] < v + 1 for u, v in campus_rd.SGATES)))): continue
                n = N[i] * sg * .18; q = [a, b, b + n, a + n]; g.face([(*v, .09) for v in (q if sg < 0 else q[::-1])], kerb); g.face([(*q[0], -.06), (*q[1], -.06), (*q[1], .09), (*q[0], .09)], kerb)
    # ------------------------------------------------ sports ground: standard 400 m track (r 36.5, 8 lanes), 68 x 105 pitch
    CX, CY, A_, r0 = -176.2, -188., 42.2, 36.5; T = lambda p, z, mat: poly(p, z, mat); rect(-238, -114.5, -280, -93, -.050, pag); trk = mat_plain('TrackRed', (.30, .085, .055), .9, var=.14, scale=.25); T(oval(CX, CY, A_, r0 + 9.76 + 1.), -.040, trk); T(rc(-223.4, -212.7, -262, -115), -.0395, trk)      # the home straight runs on beyond both bends
    T(oval(CX, CY, A_, r0 - .3), -.036, mat_plain('TrackRedB', (.25, .075, .050), .9, var=.16, scale=.2)); [poly(rc(CX - 34.3, CX + 34.3, CY - 54. + 10.8 * i, CY - 54. + 10.8 * (i + 1)), -.030, m_) for i, m_ in enumerate([mat_plain('TurfA', (.045, .145, .032), .9, var=.12), mat_plain('TurfB', (.058, .172, .040), .9, var=.12)] * 5)]
    def stroke(P, w, z, mat=paint, close=False):
        P = np.array(list(P) + ([P[0]] if close else []), float)
        for a, b in zip(P, P[1:]): d = (b - a) / (np.linalg.norm(b - a) + 1e-9); n = np.array([-d[1], d[0]]) * w / 2; g.face([(*(a - n), z), (*(b - n), z), (*(b + n), z), (*(a + n), z)], mat)
    for i in range(9): stroke(oval(CX, CY, A_, r0 + 1.22 * i), .08, -.024, close=True); x = CX - r0 - 1.22 * i; stroke([(x, -262), (x, CY - A_)], .08, -.0235); stroke([(x, CY + A_), (x, -115)], .08, -.0235)
    for dx, y, hw, hy in ((0, CY, 34, 52.5),): stroke(rc(CX - 33.9, CX + 33.9, CY - 51.2, CY + 51.2), .12, -.022, close=True); stroke([(CX - 33.9, CY), (CX + 33.9, CY)], .12, -.021); stroke([(CX + 9.15 * math.cos(t), CY + 9.15 * math.sin(t)) for t in np.linspace(0, 6.283, 48)], .12, -.020, close=True)
    for sg in (-1, 1):
        for hw, d in ((20.16, 16.5), (9.16, 5.5)): stroke([(CX - hw, CY + sg * 51.2), (CX - hw, CY + sg * (51.2 - d)), (CX + hw, CY + sg * (51.2 - d)), (CX + hw, CY + sg * 51.2)], .12, -.020)
        a = math.acos(5.5 / 9.15); stroke([(CX + 9.15 * math.sin(t), CY + sg * (51.2 - 11 - 9.15 * math.cos(t))) for t in np.linspace(-a, a, 16)], .12, -.019); f = MB('Goal'); y0 = CY + sg * 51.2; [f.tube((CX + u, y0, 0), (CX + u, y0, 2.44), .06, M['fr'], 8) for u in (-3.66, 3.66)]; f.tube((CX - 3.66, y0, 2.44), (CX + 3.66, y0, 2.44), .06, M['fr'], 8)
        for u in np.linspace(-3.66, 3.66, 25): f.tube((CX + u, y0, 2.42), (CX + u, y0 + sg * 1.7, .02), .006, M['fr'], 3)
        for v in np.linspace(0, 1, 9): f.tube((CX - 3.66, y0 + sg * 1.7 * v, 2.42 - 2.4 * v), (CX + 3.66, y0 + sg * 1.7 * v, 2.42 - 2.4 * v), .006, M['fr'], 3)
        f.build(cS)
    g.build(cS)
    # west stands: blue / white / red bays, covered rostrum in the middle
    f = MB('Stands'); sb, sw, sr = (mat_plain(n_, c_, .55, var=.08) for n_, c_ in (('SeatBlue', (.10, .28, .50)), ('SeatWhite', (.50, .49, .46)), ('SeatRed', (.42, .10, .06)))); cols = [sb, sw, sr, sw]
    for i, y in enumerate([CY + v for v in (-63.4, -55., -46.6, -38.2, -29.8, 21.4, 29.8, 38.2, 46.6, 55.)]):      # two stands of 42 m, the rostrum on the halfway line between them
        for k in range(7): x = -226.6 - 1.05 * k; f.box(x - 1.05, x, y, y + 8.2, 0, .45 + .42 * (k + 1), E.conc, E.conc); f.box(x - .72, x - .30, y + .15, y + 8.05, .45 + .42 * (k + 1), .45 + .42 * (k + 1) + .10, cols[i % 4]); f.box(x - .74, x - .68, y + .15, y + 8.05, .45 + .42 * (k + 1), .45 + .42 * (k + 1) + .40, cols[i % 4])
    [f.box(-230.4 - 1.05 * k - 1.05, -230.4 - 1.05 * k, y, y + 7.6, 0, .45 + .42 * (k + 1), sr, sr) for y in (CY - 21.2, CY + 13.4) for k in range(5)]      # low red terraces beside the rostrum
    f.box(-236, -227, CY - 13., CY + 13., 0, 2.2, M['white'], M['rg']); [f.box(-227 - .9 * (k + 1), -227 - .9 * k, CY - 12.2, CY + 12.2, 2.2, 2.2 + .45 * k + .1, E.conc) for k in range(5)]; f.box(-237, -225.4, CY - 13.6, CY + 13.6, 9.0, 9.5, M['cop'], M['rd'], bottom=True); [f.cyl(-235, y, .28, .28, 2.2, 9., M['white'], 16) for y in np.linspace(CY - 12.2, CY + 12.2, 6)]; f.box(-236.6, -236.2, CY - 13., CY + 13., 2.2, 9., M['white'])
    for x, y in ((-219.5, -269.), (-130.5, -269.), (-229, -101), (-124.5, -137.)):      # floodlight masts
        f.cyl(x, y, .34, .16, 0, 27, M['fr'], 14); dx, dy = CX - x, CY - y; d = math.hypot(dx, dy); u = np.array([-dy / d, dx / d]); fw = np.array([dx / d, dy / d])
        for r in range(3):
            for q in np.linspace(-1.9, 1.9, 5): c = np.array([x, y]) + u * q + fw * .3; f.box(-.30, .30, -.10, .10, 0, .46, M['ac'], X=lambda a, b, e: (c[0] + u[0] * a + fw[0] * (b + e * -.45), c[1] + u[1] * a + fw[1] * (b + e * -.45), 25.2 + .72 * r + e), bottom=True);
            f.tube((x - u[0] * 2.2, y - u[1] * 2.2, 25.4 + .72 * r), (x + u[0] * 2.2, y + u[1] * 2.2, 25.4 + .72 * r), .05, M['fr'], 5)
    f.build(cS)
    # hard courts with fences
    f = MB('Courts'); netg = mat_plain('FenceGreen', (.03, .13, .07), .5, var=.05); red_, gre_ = mat_plain('CourtRed', (.40, .16, .115), .85, var=.08), mat_plain('CourtGreen', (.055, .185, .115), .85, var=.08)
    def fr(x0, x1, y0, y1, z, mat): f.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat)
    def st(P, w, z, close=False):
        P = np.array(list(P) + ([P[0]] if close else []), float)
        for a, b in zip(P, P[1:]): d = (b - a) / (np.linalg.norm(b - a) + 1e-9); n = np.array([-d[1], d[0]]) * w / 2; f.face([(*(a - n), z), (*(b - n), z), (*(b + n), z), (*(a + n), z)], paint)
    def fence(P, h=4., gap=()):
        for a, b in zip(P, P[1:]):
            a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(1, round(L / 3.))
            for i in range(n + 1): c = a + (b - a) * i / n; f.tube((*c, 0), (*c, h), .035, netg, 6)
            for z in np.arange(.1, h + .05, .30): f.tube((*a, z), (*b, z), .010, netg, 3)
            for i in range(int(L / .30)): c = a + (b - a) * (i + .5) * .30 / L; f.tube((*c, .1), (*c, h), .005, netg, 3)
    def bball(cx, cy, along=1):
        W, H_ = 7.5, 14.; X = (lambda u, v: (cx + u, cy + v)) if along else (lambda u, v: (cx + v, cy + u)); st([X(-W, -H_), X(W, -H_), X(W, H_), X(-W, H_)], .06, .016, True); st([X(-W, 0), X(W, 0)], .06, .016); st([X(1.8 * math.cos(t), 1.8 * math.sin(t)) for t in np.linspace(0, 6.283, 24)], .06, .017)
        for sg in (-1, 1):
            q = [X(-2.45, sg * H_), X(2.45, sg * H_), X(2.45, sg * (H_ - 5.8)), X(-2.45, sg * (H_ - 5.8))]; f.face([(*v, .013) for v in (q if (sg < 0) == bool(along) else q[::-1])], gre_); st(q, .06, .018, True); st([X(6.75 * math.sin(t), sg * (H_ - 1.6 - 6.75 * math.cos(t))) for t in np.linspace(-1.42, 1.42, 22)], .06, .016); b = X(0, sg * (H_ + .9)); e = X(0, sg * (H_ - 1.2)); f.tube((*b, 0), (*b, 3.1), .09, netg, 8); f.tube((*b, 3.1), (*e, 3.4), .07, netg, 6); q = [X(-.9, sg * (H_ - 1.2)), X(.9, sg * (H_ - 1.2))]; f.face([(*q[0], 2.9), (*q[1], 2.9), (*q[1], 3.95), (*q[0], 3.95)], M['fr']); c = X(0, sg * (H_ - 1.6)); [f.tube((c[0] + .23 * math.cos(t), c[1] + .23 * math.sin(t), 3.05), (c[0] + .23 * math.cos(t + .5), c[1] + .23 * math.sin(t + .5), 3.05), .012, E.red, 4) for t in np.arange(0, 6.28, .5)]
    # basketball courts north-east of the chemistry buildings: campus_ne
    fr(-236, -154, -98.5, -64, .005, red_)      # six green tennis courts on a red field (images 2022-2025, official map)
    for i in range(6):
        cx = -228.2 + 13.4 * i; cy = -80.5; fr(cx - 5.5, cx + 5.5, cy - 11.9, cy + 11.9, .010, gre_); [st(rc(cx - w_, cx + w_, cy - 11.885, cy + 11.885), .06, .016, True) for w_ in (5.485, 4.115)]; [st([(cx - 4.115, cy + v), (cx + 4.115, cy + v)], .06, .017) for v in (-6.4, 6.4)]; st([(cx, cy - 6.4), (cx, cy + 6.4)], .06, .017); f.tube((cx - 6.4, cy, 0), (cx - 6.4, cy, 1.07), .05, netg, 6); f.tube((cx + 6.4, cy, 0), (cx + 6.4, cy, 1.07), .05, netg, 6); f.tube((cx - 6.4, cy, 1.0), (cx + 6.4, cy, 1.0), .035, M['fr'], 5); [f.tube((cx - 6.4, cy, z), (cx + 6.4, cy, z), .008, M['louv'], 3) for z in np.arange(.1, 1, .12)]
    fence([(-236, -64), (-154, -64), (-154, -98.5), (-236, -98.5), (-236, -64)]); fence([(-125.5, -278.9), (-240, -278.9)], 3.); fence([(-240, -278.9), (-240, -95)], 3.); f.build(cS)
    sculptures(E, camp, cS); furniture(E, camp, cS, R, onroad, inopen); proto = cars(E, camp, cS, R, bays); planting(E, camp, cS, cV, R, onroad, inopen, grassg, lite)
    import campus_n, campus_t3, campus_z1, campus_z2, campus_e; cN = bpy.data.collections.new('10_LibraryNorth'); E.S.collection.children.link(cN); S['north'] = cN; campus_n.front(E, cN, M); campus_n.flame(E, cS); campus_n.lawn(E, cS, cV, M, E.GP); campus_n.west_edge(E, cS, cV, E.protos); campus_n.garden(E, cN, E.protos); campus_n.pool_north(E, cN, M); campus_w.pool(E, cN); campus_n.key_area(E, cS, cV, M, E.protos); campus_w.courts(E, cN, cN, M); campus_t.site(E, camp, cS, cV, E.protos, proto); campus_c.site(E, camp, cS, cV, E.protos, proto); campus_t3.site(E, camp, cS, cV, E.protos, proto); campus_z1.site(E, camp, cS, cV, E.protos, proto); campus_z2.site(E, camp, cS, cV, E.protos, proto); campus_e.site(E, camp, cS, cV, E.protos, proto); campus_w.gardens(E, cS, cV, M); campus_ne.site(E, camp, cS, cV, E.protos, proto); campus_sb.site(E, cS, cV, E.protos); campus_sa.site(E, cS, cV); campus_xz.site(E, cS, cV); campus_ew.site(E, cS, cV); campus_pe.site(E, cS, cV); campus_cb.site(E, cS, cV); campus_cc.site(E, cS, cV); campus_cd.site(E, cS, cV); import campus_t2; campus_t2.site(E, cS, cV); import campus_gy; campus_gy.site(E, cS, cV); import campus_g5; campus_g5.east_ground(E, cS, cV, asp, grassg); cG = bpy.data.collections.new('11_Slogan2026'); E.S.collection.children.link(cG); campus_n.slogan(cG); cameras(E); campus_t.cameras(E); campus_c.cameras(E); campus_t3.cameras(E); campus_z1.cameras(E); campus_z2.cameras(E); campus_e.cameras(E); campus_ne.cameras(E); import campus_ca; campus_ca.cameras(E); campus_sb.cameras(E); campus_sa.cameras(E); campus_xz.cameras(E); campus_ew.cameras(E); campus_pe.cameras(E); campus_cb.cameras(E); campus_cc.cameras(E); campus_cd.cameras(E); campus_t2.cameras(E); import campus_gy; campus_gy.cameras(E); campus_rd.finish(E, cS, cV, camp.foot, inopen); campus_gd.site(E, cS, cV, camp.foot); campus_gd.cameras(E); campus_sp.site(E, cS, cV); campus_sp.cameras(E); return S

def sculptures(E, camp, cS):
    M = camp.M
    # "Key to the gate of wisdom". Dimensions solved from two photos together (p13_00 + p08_02, median error 1.3 px): four piers on a flat X (37.7 deg to the
    # east-west axis), level-bottomed arms slightly thicker than the piers, round keyhole, blunt ends that do not touch but hold a short cylinder
    k = MB('KeySculpture'); kc = KC; conc = mat_plain('KeyConcrete', (.118, .111, .100), .85, var=.24, scale=2.2, bump=.30, bscale=120); joint = mat_plain('KeyJoint', (.050, .040, .030), .9); node = mat_plain('KeyNode', (.030, .028, .027), .55, .3)
    ri, ro0, ro1, hb, Hp, ha, AL = 2.77, 3.68, 3.15, .228, 5.65, .268, .658; ro = lambda z: ro0 + (ro1 - ro0) * z / Hp
    top = [(.33 + 1.94 * t, 4.77 + .68 * t ** 1.95) for t in np.linspace(0, 1, 20)] + [(2.90, 5.29)]; key = [(.373 + .62 * math.sin(t), 3.72 + .62 * math.cos(t)) for t in np.linspace(2.12, -.07, 26)]
    arm = top[::-1] + [(.33, 4.338)] + key[::-1][1:] + [(.85, 3.23), (2.30, 3.23), (2.30, 3.41), (2.90, 3.41)]      # side view of one arm, from the outer top edge inwards and back
    for a in (AL, math.pi - AL, math.pi + AL, -AL):
        ca, sa = math.cos(a), math.sin(a); X = lambda r, u, z: (kc[0] + r * ca - u * sa, kc[1] + r * sa + u * ca, z); sec = lambda z, e=0.: [(ri - e, -hb - e), (ro(z) + e, -hb - e), (ro(z) + e, hb + e), (ri - e, hb + e)]
        for i in range(4): p, q, r_, t_ = sec(0)[i], sec(0)[(i + 1) % 4], sec(Hp)[(i + 1) % 4], sec(Hp)[i]; k.face([X(*p, 0), X(*q, 0), X(*r_, Hp), X(*t_, Hp)], conc)
        k.face([X(*p, Hp) for p in sec(Hp)], conc)
        for z in (.60, 1.95, 3.28, 4.64):      # casting joints
            for i in range(3): p, q = sec(z, .002)[i], sec(z, .002)[i + 1]; k.face([X(*p, z), X(*q, z), X(*q, z + .022), X(*p, z + .022)], joint)
        for u in (-ha, ha): k.face([X(x, u, z) for x, z in (arm if u < 0 else arm[::-1])], conc)
        for p, q in zip(arm, arm[1:] + arm[:1]): k.face([X(p[0], -ha, p[1]), X(p[0], ha, p[1]), X(q[0], ha, q[1]), X(q[0], -ha, q[1])], conc)
        for r0, r1 in ((1.75, 2.75), (3.72, 6.6)): k.face([X(r0, -.012, .009), X(r1, -.012, .009), X(r1, .012, .009), X(r0, .012, .009)], joint)      # joints of the slab run out from the piers
    k.cyl(*kc, .36, .36, 4.26, 4.64, node, 32); k.face([(kc[0] + .36 * math.cos(t), kc[1] + .36 * math.sin(t), 4.26) for t in np.linspace(0, -6.283, 32, endpoint=False)], node)
    slab = mat_plain('KeySlab', (.150, .143, .130), .88, var=.30, scale=.8, bump=.22, bscale=60)
    k.box(kc[0] - 1.35, kc[0] + 1.35, kc[1] - 1.14, kc[1] + 1.10, .004, .012, joint)
    for x0, x1, y0, y1 in [(-1.32, -.76, -1.11, 1.07), (.76, 1.32, -1.11, 1.07)] + [(-.73 + .37 * i, -.39 + .37 * i, y_, y_ + .36) for i in range(4) for y_ in (-1.11, .71)]: k.box(kc[0] + x0, kc[0] + x1, kc[1] + y0, kc[1] + y1, .012, .034, E.grate)
    k.box(kc[0] - .73, kc[0] + .73, kc[1] - .72, kc[1] + .68, .012, .036, slab); k.build(cS).data.transform(campus_sp.key_matrix(KC))      # true size, on its plinth (campus_sp)
    def rock(name, loc, scale, mat, seed, st=(.50, .20, .04), div=7, rib=1., sq=.78):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=div, radius=1); o = bpy.context.active_object; o.name = name; [c.objects.unlink(o) for c in list(o.users_collection)]; cS.objects.link(o); g = np.random.default_rng(seed); me = o.data; n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v = np.sign(v) * np.abs(v) ** sq * scale
        from mathutils import noise, Vector
        off = Vector(g.uniform(0, 50, 3)); d = np.array([st[0] * noise.fractal(Vector(p) * .55 + off, 1., 2., 4) + st[1] * abs(noise.fractal(Vector((p[0] * 1.7 * rib, p[1] * 1.7 * rib, p[2] * 1.7 / rib ** 1.6)) + off, 1., 2., 4)) + st[2] * noise.fractal(Vector(p) * 6 + off, 1., 2., 3) for p in v]); nr = v / np.array(scale) ** 2; nr /= np.linalg.norm(nr, axis=1)[:, None]; v = v + nr * d[:, None]; v[:, 2] = np.maximum(v[:, 2], -.25 - loc[2]); me.vertices.foreach_set('co', v.ravel()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(mat); me.update(); o.location = loc; return o
    rock('LibraryRock', (.1, -88.8, .1), (3.45, 1.05, 2.2), E.rock, 3, (.46, .13, .035)); rock('KeyRock', (KC[0] + .02, KC[1] - .10, .23), (.68, .32, .20), mat_plain('RedStone', (.092, .064, .050), .9, var=.35, scale=3, bump=.8), 5, (.05, .10, .018), 6, sq=.34); o_ = bpy.data.objects['KeyRock']; o_.matrix_world = campus_sp.key_matrix(KC) @ campus_sp.Matrix.Translation(o_.location); rock('GymRock', (-64.5, -122.5, .1), (2.3, .9, 1.7), E.rock, 9, div=6)
    stone = mat_plain('FossilWood', (.175, .147, .112), .9, var=.55, scale=1.6, bump=.9, bscale=9); rock('FossilWood', (31.1, -69.7, .85), (.98, .72, 1.28), stone, 12, (.10, -.52, .07), rib=2.5)
    m = MB('Plaque'); P, L = line((28.0, -74.07), (28.24, -73.80)); m.tube((28.12, -73.94, 0), (28.12, -73.94, .4), .02, M['fr'], 5); pbox(m, P, 0, L, .36, .58, -.015, .015, M['fr']); m.build(cS)
    m = MB('LawnKerb')
    # raised flower bed and green square in front of the library
    m.box(-13.2, 13.2, -104.3, -97., -.1, .42, mat_tile('BedPinkTile', (.40, .215, .185), (.36, .19, .165), (.17, .13, .12), .30, .15, .007, .5, streak=.10, blotch=.15), E.soil); m.box(-10.35, 10.35, -92.3, -71.7, -.03, .14, E.granite, E.granite); m.face([(*p, .145) for p in rc(-10.05, 10.05, -92., -72.)], E.lawn); [m.box(*sorted((sg * 17., sg * 17.22)), -104.6, -70.5, -.05, .09, E.granite) for sg in (-1, 1)]; m.build(cS)

def furniture(E, camp, cS, R, onroad, inopen):
    M = camp.M; gold, glb = E.gold, mat_plain('LampGlobe', (.78, .77, .72), .25, var=.03, coat=.5); wh = M['fr']; blk = mat_plain('LampBlack', (.014, .014, .015), .4, .3)
    m = MB('LampGold'); m.cyl(0, 0, .30, .22, 0, .25, gold, 20); m.cyl(0, 0, .20, .13, .25, 1.0, gold, 20); m.cyl(0, 0, .10, .075, 1.0, 6.4, wh, 16); [m.cyl(0, 0, a, b, z0, z1, gold, 20) for a, b, z0, z1 in ((.10, .26, 6.35, 6.5), (.26, .12, 6.5, 6.75), (.12, .34, 6.75, 7.0), (.34, .30, 7.0, 7.12))]
    for ring, (n, r, z) in enumerate(((8, .98, 7.05), (6, .62, 7.55), (1, 0., 8.0))):
        for i in range(n): a = 2 * math.pi * i / n + ring * .3; x, y = r * math.cos(a), r * math.sin(a); [m.tube(p, q, .030, gold, 6) for p, q in (((x * .25, y * .25, 6.95), (x * .75, y * .75, z - .42)), ((x * .75, y * .75, z - .42), (x, y, z - .20)))]; m.cyl(x, y, .06, .10, z - .24, z - .16, gold, 10); m.ball(x, y, z, .19, glb, 16)
    LG = m.build(cS, (0, 0, -300)); m = MB('LampGarden'); m.cyl(0, 0, .09, .07, 0, .5, blk, 14); m.cyl(0, 0, .045, .04, .5, 2.95, blk, 12); m.cyl(0, 0, .09, .14, 2.95, 3.32, glb, 16, cap=False); [m.tube((.12 * math.cos(a), .12 * math.sin(a), 2.93), (.15 * math.cos(a), .15 * math.sin(a), 3.34), .012, blk, 4) for a in np.arange(0, 6.28, math.pi / 3)]; m.cyl(0, 0, .30, .27, 3.33, 3.37, blk, 24); m.cyl(0, 0, .27, .05, 3.37, 3.46, blk, 24); GL = m.build(cS, (0, 0, -300))
    m = MB('LampStreet'); m.cyl(0, 0, .09, .06, 0, 7.2, wh, 12); m.tube((0, 0, 7.0), (1.7, 0, 7.55), .035, wh, 8); m.box(1.3, 2.05, -.14, .14, 7.46, 7.56, M['ac'], bottom=True); m.box(-.16, .16, -.13, .13, 0, .55, wh); m.tube((0, -.95, 7.32), (0, .95, 7.32), .03, wh, 8); m.cyl(0, 0, .05, .05, 7.1, 7.34, wh, 10); [m.box(-.36, .36, y0, y0 + .86, 7.36, 7.40, wh, mat_plain('SolarPanel', (.012, .020, .045), .12, .0, var=.05, coat=.6), X=lambda x, y, z: (x * .88 - (z - 7.36) * .47 - .02, y, 7.44 + x * .47 + (z - 7.36) * .88), bottom=True) for y0 in (-.94, .08)]; ST = m.build(cS, (0, 0, -300))
    m = MB('Bench2'); br_ = mat_plain('BenchRed', (.42, .095, .045), .55, var=.12); bp_ = bpy.data.materials['CapPale']; m.box(-1.25, 1.25, -.22, .42, 0, .36, bp_); [m.box(-.95 + .001, .95, -.24 + .125 * i, -.24 + .125 * i + .11, .38, .43, br_, bottom=True) for i in range(4)]; [m.box(-.95 + .64 * j, -.35 + .64 * j, .27 + .02 * i, .30 + .02 * i, .46 + .14 * i, .595 + .14 * i, br_, bottom=True) for i in range(3) for j in range(3)]; BN = m.build(cS, (0, 0, -300))
    # realistic dual-compartment campus recycling bin (brushed stainless frame + blue recyclable + charcoal residual)
    bin_st = mat_plain('BinSteel', (.52, .53, .55), .32, .75, var=.04)
    bin_bl = mat_plain('BinBlue', (.04, .18, .44), .42, .08, var=.04)
    bin_dg = mat_plain('BinDark', (.075, .080, .086), .48, .12, var=.04)
    m = MB('Bin')
    m.box(-.44, .44, -.19, .19, 0, .06, blk)                                       # grounded plinth base
    for sx in (-.43, -.015, .40):                                                    # brushed stainless uprights
        m.box(sx, sx + .03, -.185, .185, .06, .93, bin_st)
    for cx_, panel_m in ((-.21, bin_bl), (.21, bin_dg)):                            # left blue / right charcoal bins
        m.box(cx_ - .19, cx_ + .19, -.17, .17, .06, .88, panel_m)
        m.box(cx_ - .195, cx_ + .195, -.175, .175, .86, .90, bin_st)                # stainless collar rim
        for sy in (-1, 1):                                                           # front & rear recessed throw-in slots
            y0_, y1_ = sorted((sy * .17, sy * .182))
            m.box(cx_ - .13, cx_ + .13, y0_, y1_, .68, .80, blk)
            m.box(cx_ - .145, cx_ + .145, sorted((sy * .17, sy * .186))[0], sorted((sy * .17, sy * .186))[1], .80, .82, bin_st)
            m.box(cx_ - .10, cx_ + .10, sorted((sy * .171, sy * .178))[0], sorted((sy * .171, sy * .178))[1], .54, .56, bin_st)
    m.box(-.47, .47, -.22, .22, .93, .97, bin_st, bottom=True)                      # flat rain canopy rim
    m.box(-.45, .45, -.18, .18, .97, 1.01, bin_dg, bottom=True)                     # slightly crowned dark top cap
    BI = m.build(cS, (0, 0, -300))
    for o in (LG, GL, ST, BN, BI): o.hide_render = True
    put = lambda o, x, y, rz=0., s=1.: inst(o.data, cS, x, y, 0, s, rz=rz, sc=(s, s, s))
    for x in (-23.5, 24.5):
        for y in (88, 108, 128, 146): put(LG, x, y)
    for x, y in ((160, -152), (186, -152), (212, -152), (-32, -207), (32.5, -207), (-32, -262), (32.5, -262)): put(LG, x, y)
    for y in np.arange(-186, -128, 11.4):
        for sg in (-1, 1): put(GL, sg * 14.6, y); put(BN, sg * 12.9, y + 5.7, -sg * math.pi / 2); put(BN, sg * 12.9, y + 3.2, -sg * math.pi / 2)
    for y in (-190, -145, -129):
        for sg in (-1, 1): put(BI, sg * 14.55, y + 2, math.pi / 2)
    put(BI, -25.4, 86.4, math.pi / 2); put(BI, 25.4, 86.4, math.pi / 2)
    for nm, step, off in (('ringW', 24, -1), ('ringE', 24, 1), ('west', 28, 1), ('east', 28, 1), ('gymroad', 28, 1), ('canteen', 28, 1), ('staff', 26, 1), ('chem', 26, 1), ('northE', 26, -1), ('scienceB', 26, 1), ('dormE', 26, 1), ('perim', 30, -1), ('student', 26, 1)):
        P, s, w = R[nm][:3]; from_ = int(8 / 1.5); stp = max(1, int(step / 1.5)); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
        for i in range(from_, len(P) - 3, stp):
            n = np.array([d[i][1], -d[i][0]]) * off; p = P[i] + n * (w / 2 + .7)
            if onroad(p, .3) or any(inside(p, inset(f, -1.)) for f in camp.foot) or (abs(p[0] + 50) < 7 and abs(p[1] + 62) < 7) or any(math.dist(p, q_) < 13 for q_ in ((20, -71), (-20, -71), (-23.5, 88), (24.5, 88))): continue
            put(ST, *p, math.atan2(-n[1], -n[0]))
    # campus fence: stone piers and steel pickets along the north and east roads, wall on the west
    m = MB('CampusFence'); fr_ = mat_plain('FenceGrey', (.09, .095, .10), .5, .3)
    for a, b in (((-240, 166.4), (-27, 168.2)), ((28, 168.6), (161.14, 169.856)), ((168.86, 169.929), (240, 170.6)), ((244.6, 168), (244.6, -125.6)), ((244.6, -163.6), (238.9, -274.7)), ((-20, -281.5), (-236, -281.5)), ((22, -281.5), (101, -278.3)), ((110, -278.), (199, -275.5)), ((204.5, -275.4), (236, -274.7))):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = int(L / 4.2); an = math.atan2(*(b - a)[::-1])
        for i in range(n + 1): c = a + (b - a) * i / n; m.box(-.24, .24, -.24, .24, 0, 2.05, M['wtile'], M['cop'], X=lambda x, y, z: (c[0] + x * math.cos(an) - y * math.sin(an), c[1] + x * math.sin(an) + y * math.cos(an), z))
        for z in (.35, 1.65): m.tube((*a, z), (*b, z), .022, fr_, 4)
        for i in range(int(L / .16)): c = a + (b - a) * (i + .5) * .16 / L; m.tube((*c, .2), (*c, 1.82), .009, fr_, 3)
    m.build(cS)
    # notice boards moved clear of the west road intersection (plaza west edge), bike rows
    m = MB('Boards')
    for x, y, an in ((-35.8, -206.0, math.pi / 2),):
        for k in range(4): T = lambda a, b, z, k=k: (x + (a + 2.5 * k) * math.cos(an) - b * math.sin(an), y + (a + 2.5 * k) * math.sin(an) + b * math.cos(an), z); [m.box(u - .04, u + .04, -.04, .04, 0, 2.35, wh, X=T) for u in (0, 2.4)]; m.box(.04, 2.36, -.05, .05, .75, 2.2, M['ac'], X=T, bottom=True); m.box(.12, 2.28, -.056, .056, .83, 2.12, (E.red, M['gb'], E.red, M['gt'])[k], X=T); m.box(-.1, 2.5, -.32, .32, 2.35, 2.42, E.red, X=T, bottom=True)
    m.build(cS); BK = [o for o in bpy.data.meshes if o.name.startswith('Bicycle')]
    def bikes(x, y, ang, n, pitch=.55):
        for i in range(n):
            if RS.random() < .15: continue
            px = i * pitch + RS.normal(0, .05); o = inst(BK[int(RS.integers(len(BK)))], cS, x + px * math.cos(ang), y + px * math.sin(ang), 0, 1, rz=ang + math.pi / 2 + .2 + RS.normal(0, .07), sc=(1, 1, 1)); o.rotation_euler[0] = .10 + RS.normal(0, .02)
    for a in ((-47, -224, math.pi / 2, 22), (43, -178, math.pi / 2, 24), (52, -199.4, 0, 40), (66, -248, 0, 30), (-86, -247, 0, 34), (118, -112, math.pi / 4, 20), (-68.6, 30, math.pi / 2, 20), (-51.6, 68, math.pi / 2, 16)): bikes(*a)

def car_mesh(name, kind, mat, glass, black, rimm, lampw, lampr, plate):
    """lofted car body; +x is the front"""
    L, W, Hh, belt, rf, rr_, hood, tail = dict(sedan=(4.70, 1.83, 1.47, .90, (.95, -.05), (-1.20, -1.95), .98, 1.02), suv=(4.62, 1.86, 1.69, 1.02, (1.05, .20), (-1.85, -2.22), 1.08, 1.10), hatch=(4.20, 1.78, 1.50, .92, (1.0, .10), (-1.45, -2.02), .99, 1.0))[kind]
    m = MB(name); n = 44; xs = np.linspace(-L / 2, L / 2, n); wb = (-L * .29, L * .305); hw = W / 2; rw = .335 if kind != 'suv' else .36
    endf = lambda x: max(0., 1 - (abs(x) / (L / 2)) ** 7)
    def top(x):      # hood / deck line at the centre
        if x > rf[0]: u = (x - rf[0]) / (L / 2 - rf[0]); return belt + .09 - .06 * u - .20 * u ** 3.2
        if x < rr_[1]: u = (rr_[1] - x) / (L / 2 + rr_[1] + 1e-6); return belt + .12 - .10 * max(0, u) ** 2.5
        return belt + .09
    def sec(x):
        w = hw * (.86 + .14 * endf(x)) * (1 - .05 * (x / (L / 2)) ** 2); lo = .20 + .10 * (abs(x) / (L / 2)) ** 8; t = top(x); return [(w * .90, lo), (w * .985, lo + .12), (w, .55), (w * .985, .74), (w * .935, min(belt, t - .06)), (w * .80, t - .012), (w * .40, t + .012), (0, t + .018)]
    rows = [[(x, y, z) for y, z in sec(x)] for x in xs]
    for r, q in zip(rows, rows[1:]):
        for sg in (1, -1):
            for j in range(7): f = [r[j], q[j], q[j + 1], r[j + 1]]; f = [(a, sg * b, c) for a, b, c in f]; m.face(f[::-1] if sg > 0 else f, black if j == 0 else mat)
    for r, s_ in ((rows[0], 1), (rows[-1], -1)): p = [(a, b, c) for a, b, c in r] + [(a, -b, c) for a, b, c in r[::-1][1:]]; m.face(p[::s_], mat)
    # greenhouse
    z0 = belt; st = [(rf[0], z0 + .06, 0), (rf[1], Hh - .045, 1), ((rf[1] + rr_[0]) / 2, Hh, 1), (rr_[0], Hh - .05, 1), (rr_[1], z0 + .08, 0)]; hwb, hwt = hw * .93, hw * .70; half = [(x, (hwt if t else hwb * .97), z) for x, z, t in st]; bl = [(x, hwb, z0 - .01) for x, _, _ in st]
    for i in range(4):
        a, b = half[i], half[i + 1]
        for sg in (1, -1):
            c0, c1 = (a[0], 0, a[2] + .02), (b[0], 0, b[2] + .02); q = [(a[0], sg * a[1], a[2]), (b[0], sg * b[1], b[2]), c1, c0]; m.face(q if sg > 0 else q[::-1], glass if i in (0, 3) else mat)
            q = [(a[0], sg * bl[i][1], bl[i][2]), (b[0], sg * bl[i + 1][1], bl[i + 1][2]), (b[0], sg * b[1], b[2]), (a[0], sg * a[1], a[2])]; m.face(q[::-1] if sg > 0 else q, glass)
    for sg in (1, -1):
        for p, q, r in ((half[0], half[1], .040), (half[1], half[2], .040), (half[2], half[3], .040), (half[3], half[4], .045), ((-.12, hwb, z0), (-.16, hwt, Hh - .02), .035)): m.tube((p[0], sg * p[1], p[2]), (q[0], sg * q[1], q[2]), r, mat if r != .035 else black, 6)
        m.tube((rf[0], sg * hwb, z0 + .005), (rr_[1], sg * hwb, z0 + .005), .014, rimm, 4)
        x = rf[0] - .22; m.box(x - .07, x + .09, *sorted((sg * hw * .97, sg * (hw + .17))), z0 + .02, z0 + .16, mat, bottom=True); [m.box(x_, x_ + .16, *sorted((sg * hw * .995, sg * hw * 1.012)), .80, .825, rimm) for x_ in (.18, -.92)]
        for wx in wb:
            y1 = sg * (hw + .004); arch = [(wx + (rw + .065) * math.cos(t), y1, rw + (rw + .065) * math.sin(t)) for t in np.linspace(-.25, math.pi + .25, 22)]; m.face(arch[::1 if sg < 0 else -1], black); a = np.linspace(0, 2 * math.pi, 30)
            for t, u in zip(a, a[1:]): p, q = (wx + rw * math.cos(t), rw + rw * math.sin(t)), (wx + rw * math.cos(u), rw + rw * math.sin(u)); yo, yi = sg * (hw + .012), sg * (hw - .22); m.face([(p[0], yi, p[1]), (p[0], yo, p[1]), (q[0], yo, q[1]), (q[0], yi, q[1])], black); k = .70; pi, qi = (wx + (p[0] - wx) * k, rw + (p[1] - rw) * k), (wx + (q[0] - wx) * k, rw + (q[1] - rw) * k); m.face([(p[0], yo, p[1]), (q[0], yo, q[1]), (qi[0], yo, qi[1]), (pi[0], yo, pi[1])], black)
            for i in range(5):
                t = 2 * math.pi * i / 5; e = lambda r, d: (wx + r * math.cos(t + d), sg * (hw + .010), rw + r * math.sin(t + d)); m.face([e(.04, -.9), e(rw * .70, -.20), e(rw * .70, .20), e(.04, .9)], rimm)
            m.tube((wx, sg * (hw - .05), rw), (wx, sg * (hw + .015), rw), .055, rimm, 10)
        y0, y1 = sorted((sg * hw * .52, sg * hw * .86)); xf, xb = L / 2, -L / 2; m.box(xf - .16, xf + .008, y0, y1, .62, .76, lampw, bottom=True); m.box(xb - .008, xb + .16, y0, y1, .74, .90, lampr, bottom=True)
    m.box(L / 2 - .05, L / 2 + .010, -hw * .48, hw * .48, .56, .72, black, bottom=True); m.box(L / 2 - .05, L / 2 + .012, -hw * .75, hw * .75, .28, .42, black, bottom=True); [m.box(*sorted((x, x + s_ * .02)), -.22, .22, .44, .56, plate) for x, s_ in ((L / 2, 1), (-L / 2, -1))]; return m

def cars(E, camp, cS, R, bays):
    M = camp.M; glass = mat_plain('CarGlass2', (.012, .015, .018), .04, var=.02, coat=.8); black = mat_plain('CarBlack', (.012, .012, .013), .6); rimm = mat_plain('Rim', (.42, .43, .44), .28, .8, var=.05); lw = mat_plain('HeadLamp', (.62, .64, .66), .08, var=.03, coat=1.); lr = mat_plain('TailLamp', (.30, .012, .012), .15, var=.03, coat=1.); plate = mat_plain('PlateBlue', (.02, .09, .38), .4); P = []
    for i, (k, c) in enumerate((('sedan', (.62, .62, .60)), ('suv', (.014, .014, .016)), ('sedan', (.020, .020, .024)), ('suv', (.60, .60, .58)), ('hatch', (.24, .25, .27)), ('hatch', (.36, .022, .020)), ('sedan', (.30, .31, .32)), ('suv', (.045, .075, .16)))): o = car_mesh('Auto%d' % i, k, mat_plain('AutoPaint%d' % i, c, .22, .25, var=.03, coat=1.), glass, black, rimm, lw, lr, plate).build(cS, (0, 0, -300)); o.hide_render = True; P.append(o.data)
    w = np.array([.24, .16, .16, .16, .08, .05, .10, .05]); w /= w.sum(); put = lambda x, y, a, k=None: inst(P[int(RS.choice(8, p=w)) if k is None else k], cS, x, y, -.02, 1, rz=a, sc=(1, 1, 1))
    for x, y, a in bays: put(x, y, a)
    # removed illegally parked cars blocking library south steps/plaza (sfore) and cars off-road/too close to ringE trees
    for x, y, a, k in ((-28.4, -56.8, 2.45, 0), (-33.4, -52.6, 2.45, 1), (-51, -36.2, 2.35, 3), (-54.6, -32.6, 2.35, 2), (54.4, -32.4, .82, 3), (47, -39.4, .82, 6), (-60, 9, 1.9, 0), (-55.8, 24, 1.8, 3), (-50.6, 47.6, 1.4, 2), (60, 8.4, 2.05, 0)): put(x, y, a, k)
    for nm, sg, ts in (('west', 1, np.arange(-250, -210, 6.2)), ('east', -1, np.arange(-262, -212, 6.4))): [put(R[nm][0][0][0] + sg * 1.6 * (1 if nm == 'west' else -1) * -1, y + RS.normal(0, .3), math.pi / 2 * (1 if RS.random() < .8 else -1)) for y in ts if RS.random() < .5]
    # northW is a narrow 4.6 m road bordered by lawn: keep RS draws intact but do not park cars half on the grass/kerb
    for y in np.arange(100, 146, 6.4): RS.random()
    # traffic on city roads with minimum 9.5 m spacing per lane/direction (prevents ghosted/overlapping cars)
    _rt = np.random.default_rng(1808)
    _rs_keep = RS.bit_generator.state
    def _place_lane(pts_gen, rz_fn, n_target, min_d=9.5):
        placed_c = []
        for _ in range(n_target * 12):
            if len(placed_c) >= n_target: break
            x_, y_, a_ = pts_gen()
            if all(math.hypot(x_ - px, y_ - py) >= min_d for px, py in placed_c):
                placed_c.append((x_, y_)); inst(P[int(_rt.choice(8, p=w))], cS, x_, y_, -.02, 1, rz=a_, sc=(1, 1, 1))
    def _fx():
        x = _rt.uniform(-420, 520); l = int(_rt.integers(0, 2)); d = 1 if _rt.random() < .5 else -1; yc = float(np.interp(x, [-900, -300, 320, 900], [180, 181, 187, 190]))
        y = yc - d * (2.4 + 3.5 * l)
        if 240 < x < 268 and y > 192: x = 228.0  # keep clear of fuxue/kangshan corner street tree
        return x, y, (0 if d > 0 else math.pi)
    def _ks():
        y = _rt.uniform(-380, 330); l = int(_rt.integers(0, 2)); d = 1 if _rt.random() < .5 else -1; xc = float(np.interp(y, [-420, -305, -230, 1000], [236, 243, 258, 258]))
        x = xc + d * (2.4 + 3.4 * l)
        if -366 < y < -354 and x < 236: y = -345.0  # keep clear of South Campus east tree
        return x, y, (math.pi / 2 if d > 0 else -math.pi / 2)
    def _yp(): y = _rt.uniform(-280, 330); d = 1 if _rt.random() < .5 else -1; return -254 + d * (2.2 + 3.6 * int(_rt.integers(0, 2))), y, (math.pi / 2 if d > 0 else -math.pi / 2)
    _place_lane(_fx, None, 34); _place_lane(_ks, None, 26); _place_lane(_yp, None, 18)
    RS.bit_generator.state = _rs_keep
    return P

def planting(E, camp, cS, cV, R, onroad, inopen, grassg, lite):
    import os; q = float(os.environ.get('VEG', '1')); n = lambda v: int(v * q); bk, bp = E.bark, mat_plain('BarkPlane', (.225, .205, .155), .9, var=.5, scale=5, bump=.4, bscale=20); mk = lambda *a: make_tree(*a, cV)
    Lm = mat_leaf('LeafMaple', (.15, .016, .010), (.40, .075, .030), .40); Lp = mat_leaf('LeafPlane', (.115, .062, .018), (.34, .215, .060)); Ly = mat_leaf('LeafYellowGreen', (.13, .15, .018), (.50, .38, .035))
    GK = [mk('CGinkgo%d' % i, 'ginkgo', 211 + i, h, r, b, n(56000), .092, bk, E.Lg) for i, (h, r, b) in enumerate(((9.6, 2.9, 1.9), (11.2, 3.4, 2.1), (8.2, 2.6, 1.7)))]; GG = [mk('CGinkgoG%d' % i, 'ginkgo', 231 + i, h, r, 2.2, n(70000), .098, bk, m) for i, (h, r, m) in enumerate(((12.4, 3.5, E.Lgn), (14.2, 3.9, E.Lgn), (13., 3.6, Ly)))]
    BR = [mk('CBroad%d' % i, 'broad', 251 + i, h, r, b, n(62000), .135, bk, m) for i, (h, r, b, m) in enumerate(((13, 5.2, 2.8, E.Lb), (15, 5.8, 3.2, E.Lb), (11, 4.6, 2.4, Ly), (13.5, 5.4, 2.8, Ly)))]; PL = [mk('CPlane%d' % i, 'broad', 271 + i, h, r, 3.2, n(k), .165, bp, Lp) for i, (h, r, k) in enumerate(((14, 5.6, 48000), (15.5, 6.2, 52000), (13, 5.2, 26000)))]
    CO = [mk('CCedar%d' % i, 'cedar', 291 + i, h, r, .5, n(68000), .115, bk, E.Lc) for i, (h, r) in enumerate(((9.5, 3.3), (11.5, 3.7), (7.4, 2.7)))]; MP = [mk('CMaple%d' % i, 'maple', 311 + i, h, r, .3, n(17000), .085, bk, Lm) for i, (h, r) in enumerate(((4.4, 2.3), (3.7, 2.0)))]; NK = [mk('CBare%d' % i, 'broad', 331 + i, h, r, 2.6, n(k), .12, bk, Lp) for i, (h, r, k) in enumerate(((11, 4.0, 1500), (12.5, 4.4, 3800)))]
    TP = [topiary('CTopiary%d' % i, 351 + i, n(15000), bk, mat_leaf('LeafTopiary', (.028, .075, .012), (.075, .150, .022), .3)) for i in range(2)]
    E.protos = dict(BR=BR, GG=GG, CO=CO, PL=PL, GK=GK, MP=MP, NK=NK)
    BU, HE, FL, SH, GP, LS, LT = E.BU, E.HE, E.FL, E.SH, E.GP, E.LS, E.LT; pick = lambda a: a[int(RS.integers(len(a)))]; tree = lambda k, x, y, s=1.: inst(pick(k), cV, x, y, -.05, s * RS.uniform(.88, 1.12)); bush = lambda x, y, s, z=0.: inst(pick(BU), cV, x, y, z, s)
    fe = [inset(f, -2.6) for f in camp.foot]; bb = [(min(p[0] for p in f), max(p[0] for p in f), min(p[1] for p in f), max(p[1] for p in f)) for f in fe]; built = lambda x, y: any(a < x < b and c < y < d and inside((x, y), f) for f, (a, b, c, d) in zip(fe, bb))
    lib = lambda x, y: abs(x) + abs(y - 2) * 1.02 < 66 or (abs(x) < 34 and 40 < y < 70) or (y > 2 and abs(x) * .7031 + y * .7111 < 3.656 + 31.857 + 26.); sport = lambda x, y: (-240 < x < -128 and -280 < y < -92) or (-237 < x < -150 and -93 < y < -59) or (187 < x < 236 and 112 < y < 165)
    placed = []; CLR = [np.array(q, float) for q in (((38.6, -91.8), (28, -72)), ((-58, -70), (-52, -62)), ((-56.1, -60.7), (-75, -83)), ((10.6, 73), (-6, 86)))]; RCL = (6., 4.2, 6., 5.)
    def free(x, y, m=1.6, mind=0.): return not ((17 < x < 37 and -104 < y < -66) or lib(x, y) or sport(x, y) or built(x, y) or onroad(np.array([x, y]), m) or inopen((x, y)) or any(dist(np.array([x, y]), q) < r_ for q, r_ in zip(CLR, RCL))) and all((x - a) ** 2 + (y - b) ** 2 > mind ** 2 for a, b in placed)
    def put(k, x, y, s=1.): placed.append((x, y)); tree(k, x, y, s)
    # pool avenue: cedars nearest to the water, tall ginkgos and scholar trees behind (p13_00, p13_02)
    for i, y in enumerate(np.arange(-186, -104, 7.4)):
        for sg in (-1, 1):
            put(CO if y > -120 or i == 0 else (GG, GG, BR)[(i + (sg > 0)) % 3], sg * 18.6 + RS.normal(0, .25), y + RS.normal(0, .3), .84 if y > -120 or i == 0 else .96); put((CO, GG, BR)[i % 3], sg * (24.4 + RS.normal(0, .4)), y + 3.6 + RS.normal(0, .5), 1.12); put(BR if i % 2 else PL, sg * (30.6 + RS.normal(0, .5)), y + RS.normal(0, .8), 1.10); sg < 0 and put(PL if i % 2 else GG, -37.2 + RS.normal(0, .4), y + 3.4, .98)
    for y in np.arange(-184, -106, 11.4):
        for sg in (-1, 1): hedge(E, cV, sg * 15.5, y + 2.0, sg * 15.5, y + 8.4, 1.0, .75)
    # plaza rows: single inner row on each side with flush tree pits (shifted clear of Dorm2 wall)
    pl = MB('PlazaPlanters')
    for y in np.arange(-259, -206, 8.6):
        for x in (-20, 17.5):
            put(NK, x, y, .92)
            pl.box(x - 1.05, x + 1.05, y - 1.05, y + 1.05, -.03, .015, E.granite, E.soil)
    for x in np.arange(-26, 27, 6.5):
        if abs(x) > 6.8: put(CO, x, -199.2, .62)
    pl.build(cS)
    # north lawn: cedars in two rows on each side, box hedges, flower swirl
    for y in np.arange(88, 147, 8.2):
        for x in (-28.4, -33.0, 29.4, 34.0):
            if free(x, y, .5): put(CO, x + RS.normal(0, .4), y + RS.normal(0, .6) + (4 if abs(x) > 31 else 0), 1.02)
    for x in (-25.4, 26.4): hedge(E, cV, x, 86.5, x, 147, 1.0, .7)
    def curve(P, w, h, me, z=.10):
        P, s = resample(np.array(P), .62); d = np.gradient(P, axis=0)
        for p, t in zip(P, d): inst(me, cV, *p, z, 1, rz=math.atan2(t[1], t[0]), sc=(.72, w, h * RS.uniform(.92, 1.08)))
    # flower bed, green square with rock
    hedge(E, cV, -13., -100.65, 13., -100.65, 7.0, .50, FL, z=.36)
    for _ in range(24): bush(RS.uniform(-12, 12), RS.uniform(-103.6, -97.7), RS.uniform(.6, 1.), .38)
    for x, y in ((-9, -72.8), (9, -72.8), (-9, -90.6), (9, -84.6)): bush(x, y, 1.9, .1)
    for x in (-7.6, -1, 8.2): bush(x, -67.4 + .2, 1.7)
    curve([(4.0 * math.cos(t), -78.3 + 4.0 * math.sin(t)) for t in np.linspace(0, 6.283, 40)], 1.3, .6, HE); curve([(2.5 * math.cos(t), -78.3 + 2.5 * math.sin(t)) for t in np.linspace(0, 6.283, 30)], .8, .32, FL); [bush(1.1 * math.cos(t), -78.3 + 1.1 * math.sin(t), 1.5, .1) for t in (.4, 2.5, 4.6)]      # evergreen ring seen on the satellite image
    # beds and trees around the library ring, following the autumn photos p00_09 / p00_03
    for x, y, k, s in ((-29, -80, GK, 1.05), (-35, -72, MP, 1.1), (-40.5, -76, GK, 1.), (-34, -88, CO, .9), (-46, -72, MP, 1.1), (-24.4, -87.6, CO, .8), (71, -40, GK, 1.), (76, -30, MP, 1.), (82, -46, PL, .9), (-70, -78, MP, 1.15), (-66, -84.5, MP, 1.05), (-90, -73.5, GK, 1.), (-73.5, -66, BR, .8)):
        if free(x, y, .8): put(k, x, y, s)
    # south-east garden: positions triangulated from photo p00_09 (solved camera, rms 1 px) and checked against p08_03
    for x, y, k, s in ((27.0, -67.5, GK, .84), (26.5, -71.7, MP, .84), (26.3, -74.4, MP, .92), (19.3, -78.0, GK, 1.2), (20.4, -74.2, NK, .70), (31.9, -67.9, CO, .84), (34.7, -72.0, GG, .95), (46.6, -58.6, GK, .96), (56.2, -62.2, CO, .85), (61.5, -72.0, GG, 1.0), (47.6, -72.6, MP, 1.05), (44.6, -76.6, GK, .95)): placed.append((x, y)); tree(k, x, y, s)
    for t, d in ((6.6, 12.4), (10.8, 11.0)): tree(MP, -79.94 - .743 * t + .669 * d, -87.17 + .669 * t + .743 * d, 1.15)
    for x, y, s in ((45.4, -63.2, 1.8), (24.6, -69.6, 2.0), (40.6, -72.6, 1.5), (-41, -66, 1.7), (-38, -64, 1.5)):
        if free(x, y, .3): bush(x, y, s)
    hedge(E, cV, -26, -71.6, -33, -66.4, 1.6, .75); hedge(E, cV, 30.9, -80.6, 24.8, -76.4, 3.8, .78); hedge(E, cV, 35.4, -87.6, 27., -81.8, 2.4, .5)
    # topiary row and ball bushes along the fitness hall (p01_14)
    for i, x in enumerate(np.arange(-104, -49, 4.4)): abs(x + 81.6) > 4 and put(TP, x, -191.0, 1.05); abs(x + 81.6) > 5 and bush(x + 2.1, -191.6, 1.35 + .3 * (i % 2))
    for x, y in ((-68.8, -112.4), (-60.6, -104.4), (-71.6, -94.2)): tree(MP, x, y, 1.1)
    # row trees along the roads
    for nm, step, sides, kinds, s in (('west', 7.2, (1, -1), (PL, GG, BR, BR), .95), ('east', 7.2, (1, -1), (BR, GG, PL), .95), ('ringE', 7.0, (1,), (GK, GK, GK), .98), ('ringW', 7.0, (-1,), (GK, GK, GK), .98), ('gymroad', 7.4, (1, -1), (BR, BR), .9), ('canteen', 7.6, (1, -1), (GK, BR), .8), ('student', 7.4, (1, -1), (GG, PL), .75), ('dormE', 7.2, (1, -1), (BR, GK), .8), ('staff', 7.4, (1, -1), (GK, PL), .9), ('chem', 7.6, (1, -1), (BR, PL), .85), ('northE', 7.6, (1, -1), (CO, BR), .9), ('perim', 7.6, (1, -1), (BR, PL), .95), ('scienceB', 7.4, (1, -1), (BR, GG), .9), ('petro', 7.4, (1, -1), (GK, BR), .8), ('northW', 7., (1,), (CO, CO), .9), ('scienceW', 7., (1, -1), (BR,), .7)):
        P, _, w = R[nm][:3]; N, _ = normals(P); stp = max(1, int(step / 1.5))
        for sg in sides:
            for j, i in enumerate(range(2, len(P) - 2, stp)):
                p = P[i] + N[i] * sg * (w / 2 + 2.1) + RS.normal(0, .25, 2)
                if free(*p, .9, 4.6) and not (nm == 'ringW' and math.dist(p, (-66.0, -32.5)) < 2.2): put(kinds[(j + (sg > 0)) % len(kinds)], *p, s)
    # free planting in the remaining green areas
    def scatter(x0, x1, y0, y1, dens, kinds, mind=5., s=1., m=1.5):
        cnt, k = int((x1 - x0) * (y1 - y0) * dens), 0
        for _ in range(cnt * 7):
            if k >= cnt: break
            x, y = RS.uniform(x0, x1), RS.uniform(y0, y1)
            if free(x, y, m, mind): put(kinds[int(RS.integers(len(kinds)))], x, y, s); k += 1
    mix = [BR, BR, GG, GK, CO, PL]; scatter(-60, -20, -110, -60, .013, [PL, GK, MP, CO, GG], 5.); scatter(20, 75, -110, -60, .011, [PL, GK, MP, CO, GG], 5.); scatter(66, 104, -60, 50, .013, [PL, GK, BR, CO, GG]); scatter(-100, -66, -70, 15, .013, [PL, BR, GK, CO]); scatter(-240, -100, -34, 160, .0075, mix); scatter(120, 236, -34, 130, .009, mix); scatter(100, 236, -140, -34, .009, mix); scatter(-104, 110, -256, -214, .010, [BR, NK, PL, GG], 5.5); scatter(-240, -20, 140, 168, .013, [CO, PL, BR, GK]); scatter(28, 240, 100, 170, .010, [CO, PL, BR, GK]); scatter(-108, -20, -282, -262, .016, [PL, BR, GK]); scatter(22, 230, -282, -262, .016, [PL, BR, GK]); scatter(110, 240, -262, -140, .006, mix); scatter(-240, 236, -480, -300, .0045, mix); scatter(-236, -128, -282, -264, .010, [BR, CO, PL])
    # street trees of the four city roads (skip trees too close to already-placed campus trees)
    for a, b, step in (((-600, 167.0), (-30, 170.4), 7.4), ((32, 171.), (640, 175.), 7.4), ((-600, 194.6), (640, 202.), 7.6), ((-265.5, 700), (-265.5, -700), 8.), ((-242.6, 165), (-242.6, -276), 7.4), ((271, 700), (271, -225), 8.), ((246.2, 640), (246.2, -140), 7.8), ((-236, -299.5), (232, -299.5), 7.4), ((-236, -280.0), (-24, -280.0), 7.4), ((25, -280.), (230, -280.), 7.4)):
        a, b = np.array(a, float), np.array(b, float); k = int(np.linalg.norm(b - a) / step)
        for i in range(k + 1):
            p = a + (b - a) * i / k + RS.normal(0, .3, 2)
            if not built(*p) and all((p[0] - qx) ** 2 + (p[1] - qy) ** 2 > 1.8 ** 2 for qx, qy in placed):
                placed.append((float(p[0]), float(p[1]))); tree((BR, PL, BR, GG)[i % 4], *p, .92)
    # hedges between roads and buildings, bushes at house corners
    for nm, sg in (('ringE', 1), ('ringW', -1), ('west', -1), ('canteen', -1), ('staff', 1), ('chem', 1), ('scienceB', 1), ('gymroad', 1)):
        P, _, w = R[nm][:3]; N, _ = normals(P); Q = P + N * sg * (w / 2 + .85)
        for i in range(2, len(P) - 7, 7):
            a, b = Q[i], Q[i + 5]; c = (a + b) / 2
            if all(not (built(*p) or onroad(p, .25) or inopen(p) or sport(*p)) for p in (a, b, c)): hedge(E, cV, *a, *b, .9, .62)
    for f in camp.foot:
        if not (-125 < f[0][0] < 235 and -275 < f[0][1] < 165): continue
        for i in range(len(f)):
            a, b = np.array(f[i], float), np.array(f[(i + 1) % len(f)], float); L = np.linalg.norm(b - a)
            if L < 9: continue
            d = (b - a) / L; nn = np.array([d[1], -d[0]])
            for t in np.arange(2.2, L - 2, 3.1):
                p = a + d * t + nn * RS.uniform(1.5, 2.1)
                if RS.random() < .62 and not (-111 < p[0] < -44 and -195 < p[1] < -190) and not (onroad(p, .5) or inopen(p) or sport(*p) or any(inside(p, g_) for g_ in camp.foot)): inst(pick(SH), cV, *p, -.03, RS.uniform(.55, .9)) if RS.random() < .6 else bush(*p, RS.uniform(.8, 1.4))
    # grass blades near the ground cameras, fallen leaves
    def gs(x0, x1, y0, y1, z=-.06, ok=lambda x, y: True, d=1.):
        good = lambda x, y, h: all(ok(x + a, y + b) and not onroad((x + a, y + b), .24) and not any(inside((x + a, y + b), f_) for f_ in near) for a, b in ((0, 0), (-h, -h), (h, -h), (h, h), (-h, h)))
        near = [f_ for f_, (a, b, c, d) in zip(camp.foot, bb) if a < x1 + 1 and b > x0 - 1 and c < y1 + 1 and d > y0 - 1]; put_ = lambda x, y, s: inst(pick(GP), cV, x, y, z, 1, rz=int(RS.integers(4)) * math.pi / 2, sc=(s, s, RS.uniform(.75, 1.15)))
        for x in np.arange(x0 + 1, x1, 2):
            for y in np.arange(y0 + 1, y1, 2):
                if good(x, y, .97): put_(x, y, 1.)
                else: [put_(x + a, y + b, .5) for a in (-.5, .5) for b in (-.5, .5) if good(x + a, y + b, .47)]      # half-size tufts along edges
    out = lambda x, y: not inopen((x, y)); gs(-39.5, -13, -196, -104, ok=out); gs(13, 35.5, -196, -104, ok=out); gs(-10, 10, -92, -72, .145); gs(16, 76, -106, -44, ok=lambda x, y: out(x, y) and not lib(x, y)); gs(-62, -16, -106, -44, ok=lambda x, y: out(x, y) and not lib(x, y)); gs(-36, -22, 86, 148, ok=out); gs(22, 36, 86, 148, ok=out); gs(-108, -46, -193.4, -188.9); gs(66, 96, -40, 40, ok=lambda x, y: not lib(x, y)); gs(-76, -46, -128, -92, ok=out); gs(-48, -39, 64, 112, ok=out)
    def litterf(x0, x1, y0, y1, d, z=-.05, dense=False, ok=lambda x, y: True):
        for x in np.arange(x0 + 1, x1, 2):
            for y in np.arange(y0 + 1, y1, 2):
                if RS.random() < d and ok(x, y) and not lib(x, y): inst(pick(LT if dense else LS), cV, x, y, z, 1, rz=RS.uniform(0, 6.28), sc=(1, 1, 1))
    litterf(-39, -13, -196, -104, .85, -.045, True); litterf(13, 36, -196, -104, .85, -.045, True); litterf(-16, 16, -196, -66, .35, .001, ok=lambda x, y: abs(x) > 5); litterf(22, 78, -106, -30, .75, -.02, ok=lambda x, y: not (x < 28 and y > -52)); litterf(-64, -22, -106, -30, .75, -.02, ok=lambda x, y: not (x > -28 and y > -52)); litterf(-46, -38, -280, -100, .6, -.03); litterf(35, 42, -280, -100, .6, -.03); litterf(-108, -46, -202, -190, .4, -.03); litterf(-36, 36, -268, -202, .3, -.012, ok=lambda x, y: math.hypot(x - KC[0], y - KC0[1]) > 7.5); litterf(150, 233, -166, -132, .15, -.02); litterf(-21, 21, 60, 150, .10, -.012); litterf(26, 74, -100, -60, .5, -.045, True)
    # surgical zero-RNG-drift cleanup: scienceB parking bay, wall-clipping crowns, tree-in-lamp & overlapping pairs
    _wall_bad = ((146.2, 25.7), (-122.0, 55.3), (-116.4, 40.5), (201.8, 103.6), (155.9, 34.5), (-47.3, -119.1), (-132.1, 54.5), (-158.3, 54.6), (173.3, 89.8), (-176.0, 36.1), (159.0, 88.9), (-153.3, -27.8), (-217.7, 49.6), (136.6, 64.7), (94.6, -267.9), (-242.7, 98.1),
                 (-37.8, -268.1), (-162.6, 77.0), (-188.1, 35.5), (123.6, 22.9), (-120.4, -10.3), (-130.3, 54.8), (215.3, 32.5), (169.5, 92.0), (120.5, 46.8), (136.1, -86.6), (84.5, -266.6), (136.7, 14.6), (72.2, -248.1),
                 (-126.0, -319.0))
    _lamps = [o.location[:2] for o in cS.objects if o.type == 'MESH' and o.data.name == 'LampStreet' and not o.hide_render]
    for _o in list(cV.objects):
        if _o.type == 'MESH' and _o.data.name[:2] in ('CG', 'CB', 'CP', 'CC', 'CM'):
            _p = _o.location[:2]
            if ((-194.5 < _p[0] < -115.5 and 25.0 < _p[1] < 34.5)
                    or any(math.dist(_p, _q) < 0.85 for _q in _wall_bad)
                    or any(math.dist(_p, _l) < 1.8 for _l in _lamps)):
                bpy.data.objects.remove(_o)
    # remove 3 legacy build.py Broad trees colliding with Z2 SE5/SE6 east wing
    for _o in list(E.cVeg.objects):
        if _o.type == 'MESH' and any(math.dist(_o.location[:2], _q) < 1.0 for _q in ((221.4, -321.4), (221.5, -329.0), (222.0, -351.9))):
            bpy.data.objects.remove(_o)

def topiary(name, seed, nleaf, bark, leafmat):
    """clipped umbrella crown on a clear stem (p01_14)"""
    from kit import _tubes
    g = np.random.default_rng(seed); a = g.uniform(0, 2 * math.pi, nleaf); c = g.uniform(-1, 1, nleaf); q = np.sqrt(1 - c * c); lump = 1 + .10 * np.sin(3 * a + seed) + .07 * np.sin(5 * a + 4 * c); r = lump * g.uniform(.72, 1., nleaf) ** .5; P = np.stack([1.55 * r * q * np.cos(a), 1.55 * r * q * np.sin(a), 2.42 + .60 * r * c], 1)
    o = np.array([.06, .03, 1.75]); segs = [(np.zeros(3), np.array([.08, -.02, .9]), .085, .07), (np.array([.08, -.02, .9]), o, .07, .06)] + [(o, np.array([.95 * math.cos(t), .95 * math.sin(t), 2.4 + .2 * math.sin(3 * t)]), .04, .015) for t in np.arange(0, 6.28, .7)]
    v = g.normal(0, 1, (nleaf, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; w = np.cross(v, g.normal(0, 1, (nleaf, 3))); w /= np.linalg.norm(w, axis=1)[:, None]; s = .036 * g.uniform(.7, 1.4, (nleaf, 1)); lv = np.stack([P - v * s * 1.5, P + w * s, P + v * s * 1.5, P - w * s], 1).reshape(-1, 3); V, F = _tubes(segs, 7)
    me = bpy.data.meshes.new(name); me.from_pydata(V + lv.tolist(), [], F + (np.arange(nleaf * 4).reshape(-1, 4) + len(V)).tolist()); me.materials.append(bark); me.materials.append(leafmat); me.polygons.foreach_set('material_index', [0] * len(F) + [1] * nleaf); me.attributes.new('rnd', 'FLOAT', 'FACE').data.foreach_set('value', np.concatenate([np.zeros(len(F)), g.random(nleaf)]).astype(np.float32)); me.update(); return me

def hedge(E, cV, x0, y0, x1, y1, w, h, me=None, z=0.):
    a, b = np.array([x0, y0], float), np.array([x1, y1], float); L = np.linalg.norm(b - a); m = max(1, round(L / 1.2)); k = max(1, round(w / 1.2)); r = math.atan2(*(b - a)[::-1]); nn = np.array([-(b - a)[1], (b - a)[0]]) / L
    for i in range(m):
        for j in range(k): c = a + (b - a) * (i + .5) / m + nn * (w / k * (j + .5) - w / 2); inst(me or E.HE, cV, *c, z, 1, rz=r, sc=(L / m, w / k, h * RS.uniform(.92, 1.08)))

def cameras(E):
    look = E.look; C = bpy.data.objects; import campus_ws; campus_ws.cameras(E)
    look('Campus_Aerial_SE', (330, -395, 215), (12, -62, 0), 32); look('Campus_Aerial_South', (-8, -385, 118), (4, -40, 6), 27); look('Campus_Aerial_North', (-105, 262, 96), (28, -30, 5), 27)
    o = look('Campus_Map', (0, 0, 0), (0, 0, -1), 50, (1900, 1140)); ce, el = np.array([8., -62., 0.]), math.radians(37.5); d = np.array([.669 * math.cos(el), -.743 * math.cos(el), math.sin(el)]); from mathutils import Vector      # parallel projection like the official map
    o.location = Vector(ce + d * 900); o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); o.data.type = 'ORTHO'; o.data.ortho_scale = 715.
    up = lambda n, p, az, pitch, lens, size: look(n, p, (p[0] + math.sin(math.radians(az)) * math.cos(math.radians(pitch)), p[1] + math.cos(math.radians(az)) * math.cos(math.radians(pitch)), p[2] + math.sin(math.radians(pitch))), lens, size)
    up('Campus_Pool', (0., KC[1] - 8.74 * campus_sp.KS, 1.65), -.12, 5.96, 30.4, (1500, 1000)); up('Campus_NorthLawn', (13.534, 87.532, 1.66), -94.67, 8.585, 28.49, (1500, 906)); look('Campus_LibraryNorth', (15.5, 97.5, 2.0), (-1.2, 52, 9.6), 27, (1500, 1000)); look('Campus_PoolSteps', (8.6, -141.5, 1.75), (-1.2, -110., 3.4), 27, (1500, 1000)); look('Campus_LibraryTop', (0., -58., 92.), (0., .5, 14.), 34, (1500, 1300)); look('Campus_Fountain', (7.6, -157., 1.65), (-2.4, -135., .75), 30, (1500, 1000)); up('Campus_Corridor', (33.5, -27.5, 2.3), -20, 6, 26, (1500, 1000)); up('Match_drone222', (-1.882, 129.176, 28.226), 179.6, 1.15, 27.72, (1600, 900)); up('Match_drone236', (.328, 159.905, 6.997), 179.54, .63, 27.72, (1600, 900)); up('Campus_Gym', (-56.1, -60.7, 1.6), 226, 16.9, 32.3, (1500, 1000)); up('Campus_TowerA', (187., -84, 27), 176, 3.4, 26, (1500, 1000)); look('Campus_Towers_SW', (-6, -334, 38), (112, -226, 27), 30)
    look('Campus_Ginkgo', (-58.5, -70.5, 1.5), (-30, -40, 5.2), 27, (1500, 930)); up('Campus_Autumn', (34.6, -79.9, 1.6), -50.3, 12.6, 22.1, (1500, 1000)); look('Campus_Track', (-218, -262, 7.5), (-140, -150, 6), 25); look('Campus_Fitness', (-48.6, -196.6, 1.6), (-90, -189.4, 3.7), 28, (1500, 810)); look('Campus_GymRoof', (-22, -152, 27), (-93, -106, 21), 34); look('Campus_Plaza', (.6, -262, 1.7), (-.6, -200, 5.6), 25)
    for k, v in (('Campus_Gym', .1), ('Campus_Ginkgo', .15), ('Campus_NorthLawn', .15), ('Campus_TowerA', .85), ('Campus_Autumn', .3), ('Campus_Fitness', .6), ('Campus_Pool', .55)): C[k]['ev'] = v
