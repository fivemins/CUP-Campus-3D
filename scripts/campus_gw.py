# Garden west of the library: the ring path with the two red pergolas. TRUE metres, z = 0 at the lawn. Called from campus_gd.
# Solved from the walk-through video BV1V5hk6QEc5 01:52-01:54 (focal length from the pan, camera 1.6 m above ground, frame 01:52.75) and tied to the
# campus by the kerb of the south-east road and the pines of the Esri images. p13_01, solved on its own afterwards, gives the same place for the
# rock (0.8 m apart), the column pairs and the ginkgo at the kerb.
#   far pergola   8 pairs of columns, centre CW;   near pergola   6 pairs, a tighter arc about NW;   one low wall without a roof beside the entrance
# 推测: the two short paths to the west road (the official plan shows two exits, no picture does), the back of the rock, the far side of the near pergola.
import bpy, bmesh, math, numpy as np
from kit import make_tree, mat_leaf
from kit2 import *
CW, NW = np.array([-68.8, -37.5]), np.array([-68.5, -34.9])
R0, R1, Q0, Q1 = 7.82, 10.03, 5.80, 7.90      # centre lines of the low walls: far pergola, near pergola
FAR, NEAR, SHORT = (193., 287.), (44., 140.), (-8., 16.)
COLF, COLN = (195.2, 207.7, 220., 232., 244., 256., 268.6, 281.), (46.5, 64., 81.5, 99.5, 117., 135.)
T0, TA = np.array([-53.9, -24.]), math.radians(133.)      # camera of the video; view(x to the right, y ahead) -> campus
view = lambda x, y: (T0[0] + x * math.cos(TA) - y * math.sin(TA), T0[1] + x * math.sin(TA) + y * math.cos(TA))
at = lambda O, r, a: (O[0] + r * math.cos(math.radians(a)), O[1] + r * math.sin(math.radians(a)))
ROCK = (-69.5, -40.7)
RING = [at(CW, 8.92, a) for a in range(171, 399, 4)] + [at(NW, 6.85, a) for a in range(52, 141, 4)]; RING.append(RING[0]); WR = .87
PATHS = [('gwE', [view(.1, 11.2), view(.1, 7.), view(0., 2.2)], 2.3), ('gwN', [(-75.9, -33.6), (-79.6, -31.9), (-84.4, -30.7)], 1.7), ('gwS', [at(CW, 8.92, 187.), (-80.6, -40.6), (-84.4, -42.)], 1.7)]
PINES = [(-63.1, -39.4), (-65.4, -44.7), (-69.4, -37.3)]
HOSTA = [(-66.4, -44.4), (-68.0, -40.6), (-70.9, -37.9), (-72.4, -38.9), (-71.2, -41.2), (-69.6, -44.6)]
HEDGE = [(-64.6, -55.6), (-69.4, -53.3), (-74.4, -49.0), (-79.3, -44.9)]
WALLS = [(CW, R0, *FAR), (CW, R1, *FAR), (NW, Q0, *NEAR), (NW, Q1, *NEAR), (CW, R1, *SHORT)]


def _dseg(p, Q): from campus_s import dist; return dist(np.array(p, float), np.array(Q, float))
def inwall(p, m=0.):
    for O, r, a, b in WALLS:
        d = np.array(p[:2]) - O; g = math.degrees(m / r)
        if abs(np.hypot(*d) - r) < .24 + m and (math.degrees(math.atan2(d[1], d[0])) - a + g) % 360 < b - a + 2 * g: return True
    return False
def onpath(p, m=0.):
    """on the ring, on a connecting path or in a low wall"""
    return inwall(p, m) or _dseg(p, RING) < WR + m or any(_dseg(p, q) < w / 2 + m for n, q, w in PATHS)


PLUMS = [view(7.9, 7.6), view(10.5, 13.1), view(14.6, 20.6), view(12.4, 6.4)]
def dist_in_view(p): return any(math.dist(p, q) < 3. for q in PLUMS) or _dseg(p, [view(0., 1.), view(.4, 20.)]) < 4.5      # old trees that would stand in front of the entrance


def _arc(m, O, r0, r1, z0, z1, a0, a1, mt, n, bottom=False):
    A = np.linspace(a0, a1, n + 1); P = lambda r, a, z: (*at(O, r, a), z)
    for a, b in zip(A, A[1:]):
        m.face([P(r0, a, z1), P(r1, a, z1), P(r1, b, z1), P(r0, b, z1)], mt); m.face([P(r1, a, z0), P(r1, b, z0), P(r1, b, z1), P(r1, a, z1)], mt); m.face([P(r0, b, z0), P(r0, a, z0), P(r0, a, z1), P(r0, b, z1)], mt)
        if bottom: m.face([P(r0, b, z0), P(r1, b, z0), P(r1, a, z0), P(r0, a, z0)], mt)
    m.face([P(r0, a0, z0), P(r1, a0, z0), P(r1, a0, z1), P(r0, a0, z1)], mt); m.face([P(r1, a1, z0), P(r0, a1, z0), P(r0, a1, z1), P(r1, a1, z1)], mt)


def pergola(cS, X):
    m = MB('GardenPergola'); W, B = X['wood'], X['wall']
    def loc(O, a): t = math.radians(a); return lambda x, y, z: (O[0] + y * math.cos(t) - x * math.sin(t), O[1] + y * math.sin(t) + x * math.cos(t), z)
    for O, r, a0, a1 in WALLS:      # low seat walls faced with upright boards, two boards on top
        k = max(3, int((a1 - a0) / 3)); _arc(m, O, r - .195, r + .195, -.08, .41, a0, a1, B, k); g = math.degrees(.02 / r)
        for u, v in ((-.225, -.006), (.006, .225)): _arc(m, O, r + u, r + v, .41, .45, a0 - g, a1 + g, B, k, True)
        n = max(2, round(math.radians(a1 - a0) * r / .112)); w = .049
        for a in np.linspace(a0, a1, 2 * n + 1)[1::2]:
            for y0, y1 in ((-.213, -.195), (.195, .213)): m.box(-w, w, r + y0, r + y1, -.08, .405, B, X=loc(O, a))
        for a, s in ((a0, -1), (a1, 1)):
            for y in (-.15, -.05, .05, .15): m.box(min(0, s * .016), max(0, s * .016), r + y - .044, r + y + .044, -.08, .405, B, X=loc(O, a))
    for O, r0, r1, cols in ((CW, R0, R1, COLF), (NW, Q0, Q1, COLN)):
        rm = (r0 + r1) / 2; e = math.degrees(.5 / rm); a0, a1 = cols[0] - e, cols[-1] + e; n = int((a1 - a0) / 3)
        for r in (r0, r1):
            _arc(m, O, r - .055, r + .055, 2.46, 2.60, a0 + .5, a1 - .5, W, n, True)      # beam over the columns
            for a in cols: m.box(-.10, .10, r - .10, r + .10, .45, 2.46, W, X=loc(O, a))
        k = int(math.radians(a1 - a0) * rm / .37)
        for i, a in enumerate(np.linspace(a0, a1, k + 1)): m.box(-.036, .036, r0 - .45, r1 + .45, 2.60 - (.10 if i in (0, k) else 0), 2.76, W, X=loc(O, a), bottom=True)
    m.build(cS)
    # red rail of nested waves on a low beam, along the kerb of the west road (video 01:52.25 and 01:55.0, right)
    m = MB('GardenWaveRail'); rd = mat_plain('GD_WaveRed', (.36, .022, .026), .4, .1); m.box(-82.88, -82.72, -27.7, -22.6, -.06, .17, rd)
    for c, h, w in ((-26.5, 1.45, 1.15), (-23.95, 1.75, 1.3)):
        for k in range(4):
            q = 1 - .19 * k; P = [(-82.8, c + w * q * math.cos(t) - .10 * k, .17 + (h * q - .17) * math.sin(t)) for t in np.linspace(0, math.pi, 19)]; [m.tube(p, r, .028, rd, 6) for p, r in zip(P, P[1:])]
    m.build(cS)


def ground(cS, X):
    from campus_s import resample, fillet, normals; g = MB('GardenRing'); ker = mat_plain('GD_PathEdge', (.215, .225, .225), .85, var=.2, scale=2.)
    import campus_rd; from campus_s import dist; RL = [(Q, w) for Q, w in campus_rd.lines() if min(math.dist(p, CW) for p in Q) < 45]; onroad = lambda c: min(dist(np.array(c[:2]), Q) - w / 2 for Q, w in RL) < .05      # no slabs on the asphalt
    def strip(Q, w, z, closed):
        if closed: T = np.roll(Q[:-1], -1, 0) - np.roll(Q[:-1], 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; M = np.c_[-T[:, 1], T[:, 0]]; M = np.vstack([M, M[:1]])
        else: M, _ = normals(Q)
        for (a, b), zz, mt in (((-w / 2, w / 2), z, X['crazy']), ((w / 2, w / 2 + .09), z + .008, ker), ((-w / 2 - .09, -w / 2), z + .008, ker)):
            A, B = Q + M * a, Q + M * b
            for k in range(len(Q) - 1):
                f = [(*A[k], zz), (*A[k + 1], zz), (*B[k + 1], zz), (*B[k], zz)]
                if not closed and onroad(sum(np.array(v[:2]) for v in f) / 4): continue
                if mt is ker:      # the edging stops where another path joins
                    c = sum(np.array(v[:2]) for v in f) / 4
                    if (not closed and _dseg(c, RING) < WR + .02) or (closed and any(_dseg(c, q) < v / 2 for n, q, v in PATHS)): continue
                u, v, s_ = (np.array(f[i][:2]) for i in (0, 1, 2)); g.face(f if np.cross(np.r_[v - u, 0], np.r_[s_ - u, 0])[2] > 0 else f[::-1], mt)
    R = np.array(RING); strip(resample(R, .35)[0] if not np.allclose(R[0], R[-1]) else np.vstack([resample(R, .35)[0][:-1], R[:1]]), 2 * WR, -.022, True)
    for i, (n, q, w) in enumerate(PATHS): strip(resample(fillet(q, 3.), .4)[0], w, -.024 - .001 * i, False)
    g.build(cS)


def _rock(cS):
    """free-standing pitted garden rock, honey coloured, wider half way up (p13_01; video 01:52.75: 1.9 m high)"""
    old = bpy.data.objects.get('GymRock'); old and bpy.data.objects.remove(old); bm = bmesh.new(); from mathutils import Matrix, Vector, noise
    for x, y, z, a, b, c in ((0, 0, .10, .60, .46, .42), (.03, .02, .62, .52, .42, .48), (-.05, 0, 1.10, .56, .43, .42), (.08, .03, 1.48, .47, .37, .36), (.38, -.42, .16, .36, .32, .44), (-.36, .24, .85, .26, .24, .34)):
        s = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.)['verts']; bmesh.ops.transform(bm, matrix=Matrix.Translation((x, y, z)) @ Matrix.Diagonal((a, b, c, 1)), verts=s)
    me = bpy.data.meshes.new('GymRock0'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('GymRock0', me); cS.objects.link(o); d = o.modifiers.new('r', 'REMESH'); d.mode = 'VOXEL'; d.voxel_size = .034
    bpy.context.view_layer.update(); new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    bm = bmesh.new(); bm.from_mesh(new); bm.normal_update(); mv, pit = [], []
    for v in bm.verts:
        p = v.co; k = 0.
        for f, s in ((2.9, .22), (5.6, .10)):      # rounded pits
            q = noise.voronoi(p * f + Vector((3.1, 7.7, 1.3)))[0][0]; k -= s * max(0., 1 - (q / .46) ** 2)
        k += .07 * noise.noise(p * 2.1) + .035 * noise.noise(p * 6.5) + .014 * noise.noise(p * 17); mv.append(v.co + v.normal * k); pit.append(k < -.115)
    for v, c in zip(bm.verts, mv): v.co = c
    bm.to_mesh(new); bm.free(); new.name = 'GymRock'; new.materials.clear(); new.materials.append(mat_plain('GD_HoneyRock', (.215, .125, .068), .92, var=.6, scale=2.8, bump=.8, bscale=16)); new.materials.append(mat_plain('GD_HoneyRockPit', (.060, .034, .020), .95, var=.5, scale=5, bump=.6, bscale=18)); new.polygons.foreach_set('use_smooth', [True] * len(new.polygons)); new.polygons.foreach_set('material_index', [int(all(pit[v] for v in f.vertices)) for f in new.polygons])
    o = bpy.data.objects.new('GymRock', new); o.location = (*ROCK, 0); cS.objects.link(o)


def _canna(cV, g):
    """美人蕉 at the kerb beside the entrance (video 01:53.75, left edge)"""
    m = MB('GardenCanna'); lf, fl = mat_leaf('LeafCanna', (.045, .13, .018), (.13, .30, .045), .35), mat_plain('GD_CannaRed', (.55, .018, .012), .5, .1); c = view(-4.5, 5.0)
    for i in range(15):
        a, d = g.uniform(0, 6.28), .62 * math.sqrt(g.random()); x, y, h = c[0] + 1.3 * d * math.cos(a), c[1] + d * math.sin(a), g.uniform(.75, 1.1); m.tube((x, y, -.05), (x, y, h), .012, lf, 5); t0 = g.uniform(0, 6.28)
        for k in range(6):
            t, z, L, w = t0 + 2.5 * k, h * (.22 + .13 * k), g.uniform(.38, .55), g.uniform(.055, .08); u = np.array([math.cos(t), math.sin(t)]); n = np.array([-u[1], u[0]]); S = [(s * L * .62, z + L * (.95 * s - .28 * s * s), w * math.sin(math.pi * min(1., .14 + .86 * s)) ** .7) for s in np.linspace(0, 1, 6)]
            for (p, zp, wp), (q, zq, wq) in zip(S, S[1:]):
                A, B = np.array([x, y]) + u * p, np.array([x, y]) + u * q
                for e in (-1, 1): m.face([(*A, zp), (*B, zq), (*(B + n * e * wq), zq + .35 * wq), (*(A + n * e * wp), zp + .35 * wp)][::e], lf)
        if i % 3 == 0:
            m.tube((x, y, h), (x, y, h + .32), .008, lf, 5)
            for k in range(7): a = g.uniform(0, 6.28); q = (x + .05 * math.cos(a), y + .05 * math.sin(a), h + .16 + .028 * k); e = .055; m.face([q, (q[0] + e * math.cos(a), q[1] + e * math.sin(a), q[2] + .03), (q[0] + e * math.cos(a + .9), q[1] + e * math.sin(a + .9), q[2] + .085), (q[0], q[1], q[2] + .06)], fl)
    m.build(cV)


def plants(E, cS, cV, plot, PI, AC, HO, rose, road, tr, hedge):
    """lawn, planting and rock; own random numbers, so that the rest of campus_gd keeps its sequence"""
    from campus_b import inside; r = np.random.default_rng(20261229); u = lambda a, b: float(r.uniform(a, b)); pick = lambda a: a[int(r.integers(len(a)))]; P = E.protos; bk = E.bark; far = lambda p, d: all(math.dist(p, q) > d for q in tr)
    def put(me, x, y, s=1., lean=None):
        o = inst(me, cV, x, y, -.05, 1, rz=u(0, 6.283), sc=(s, s, s * u(.95, 1.05)))
        if lean: from mathutils import Matrix; o.rotation_euler = (Matrix.Rotation(math.radians(lean[0]), 3, (-math.sin(math.radians(lean[1])), math.cos(math.radians(lean[1])), 0)) @ o.rotation_euler.to_matrix()).to_euler()
        tr.append((x, y)); return o
    # ---- lawn: tufts, halved along the kerbs, paths and walls
    n = 0
    def tuft(x, y, h, rz, sz):
        nonlocal n; c = [(x + a * h, y + b * h) for a in (-1, 0, 1) for b in (-1, 0, 1)]
        if not any(inside(p, plot) for p in c): return
        free = road((x, y)) > 1.42 * h + .12 and not onpath((x, y), 1.42 * h + .07); ok = [inside(p, plot) and (free or road(p) > .12 and not onpath(p, .07)) for p in c]
        if all(ok): inst(pick(E.GP), cV, x, y, -.06, 1, rz=rz, sc=(h, h, sz)); n += 1
        elif h > .12 and (any(ok) or h > .4): [tuft(x + a * h / 2, y + b * h / 2, h / 2, rz, sz) for a in (-1, 1) for b in (-1, 1)]
    xs, ys = zip(*plot)
    for x in np.arange(min(xs) + 1, max(xs) + 1, 2):
        for y in np.arange(min(ys) + 1, max(ys) + 1, 2): tuft(x, y, 1., int(r.integers(4)) * math.pi / 2, u(.65, 1.))
    # ---- 油松: clear trunks to 3.7 m, one leaning over the lawn
    Lpi = bpy.data.materials['LeafPine']; put(PI[0], *PINES[0], 1., (3., 60.)); put(PI[1], *PINES[1], 1., (4., 250.)); put(PI[1], *PINES[2], .97, (9., 313.))
    # ---- 紫叶李 with whitewashed trunks between the near pergola and the road
    Lpu = bpy.data.materials['LeafPlum']; wt = mat_plain('GD_Whitewash', (.62, .62, .58), .9, var=.2, scale=6); PU = []
    for i, (h, w) in enumerate(((4.3, 2.1), (4.8, 2.3))):
        me = make_tree('CMPlumW%d' % i, 'broad', 661 + i, h, w, 1.75, 10500, .070, bk, Lpu, cV); me.materials.append(wt); z = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', z); z = z[2::3]
        for p in me.polygons:
            if p.material_index == 0 and all(z[v] < 1.0 for v in p.vertices): p.material_index = 2
        PU.append(me)
    for i, (x, y) in enumerate(PLUMS): put(PU[i % 2], x, y, u(.92, 1.05))
    # ---- 鸡爪槭 and shade trees of p13_01, ginkgoes along the south-east kerb (video 01:53.75)
    for x, y, s in ((-74.3, -39.1, .85), (-74.9, -35.5, .8), (-72.4, -34.0, .95)): put(pick(AC), x, y, s)
    for x, y, k, s in ((-72.4, -43.3, 'PL', .72), (-71.7, -31.4, 'PL', .85), (-52.0, -43.2, 'GG', .95), (-59.6, -50.4, 'GG', 1.), (-67.6, -57.4, 'GK', .9), (-79.9, -48.6, 'PL', .85), (-80.6, -22.2, 'BR', .85), (-75.2, -15.6, 'GG', .9), (-70.0, -17.8, 'GK', .85), (-73.6, -53.4, 'BR', .85), (-79.8, -54.6, 'GG', .85)):
        if road((x, y)) > .6 and not onpath((x, y), .25) and far((x, y), 2.4): put(pick(P[k]), x, y, s)
    # ---- 玉簪 with dry flower stalks in front of the rock
    st = MB('GardenHostaStalks'); sm = mat_plain('GD_Stalk', (.30, .19, .055), .8, var=.3, scale=8); xs, ys = zip(*HOSTA)
    for x in np.arange(min(xs), max(xs), .47):
        for y in np.arange(min(ys), max(ys), .47):
            p = (x + u(-.13, .13), y + u(-.13, .13))
            if not inside(p, HOSTA) or math.dist(p, ROCK) < .95 or any(math.dist(p, q) < .4 for q in PINES): continue
            s = u(.55, .8); inst(HO, cV, *p, -.12, 1, rz=u(0, 6.28), sc=(s, s, s * .68))
            for _ in range(int(r.integers(1, 4))): a = u(0, 6.28); e = u(.05, .22); h = u(.5, .78); b = (p[0] + u(-.15, .15), p[1] + u(-.15, .15)); c = (b[0] + e * math.cos(a), b[1] + e * math.sin(a), h); st.tube((*b, 0), c, .005, sm, 4); st.tube((b[0] * .28 + c[0] * .72, b[1] * .28 + c[1] * .72, h * .72), c, .013, sm, 5)
    st.build(cV)
    # ---- roses and hedge behind the far pergola, shrubs at the open bench, one shrub on the lawn
    for a in np.arange(199, 285, 2.7):
        for d in (10.95, 11.75):
            p = at(CW, d + u(-.15, .15), a + u(-.6, .6))
            if _dseg(p, HEDGE) > .85 and not onpath(p, .35): rose(*p, u(.55, .8), -.03)
    [hedge(E, cV, *a, *b, .95, .95, r) for a, b in zip(HEDGE, HEDGE[1:])]
    for x, y, s in ((-57.3, -39.2, 1.75), (-57.6, -37.4, 1.8), (-57.75, -35.75, 1.55), (*view(-14.6, 16.1), 1.35)): inst(E.BU[0], cV, x, y, -.03, 1, rz=u(0, 6.28), sc=(s, s, s * .9))
    _rock(cS); _canna(cV, r); print('campus_gw: %d tufts' % n, flush=True)


def cameras(look, O):
    look('Campus_PergolaIn', (*T0, 1.6), (*view(0, 20.), 1.56), 23.6, (1600, 900)); O['Campus_PergolaIn']['ev'] = .25      # BV1V5hk6QEc5 01:52.75, solved
    a = math.radians(-48.4); look('Campus_GymPergola', (-80.54, -32.1, 1.27), (-80.54 + 10 * math.cos(a), -32.1 + 10 * math.sin(a), 1.27 + 10 * math.tan(math.radians(4.4))), 45.5, (1500, 1000)); O['Campus_GymPergola']['ev'] = 1.      # p13_01, solved
    look('Campus_WestGarden', (-61.2, -45.2, 1.65), (-71.5, -34.5, 1.55), 22, (1600, 900)); O['Campus_WestGarden']['ev'] = .25      # from the east end of the far pergola across the lawn
