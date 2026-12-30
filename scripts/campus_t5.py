# The two planting beds in front of teaching building 5. TRUE metres; called at the very end of build.py, own random numbers only.
# Building frame: u along the front (east +), v outward from the main front, origin = middle of the front at plaza level.
# Evidence: Esri images 2022-06 / 2024-01 / 2025-04 / 2026-08, measured against the terrace wall (terrace width agrees within .1 m): front edge of the beds
# v = 23.85, rounded outer ends that run round the terrace end; p02_10 (planting, autumn colours); campus walk BV1V5hk6QEc5 11:04 (camera solved from stairs,
# canopy and columns: bay lines, height of the shrubs; lens height assumed 1.7 m).
# 推测: species, west end of the west bed (hidden by crowns), number of parking bays beyond the picture.
import bpy, math, numpy as np
from mathutils import Matrix, Vector
from kit import make_tree, mat_leaf, inst, add_haze, _tubes
from kit2 import *
from campus_b import inside
PHI = .019
F, ZL = 23.85, .07                  # front edge, level of the lawn


SH = (4.0, 4.5); SM = (5.4, .8)      # the building with its avenue and gate / the monument: old position -> position on the images


def shift(E, NEW, names):
    """The teaching building was placed with the campus axis turned .44 deg too far, which put it, the avenue and the south gate about 4 m west and 4.5 m
    south of the images, while dormitories, canteen, pond, courts and laboratory agree within 1-2 m. The group moves as one body, so the cameras solved
    against it stay valid; the monument has its own offset. The yard behind only needed a shift to the east (campus_rd); the north annexe is rebuilt in place (campus_an)."""
    T = lambda d: Matrix.Translation((*d, 0)); bpy.context.view_layer.update(); mon = ('Monument', 'Crew', 'Hull'); n = 0; mv = lambda o, d: setattr(o, 'matrix_world', T(d) @ o.matrix_world)
    for o in E.cMain.objects: mv(o, SM if o.name.startswith(mon) else SH)
    mv(bpy.data.objects['Furniture'], SH)
    from campus_e2 import FOOT as F2; wall = lambda x, y: 370 < x < 460 and any(inside((x + a_, y + b_), q) for q in F2 for a_, b_ in ((0, 0), (2, 0), (-2, 0), (0, 2), (0, -2)))      # never shift a tree into the hall group or Huicai 7
    B = ((424., 524., -576., -511.5), (440., 512., -660., -576.), (448., 500., -670., -640.)); seen = set()
    for col in {E.cVeg, E.cSite, NEW['site'], NEW['veg']}:
        for o in col.objects:
            if o.type != 'MESH' or o in seen or o.hide_render: continue
            if o.name.startswith('E_SouthGate'): mv(o, SH); seen.add(o); continue
            if o.data.users < 2: continue
            p = o.matrix_world.translation
            if any(a <= p.x <= b and c <= p.y <= d for a, b, c, d in B) and not (o.data.name.startswith(('Auto', 'Bicycle')) or o.data.name.startswith('Bin') and p.y > -645 and p.x < 470) and not wall(p.x + SH[0], p.y + SH[1]): mv(o, SH); seen.add(o); n += 1
    # the paving now reaches x = 532.6: shrubs west of the song stone go to its east side, the ginkgo at the corner back onto the lawn
    for o in [o for col in (E.cVeg, NEW['site'], NEW['veg']) for o in col.objects if o.type == 'MESH' and o.data.users > 1]:
        p = o.matrix_world.translation; k = o.data.name
        if 529.5 < p.x < 532.6 and -558.5 < p.y < -554 and k.startswith(('Bush', 'E_RoseBush')): mv(o, (1068.8 - 2 * p.x, 0))
        elif k.startswith('Ginkgo') and math.dist((p.x, p.y), (528, -554)) < .5: mv(o, (6.4, 4.))
    for k in names:
        o = bpy.data.objects.get(k)
        if o: o.location.x += SH[0]; o.location.y += SH[1]
    import campus_an; campus_an.build(E, bpy.data.collections['07_CampusBuildings'], (NEW['site'], NEW['veg']))      # north annexe
    for k in ('Close_Monument', 'Campus_Monument'): o = bpy.data.objects[k]; o.location.x += SM[0]; o.location.y += SM[1]
    print('campus_t5: axis of building 5 moved by %s, %d instances' % (SH, n)); return [O_ + d / E.SF for O_, d in zip(E.MO, SH)]


def bed(sg):
    a = lambda cx, cy, r, t0, t1, n: [(cx + r * math.cos(t), cy + r * math.sin(t)) for t in np.linspace(t0, t1, n)]
    rim = [(11.97, 18.68), (12.05, 20.3), (12.45, 22.3), (13.3, F)] + a(40.2, F - 7., 7., math.pi / 2, 0, 12) + a(44.7, 13.2, 2.5, 0, -math.pi / 2, 7) + [(39.86, 10.7)]
    back = [(39.86, 15.26), (29.64, 15.26), (29.64, 16.36), (11.97, 16.36)]
    return [(sg * u, v) for u, v in rim], [(sg * u, v) for u, v in back]


def make_spray(name, seed, h, ru, bark, leafmat, n=760, m=190, leaf=(.085, .015), low=.10, cone=0., core=None, up=.55, stems=5):
    """dense shrub to the ground: short sprays on an uneven egg-shaped crown, several stems. cone > 0 narrows the top"""
    g = np.random.default_rng(seed); d = g.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; ph = g.uniform(0, 6.283, 6)
    lump = 1 + .10 * np.sin(3 * np.arctan2(d[:, 1], d[:, 0]) + ph[0]) + .09 * np.sin(5 * d[:, 2] + ph[1]) + .07 * np.sin(7 * d[:, 0] + ph[2]) + g.normal(0, .05, n); k = lump * g.uniform(.45, 1., n) ** .45
    z = (d[:, 2] * k * .5 + .5) * h * (1 - low) + low * h; w = ru * (1 - cone * np.clip(z / h, 0, 1)); c = np.c_[d[:, 0] * k * w, d[:, 1] * k * w, np.maximum(z, .12)]
    ax = d * (1, 1, .6) + (0, 0, up) + g.normal(0, .22, (n, 3)); ax /= np.linalg.norm(ax, axis=1)[:, None]; L = g.uniform(.45, .85, n) * min(1., h / 4.); t = g.random((n, m)) ** .8
    s = np.cross(ax, g.normal(0, 1, (n, 3))); s /= np.linalg.norm(s, axis=1)[:, None]; q = np.cross(ax, s); an = g.uniform(0, 6.283, (n, m)); rr = (.05 + .30 * t * (1.15 - t)) * L[:, None] * g.random((n, m)) ** .5
    out = s[:, None] * np.cos(an)[..., None] + q[:, None] * np.sin(an)[..., None]; p = (c[:, None] + ax[:, None] * ((t - .35) * L[:, None])[..., None] + out * rr[..., None]).reshape(-1, 3)
    a = (ax[:, None] * .8 + out * .7).reshape(-1, 3) + g.normal(0, .35, (n * m, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, g.normal(0, 1, (n * m, 3))); b /= np.linalg.norm(b, axis=1)[:, None]; sz = g.uniform(.7, 1.35, (n * m, 1)); a *= sz * leaf[0]; b *= sz * leaf[1]
    p[:, 2] = np.maximum(p[:, 2], .03); lv = np.stack([p, p + a * .5 + b, p + a, p + a * .5 - b], 1).reshape(-1, 3); segs = []
    for i in range(stems):
        e = c[int(g.integers(n))] * (.75, .75, 1.); e[2] = max(e[2], .55 * h); P = [np.array([.10 * math.cos(i * 6.283 / stems), .10 * math.sin(i * 6.283 / stems), 0.])]; P += [P[0] + (e - P[0]) * (f, f, f ** .8) for f in (.3, .6, 1.)]
        segs += [(x, y, .017 * h * (1 - .28 * j), .017 * h * (1 - .28 * (j + 1))) for j, (x, y) in enumerate(zip(P, P[1:]))]
    for i in g.choice(n, n // 2, replace=False): o = np.array([0, 0, c[i][2] * .55]) + c[i] * (.35, .35, 0); segs.append((o, c[i], .008, .004))
    V, Fc = _tubes(segs, 5); nt = len(Fc); mats_ = [bark, leafmat]
    if core:      # dark inside, keeps the sky from showing through the middle
        N, K = 14, 8; k0 = len(V); V = list(V) + [((lambda e, a_: (ru * (1 - cone * (e * .5 + .5)) * .44 * math.cos(math.asin(e)) * math.cos(a_), ru * (1 - cone * (e * .5 + .5)) * .44 * math.cos(math.asin(e)) * math.sin(a_), h * (.12 + .33 * (e + 1))))(-1 + 2 * j / K, 6.283 * i / N)) for j in range(K + 1) for i in range(N)]
        Fc = list(Fc) + [(k0 + j * N + i, k0 + j * N + (i + 1) % N, k0 + (j + 1) * N + (i + 1) % N, k0 + (j + 1) * N + i) for j in range(K) for i in range(N)]; mats_.append(core)
    nv, nf, M = len(V), len(Fc), len(p); me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in V] + lv.tolist(), [], list(Fc) + (np.arange(M * 4).reshape(-1, 4) + nv).tolist())
    for x in mats_: me.materials.append(x)
    me.polygons.foreach_set('material_index', [0] * nt + [2] * (nf - nt) + [1] * M); me.attributes.new('rnd', 'FLOAT', 'FACE').data.foreach_set('value', np.concatenate([np.zeros(nf), np.repeat(g.random(n) * .5, m) + g.random(M) * .5]).astype(np.float32)); me.update(); return me


def build(E, O, SF, cols, look):
    """O: middle of the front in old units; cols = (site, vegetation) collections that take the new objects"""
    old = set(bpy.data.materials); cS, cV = cols; r = np.random.default_rng(20261231); u_ = lambda a, b: float(r.uniform(a, b)); c, s = math.cos(PHI), math.sin(PHI); ox, oy = O[0] * SF, O[1] * SF
    W = lambda u, v: (ox + u * c + v * s, oy + u * s - v * c); loc = lambda x, y: ((x - ox) * c + (y - oy) * s, (x - ox) * s - (y - oy) * c)
    B = {sg: bed(sg) for sg in (-1, 1)}; poly = {sg: a + b for sg, (a, b) in B.items()}; bpy.context.view_layer.update(); n = 0
    for col in {E.cVeg, E.cSite, cS, cV}:      # planting of the first version
        for o in list(col.objects):
            if o.type != 'MESH' or o.data.users < 2 or o.hide_render: continue
            p = o.matrix_world.translation; u, v = loc(p.x, p.y)
            if p.z < .6 and 10 < v < 25.6 and 11.9 < abs(u) < 50 and (any(inside((u, v), q) for q in poly.values()) or 15.3 < v and abs(u) < 49.2 and not o.data.name.startswith(('Leaf', 'Litter'))): bpy.data.objects.remove(o); n += 1
    m = MB('Teach5Beds'); ker = mat_tile('T5_Kerb', (.335, .325, .305), (.305, .295, .275), (.13, .125, .115), .8, .4, .006, .8, streak=.06, blotch=.2, speck=.1); line_ = mat_plain('T5_BayLine', (.52, .52, .49), .7, var=.35, scale=5.)
    for sg, (rim, back) in B.items():
        q = [W(*p) for p in rim + back]; q = q if sg < 0 else q[::-1]; a = sum(x[0] * y[1] - y[0] * x[1] for x, y in zip(q, q[1:] + q[:1])); m.face([(*p, ZL) for p in (q if a > 0 else q[::-1])], E.lawn)
        R = np.array(rim); T = np.gradient(R, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1) * sg; I = R - N * .13; I[-1, 0] = R[-1, 0]; L = 0.
        for i in range(len(R) - 1):
            l = float(np.linalg.norm(R[i + 1] - R[i])); o0, o1, i0, i1 = W(*R[i]), W(*R[i + 1]), W(*I[i]), W(*I[i + 1])
            for f, uv in (([(*o0, .11), (*o1, .11), (*i1, .11), (*i0, .11)], (0, .13)), ([(*o0, -.02), (*o1, -.02), (*o1, .11), (*o0, .11)], (0, .13)), ([(*i0, ZL - .02), (*i1, ZL - .02), (*i1, .11), (*i0, .11)], (0, .06))): m.face(f, ker, [(L, uv[0]), (L + l, uv[0]), (L + l, uv[1]), (L, uv[1])])
            L += l
    for k in range(11): u = 11.95 + 2.45 * k; m.face([(*W(a, b), .008) for a, b in ((u - .05, F + 4.95), (u + .05, F + 4.95), (u + .05, F + .05), (u - .05, F + .05))], line_)
    m.build(cS)
    # ---- planting
    core = mat_plain('T5_ShrubCore', (.018, .024, .012), .95, var=.4); Lj = mat_leaf('T5_LeafJuniper', (.022, .040, .018), (.080, .105, .045), .16); Ls = mat_leaf('T5_LeafShrub', (.050, .075, .016), (.285, .255, .060), .38); Lr = mat_leaf('T5_LeafRed', (.045, .009, .010), (.175, .028, .022), .35)
    J = [make_spray('T5_Juniper%d' % i, 901 + i, h, w, E.bark, Lj, core=core) for i, (h, w) in enumerate(((5.6, 3.1), (5.3, 2.75)))]; K = make_spray('T5_JuniperCone', 911, 5.9, 2.05, E.bark, Lj, n=560, cone=.78, core=core, up=1.1, stems=1)
    H = [make_spray('T5_Shrub%d' % i, 921 + i, h, w, E.bark, Ls, n=230, m=95, leaf=(.060, .021), low=.04, up=1.2, stems=9) for i, (h, w) in enumerate(((2.15, 1.35), (2.0, 1.2), (2.3, 1.4)))]
    A = [make_spray('T5_RedShrub%d' % i, 931 + i, h, w, E.bark, Lr, n=230, m=80, leaf=(.060, .021), low=.12, up=.9, stems=7) for i, (h, w) in enumerate(((2.9, 1.9), (2.5, 1.7)))]
    put = lambda me, u, v, k=1., z=ZL - .02: inst(me, cV, *W(u, v), z, 1, rz=u_(0, 6.283), sc=(k, k, k * u_(.96, 1.05)))
    for sg in (-1, 1):
        put(J[0], sg * (16.0 if sg > 0 else 17.6), 19.75, 1.); put(J[1], sg * 38.7, 19.3, .98)
        for i, u in enumerate((22.4, 27.1, 31.8)): put(H[(i + (sg > 0)) % 3], sg * u + u_(-.15, .15), 19.6 + u_(-.15, .15), u_(.95, 1.05))
        for me, u, v in ((A[0], 43.3, 13.2), (A[1], 45.0, 16.2), (A[0], 43.4, 19.0)): put(me, sg * u, v, u_(.9, 1.05))
    put(H[1], 13.75, 20.6, .74); put(K, -13.75, 20.7, .88)
    for sg in (-1, 1):
        for u in np.arange(12.5, 47.2, 1.):
            for v in np.arange(11.2, F, 1.):
                if all(inside((sg * u + a, v + b), poly[sg]) for a in (-.56, .56) for b in (-.56, .56)): inst(E.GP[int(r.integers(len(E.GP)))], cV, *W(sg * u, v), ZL, 1, rz=PHI + int(r.integers(4)) * math.pi / 2, sc=(.5, .5, u_(.7, 1.05)))
    LS = [me for me in bpy.data.meshes if me.name.startswith('LeafSparse')][:3]
    for sg in (-1, 1):
        for u, v in ((15.5, 22.), (24., 21.5), (33., 21.), (43., 21.)): LS and inst(LS[int(r.integers(len(LS)))], cV, *W(sg * u, v), ZL + .03, 1, rz=u_(0, 6.28), sc=(.9, .9, 1))
    for k, u in (('Auto1', 13.17), ('Auto0', 15.62), ('Auto2', 18.07)):      # three cars nose to the bed, as in the video
        if k in bpy.data.meshes: inst(bpy.data.meshes[k], cS, *W(u, F + 2.75), 0, 1, rz=PHI + math.pi / 2, sc=(1, 1, 1))
    for o in cV.objects:
        if o.data and o.data.name.startswith('T5_'): o.display_type = 'BOUNDS'
    # ---- cameras
    p = (27., 32.); az = -.72 - PHI; w = W(*p); look('Campus_Teach5Beds', (*w, 1.68), (w[0] + 10 * math.sin(az), w[1] + 10 * math.cos(az), 1.68 + 10 * math.tan(.13)), 18.95, (1600, 900))      # view of BV1V5hk6QEc5 11:04, but standing clear of the bow of the monument
    look('Campus_Teach5BedsAir', (*W(60., 74.), 40.), (*W(17., 14.), 0.), 36, (1600, 1000))
    new = [x for x in bpy.data.materials if x not in old]; add_haze((.55, .66, .80), 8000., .62, only=new); print('campus_t5: %d first-version plants cleared, %d new materials' % (n, len(new)))
