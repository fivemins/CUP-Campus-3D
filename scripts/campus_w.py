# Ornamental pool on the south axis (water and fountains) and the two courts of the library. TRUE metres, building datum (z 0 = south plaza).
# Evidence: satellite image (outline, weirs), drone clips BV16G4y1Z7oD 2-12 s and BV1Ke4y1s7Bp 2-3 s (basins, spray pipes, channels), BV1vf4y1q7s8 8 s
# (pipe, nozzles and pumps close up), p13_00, p13_02 (weirs, pump cage), p12_13 (water standing about .3 m below the walk).
# Every public picture shows the fountain switched off: nozzle positions are observed, jet heights and water levels are inferred.
import bpy, math
import numpy as np
from kit2 import *
from kit2 import _n
HW = 5.9; YS, W1, W2, W3, YNE = -182.3, -163.9, -145.7, -128.2, -115.0      # measured again on four images (2026-12-28); half width; south wall, three weirs, north edge
FA, FB, FC, FD = -.88, -.50, -.18, -.045      # floors from south to north
WA, WB, WC, WL = -.56, -.375, -.055, -.022      # water levels
YCH = (-125.5, -121.7, -117.9); XCH = 3.1      # spray channels of the north basin: two rectangles side by side
JET_RAIL, JET_CH = 1.25, 1.9      # jet heights (inferred)

def mat_water(name, tint, wave, strength, rough=.015, scale=(1.6, 7.)):
    """see-through surface: Fresnel mirror over a tinted view of the floor, two sizes of ripples"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); out = _n(N, 'OutputMaterial'); geo = _n(N, 'NewGeometry')
    h = None
    for s, k in zip(scale, (1., .35)):
        t = _n(N, 'TexNoise'); t.inputs['Scale'].default_value = s; t.inputs['Detail'].default_value = 3; t.inputs['Distortion'].default_value = .6; L.new(geo.outputs['Position'], t.inputs['Vector']); q = _n(N, 'Math', operation='MULTIPLY'); L.new(t.outputs['Fac'], q.inputs[0]); q.inputs[1].default_value = k
        if h: a = _n(N, 'Math', operation='ADD'); L.new(h, a.inputs[0]); L.new(q.outputs[0], a.inputs[1]); h = a.outputs[0]
        else: h = q.outputs[0]
    bp = _n(N, 'Bump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = wave; L.new(h, bp.inputs['Height'])
    fr = _n(N, 'Fresnel'); fr.inputs['IOR'].default_value = 1.33; L.new(bp.outputs[0], fr.inputs['Normal']); t = _n(N, 'BsdfTransparent'); t.inputs[0].default_value = (*tint, 1); g = _n(N, 'BsdfAnisotropic'); g.inputs['Roughness'].default_value = rough; L.new(bp.outputs[0], g.inputs['Normal'])
    mx = _n(N, 'MixShader'); L.new(fr.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface']); return m

def mat_spray(name, opacity):
    """white water: scattering droplets, partly see-through"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); out = _n(N, 'OutputMaterial')
    d, tl, t, g = _n(N, 'BsdfDiffuse'), _n(N, 'BsdfTranslucent'), _n(N, 'BsdfTransparent'), _n(N, 'BsdfAnisotropic'); d.inputs[0].default_value = tl.inputs[0].default_value = (.86, .89, .92, 1); g.inputs['Roughness'].default_value = .12
    a, b, c = (_n(N, 'MixShader') for _ in range(3)); a.inputs[0].default_value = .5; L.new(d.outputs[0], a.inputs[1]); L.new(tl.outputs[0], a.inputs[2]); b.inputs[0].default_value = .22; L.new(a.outputs[0], b.inputs[1]); L.new(g.outputs[0], b.inputs[2])
    c.inputs[0].default_value = opacity; L.new(t.outputs[0], c.inputs[1]); L.new(b.outputs[0], c.inputs[2]); L.new(c.outputs[0], out.inputs['Surface']); return m

def jet(name, h, drop, seed, mat, core, n=520):
    """one vertical jet, frozen at about 1/125 s: a solid thread that breaks up, droplets on ballistic paths falling back `drop` below the nozzle, splash at the foot"""
    r = np.random.default_rng(seed); G = 9.81; v0 = math.sqrt(2 * G * h); T = (v0 + math.sqrt(v0 * v0 + 2 * G * drop)) / G
    t = T * r.random(n) ** .8; a = r.uniform(0, 2 * math.pi, n); vr = np.abs(r.normal(0, .045 * math.sqrt(h), n)) + .012; k = r.uniform(.90, 1.02, n)      # slower drops peak lower
    x, y, z = vr * t * np.cos(a), vr * t * np.sin(a), v0 * k * t - G * t * t / 2; vz = v0 * k - G * t; ok = z > -drop; V, F, M = [], [], []
    for X, Y, Z, w, ca, sa, u in zip(x[ok], y[ok], z[ok], vz[ok], np.cos(a[ok]), np.sin(a[ok]), vr[ok]):
        l = max(.006, abs(w) * .004); q = r.uniform(.0022, .0062); i = len(V); tx, ty = u / (abs(w) + .3) * ca * l, u / (abs(w) + .3) * sa * l
        V += [(X + tx, Y + ty, Z + l), (X + q, Y, Z), (X, Y + q, Z), (X - q, Y, Z), (X, Y - q, Z), (X - tx, Y - ty, Z - l)]
        F += [(i, i + 1, i + 2), (i, i + 2, i + 3), (i, i + 3, i + 4), (i, i + 4, i + 1), (i + 5, i + 2, i + 1), (i + 5, i + 3, i + 2), (i + 5, i + 4, i + 3), (i + 5, i + 1, i + 4)]; M += [0] * 8
    zz = np.linspace(0, h * .80, 15); rr = .0065 + .010 * (zz / h) ** 1.4; wob = r.normal(0, .0022, (15, 2)) * (zz / h * 3)[:, None]; i0 = len(V); c = 7
    for Z, R_, w in zip(zz, rr, wob): V += [(w[0] + R_ * math.cos(2 * math.pi * j / c), w[1] + R_ * math.sin(2 * math.pi * j / c), Z) for j in range(c)]
    for i in range(14): F += [(i0 + i * c + j, i0 + i * c + (j + 1) % c, i0 + (i + 1) * c + (j + 1) % c, i0 + (i + 1) * c + j) for j in range(c)]; M += [1] * c
    for _ in range(90):      # splash crown on the water
        b, d, q = r.uniform(0, 6.283), abs(r.normal(0, .075)) + .01, r.uniform(.003, .008); X, Y, Z = d * math.cos(b), d * math.sin(b), -drop + r.exponential(.028); i = len(V)
        V += [(X, Y, Z + q), (X + q, Y, Z), (X - q * .5, Y + q * .87, Z), (X - q * .5, Y - q * .87, Z)]; F += [(i, i + 1, i + 2), (i, i + 2, i + 3), (i, i + 3, i + 1), (i + 1, i + 3, i + 2)]; M += [0] * 4
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(mat); me.materials.append(core); me.polygons.foreach_set('material_index', M); me.update(); return me

def pool(E, col):
    """basins, weirs, spray pipes, channels, water, jets"""
    m = MB('PoolBasin'); mo, pf, gran = E.mosaic, E.poolf, E.granite; dark = mat_tile('PoolSlateWet', (.050, .058, .066), (.038, .045, .052), (.018, .020, .022), .60, .30, .006, .22, .5, streak=0, blotch=.22, speck=.06)
    red, br, st, pump = mat_plain('SprayPipeRed', (.26, .022, .018), .45, var=.25, scale=3), E.bronze, mat_plain('SprayValve', (.10, .095, .09), .4, .6), mat_plain('PumpDark', (.035, .045, .040), .5, .3, var=.3)
    sl, wh = E.gdark, mat_plain('ChannelCoverPale', (.55, .56, .55), .5)
    wall = lambda x0, y0, x1, y1, z0, z1, mt: m.face([(x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1)], mt)
    for y0, y1, z, mt in ((YS, W1, FA, pf), (W1, W2, FB, pf), (W2, W3, FC, pf), (W3, YNE, FD, dark)):
        m.face([(-HW, y0, z), (HW, y0, z), (HW, y1, z), (-HW, y1, z)], mt); wall(-HW, y0, -HW, y1, z, 0, mo); wall(HW, y1, HW, y0, z, 0, mo)
    wall(HW, YS, -HW, YS, FA, 0, mo); wall(-HW, YNE, HW, YNE, FD, 0, mo)
    for y, z0, z1 in ((W1, FA, FB + .11), (W2, FB, FC + .11), (W3, FC, FD + .004)): wall(-HW, y, HW, y, z0, z1, mo); m.box(-HW, HW, y, y + .28, z1 - .2, z1, mo, pf)
    for x in (-HW - .28, HW): m.box(x, x + .28, YS, YNE, -.02, -.002, gran)
    for y in (YS - .28, YNE): m.box(-HW - .28, HW + .28, y, y + .28, -.02, -.003, gran)
    # spray pipes: 7.6 m of red pipe on legs behind each weir and along the south wall, 38 nozzles .2 m apart, two pumps (close view in the snow clip)
    tips = []
    for y, fz in ((W1 + .62, FB), (W2 + .62, FC), (YS + .30, FA + .30)):
        z = fz + .27; m.tube((-3.8, y, z), (3.8, y, z), .055, red, 12)
        for sg in (-1, 1): m.tube((sg * 3.8, y, z), (sg * 3.8, y, z + .15), .045, st, 10)
        for x in (-3.6, -1.2, 1.2, 3.6): m.tube((x, y, fz - (.30 if y < W1 else 0)), (x, y, z), .016, red, 6)
        for x in (-1.9, 1.9): m.tube((x - .45, y + .22, fz + .1), (x + .05, y + .22, fz + .1), .085, pump, 12); m.tube((x + .05, y + .22, fz + .1), (x + .05, y, z), .04, red, 8)
        for x in np.linspace(-3.7, 3.7, 38): m.tube((x, y, z + .04), (x, y, z + .13), .012, st, 6); m.tube((x, y, z + .13), (x, y, z + .20), .006, br, 5); tips.append((x, y, z + .20))
    # pump cage against the first weir (p13_02)
    cg = mat_plain('CageRust', (.20, .085, .045), .75, var=.3, scale=4); x0, x1, y0, y1, zt = 4.25, 5.86, W1 - .95, W1 - .03, FB + .13
    for a in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): m.tube((*a, FA), (*a, zt), .022, cg, 5)
    for z in (FA + .03, zt):
        for a, b in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))): m.tube((*a, z), (*b, z), .018, cg, 5)
    for x in np.arange(x0 + .05, x1, .05): m.tube((x, y0, FA), (x, y0, zt), .0028, cg, 3); m.tube((x, y0, zt), (x, y1, zt), .0028, cg, 3)
    for z in np.arange(FA + .05, zt, .05): m.tube((x0, y0, z), (x1, y0, z), .0028, cg, 3); m.tube((x0, y0, z), (x0, y1, z), .0028, cg, 3)
    m.box(x0 + .3, x1 - .5, y0 + .25, y1 - .2, FA, FA + .34, pump)
    # north basin: covered channels in the shape of the character 日, pale covers along the two long sides
    for y in YCH: m.face([(-XCH, y - .16, FD + .003), (XCH, y - .16, FD + .003), (XCH, y + .16, FD + .003), (-XCH, y + .16, FD + .003)], sl); [m.box(x, x + .05, y - .15, y + .15, FD, FD + .008, st) for x in np.arange(-XCH + .02, XCH - .05, .10)]
    for sg in (-1, 1): a, b = sorted((sg * XCH, sg * (XCH + .42))); m.box(a, b, YCH[0] - .16, YCH[2] + .16, FD - .02, FD + .010, wh)
    ch = [(x, y, FD + .012) for y in YCH for x in np.linspace(-2.7, 2.7, 9)]
    for x, y, z in ch: m.cyl(x, y, .035, .025, FD, z, br, 10)
    m.build(col)
    # water: still in the three basins, a film running over the dark floor and down each weir
    w = MB('PoolWater'); wt = mat_water('PoolWaterMat', (.66, .80, .80), .012, .55); wf = mat_water('PoolFilmMat', (.90, .94, .95), .004, .35, scale=(2.2, 9.)); fall = mat_water('PoolFallMat', (.88, .93, .94), .03, .9, .06, (5., 14.))
    for y0, y1, z, mt in ((YS, W1, WA, wt), (W1 + .28, W2, WB, wt), (W2 + .28, W3, WC, wt), (W3, YNE, WL, wf)): w.face([(-HW, y0, z), (HW, y0, z), (HW, y1, z), (-HW, y1, z)], mt)
    for y, z0, z1 in ((W1, WA, FB + .118), (W2, WB, FC + .118), (W3, WC, WL)):
        w.face([(-HW, y - .012, z0), (HW, y - .012, z0), (HW, y - .012, z1), (-HW, y - .012, z1)], fall)
        if z1 != WL: w.face([(-HW, y - .012, z1), (HW, y - .012, z1), (HW, y + .30, z1), (-HW, y + .30, z1)], wf)
    foam = mat_spray('FoamMat', .34); r = np.random.default_rng(20270101)
    for y, z in ((W1, WA), (W2, WB), (W3, WC)):      # broken foam line where the water falls
        for _ in range(260): x, d, q = r.uniform(-HW + .05, HW - .05), r.exponential(.07), r.uniform(.008, .03); w.face([(x + q * r.uniform(.6, 1.5) * math.cos(b), y - .03 - d + q * .6 * math.sin(b), z + .003) for b in np.linspace(0, 6.283, 7, endpoint=False)], foam)
    w.build(col)
    sp, co = mat_spray('SprayMat', .68), mat_spray('JetCoreMat', .55)
    A = [jet('JetRail%d' % i, JET_RAIL * k, .42, 31 + i, sp, co, 420) for i, k in enumerate((1., .97, 1.03, .94, 1.01))]; B = [jet('JetTall%d' % i, JET_CH * k, .0, 51 + i, sp, co, 820) for i, k in enumerate((1., .96, 1.04))]
    for i, (x, y, z) in enumerate(tips): o = inst(A[int(r.integers(5))], col, x, y, z, 1., rz=r.uniform(0, 6.283), sc=(1.25, 1.25, r.uniform(.90, 1.08)))
    for x, y, z in ch: k = 1. - .30 * (x / 2.7) ** 2; inst(B[int(r.integers(3))], col, x, y, z, 1., rz=r.uniform(0, 6.283), sc=(1.3, 1.3, k * r.uniform(.92, 1.06)))

def courts(E, col, colv, M):
    """the two courts inside the library: concrete paths, planted beds, big trees (straight-down drone frames 184-192 s, curved west path from the official plan)"""
    import campus_n
    r = np.random.default_rng(20270102); g = MB('LibraryCourts'); z = lambda x, y, d: (x, y, campus_n.dz(x, y) + d); pv = mat_tile('CourtConcrete', (.23, .215, .19), (.21, .195, .172), (.10, .09, .08), 3., 3., .010, .85, streak=0, blotch=.32, speck=.10)
    gr = E.lawn; soil = E.soil
    def patch(pts, mt, d):      # fan of thin strips so that the slope between y 0 and 24 is followed
        c = np.mean(pts, 0); n = 5
        for a, b in zip(pts, list(pts[1:]) + [pts[0]]):
            for i in range(n):
                q = [c + (np.array(p) - c) * s for p, s in ((a, i / n), (a, (i + 1) / n), (b, (i + 1) / n), (b, i / n))]
                if i == 0: q = q[1:3] + [c]; q = [q[2], q[0], q[1]]
                g.face([z(*p, d) for p in q], mt)
    blob = lambda cx, cy, a, b, rot=0., n=26: [(cx + a * math.cos(t) * math.cos(rot) - b * math.sin(t) * math.sin(rot), cy + a * math.cos(t) * math.sin(rot) + b * math.sin(t) * math.cos(rot)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    dense = lambda q: [tuple(np.array(a) + (np.array(b) - a) * i / m) for a, b in zip(q, q[1:] + q[:1]) for m in [max(1, math.ceil(math.dist(a, b) / 2.))] for i in range(m)]
    for sg in (1, -1): patch(dense([(sg * x, y) for x, y in ((6.6, -9.4), (16.2, -18.6), (27.0, -8.4), (28.0, .95), (27.0, 10.2), (9.6, 27.0), (6.2, 20.2), (9.8, 9.5), (9.6, 3.0), (12.0, -3.5))])[::sg], pv, -.012)
    P = E.protos; BU = E.BU
    # east court: a large bed of low dark shrubs with one pink tree, grass along the north-east wing
    beds = [(blob(20.2, -5.2, 5.6, 4.6, .3), soil, .012), (blob(18.6, 13.2, 4.6, 1.7, -.78), gr, .012), (blob(12.6, 19.8, 2.8, 1.5, -.78), gr, .012), (blob(16.2, -13.2, 2.6, 1.5, .78), soil, .012)]
    # west court: tree groves on both sides of a curved path
    beds += [(blob(-22.0, -3.2, 5.4, 4.6, .8), soil, .012), (blob(-12.6, 15.6, 3.4, 2.6, .4), soil, .012), (blob(-25.2, 8.4, 1.9, 1.5), soil, .012)]
    for q, mt, d in beds: patch(q, mt, d)
    g.build(col)
    def bush(x, y, s): inst(BU[int(r.integers(len(BU)))], colv, x, y, campus_n.dz(x, y) - .05, s, rz=r.uniform(0, 6.283), sc=(s, s, s * .72))
    for (cx, cy, a, b, rot, n, s0, s1) in ((20.2, -5.2, 5.0, 4.0, .3, 46, .8, 1.25), (16.2, -13.2, 2.1, 1.1, .78, 9, .7, 1.1), (-22., -3.2, 4.8, 4., .8, 16, .6, 1.), (-12.6, 15.6, 2.8, 2., .4, 9, .6, 1.), (-25.2, 8.4, 1.3, .9, 0, 5, 1.0, 1.4)):
        for _ in range(n): t, q = r.uniform(0, 6.283), math.sqrt(r.random()); u, v = a * q * math.cos(t), b * q * math.sin(t); bush(cx + u * math.cos(rot) - v * math.sin(rot), cy + u * math.sin(rot) + v * math.cos(rot), r.uniform(s0, s1))
    def tree(k, x, y, s): inst(P[k][int(r.integers(len(P[k])))], colv, x, y, campus_n.dz(x, y) - .05, s, rz=r.uniform(0, 6.283), sc=(s, s, s))
    for k, x, y, s in (('BR', -20.6, -5.6, .82), ('BR', -23.6, .6, .74), ('GG', -17.6, -1.6, .72), ('BR', -12.6, 15.6, .70), ('MP', 21.8, 1.4, .62), ('MP', 14.2, 16.6, .50), ('GG', 16.0, -12.8, .52)): tree(k, x, y, s)

def gardens(E, col, colv, M):
    """two courtyard gardens drawn on the official plan but missing before: the octagonal garden between the chemistry buildings and the round one with the bust of Niels Bohr
    in the court of science building A. Outlines and paths follow the plan (+-2 m); shrubs, pedestal and bust are inferred."""
    r = np.random.default_rng(20270103); g = MB('PlanGardens'); lawn, pw, gran = E.lawn, bpy.data.materials['PavingPale'], E.granite; ker = bpy.data.materials['Kerb']; bz = mat_plain('BohrBronze', (.10, .062, .035), .38, .75, var=.2, scale=6)
    n = 0; C1, C2 = np.array([165., 57.5]), np.array([-69., 104.])
    for o in list(colv.objects):
        x, y = o.matrix_basis.translation[:2]
        if (abs(x - C1[0]) < 20 and abs(y - C1[1]) < 22) or math.hypot(x - C2[0], y - C2[1]) < 12.5: bpy.data.objects.remove(o); n += 1
    def bed(q, c):
        q = [(c[0] + x, c[1] + y) for x, y in q]; m = len(q); area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])); q = q if area > 0 else q[::-1]; cx = np.mean(q, 0); i = [tuple(np.array(p) + (cx - p) / np.linalg.norm(cx - p) * .16) for p in q]
        g.face([(*p, .05) for p in i], lawn)
        for k in range(m): a, b, a_, b_ = q[k], q[(k + 1) % m], i[k], i[(k + 1) % m]; g.face([(*a, -.06), (*b, -.06), (*b, .10), (*a, .10)], ker); g.face([(*a, .10), (*b, .10), (*b_, .10), (*a_, .10)], ker)
    # chemistry court: diamond lawn with a paved oval across it, ring joint in the middle, four short walks at the corners of the oval, round bed in the south point (images 2022-06, 2024-01, 2025-04; +-1 m)
    O = np.array([166.7, 57.6]); hx, hr = 7.6, 5.1; dia = [(168.5, 39.6), (176.2, 46.6), (181.4, 52.), (183., 58.), (180., 66.), (172., 79.), (161.5, 79.), (154.6, 67.6), (151.2, 60.6), (153.2, 53.8)]
    bed([(x - C1[0], y - C1[1]) for x, y in dia], C1); arc = lambda x, a, b, R=hr: [(O[0] + x + R * math.cos(t), O[1] + R * math.sin(t)) for t in np.linspace(a, b, 15)]; oval = lambda R: arc(hx, -math.pi / 2, math.pi / 2, R) + arc(-hx, math.pi / 2, math.pi * 1.5, R)
    a, b = oval(hr), oval(hr + .32); g.face([(*p, .062) for p in a], pw, a); m = len(a)
    for i in range(m):      # low granite edge, open at the four walks
        j = (i + 1) % m; x, y = (a[i][0] + a[j][0]) / 2 - O[0], (a[i][1] + a[j][1]) / 2 - O[1]
        if i in (14, 29) or all(math.hypot(abs(x) - 8.6, abs(y) - 5.) > .9 for _ in (0,)): g.face([(*a[i], .30), (*a[j], .30), (*b[j], .30), (*b[i], .30)], gran); g.face([(*b[i], .0), (*b[j], .0), (*b[j], .30), (*b[i], .30)], gran); g.face([(*a[j], .06), (*a[i], .06), (*a[i], .30), (*a[j], .30)], gran)
    for sx, sy, ex, ey in ((-1, 1, 156.2, 66.4), (1, 1, 177.2, 66.8), (-1, -1, 155.8, 49.6), (1, -1, 177.4, 49.4)):
        p, q = O + (sx * 8.6, sy * 4.7), np.array([ex, ey]); d = (q - p) / np.linalg.norm(q - p); k = np.array([-d[1], d[0]]) * .75; g.face([(*(p - k), .058), (*(q - k), .058), (*(q + k), .058), (*(p + k), .058)], pw)
    bed([(x - C1[0], y - C1[1]) for x, y in ((177.6, 50.), (185.6, 45.4), (185.8, 36.8), (176.6, 41.))], C1)      # lawn corner south-east of the lane
    ring = lambda R0, R1, z, mt, c=O: [g.face([(c[0] + R * math.cos(t), c[1] + R * math.sin(t), z) for R, t in ((R0, u), (R1, u), (R1, v), (R0, v))], mt) for u, v in zip(np.linspace(0, 6.2832, 33), np.linspace(0, 6.2832, 33)[1:])]
    ring(2.5, 2.9, .066, gran); ring(0., 1.5, .066, gran); ring(3.1, 3.35, .11, gran, (167., 45.9)); ring(0., 3.1, .07, E.soil, (167., 45.9))
    ball = lambda x, y, s: inst(E.BU[int(r.integers(len(E.BU)))], colv, x, y, .02, 1, rz=r.uniform(0, 6.283), sc=(s, s, s * .95))
    for R, k in ((2.6, 13), (1.6, 8), (.5, 2)):      # 推测: low shrubs in the round bed
        for t in np.linspace(0, 6.283, k, endpoint=False): ball(167. + R * math.cos(t), 45.9 + R * math.sin(t), .8)
    P = E.protos; tree = lambda k, x, y, s: inst(P[k][int(r.integers(len(P[k])))], colv, x, y, .0, 1, rz=r.uniform(0, 6.283), sc=(s, s, s))
    for x, y, k, s in ((162.4, 72.4, 'CO', .95), (166.6, 74.6, 'CO', .8), (172.6, 71., 'GK', .6), (157.4, 70., 'GK', .55), (180.6, 45., 'CO', .9), (155., 64.6, 'MP', .8), (167.6, 41.8, 'NK', .5)): tree(k, x, y, s)      # the dark crowns are evergreen on every winter image
    # science court: ring walk 2.4 m wide, four quarter lawns, the bust on a round pavement in the middle
    ci = lambda R, a0, a1, m=10: [(R * math.cos(a), R * math.sin(a)) for a in np.linspace(a0, a1, m)]
    for i in range(48):
        a, b = 2 * math.pi * i / 48, 2 * math.pi * (i + 1) / 48; g.face([(C2[0] + 11. * math.cos(t), C2[1] + 11. * math.sin(t), -.016) for t in (a, b)] + [(*C2, -.016)], pw)
    for i in range(4):
        a, b = math.pi / 2 * i, math.pi / 2 * (i + 1); q = ci(8.4, a + .12, b - .12) + ci(2.9, b - .36, a + .36, 6); w = [(C2[0] + x, C2[1] + y) for x, y in q]
        g.face([(*p, .05) for p in w], lawn); [(g.face([(*p, -.06), (*s, -.06), (*s, .06), (*p, .06)], ker)) for p, s in zip(w, w[1:] + w[:1])]
    for t in np.linspace(0, 2 * math.pi, 28, endpoint=False):
        if min(abs((t + .001) % (math.pi / 2)), abs(math.pi / 2 - (t + .001) % (math.pi / 2))) > .2: ball(C2[0] + 7.7 * math.cos(t), C2[1] + 7.7 * math.sin(t), .62)
    x, y = C2; g.box(x - .75, x + .75, y - .75, y + .75, -.02, .16, gran); g.box(x - .42, x + .42, y - .36, y + .36, .16, 1.55, gran); g.box(x - .47, x + .47, y - .41, y + .41, 1.55, 1.62, gran)
    prof = [(.30, .20, 1.62), (.33, .21, 1.76), (.31, .19, 1.90), (.17, .13, 1.98), (.075, .085, 2.04), (.078, .092, 2.10), (.105, .125, 2.16), (.118, .142, 2.25), (.115, .140, 2.34), (.085, .105, 2.42), (.02, .03, 2.46)]; e = lambda a, b, z: [(x + a * math.cos(t), y + b * math.sin(t) - (.03 if z > 2.0 else 0), z) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    for p, q in zip(prof, prof[1:]): A, B = e(*p), e(*q); [g.face([A[k], A[(k + 1) % 20], B[(k + 1) % 20], B[k]], bz) for k in range(20)]
    g.build(col); print('plan gardens: %d old plants removed' % n)
