# South plaza of the library campus: paving, screen, planter seats, willows, the road between plaza and pool, both side roads. TRUE metres.
# Called at the very end of campus_s.build_site(), after campus_gd. Own random numbers only.
# Evidence: campus walk BV1V5hk6QEc5 05:22-06:06 (one standpoint, solved: (7.7, -222.5), eye 1.6 m, 23.6 mm; the length of a parked car and the ground
# plane agree within 5 %) and the Esri images 2022-06-29 / 2024-01-18 / 2025-04-24 / 2026-08-05 (scale checked against longitude and latitude, < .4 % off).
# 推测: two planters hidden behind the screen, the back of the screen, species of the trees beside the dormitory ends, the side roads north of y = -205.
import bpy, math, numpy as np
from mathutils import Matrix
from kit import mat_leaf, inst
from kit2 import *
from campus_b import inside
KS = 1 / 1.1826      # the sculpture was solved in the old, 18 % too large unit: slab 11.3 m wide on the images, piers 4.8 m high in the video
LIFT = .24           # its slab stands above the road
YR0, YR1 = -204.5, -196.6      # road between plaza and sculpture
XP = 30.7                      # half width of the paving
PLAZA = [(-XP, YR0), (-XP, -250.), (-20.4, -250.), (-14.3, -255.5), (-14.3, -268.), (-20., -268.), (-20., -284.), (21., -284.), (21., -268.), (14.3, -268.), (14.3, -255.5), (20.4, -250.), (XP, -250.), (XP, YR0)]
PLANT = [(-28.4, -26.), (-23.9, -21.5), (-19.2, -16.8), (-14.5, -12.1), (-9.9, -7.5), (-5.8, -3.4), (-1.8, .6), (2.3, 4.6), (7.4, 9.7), (15.8, 20.8), (22.6, 25.4)]; PY = (-207.3, -204.8)
WILLOW = [(-19., -245.6), (-6.3, -245.6), (6.4, -245.6), (18.6, -245.2)]; WILLOW_W = (-39.7, -211.)
SX, SW, SY, SZ0, SZ1 = -1.2, 9.6, -211.35, 1.12, 6.45      # screen: centre, width, face, bottom, top


def key_matrix(kc): return Matrix.Translation((kc[0], kc[1], LIFT)) @ Matrix.Scale(KS, 4) @ Matrix.Translation((-kc[0], -kc[1], 0))


def make_willow(name, seed, h, rad, bark, leafmat, strands=1650):
    """垂柳: short leaning trunk, a few arching limbs, long hanging shoots with narrow leaves"""
    from kit import _tubes
    g = np.random.default_rng(seed); segs, tips = [], []; lean = g.uniform(-.13, .13, 2); fork = 2.5 + g.uniform(-.2, .3); r0 = .034 * h
    P = [np.array([lean[0] * z + .06 * math.sin(2 * z), lean[1] * z, z]) for z in np.linspace(0, fork, 6)]
    for i, (a, b) in enumerate(zip(P, P[1:])): segs.append((a, b, r0 * (1.28 if i == 0 else 1.06 - .03 * i), r0 * (1.03 - .03 * i)))
    def limb(p, d, L, r, lv):
        n = 7; st = L / n; d = d / np.linalg.norm(d)
        for i in range(n):
            d = d + g.normal(0, .10, 3) + np.array([0, 0, .03 if lv == 0 else -.035 * i / n]); out = np.array([p[0], p[1], 0.]); d = d + out / (np.linalg.norm(out) + 1.) * .05; d /= np.linalg.norm(d)
            if math.hypot(p[0], p[1]) > rad * .80: d = d * (.7, .7, 1.) + np.array([0, 0, -.12]); d /= np.linalg.norm(d)
            if p[2] > h * .93: d[2] = min(d[2], -.05)
            q = p + d * st; ra, rb = r * (1 - .72 * i / n), r * (1 - .72 * (i + 1) / n); segs.append((p, q, ra, rb)); p = q
            if lv >= 1 and i >= 1 or i >= 4: tips.append((p.copy(), d.copy(), lv + i / n))
            if lv < 3 and i >= (2 if lv == 0 else 1) and g.random() < (1. if lv == 0 else .84):
                a = g.uniform(0, 6.283); s = np.array([math.cos(a), math.sin(a), g.uniform(-.1, .5)]); limb(p.copy(), d * .8 + s * .85, L * g.uniform(.42, .62), rb * .62, lv + 1)
    a0 = g.uniform(0, 6.283); k = 5
    for i in range(k): a = a0 + 6.283 * i / k + g.normal(0, .2); e = g.uniform(.85, 1.6); limb(P[-1], np.array([math.cos(a), math.sin(a), e]), (h - fork) * g.uniform(.74, .92), r0 * .56, 0)
    w = np.array([.25 + t[2] for t in tips]); w /= w.sum(); C, D = [], []
    for j in g.choice(len(tips), strands, p=w):
        p, d, _ = tips[j]; p = p + g.normal(0, .10, 3); a = g.uniform(0, 6.283); v = np.array([math.cos(a), math.sin(a), .15]) * .5 + d * .5; floor = g.uniform(1.9, 4.2); L = min(g.uniform(1.4, 5.2), max(.8, p[2] - floor + .5)); n = max(4, int(L / .24)); pts = [p]
        for i in range(n):
            v = v * .74 + np.array([0, 0, -1.]) * .26 + g.normal(0, .035, 3); v /= np.linalg.norm(v); pts.append(pts[-1] + v * L / n)
        for a_, b_ in zip(pts, pts[1:]): segs.append((a_, b_, .0055, .004))
        pts = np.array(pts); m = int(L / .034); t = np.sort(g.uniform(.05, 1, m)) * n; i = np.minimum(t.astype(int), n - 1); f = (t - i)[:, None]; C.append(pts[i] * (1 - f) + pts[i + 1] * f); D.append(pts[i + 1] - pts[i])
    C, D = np.concatenate(C), np.concatenate(D); D /= np.linalg.norm(D, axis=1)[:, None]; M = len(C); ax = D * .8 + g.normal(0, .42, (M, 3)); ax /= np.linalg.norm(ax, axis=1)[:, None]; by = np.cross(ax, g.normal(0, 1, (M, 3))); by /= np.linalg.norm(by, axis=1)[:, None]
    ln = g.uniform(.10, .17, (M, 1)); wd = .0145; lv = np.stack([C, C + ax * ln * .45 + by * wd, C + ax * ln, C + ax * ln * .45 - by * wd], 1).reshape(-1, 3); V, F = [], []
    for grp, sd in (([x for x in segs if x[2] > .05], 10), ([x for x in segs if .008 < x[2] <= .05], 5), ([x for x in segs if x[2] <= .008], 3)):
        if grp: v, f = _tubes(grp, sd); k = len(V); V += v; F += [tuple(i + k for i in q) for q in f]
    me = bpy.data.meshes.new(name); me.from_pydata(V + lv.tolist(), [], F + (np.arange(M * 4).reshape(-1, 4) + len(V)).tolist()); me.materials.append(bark); me.materials.append(leafmat)
    me.polygons.foreach_set('material_index', [0] * len(F) + [1] * M); me.polygons.foreach_set('use_smooth', [True] * len(F) + [False] * M); me.attributes.new('rnd', 'FLOAT', 'FACE').data.foreach_set('value', np.concatenate([np.zeros(len(F)), g.random(M)]).astype(np.float32)); me.update(); return me


def plinth(cS):
    """slab of the sculpture: a hand's breadth above the road, brick red kerb, rounded southern corners, sloping down to the pool walk"""
    from campus_s import KC
    m = MB('KeyPlinth'); kb = mat_plain('KeyKerb', (.20, .105, .082), .7, var=.25, scale=3., bump=.15, bscale=40); slab = bpy.data.materials['KeySlab']; w, y0, y1, r, z = 5.8, KC[1] - 4.3, KC[1] + 3.0, 1.35, LIFT + .002
    arc = lambda cx, a0, a1, e=0.: [(cx + (r - e) * math.cos(t), y0 + r + (r - e) * math.sin(t)) for t in np.linspace(a0, a1, 9)]
    ring = lambda e: [(-w + e, y1)] + arc(-w + r, math.pi, 1.5 * math.pi, e) + arc(w - r, 1.5 * math.pi, 2 * math.pi, e) + [(w - e, y1)]
    o, i = ring(0.), ring(.16); m.face([(*p, z) for p in i], slab)
    for a, b, c, d in zip(o, o[1:], i[1:], i): m.face([(*a, z + .015), (*b, z + .015), (*c, z + .015), (*d, z + .015)], kb); m.face([(*a, -.05), (*b, -.05), (*b, z + .015), (*a, z + .015)], kb); m.face([(*d, z + .015), (*c, z + .015), (*c, z), (*d, z)], kb)
    y2 = y1 + 1.3; m.face([(-w, y1, z), (w, y1, z), (w, y2, -.006), (-w, y2, -.006)], slab)
    for s in (-1, 1): q = [(s * w, y1, -.05), (s * w, y2, -.05), (s * w, y2, -.006), (s * w, y1, z + .015)]; m.face(q if s > 0 else q[::-1], kb)
    m.build(cS)


def screen(E, cS):
    import campus_z1
    st = mat_plain('SP_Steel', (.50, .515, .53), .34, .75, var=.06, scale=1.5); wh = mat_plain('SP_White', (.60, .61, .61), .42, .05, var=.08, scale=1.2); dk = mat_plain('SP_Dark', (.030, .031, .033), .55, .3, var=.15); led = mat_plain('SP_Led', (.050, .053, .061), .58, var=.05, scale=.4); red = mat_plain('SP_Red', (.42, .016, .030), .45, var=.04)
    m = MB('PlazaScreen'); x0, x1, f, b = SX - SW / 2, SX + SW / 2, SY, SY + .80; t = .17
    m.box(x0 + .02, x1 - .02, f + .10, b, SZ0 + .02, SZ1 - .02, dk, bottom=True)
    for a, c, d, e in ((x0, x1, SZ0, SZ0 + t), (x0, x1, SZ1 - t, SZ1), (x0, x0 + t, SZ0 + t, SZ1 - t), (x1 - t, x1, SZ0 + t, SZ1 - t)): m.box(a, c, f, f + .16, d, e, st, bottom=True)
    m.face([(x0 + t, f + .035, SZ0 + t), (x1 - t, f + .035, SZ0 + t), (x1 - t, f + .035, SZ1 - t), (x0 + t, f + .035, SZ1 - t)], led, [(0, 0), (SW - 2 * t, 0), (SW - 2 * t, SZ1 - SZ0 - 2 * t), (0, SZ1 - SZ0 - 2 * t)])
    for i in range(1, 5): x = x0 + SW * i / 5; [m.box(x - .006, x + .006, f - .002, f, z, z + t, dk, bottom=True) for z in (SZ0, SZ1 - t)]      # joints of the frame
    for i in range(1, 3): z = SZ0 + (SZ1 - SZ0) * i / 3; [m.box(x, x + t, f - .002, f, z - .006, z + .006, dk, bottom=True) for x in (x0, x1 - t)]
    for i in range(1, 3): m.box(x0 + .02, x1 - .02, b, b + .03, SZ0 + (SZ1 - SZ0) * i / 3 - .03, SZ0 + (SZ1 - SZ0) * i / 3 + .03, st, bottom=True)
    # crest: stepped white housing with the emblem in the middle
    def cap(a, c, h, r, d0=.05, d1=.62):
        q = [(a, SZ1)] + [(a + r - r * math.cos(t_), SZ1 + h - r + r * math.sin(t_)) for t_ in np.linspace(0, math.pi / 2, 7)] + [(c - r + r * math.sin(t_), SZ1 + h - r + r * math.cos(t_)) for t_ in np.linspace(0, math.pi / 2, 7)] + [(c, SZ1)]
        m.face([(x, f + d0, z) for x, z in q[::-1]], wh); m.face([(x, f + d1, z) for x, z in q], wh)
        for (xa, za), (xb, zb) in zip(q, q[1:]): m.face([(xa, f + d0, za), (xb, f + d0, zb), (xb, f + d1, zb), (xa, f + d1, za)], wh)
    cap(SX - 1.55, SX - .60, .48, .12, .08); cap(SX + .60, SX + 1.55, .48, .12, .08); cap(SX - .72, SX + .72, 1.16, .17)
    cx, cz, y = SX, SZ1 + .62, f + .035; R = .36
    for i in range(36): a, c = 6.283 * i / 36, 6.283 * (i + 1) / 36; m.tube((cx + R * math.cos(a), y, cz + R * math.sin(a)), (cx + R * math.cos(c), y, cz + R * math.sin(c)), .011, red, 5)
    for s in (-1, 1):      # two interlocked strokes
        q = [(s * (.035 + .105 * math.sin(u)), .21 * math.cos(u)) for u in np.linspace(0, math.pi, 12)]; [m.tube((cx + p[0], y, cz + p[1] + s * .04), (cx + r[0], y, cz + r[1] + s * .04), .021, red, 6) for p, r in zip(q, q[1:])]
        m.tube((cx + s * .035, y, cz - .25), (cx + s * .035, y, cz + .25), .017, red, 6)
    # foot: curved skirts to the front and to the back, sign board above
    X0, X1 = SX - 2.0, SX + 2.0; prof = [(.10 + .98 * (1 - math.sin(u)), .94 - .84 * (1 - math.cos(u))) for u in np.linspace(math.pi / 2, 0, 14)]      # (distance in front of the middle, height), lip to sign
    mid = f + .42
    for sg in (-1, 1):
        q = [(mid + sg * (p + .16), z) for p, z in prof]
        for k in range(2):
            a, c = X0 + 2. * k + .012 * k, X0 + 2. * (k + 1)
            for (ya, za), (yb, zb) in zip(q, q[1:]): v = [(a, ya, za), (c, ya, za), (c, yb, zb), (a, yb, zb)]; m.face(v if sg < 0 else v[::-1], st)
        ya = q[0][0]; m.box(X0, X1, *sorted((ya, ya - sg * .05)), .035, .125, wh, bottom=True)
        for x in (X0, X1): v = [(x, mid, 0.), (x, ya - sg * .10, 0.), *[(x, p, z) for p, z in q], (x, mid, .96)]; m.face(v if (x == X1) == (sg > 0) else v[::-1], dk)
    m.box(X0 + .12, X1 - .12, mid - 1.05, mid + 1.05, -.03, .05, dk); m.box(SX - 1.3, SX + 1.3, mid - .20, mid + .24, .05, SZ0 + .05, dk)
    m.box(X0 + .05, X1 - .05, f - .10, f - .05, .90, 1.20, wh, bottom=True); m.box(X0 + .05, X1 - .05, f - .05, f + .3, .92, 1.18, dk, bottom=True); m.build(cS)
    campus_z1._text(E, '中国石油大学（北京）石油精神教育展播平台', .212, red, cS, (SX, f - .102, 1.05), (math.pi / 2, 0, 0), ext=.003, bevel=0, font='simhei.ttf', space=.93, name='PlazaScreenSign')


def planters(m, soil):
    fa = mat_tile('SP_SeatStone', (.40, .355, .315), (.375, .33, .29), (.17, .145, .125), 1.2, 1.0, .005, .55, streak=.10, blotch=.18, u0=.05, v0=.2); ca = mat_tile('SP_SeatCap', (.36, .245, .20), (.335, .225, .185), (.14, .10, .085), 1.2, 3., .004, .30, streak=.03, blotch=.14, speck=.12)
    def one(x0, x1, y0, y1, h):
        m.box(x0, x1, y0, y1, -.04, h - .055, fa); w = .36; e = .035
        for a, b, c, d in ((x0 - e, x1 + e, y0 - e, y0 + w), (x0 - e, x1 + e, y1 - w, y1 + e), (x0 - e, x0 + w, y0 + w, y1 - w), (x1 - w, x1 + e, y0 + w, y1 - w)): m.box(a, b, c, d, h - .055, h, ca, bottom=True)
        m.face([(x0 + w, y0 + w, h - .05), (x1 - w, y0 + w, h - .05), (x1 - w, y1 - w, h - .05), (x0 + w, y1 - w, h - .05)], soil)
    for a, b in PLANT: one(a, b, *PY, .46)
    for x, y in WILLOW: one(x - 1.35, x + 1.35, y - 1.35, y + 1.35, .44)


def site(E, cS, cV):
    import campus_rd, campus_s as cs; r = np.random.default_rng(20261230); u = lambda a, b: float(r.uniform(a, b)); T = lambda o, k: o.data.name.startswith(k)
    road = lambda q: [(cs.resample(cs.fillet(campus_rd.SURF[k][0], 11.), 1.5)[0], w) for k, w in q]; new = road((('west', 5.6), ('east', 5.8))); old = [(cs.resample(cs.fillet(campus_rd.GEO[k][0], 11.), 1.5)[0], w) for k, w in (('west', 5.6), ('east', 5.8))]; gap = lambda p, S: min(cs.dist(np.array(p), Q) - w / 2 for Q, w in S)
    hard = lambda x, y: abs(x) < XP + .2 and -250. < y < YR1 or abs(x) < 15. and -268. < y < -249. or abs(x) < 21. and -284. < y < -268.
    for n in ('PlazaPlanters',): o = bpy.data.objects.get(n); o and bpy.data.objects.remove(o)
    n = c = 0; lamps = []
    for o in [o for col in (cS, cV) for o in col.objects if o.type == 'MESH' and o.data.users > 1 and not o.hide_render]:
        x, y = o.location[:2]
        if not (-47 < x < 47 and -285 < y < -176): continue
        if T(o, 'Auto'):
            if y < -205 and 35 < abs(x) < 44: o.location.x = math.copysign(35.9, x); c += 1
            elif hard(x, y): bpy.data.objects.remove(o); n += 1
        elif T(o, 'LampGold'):
            if y < -204: lamps.append(o)
        elif T(o, ('Litter', 'LeafSparse')): pass
        elif hard(x, y) and y > -268 or gap(x_ := (x, y), new) < (1.5 if o.data.name[:2] in campus_rd.PLANT else 1.0 if T(o, 'Grass') else .5) or math.dist((x, y), WILLOW_W) < 3.4 and o.data.name[:2] in campus_rd.PLANT or 14 < abs(x) < 21 and -268 < y < -249 or -40.6 < x < -38. and -230.5 < y < -216 and not T(o, 'Grass'): bpy.data.objects.remove(o); n += 1
    lamps.sort(key=lambda o: o.location.y)
    for o, x in zip(lamps, (-15.4, 15.4)): o.location.x, o.location.y = x, -264.
    for o in lamps[2:]: bpy.data.objects.remove(o)
    o = bpy.data.objects.get('Boards')
    if o: o.location.x -= 3.5; o.location.y -= 22.
    # ---- ground
    pv = mat_tile('SP_Paving', (.285, .262, .232), (.250, .230, .204), (.135, .125, .112), 1.0, .5, .006, .72, .5, streak=0, blotch=.24, speck=.08, relief=.004); asp, ker, lawn = (bpy.data.materials[k] for k in ('Asphalt', 'Kerb', 'CampusGrassGround'))
    g = MB('SouthPlaza'); C = [(-XP, XP, -250., YR0), (-14.3, 14.3, -268., -255.5), (-20., 21., -284., -268.)]
    for a, b, p, q in C: g.face([(a, p, -.022), (b, p, -.022), (b, q, -.022), (a, q, -.022)], pv, [(a, p), (b, p), (b, q), (a, q)])
    q = [(-14.3, -255.5), (14.3, -255.5), (20.4, -250.), (-20.4, -250.)]; g.face([(*p, -.022) for p in q], pv, q)
    g.face([(-37.4, YR0, -.040), (37.4, YR0, -.040), (37.4, YR1, -.040), (-37.4, YR1, -.040)], asp)
    for s in (-1, 1): a, b = sorted((s * XP, s * 33.)); g.face([(a, -246., -.050), (b, -246., -.050), (b, YR0, -.050), (a, YR0, -.050)], asp); a, b = sorted((s * XP, s * (XP + .15))); g.box(a, b, -250., YR0, -.06, -.018, ker)
    g.box(-XP, XP, YR0, YR0 + .14, -.06, -.017, ker)
    for a, b in ((-33.6, -10.4), (10.4, 33.6)): g.box(a, b, YR1, YR1 + .15, -.06, .075, ker)      # raised kerb, open in front of sculpture and pool walks
    for s in (-1, 1):
        q = [(s * 14.45, -268.), (s * 14.45, -255.6), (s * 20.5, -250.2), (s * 20.5, -268.)]; q = q if s < 0 else q[::-1]; q = q[::-1] if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) < 0 else q; g.face([(*p, -.018) for p in q], lawn)
        for a, b in (((14.3, -268.), (14.3, -255.5)), ((14.3, -255.5), (20.4, -250.))): a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a); w = np.array([d[1], -d[0]]) * .15; v = [a, b, b + w, a + w]; g.face([(s * p[0], p[1], .075) for p in (v if s < 0 else v[::-1])], ker); g.face([(s * p[0], p[1], z) for p, z in ((a, -.06), (b, -.06), (b, .075), (a, .075))][::1 if s < 0 else -1], ker); g.face([(s * p[0], p[1], z) for p, z in ((a + w, -.06), (b + w, -.06), (b + w, .075), (a + w, .075))][::-1 if s < 0 else 1], ker)
    # student centre: the forecourt runs through to the moved road (all four images), a strip of lawn only south of y = -204.5 beside the dormitory
    Q = new[1][0]; e = [(q[0] + 2.98, q[1]) for q in Q if -204.4 < q[1] < -181.]; e = sorted(e, key=lambda q: q[1]); fc = [(e[0][0], -204.5), (41.12, -204.5), (41.12, e[-1][1])] + e[::-1]
    g.face([(*q, -.0185) for q in fc], bpy.data.materials['PavingDark'], fc); g.box(e[0][0], 41.12, -204.62, -204.5, -.06, .02, ker); g.box(41.0, 41.12, -221.5, -204.62, -.06, .02, ker)
    planters(g, E.soil)
    bs, by, bk = mat_plain('SP_Bollard', (.33, .31, .28), .75, var=.25, scale=6, bump=.2, bscale=60), mat_plain('SP_BandYellow', (.62, .42, .03), .5), mat_plain('SP_BandBlack', (.02, .02, .02), .6)
    for x in [(b + (c_ - b) * t) for (a, b), (c_, d) in zip(PLANT, PLANT[1:]) for t in ((.3, .68) if c_ - b > 3 else (.5,))]:      # half round stone bollards between the planters
        y, R = -204.95, .24
        for i in range(6):
            t0, t1 = math.pi / 2 * i / 6, math.pi / 2 * (i + 1) / 6
            for j in range(20):
                a, b = 6.283 * j / 20, 6.283 * (j + 1) / 20; P = lambda t, a: (x + R * math.cos(t) * math.cos(a), y + R * math.cos(t) * math.sin(a), .05 + R * math.sin(t)); g.face([P(t0, a), P(t0, b), P(t1, b), P(t1, a)], (by, bk)[j // 2 % 2] if i == 1 else bs)
        g.cyl(x, y, .25, .25, -.03, .05, bs, 20)
    g.build(cS); plinth(cS); screen(E, cS)
    # ---- trees
    Lw = mat_leaf('LeafWillow', (.105, .135, .022), (.33, .31, .055), .45); W = [make_willow('CWillow%d' % i, 711 + i, h, w, E.bark, Lw) for i, (h, w) in enumerate(((10.2, 5.4), (11.4, 6.0), (9.6, 5.2)))]; put = lambda me, x, y, s=1., z=-.05: inst(me, cV, x, y, z, 1, rz=u(0, 6.283), sc=(s, s, s * u(.95, 1.05)))
    for i, (x, y) in enumerate(WILLOW): put(W[i % 3], x, y, u(.94, 1.04) * (.95 if i == 3 else 1), .38)
    put(W[1], *WILLOW_W, 1.02)
    PL = E.protos['PL']; GK = E.protos['GK']
    for i, (a, b) in enumerate(PLANT): put(PL[i % 3], (a + b) / 2 + u(-.15, .15), sum(PY) / 2 + u(-.1, .1), u(.80, .90), .40)
    for s in (-1, 1): [put(GK[k % 3], s * 17.6 + u(-.2, .2), y, .82) for k, y in enumerate((-256.4, -260.6, -266.))]
    # ---- lawn on the strips of the old side roads and beside the dormitory ends
    t = 0; dry = lambda x, y: x > 0 and (y > -204.9 or y > -222. and x > 40.52); G = lambda x, y, h, z=-.06: (r.integers(9), r.integers(4), r.random()) if dry(x, y) else inst(E.GP[int(r.integers(len(E.GP)))], cV, x, y, z, 1, rz=int(r.integers(4)) * math.pi / 2, sc=(h, h, u(.75, 1.15)))
    for x in np.arange(30.5, 46.5, 1.):
        for s in (-1, 1):
            for y in np.arange(-245.5, -178, 1.):
                p = (s * x, y)
                if min(gap((p[0] + a, y + b), new) for a in (-.48, .48) for b in (-.48, .48)) > .2 and gap(p, old) < .5 and not (hard(*p) or YR0 - .5 < y < YR1 + .7 and x < 38.2): G(*p, .5); t += 1
    for x in np.arange(15.1, 20.6, 1.):
        for s in (-1, 1):
            for y in np.arange(-267.4, -250, 1.):
                if y + .55 < -255.5 + (x - .55 - 14.45) * 5.5 / 6.1: G(s * x, y, .5, -.02); t += 1
    # ---- cars along the north edge, as in the video
    A = [bpy.data.meshes[k] for k in ('Auto3', 'Auto1', 'Auto3', 'Auto0', 'Auto2') if k in bpy.data.meshes]
    for me, x in zip(A, (12.8, 1.1, -11.2, -17.8, -24.4)): inst(me, cS, x, -203.35, -.03, 1, rz=0. if r.random() < .5 else math.pi, sc=(1, 1, 1))
    print('campus_sp: %d things cleared, %d cars moved, %d tufts' % (n, c, t), flush=True)


def cameras(E):
    look = E.look; O = bpy.data.objects; P = (7.7, -222.5, 1.6)
    up = lambda n, az, pitch: look(n, P, (P[0] + math.sin(math.radians(az)) * 10, P[1] + math.cos(math.radians(az)) * 10, P[2] + math.tan(math.radians(pitch)) * 10), 23.6, (1600, 900))
    up('Campus_PlazaScreen', -30.8, 9.5); up('Campus_PlazaKey', 1.3, 4.4)      # BV1V5hk6QEc5 05:24 and 05:30
    look('Campus_PlazaWillows', (3.5, -262., 1.7), (-9., -236., 3.6), 25, (1600, 900)); look('Campus_PlazaAir', (34., -300., 52.), (-2., -222., 0.), 30, (1600, 1000))
