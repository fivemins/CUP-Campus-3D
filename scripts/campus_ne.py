# 化工楼东北：转盘、北2门、篮球场 Roundabout north of chemistry building A, north gate 2, basketball courts. TRUE metres, ground z = 0.
# Plan: official campus map (user screenshot) for roads and lawns, Esri satellite image for the courts (three north-south, one east-west,
# red with green surround), the paved circle without an island and the cars standing on it. Both were registered on the chemistry buildings and on the courts (+-2-3 m).
# The football markings on the official map are only its symbol for a sports court.
# 推测: 北2门的门体、东侧小平房的立面和高度、树种与灯位。
import bpy, math, numpy as np
from kit2 import *
from kit import line, inst
from campus_b import rc, inside, inset
C0 = (166., 137.8); RI, RO = 11.2, 14.0            # roundabout: paved circle, outer edge of the ring road
GATE = (161.5, 168.5)                              # opening in the north fence
# roads of campus_s.ROADS that are drawn only up to the edge of this area; the rest is redrawn below
GEO = dict(chem=[[(101, 19), (91, 48), (104, 76), (110, 85.75)]], northE=[[(28, 92), (36, 100), (38, 145), (62, 156), (112, 158)]], perim=[[(234, -273), (234, 60)]])
SKIP_OPEN = ('park2',)
ROADS = [([(110, 85.75), (118, 93), (127, 102), (156, 131)], 4.5), ([(127, 102), (116.5, 112.5), (132.5, 130.5), (132.5, 141), (122, 154.5), (112, 158)], 4.2), ([(132.5, 140.4), (154, 140.4)], 2.9), ([(132.5, 132.2), (154, 132.2)], 2.9),
         ([(166, 150), (165, 169), (165, 174.4)], 4.5), ([(177, 131), (232, 76), (234, 70), (234, 60)], 5.0)]
APRON = [(142, 117), (149, 124), (156, 131), (177, 131), (191, 117), (186.5, 112), (145.5, 112)]
STRIP = rc(134.6, 152.4, 133.6, 139.)
COURT = [(186, 131.5), (195.5, 131.5), (208.5, 111.4), (238.8, 111.4), (238.8, 163), (186, 163)]
RED = [(187.6, 204.2, 132.4, 161.4), (205.8, 220.6, 132.4, 161.4), (222., 238., 132.4, 161.4), (209.4, 238., 112.6, 129.)]
SHED = rc(231., 237., 97., 104.)
FOOT = [SHED]


def _lines():
    from campus_s import fillet, resample
    return [(resample(fillet(p, 7.), 1.)[0], w) for p, w in ROADS]


def site(E, camp, cS, cV, P, cars):
    from campus_s import dist, normals
    M = camp.M; r = np.random.default_rng(20271227); L = _lines(); B = bpy.data.materials; ker, pav, asp, paint = B['Kerb'], B['PavingPale'], E.asphalt, E.paint
    ring = lambda p: math.dist(p, C0); hard = lambda p, m=0.: ring(p) < RO + m or any(dist(np.array(p, float), Q) < w / 2 + m for Q, w in L) or inside(p, APRON) or inside(p, STRIP)
    cb = inset(COURT, -1.8); lawn = lambda p, m=1.: not hard(p, m) and not inside(p, cb) and not inside(p, inset(SHED, -1.5)) and not any(inside(p, inset(f, -2.2)) for f in near)
    near = [f for f in camp.foot if max(a[0] for a in f) > 100 and max(a[1] for a in f) > 50 and min(a[1] for a in f) < 180]
    # ---- clear what the general pass left here
    n = 0
    for o in list(cV.objects) + list(cS.objects):
        if o.type != 'MESH' or o.data.users < 2: continue
        x, y = o.location[:2]; k = o.data.name
        if not (108 < x < 243.5 and 60 < y < 177): continue
        car = k.startswith('Auto') and 116 < x < 188 and 117 < y < 152; lamp = k.startswith('LampStreet') and y > 88; hd = k.startswith('Hedge') and y > 96
        if car or lamp or hd or (o.name in cV.objects and (hard((x, y), 1.3) or inside((x, y), cb))): bpy.data.objects.remove(o); n += 1
    print('chemistry north-east: %d general instances replaced' % n)
    # ---- paving, roads, kerbs
    g = MB('NE_Ground')
    def flat(q, z, mt): q = list(q); a = sum(p[0] * s[1] - s[0] * p[1] for p, s in zip(q, q[1:] + q[:1])); g.face([(*p, z) for p in (q if a > 0 else q[::-1])], mt)
    circ = lambda R, m=72: [(C0[0] + R * math.cos(t), C0[1] + R * math.sin(t)) for t in np.linspace(0, 2 * math.pi, m, endpoint=False)]
    flat(APRON, -.040, pav); flat(STRIP, -.040, pav); flat(circ(RO), -.026, asp); flat(circ(RI), -.022, pav)
    for i in range(72): a, b = circ(RI)[i], circ(RI)[(i + 1) % 72]; a_, b_ = circ(RI + .18)[i], circ(RI + .18)[(i + 1) % 72]; flat([a, a_, b_, b], -.018, E.granite)      # flush granite edge
    for j, (Q, w) in enumerate(L):
        N, _ = normals(Q); A, D = Q + N * w / 2, Q - N * w / 2; z = -.036 + .001 * j
        for i in range(len(Q) - 1): flat([A[i], A[i + 1], D[i + 1], D[i]], z, asp)
    def kerb(a, b, out, me=None):
        m = (a + b) / 2
        if ring(m) < RO - .1 or any(k != me and dist(m, Q) < w / 2 + .05 for k, (Q, w) in enumerate(L)) or any(inside(m, inset(q, -.1)) for q in (APRON, STRIP)) or m[1] > 168.5: return
        c, d = b + out * .15, a + out * .15; flat([a, b, c, d], .075, ker)
        for p, q in ((a, b), (b, a), (c, d), (d, c)): g.face([(*p, -.06), (*q, -.06), (*q, .075), (*p, .075)], ker)
    for j, (Q, w) in enumerate(L):
        N, _ = normals(Q)
        for sg in (-1, 1):
            X = Q + N * sg * w / 2
            for i in range(len(Q) - 1):
                h = (X[i] + X[i + 1]) / 2; kerb(X[i], h, N[i] * sg, j); kerb(h, X[i + 1], N[i] * sg, j)
    cc = [np.array(p) for p in circ(RO, 180)]
    for a, b in zip(cc, cc[1:] + cc[:1]): kerb(a + (a - C0) / RO * .1, b + (b - C0) / RO * .1, (a - C0) / RO)
    # green island between the two parallel roads
    q = rc(138.6, 148.4, 135.3, 137.3); g.box(138.6, 148.4, 135.3, 137.3, -.06, .10, ker, E.lawn)
    # bays on the circle (one row of four cars in the satellite image)
    bx = [161. + 2.5 * i for i in range(5)]; [flat(rc(x - .05, x + .05, 135.6, 140.6), -.014, paint) for x in bx]; flat(rc(bx[0] - .05, bx[-1] + .05, 135.5, 135.6), -.014, paint)
    # ramp over the street kerb in front of the gate
    for y0, z0, y1, z1 in ((173.2, -.02, 174.6, .10), (174.6, .10, 175.5, .10), (175.5, .10, 176.4, -.03)): g.face([(162.2, y0, z0), (167.8, y0, z0), (167.8, y1, z1), (162.2, y1, z1)], pav)
    g.build(cS)
    for x, a in zip(bx[:4], (1, -1, 1, 1)): inst(cars[int(r.integers(len(cars)))], cS, x + 1.25, 138.1, -.012, 1, rz=a * math.pi / 2, sc=(1, 1, 1))
    for x, y, a in ((145.6, 115.9, .785), (149.4, 119.7, .785), (184.6, 119.3, 2.356)): inst(cars[int(r.integers(len(cars)))], cS, x, y, -.03, 1, rz=a, sc=(1, 1, 1))
    # ---- north gate 2: opening in the fence, two piers and a retracting gate
    m = MB('NorthGate2'); st = M['fr']; yg = 168.6 + (165 - 28) * 2 / 212
    for x in GATE: m.box(x - .36, x + .36, yg - .36, yg + .36, -.06, 2.6, M['wtile']); m.box(x - .44, x + .44, yg - .44, yg + .44, 2.6, 2.74, M['cop'], bottom=True)
    xs = np.arange(GATE[0] + .5, GATE[1] - .4, .42)
    for i, x in enumerate(xs):
        for d in (-.17, .17): m.tube((x, yg + d, .06), (x, yg + d, 1.45), .022, st, 6)
        m.tube((x, yg - .17, 1.45), (x, yg + .17, 1.45), .022, st, 6)
        if i:
            for z0, z1 in ((.2, .75), (.75, .2), (.75, 1.3), (1.3, .75)): m.tube((xs[i - 1], yg - .17, z0), (x, yg - .17, z1), .012, st, 4)
    m.build(cS)
    # ---- basketball courts
    red, gre = B['CourtRed'], B['CourtGreen']; net = B['FenceGreen']; f = MB('NE_Courts')
    def fl(q, z, mt): a = sum(p[0] * s[1] - s[0] * p[1] for p, s in zip(q, q[1:] + q[:1])); f.face([(*p, z) for p in (q if a > 0 else q[::-1])], mt)
    def st_(Q, z, close=False):
        Q = [np.array(p, float) for p in Q]; Q = Q + Q[:1] if close else Q
        for a, b in zip(Q, Q[1:]): d = (b - a) / (np.linalg.norm(b - a) + 1e-9); k = np.array([-d[1], d[0]]) * .03; fl([tuple(v) for v in (a - k, b - k, b + k, a + k)], z, paint)
    fl(COURT, .005, gre); [fl(rc(*q), .009, red) for q in RED]
    for x0, x1, y0, y1 in RED:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; ns = y1 - y0 > x1 - x0; X = (lambda u, v: (cx + u, cy + v)) if ns else (lambda u, v: (cx + v, cy + u)); W, H = 7.2, 13.7
        st_([X(-W, -H), X(W, -H), X(W, H), X(-W, H)], .016, True); st_([X(-W, 0), X(W, 0)], .016); st_([X(1.8 * math.cos(t), 1.8 * math.sin(t)) for t in np.linspace(0, 6.2832, 32)], .017)
        for s in (-1, 1):
            k = [X(-2.45, s * H), X(2.45, s * H), X(2.45, s * (H - 5.8)), X(-2.45, s * (H - 5.8))]; fl(k, .013, gre); st_(k, .018, True); st_([X(1.8 * math.cos(t), s * (H - 5.8 - 1.8 * math.sin(t))) for t in np.linspace(0, math.pi, 16)], .018)
            st_([X(6.6 * math.sin(t), s * (H - 1.6 - 6.6 * math.cos(t))) for t in np.linspace(-1.33, 1.33, 26)], .016); [st_([X(u * 6.41, s * H), X(u * 6.41, s * (H - 3.17))], .016) for u in (-1, 1)]
            # stand, board, ring, net
            b, e, c = X(0, s * (H + .55)), X(0, s * (H - 1.15)), X(0, s * (H - 1.55)); f.tube((*b, 0), (*b, 3.0), .085, net, 10); f.tube((*b, 3.0), (*e, 3.35), .06, net, 8); f.tube((*b, 2.2), (*X(0, s * (H - .55)), 3.2), .04, net, 6)
            p, q = X(-.9, s * (H - 1.2)), X(.9, s * (H - 1.2)); p_, q_ = X(-.9, s * (H - 1.16)), X(.9, s * (H - 1.16))
            for a, d in ((p, q), (q_, p_)): f.face([(*a, 2.9), (*d, 2.9), (*d, 3.95), (*a, 3.95)], M['fr'])
            for a, d in ((p, q), (q, q_), (q_, p_), (p_, p)):
                for z in (2.9, 3.95): f.tube((*a, z), (*d, z), .018, E.red, 5)
            [f.tube((*a, 2.9), (*a, 3.95), .018, E.red, 5) for a in (p, q)]; R = [(c[0] + .23 * math.cos(t), c[1] + .23 * math.sin(t), 3.05) for t in np.linspace(0, 6.2832, 17)]; [f.tube(a, d, .011, E.red, 5) for a, d in zip(R, R[1:])]
            for i in range(0, 16, 2): f.tube(R[i], (c[0] + .6 * (R[i][0] - c[0]), c[1] + .6 * (R[i][1] - c[1]), 2.65), .004, paint, 3)
    # wire fence, 4 m, open at the south-west corner
    Q = COURT + COURT[:1]
    for k, (a, b) in enumerate(zip(Q, Q[1:])):
        a, b = np.array(a, float), np.array(b, float)
        if k == 0: a = a + (3., 0)      # entrance from the roundabout side
        l = np.linalg.norm(b - a); m_ = max(1, round(l / 3.))
        for i in range(m_ + 1): c = a + (b - a) * i / m_; f.tube((*c, 0), (*c, 4.), .035, net, 6)
        for z in np.arange(.1, 4.05, .30): f.tube((*a, z), (*b, z), .010, net, 3)
        for i in range(int(l / .30)): c = a + (b - a) * (i + .5) * .30 / l; f.tube((*c, .1), (*c, 4.), .005, net, 3)
    f.build(cS)
    # ---- small flat building east of the lawn (outline on the map and in the satellite image)
    m = MB('NE_Shed'); q = SHED
    for i in range(4):
        X, l = line(q[i], q[(i + 1) % 4]); facade(m, X, 0, l, 0, 3.3, M['white'], [dict(t=l / 2, z=1.7, w=1.6, h=1.3, glass=M['gw'], frame=M['fr'], mull=(2, 1), deep=.10)] if i in (0, 2) else [dict(t=1.6, z=1.1, w=1., h=2.1, glass=M['fd'], frame=M['fr'], mull=(1, 1), deep=.08), dict(t=4.6, z=1.7, w=1.6, h=1.3, glass=M['gw'], frame=M['fr'], mull=(2, 1), deep=.10)], M['white'])
    m.box(230.8, 237.2, 96.8, 104.2, 3.3, 3.48, M['cop'], M['rg'], bottom=True); m.build(cS)
    # ---- lamps, hedges, trees
    lm = next(o.data for o in cS.objects if o.type == 'MESH' and o.data.name == 'LampStreet')
    lamps = [(134.9, 146.4, 3.7), (140., 111., 2.36), (149.8, 144.6, -.8), (163.2 - 1.6, 160., 0.), (182.6, 142., 3.4), (196.8, 115., -2.36), (214.6, 97.2, -2.36), (230.6, 81.2, -2.36), (119., 107., -.6)]
    for x, y, a in lamps: inst(lm, cS, x, y, 0, 1, rz=a, sc=(1, 1, 1))
    def hedge(a, b, w=.8, h=.6):
        a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b - a); m = max(1, round(l / 1.2)); ang = math.atan2(*(b - a)[::-1])
        for i in range(m):
            c = a + (b - a) * (i + .5) / m
            if not hard(c, .55): inst(E.HE, cV, *c, 0, 1, rz=ang, sc=(l / m, w, h * r.uniform(.93, 1.07)))
    hedge((139.2, 136.3), (147.8, 136.3), 1.1, .55) if False else [inst(E.HE, cV, 139.4 + 1.2 * i, 136.3, .08, 1, rz=0., sc=(1.2, 1.1, .5)) for i in range(8)]
    hedge((184., 126.8), (229., 81.8)); hedge((131., 109.9), (150., 128.9)); hedge((136., 143.2), (151., 143.2))
    old = [o.location[:2] for o in cV.objects if o.type == 'MESH' and o.data.name[:2] in ('CG', 'CB', 'CP', 'CC', 'CM') and 105 < o.location.x < 246 and 60 < o.location.y < 180]
    def tree(k, x, y, s, d=4.6):
        if not lawn((x, y), 1.5) or any(math.dist((x, y), q) < d for q in old) or any(math.dist((x, y), q[:2]) < 2.6 for q in lamps): return
        old.append((x, y)); inst(P[k][int(r.integers(len(P[k])))], cV, x, y, -.03, 1, rz=r.uniform(0, 6.283), sc=(s, s, s * r.uniform(.94, 1.06)))
    for y in np.arange(134., 166., 5.6): tree('BR', 182.9 + r.normal(0, .3), y, .72)
    for x in np.arange(118., 160., 6.): tree('CO', x, 163.6 + r.normal(0, .4), .85)
    for x, y in ((212, 106.5), (219, 106.8), (226, 106.4), (221, 99.5), (226.5, 92.5), (217, 104)): tree('BR', x, y, .8)
    for y in np.arange(76., 166., 7.4): tree('PL', 241.6, y, .72)
    for k, box, num in ((('CO', 'GG', 'GK'), (124, 160, 144, 162), 12), (('GK', 'MP', 'GG'), (118, 152, 106, 130), 8), (('GG', 'BR'), (170, 186, 150, 167), 5)):
        for _ in range(num): tree(k[int(r.integers(len(k)))], r.uniform(*box[:2]), r.uniform(*box[2:]), r.uniform(.62, .85), 5.5)
    for _ in range(46):
        x, y = r.uniform(118, 184), r.uniform(105, 166)
        if lawn((x, y), .9) and all(math.dist((x, y), q) > 1.6 for q in old): s = r.uniform(.8, 1.3); inst(E.BU[int(r.integers(len(E.BU)))], cV, x, y, -.03, 1, rz=r.uniform(0, 6.283), sc=(s, s, s * .85))


def cameras(E):
    E.look('Campus_NECircle', (118., 186., 44.), (184., 132., -4.), 27, (1600, 1000)); E.look('Campus_NECourts', (189.2, 134.2, 1.7), (217., 149., 2.0), 24, (1500, 1000))
    for k, v in (('Campus_NECircle', .25), ('Campus_NECourts', -.05)): bpy.data.objects[k]['ev'] = v
