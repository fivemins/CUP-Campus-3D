# Lawns, gardens and planting of the north campus, corrected against the official plan (user screenshots of 2026-12-28), the Esri images of
# 2022-06-29 / 2024-01-18 / 2025-04-24 / 2026-08-05 and the campus walk BV1V5hk6QEc5 01:51-01:55. TRUE metres. Called last in campus_s.build_site().
#   garden W   in campus_gw.py: ring path, the two red pergolas, rock, pines
#   garden E   Mengxi Yuan: Shen Kuo and the stele on the west lawn, path that bends round one big pine, red granite benches, rose bed, two standing
#              stones, three leaning pines (BV1eu4y1B77N 00:47-00:53; p12_10, p12_11, p12_14, p00_07; second bench row BV1vf4y1q7s8 00:21)
#   aprons     red paving with three lawns on each side of the library's south corners (all four images)
#   evergreens read off the winter images; everything else keeps its place
# 推测: which evergreen is which species, the planting of the middle beds.
import bpy, math, numpy as np, campus_z1, campus_gw as gw
from campus_gw import ROCK, PINES
from kit import make_bush, make_tree, mat_leaf
from kit2 import *
from campus_b import inside, inset
C = gw.CW
C2 = np.array([66.3, -41.]); pol2 = lambda r, a: (C2[0] + r * math.cos(math.radians(a)), C2[1] + r * math.sin(math.radians(a)))      # garden E: the big pine (same dark crown in all four images)
PATHS = gw.PATHS + [('ge1', [(83.6, -16.6), (76., -20.6), (68.5, -25.6), (63.4, -30.8), *[pol2(7., a) for a in (138, 160, 182, 204, 226, 248, 268)], (70.6, -48.2), (75., -49.5), (77.8, -52.), (78.8, -55.8)], 1.9), ('ge2', [(63.6, -30.6), (61., -27.4), (57.8, -23.6)], 1.9)]
SHEN, TURN = campus_z1.MENGXI_NEW, campus_z1.MENGXI_TURN      # solved from the video: view past the statue to the slogan letters and the library steps
mx = lambda x, y: campus_z1._xf2(SHEN, TURN, x, y)
MPINES = [(55.7, -37.8), (54.9, -42.3), (60.8, -48.9)]; STONE, SMALL = (56.4, -43.7), (58., -42.4); BED = (57.3, -46.0)      # leaning pines, standing stone, small white stone, rose bed beside the path
PLOTW = [(-84., -8.), (-74., -7.6), (-69., -13.4), (-49., -34.5), (-50.5, -43.6), (-66., -57.6), (-74.5, -65.), (-84., -56.)]      # inside the kerbs
PLOTE = [(49., -34.5), (69., -13.4), (77., -4.), (83.2, 0.), (83.4, -28.), (84.6, -50.), (79., -53.6), (71.8, -62.), (59.6, -51.2), (47.4, -39.4)]
# aprons: s along the foot of the library terraces, d away from it (west side; the east side is its mirror image)
L0, U, N = np.array([-57.5, -3.]), np.array([.736, -.677]), np.array([-.677, -.736]); sd = lambda s, d, m=1: ((L0 + U * s + N * d)[0] * m, (L0 + U * s + N * d)[1])
APRON = [(-9.5, -4.5), (31.6, -4.5), (31.6, 11.7), (0., 9.45), (-4., 9.2), (-8., 5.)]; LAWNS = [(2.2, 4.9), (13.5, 4.9), (24.9, 4.9)]; HL, HD = 3.6, 2.4
apron = lambda m, g=0.: [sd(s, d, m) for s, d in APRON]
# evergreens with a clear dark crown in at least two winter images (crown = ground + about 1.5 m north)
EVER = [(-43, -66), (-45.5, -63.5), (38, -63), (41, -60.5), (73.8, -27.4), (34, 60), (30.5, 56), (-49, 56), (-46, 76), (-49.5, 73.5), (162, 73), (180.4, 46), (229, 56), (226, 62), (213, 8), (208, 5), (149, 16), (155, 9), (152, 22), (170, 9), (176, 14), (171, 19), (-104, 137), (-96, 138)]
GROVE = [(145, 197, -31, -4)]      # rows of conifers north of the lane between the engineering buildings
CORE = (-75., 95., -110., 52.)      # crowns can be told apart here: conifers that the images do not show become deciduous
STATE_E, STATE_M = (291717822223989517343277846615906165490, 50199828508641965951077672444297805141, 0, 997041678), (191742947971895840270737157163280277808, 50199828508641965951077672444297805141, 1, 1711124664)
WLAWN = [(47., -39.4), (50., -33.), (57., -25.8), (63., -31.), (59.5, -41.), (63., -48.), (59.6, -51.2)]      # open lawn between the road and the path
PLANT = ('CG', 'CB', 'CP', 'CC', 'CM')
_X = {}


def _mat():
    if _X: return _X
    m = bpy.data.materials.new('GD_CrazyPaving'); m.use_nodes = True; T, K = m.node_tree.nodes, m.node_tree.links; b = T['Principled BSDF']; b.inputs['Roughness'].default_value = .82
    g = T.new('ShaderNodeNewGeometry'); a, v = (T.new('ShaderNodeTexVoronoi') for _ in range(2)); a.feature = 'DISTANCE_TO_EDGE'
    for q in (a, v): q.inputs['Scale'].default_value = 3.5; K.new(g.outputs['Position'], q.inputs['Vector'])
    r = T.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color = (.098, .114, .130, 1); e[1].color = (.185, .208, .228, 1); s = T.new('ShaderNodeSeparateColor'); K.new(v.outputs['Color'], s.inputs[0]); K.new(s.outputs[0], r.inputs[0])
    j = T.new('ShaderNodeMath'); j.operation = 'LESS_THAN'; j.inputs[1].default_value = .020; K.new(a.outputs['Distance'], j.inputs[0]); x = T.new('ShaderNodeMix'); x.data_type = 'RGBA'; K.new(j.outputs[0], x.inputs[0]); K.new(r.outputs[0], x.inputs[6]); x.inputs[7].default_value = (.070, .074, .074, 1); K.new(x.outputs[2], b.inputs['Base Color'])
    _X.update(crazy=m, wall=mat_plain('GD_BenchRed', (.215, .022, .024), .5, var=.10, scale=1.4, bump=.06, bscale=30), wood=mat_plain('GD_PergolaWood', (.088, .029, .022), .5, var=.25, scale=2.2, bump=.10, bscale=40),
              pave=mat_tile('GD_ApronRed', (.300, .172, .140), (.262, .150, .124), (.12, .085, .075), .40, .20, .006, .72, .5, streak=.04, blotch=.18), setts=mat_tile('GD_Setts', (.300, .285, .270), (.215, .210, .205), (.10, .095, .085), .20, .10, .006, .8, .5, streak=.03, blotch=.18), soil=mat_plain('GD_BedSoil', (.075, .050, .034), .95, var=.4, scale=1.5, bump=.5, bscale=14))
    return _X


def dseg(p, Q): from campus_s import dist; return dist(np.array(p, float), np.array(Q, float))
def onpath(p, m=0.):
    """on the paths of either garden or under a low wall"""
    return gw.onpath(p, m) or any(dseg(p, q) < w / 2 + m for n, q, w in PATHS if n[1] == 'e')
def open_(p): return any(math.dist(p, q[k]) < w / 2 + .5 for n, q, w in PATHS for k in (0, -1)) or any(dseg(p, q) < w / 2 + .1 for n, q, w in PATHS) or any(inside(p, apron(m)) for m in (1, -1))      # kerbs stop here


def ground(cS):
    from campus_s import resample, fillet, normals; X = _mat(); gw.ground(cS, X); g = MB('GardenGround'); ker, lawn = bpy.data.materials['Kerb'], bpy.data.materials['LawnGreen']
    for i, (n, q, w) in enumerate(PATHS):
        if n[1] == 'w': continue
        Q, s = resample(fillet(q, 1.2), .4); M, _ = normals(Q); a, b = Q + M * w / 2, Q - M * w / 2; z = -.026 - .001 * i
        for k in range(len(Q) - 1): g.face([(*a[k + 1], z), (*b[k + 1], z), (*b[k], z), (*a[k], z)], X['setts'], [(-w / 2, s[k + 1]), (w / 2, s[k + 1]), (w / 2, s[k]), (-w / 2, s[k])])
        for e0, e1 in ((w / 2, w / 2 + .1), (-w / 2 - .1, -w / 2)):      # flush stone edging
            a, b = Q + M * e1, Q + M * e0
            for k in range(len(Q) - 1): g.face([(*a[k + 1], z + .012), (*b[k + 1], z + .012), (*b[k], z + .012), (*a[k], z + .012)], ker)
    for m in (1, -1):
        q = [(*p, -.036) for p in apron(m)]; g.face(q[::-m], X['pave'], [(p[0], p[1]) for p in q][::-m])
        for i, (s, d) in enumerate(LAWNS):
            box = lambda h, e, z: [(*sd(s + a * (h + e), d + b * (HD + e), m), z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o, k = box(HL, 0, .07), box(HL, -.13, .07); lo = box(HL, 0, -.06); f = 1 if m < 0 else -1
            up = lambda v: v if sum(p[0] * r[1] - r[0] * p[1] for p, r in zip(v, v[1:] + v[:1])) > 0 else v[::-1]
            for j in range(4): l = (j + 1) % 4; g.face(up([o[j], o[l], k[l], k[j]]), ker); e = [lo[j], lo[l], o[l], o[j]]; g.face(e if up(o) == o else e[::-1], ker)
            g.face(up(box(HL, -.13, .04)), X['soil'] if i == 1 else lawn)
    g.build(cS)


def _kill(col, f, world=False):
    k = 0
    for o in list(col.objects):
        if o.type == 'MESH' and o.data.users > 1 and f((o.matrix_world if world else o.matrix_basis).translation[:2], o.data.name): bpy.data.objects.remove(o); k += 1
    return k


istree = lambda n: n[:2] in PLANT or n.startswith(('Ginkgo', 'Broad', 'Rust', 'Conifer'))
inlawn = lambda p, e=0.: any(abs((np.array((p[0] * m, p[1])) - L0) @ U - s) < HL + e and abs((np.array((p[0] * m, p[1])) - L0) @ N - d) < HD + e for m in (1, -1) for s, d in LAWNS)
def _bad(p, n):
    """plants that stand on the new paving or paths"""
    if n.startswith(('Litter', 'LeafSparse')): return False
    if any(inside(p, apron(m)) for m in (1, -1)): return n.startswith(('Grass', 'Bush', 'Shrub')) or istree(n)
    if inside(p, PLOTW): return n.startswith(('Grass', 'Bush', 'Shrub', 'Hedge')) or (istree(n) and (math.dist(p, C) < 13.2 or onpath(p, .9) or gw.dist_in_view(p) or dseg(p, gw.HEDGE) < 1.3))
    if inside(p, PLOTE): return n.startswith(('Grass', 'Hedge', 'Bush', 'Shrub', 'Flower')) or (istree(n) and (onpath(p, 1.2) or math.dist(p, C2) < 9.6 or math.dist(p, mx(.5, 1.)) < 10.5 or inside(p, WLAWN) or math.dist(p, (78.6, -48.6)) < 3.6))
    return False
def clear(cols): n = sum(_kill(c, _bad, True) for c in cols); print('campus_gd: %d first-version plants cleared' % n)


def site(E, cS, cV, foot):
    import campus_rd, campus_s as cs; X = _mat(); st = kit2_state(); r = np.random.default_rng(20261228); n = _kill(cV, _bad); o = bpy.data.objects.get('GymPergola'); o and bpy.data.objects.remove(o)      # still built at its old place for the sake of the shared random numbers
    gw.pergola(cS, X); ground(cS); P = E.protos; pick = lambda a: a[int(r.integers(len(a)))]; u = lambda a, b: float(r.uniform(a, b)); L = campus_rd.lines(); road = lambda p: min(cs.dist(np.array(p), Q) - w / 2 for Q, w in L)
    put = lambda me, x, y, s=1., z=-.05: inst(me, cV, x, y, z, 1, rz=u(0, 6.283), sc=(s, s, s * u(.94, 1.06)))
    # ---- species seen in photos and video
    bk = E.bark; Lpi = mat_leaf('LeafPine', (.034, .070, .030), (.105, .165, .066), .22); Lpu = mat_leaf('LeafPlum', (.045, .012, .016), (.17, .045, .035), .35); Lho = mat_leaf('LeafHosta', (.060, .115, .020), (.20, .27, .060), .35)
    PI = [make_pine('CCPine%d' % i, 611 + i, h, w, b, bk, Lpi) for i, (h, w, b) in enumerate(((7.6, 2.9, 2.5), (6.8, 2.6, 2.2), (8.2, 3.2, 2.7)))]      # 油松
    PU = [make_tree('CMPlum%d' % i, 'maple', 621 + i, h, w, .9, 9000, .075, bk, Lpu, cV) for i, (h, w) in enumerate(((4.4, 2.0), (3.9, 1.8)))]      # 紫叶李
    Lac = mat_leaf('LeafAcer', (.095, .135, .020), (.46, .125, .030), .45); AC = [make_tree('CMAcer%d' % i, 'maple', 641 + i, h, w, b, 34000, .058, bk, Lac, cV) for i, (h, w, b) in enumerate(((5.4, 2.7, 1.1), (4.6, 2.3, .9)))]      # 鸡爪槭 turning colour
    HO = make_bush('GD_Hosta', 631, 420, .30, Lho); RO = [m for m in map(bpy.data.meshes.get, ('E_RoseBushP', 'E_RoseBushR')) if m]
    rose = lambda x, y, s, z=0.: (inst(pick(E.BU), cV, x, y, z, 1, rz=u(0, 6.28), sc=(s, s, s * .95)), RO and inst(pick(RO), cV, x, y, z, 1, rz=u(0, 6.28), sc=(s * 1.05, s * 1.05, s)))
    # ---- lawns: tufts, half size along the edges
    ok = lambda p, h, q: all(inside((p[0] + a, p[1] + b), q) and not onpath((p[0] + a, p[1] + b), .02) for a in (-h, h) for b in (-h, h)); t = 0
    def fine(x, y, q, h=.5):
        out = []
        for a in (-h, h):
            for b in (-h, h):
                if ok((x + a, y + b), h * .94, q): out.append(((x + a, y + b), h))
                elif h > .2: out += fine(x + a, y + b, q, h / 2)
        return out
    def offroad(c, h):      # the plots cut a road corner here and there: split the tufts at the kerb
        if road(c) > 1.42 * h + .12 or all(road((c[0] + a, c[1] + b)) > .12 for a in (-h, 0, h) for b in (-h, 0, h)): return [(c, h)]
        return [] if h < .13 else [e for a in (-h / 2, h / 2) for b in (-h / 2, h / 2) for e in offroad((c[0] + a, c[1] + b), h / 2)]
    r.bit_generator.state = _state(STATE_E)      # the west garden once drew from this sequence; keep everything after it as it was
    for q in (PLOTE,):
        xs, ys = zip(*q)
        for x in np.arange(min(xs) + 1, max(xs), 2):
            for y in np.arange(min(ys) + 1, max(ys), 2):
                for c, h in ([((x, y), 1.)] if ok((x, y), .97, q) else fine(x, y, q)): me, rz, sz = pick(E.GP), int(r.integers(4)) * math.pi / 2, u(.75, 1.15); [inst(me, cV, *e, -.06, 1, rz=rz, sc=(g, g, sz)) for e, g in offroad(c, h)]; t += 1
    for m in (1, -1):
        for i, (s, d) in enumerate(LAWNS):
            for a in np.arange(-HL + .55, HL - .3, .98 if i != 1 else .84):
                for b in np.arange(-HD + .55, HD - .3, .93 if i != 1 else .84):
                    p = sd(s + a, d + b, m)
                    if i == 1: rose(p[0] + u(-.1, .1), p[1] + u(-.1, .1), u(.52, .74), .03)
                    else: inst(pick(E.GP), cV, *p, .035, 1, rz=math.atan2(U[1], U[0] * m) + int(r.integers(4)) * math.pi / 2, sc=(.46, .46, u(.5, .8)))
        [cs_hedge(E, cV, *sd(e, 1., m), *sd(e, 8.8, m), .9, .7, r) for e in (30.6,)]
    # ---- garden W
    tr = [tuple(o.matrix_basis.translation[:2]) for o in cV.objects if o.type == 'MESH' and istree(o.data.name)]; far = lambda p, d: all(math.dist(p, q) > d for q in tr)
    PW = [make_pine('CCPineW%d' % i, 615 + i, h, w, b, bk, Lpi) for i, (h, w, b) in enumerate(((9.3, 3.2, 3.6), (8.7, 3.0, 3.3)))]; LW = [(Q, w) for Q, w in L if min(math.dist(p, (-68., -36.)) for p in Q) < 60]
    gw.plants(E, cS, cV, PLOTW, PW, AC, HO, rose, lambda p: min(cs.dist(np.array(p), Q) - w / 2 for Q, w in LW), tr, cs_hedge)
    r.bit_generator.state = _state(STATE_M)
    mengxi(E, cS, cV, r, put, pick, u, PI, PU, AC, HO, rose, far, road, tr)
    # ---- hedge on the image where the pergola used to stand, west lawn south of the forecourt
    Q = [(-44.6, -87.4), (-38.6, -84.2), (-32.8, -80.8), (-27.4, -76.6), (-22.6, -72.2)]; _kill(cV, lambda p, k: dseg(p, Q) < 1.2 and not k.startswith(('Litter', 'Leaf')))
    for a, b in zip(Q, Q[1:]):
        if min(road(a), road(b), road(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))) > .7: cs_hedge(E, cV, *a, *b, 1.5, .8, r)
    # ---- evergreens from the winter images
    sw = ad = 0; near = lambda p: min(math.dist(p, q) for q in EVER + PINES + MPINES + [tuple(C2)])
    for o in list(cV.objects):
        if o.type != 'MESH' or o.data.users < 2 or not istree(o.data.name): continue
        p = tuple(o.matrix_basis.translation[:2]); ev = o.data.name.startswith('CC'); z = any(a < p[0] < b and c < p[1] < d for a, b, c, d in GROVE)
        if (z or near(p) < 3.4) and not ev: o.data = pick(PI if r.random() < .5 else P['CO']); s = u(.8, 1.); o.scale = (s, s, s); sw += 1
        elif ev and not z and CORE[0] < p[0] < CORE[1] and CORE[2] < p[1] < CORE[3] and near(p) > 5. and abs(p[0]) > 26: o.data = pick(P[('GG', 'BR', 'PL')[int(r.integers(3))]]); s = u(.75, .9); o.scale = (s, s, s); sw += 1
    fe = [inset(f, -2.4) for f in foot]
    for p in EVER:
        if far(p, 3.2) and road(p) > 1.2 and not onpath(p, .8) and not any(inside(p, f) for f in fe): put(pick(P['CO']), *p, u(.8, 1.)); ad += 1
    # ---- cars that stood on the old curve of the ring road; the images show them along the new one
    c = 0
    for o in list(cS.objects):
        if o.type == 'MESH' and o.data.name.startswith('Auto') and o.data.users > 1:
            x, y = o.location[:2]
            if abs(x) < 76 and -64 < y < 52 and math.hypot(x, y) > 38 and (road((x, y)) > -.9 or abs(abs(x) - 57) < 5 and y > 5): bpy.data.objects.remove(o); c += 1
        elif o.type == 'MESH' and o.data.name.startswith('Bicycle') and (inside(o.location[:2], PLOTW) or inside(o.location[:2], PLOTE) or road(o.location[:2]) < .4 and abs(o.location.x) < 80 and -64 < o.location.y < 52): bpy.data.objects.remove(o)
    A = [bpy.data.meshes['Auto%d' % i] for i in range(8) if 'Auto%d' % i in bpy.data.meshes]; an = math.atan2(U[1], U[0]); b = -an
    for x, y, a in ((-72.6, -8.6, an), (-49.9, -45.6, math.atan2(14., 15.5)), (-32.6, -49.4, an - .1), (74.2, -5.4, b), (68.6, -11.5, b), (63.2, -17.4, b)): inst(pick(A), cS, x, y, -.02, 1, rz=a + (math.pi if r.random() < .5 else 0), sc=(1, 1, 1))
    kit2_state(st); print('campus_gd: %d plants cleared, %d tufts, %d trees changed between evergreen and deciduous, %d evergreens added, %d cars moved' % (n, t, sw, ad, c), flush=True)


def make_pine(name, seed, h, rad, base, bark, leafmat, top=.45):
    """油松: whorls of level branches on a slightly bent trunk, needles in tufts at the ends of the twigs. top: width of the crown at its summit"""
    from kit import _tubes
    g = np.random.default_rng(seed); segs, tuf = [], []; bend = g.uniform(-.35, .35, 2); C_ = lambda z: np.array([bend[0] * math.sin(z / h * 2.2), bend[1] * math.sin(z / h * 2.9), z]); R = lambda z: .030 * h * .62 * (1 - .86 * z / h) + .012
    zs = np.linspace(0, h - .25, 15); segs += [(C_(a), C_(b), R(a), R(b)) for a, b in zip(zs, zs[1:])]; z = base
    while z < h - .15:
        t = (z - base) / (h - base); L = rad * (min(1., .74 + 1.5 * t) * (1 - (1 - top) * max(0., (t - .15) / .85) ** 1.5)) if t < .93 else rad * top * .55
        k = int(g.integers(4, 7)); a0 = g.uniform(0, 6.283)
        for i in range(k):
            a = a0 + 6.283 * i / k + g.normal(0, .22); l = L * g.uniform(.68, 1.08); d = np.array([math.cos(a), math.sin(a), 0]); sd_ = np.array([-d[1], d[0], 0]); p0 = C_(z + g.uniform(-.12, .12)); rise = .10 + .55 * t; N_ = max(4, int(l / .38)); P = [p0 + d * l * u + sd_ * l * .10 * math.sin(3 * u + i) + np.array([0, 0, l * (rise * u - .30 * (1 - t) * u * u + .10 * u ** 4)]) for u in np.linspace(0, 1, N_ + 1)]; rb = .012 + .011 * l
            for m_, (p, q) in enumerate(zip(P, P[1:])):
                segs.append((p, q, rb * (1 - .85 * m_ / N_), rb * (1 - .85 * (m_ + 1) / N_))); u = (m_ + 1) / N_
                if u < .25: continue
                for s_ in (-1, 1):
                    w = l * .34 * (1.15 - .75 * u) * g.uniform(.6, 1.2) + .12; e = q + (sd_ * s_ + d * .75) / 1.25 * w + np.array([0, 0, .16 * w + g.normal(0, .03)]); segs.append((q, e, .008, .004)); nt = max(2, int(w / .15))
                    for v in np.linspace(.35, 1, nt): tuf.append((q + (e - q) * v + g.normal(0, .035, 3), (e - q) / np.linalg.norm(e - q)))
            tuf.append((P[-1], d))
        z += g.uniform(.36, .56)
    P = np.array([t[0] for t in tuf]); D = np.array([t[1] for t in tuf]); n = 26; P, D = np.repeat(P, n, 0), np.repeat(D, n, 0); M_ = len(P)
    ax = g.normal(0, 1, (M_, 3)); ax /= np.linalg.norm(ax, axis=1)[:, None]; ax = ax * .85 + D * .55 + np.array([0, 0, .50]); ax /= np.linalg.norm(ax, axis=1)[:, None]; by = np.cross(ax, g.normal(0, 1, (M_, 3))); by /= np.linalg.norm(by, axis=1)[:, None]; ln = g.uniform(.13, .21, (M_, 1)); wd = .0095
    lv = np.stack([P - by * wd * .5, P + by * wd * .5, P + ax * ln + by * wd, P + ax * ln - by * wd], 1).reshape(-1, 3); V, F = [], []
    for grp, sd in (([x for x in segs if x[2] > .03], 9), ([x for x in segs if .009 < x[2] <= .03], 5), ([x for x in segs if x[2] <= .009], 3)):
        if grp: v, f = _tubes(grp, sd); k = len(V); V += v; F += [tuple(i + k for i in q) for q in f]
    lf = np.arange(M_ * 4).reshape(-1, 4) + len(V); me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in V] + lv.tolist(), [], F + lf.tolist()); me.materials.append(bark); me.materials.append(leafmat); me.polygons.foreach_set('material_index', [0] * len(F) + [1] * M_); me.polygons.foreach_set('use_smooth', [True] * len(F) + [False] * M_)
    me.attributes.new('rnd', 'FLOAT', 'FACE').data.foreach_set('value', np.concatenate([np.zeros(len(F)), np.repeat(g.random(len(tuf)), n) * .6 + g.random(M_) * .4]).astype(np.float32)); me.update(); return me


def stone(name, cS, mt, p, size, seed, turn):
    """standing garden stone: a tapering lump cut by a few flat faces, with a vertical cleft"""
    r = np.random.default_rng(seed); m = MB(name); nu, nv = 40, 22; w, d, h = size; cut = [(v / np.linalg.norm(v), r.uniform(.84, 1.08)) for v in r.normal(size=(9, 3))]; c, s = math.cos(turn), math.sin(turn); rows = []
    for j in range(nv + 1):
        t = math.pi * j / nv; row = []
        for i in range(nu):
            a = 2 * math.pi * i / nu; q = np.array([math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), -math.cos(t)]); q = np.sign(q) * np.abs(q) ** (.50, .50, .42)
            for n, e in cut:
                o = q @ n - e
                if o > 0: q = q - n * o * .85
            k = 1 - .10 * math.exp(-(math.sin(a - 1.2) / .10) ** 2) * (math.sin(t)) + .035 * math.sin(4 * a + 3 * t + seed) + .028 * math.sin(9 * a - 8 * t) + .02 * math.sin(17 * t + 3 * a) + float(r.uniform(-.012, .012))
            x, y, z = q[0] * k * w / 2 * (1.03 - .08 * q[2]), q[1] * k * d / 2 * (1.03 - .08 * q[2]), q[2] * h / 2; row.append((p[0] + x * c - y * s, p[1] + x * s + y * c, z + h / 2 - .14))
        rows.append(row)
    for A, B in zip(rows, rows[1:]):
        for i in range(nu): l = (i + 1) % nu; m.face([A[i], A[l], B[l], B[i]], mt)
    m.build(cS, smooth=True)


def bench(m, mt, p, a):
    """red granite slab with a rounded edge on two block legs (p12_14)"""
    c, s = math.cos(a), math.sin(a); T = lambda x, y, z: (p[0] + x * c - y * s, p[1] + x * s + y * c, z)
    for x in (-.52, .52): m.box(x - .10, x + .10, -.17, .17, -.08, .37, mt, X=T)
    m.box(-.76, .76, -.20, .20, .37, .46, mt, X=T, bottom=True)
    for y in (-.20, .20): m.tube(T(-.76, y, .415), T(.76, y, .415), .045, mt, 10)
    for x in (-.76, .76): m.tube(T(x, -.20, .415), T(x, .20, .415), .045, mt, 8)


def mengxi(E, cS, cV, r, put, pick, u, PI, PU, AC, HO, rose, far, road, tr):
    """garden E. The bronze, its block, the stele and the lettering are built by campus_z1 at their old place and moved here as one piece"""
    from mathutils import Matrix; z = campus_z1; X = _mat(); O = bpy.data.objects
    mv = Matrix.Translation((*SHEN, 0)) @ Matrix.Rotation(TURN - z.MENGXI_YAW, 4, 'Z') @ Matrix.Translation((-z.MENGXI_POS[0], -z.MENGXI_POS[1], 0)); k = 0
    shift = lambda v: Matrix.Translation((float(v[0]), float(v[1]), 0))
    if 'MengxiBenches' in O: O.remove(O['MengxiBenches'])
    for o in list(O):
        if o.name.startswith(('Mengxi', 'ShenKuo')):
            o.matrix_basis = (shift(np.array([50., -34.9]) - mx(-2.4, .9)) if o.name.startswith('MengxiCanna') else shift(np.array(mx(-2.2, .6)) - SHEN) if o.name.startswith('MengxiGarden') else Matrix()) @ mv @ o.matrix_basis; k += 1      # the broad-leaved clump stands at the library road (left in p00_07, right in the video)
    # benches on the outer side of the bend, facing the pine; a second row at the south-east bend
    rg = next(m for m in bpy.data.materials if m.name.startswith('Z1_') and 'Gran' in m.name and m.node_tree and 'Red' in m.name); m = MB('MengxiBenchRow'); n = 0; at = []
    for a in (*np.arange(114, 190, 14.2), 232, 246.2, 260.4): p = pol2(8.42, a); bench(m, rg, p, math.radians(a + 90)); at.append(p)
    from campus_s import resample, fillet, normals; q = next(q for i, q, w in PATHS if i == 'ge1'); Q, s = resample(fillet(q[-5:], 1.2), .1); N2, T2 = normals(Q)
    for d in np.arange(2.2, s[-1] - 2.2, 2.05): i = int(d / .1); p = Q[i] - N2[i] * 1.42; bench(m, rg, p, math.atan2(*T2[i][::-1])); at.append(tuple(p))
    m.build(cS)
    # stones
    hr = mat_plain('GD_GardenStone', (.40, .355, .29), .92, var=.45, scale=1.8, bump=.9, bscale=9); stone('MengxiStone', cS, hr, STONE, (1.15, .85, 2.15), 71, .5); stone('MengxiStoneB', cS, hr, (STONE[0] + .74, STONE[1] - .30), (.50, .6, 1.85), 72, 1.1); stone('MengxiStoneSmall', cS, bpy.data.materials.get('Z1_RoughGranite') or hr, SMALL, (.50, .42, .52), 73, .2)
    # trees: the big pine with its low spreading crown, leaning pines on the lawn, ginkgos by the library road, plums and maples behind
    big = make_pine('CCPineBig', 651, 8.6, 4.5, 1.9, PI[0].materials[0], PI[0].materials[1], .22); inst(big, cV, *C2, -.05, 1, rz=.7, sc=(1, 1, 1))
    for (x, y), a in zip(MPINES, (.09, -.12, .07)): o = put(PI[2], x, y, u(.82, .94)); o.rotation_euler = (a, .06, u(0, 6.28))
    P = E.protos; put(pick(P['GG']), 52., -33.1, .9); put(pick(P['GK']), 54.6, -30.6, .85)
    for x, y in ((73.2, -53.4), (71.8, -51.0), (74.4, -34.4), (77.6, -37.6), (77.2, -31.6)): put(pick(PU), x, y, u(1., 1.2))
    for x, y in ((72.6, -31.2), (81., -46.4), (80.6, -41.4)): put(pick(AC), x, y, u(.85, 1.))
    tr += [tuple(C2), *MPINES]
    # rose bed on the pad beside the path; a few roses along the hedge (p00_07, foreground)
    g = MB('MengxiBeds')
    for (x, y), a, b, t in ((BED, 2.0, 1.1, math.radians(114)),):
        c, s_ = math.cos(t), math.sin(t); el = [(x + a * math.cos(v) * c - b * math.sin(v) * s_, y + a * math.cos(v) * s_ + b * math.sin(v) * c) for v in np.linspace(0, 2 * math.pi, 28, endpoint=False)]; g.prism(el, -.06, .02, X['soil'])
        for i in np.arange(-a + .35, a - .2, .62):
            for j in np.arange(-b + .3, b - .1, .62):
                if (i / a) ** 2 + (j / b) ** 2 < .82: rose(x + i * c - j * s_, y + i * s_ + j * c, u(.38, .52), .0)
    g.build(cS)
    for t in (0, .13, .3, .52, .66, .85, 1.): rose(50.0 + 3.1 * t + u(-.08, .08), -41.1 - 3. * t + u(-.08, .08), u(.30, .42), -.03)
    # low planting under the big pine and along the inner edge of the path
    for a in np.arange(112, 262, 5.): x, y = pol2(5.55 + u(-.15, .15), a); s_ = u(.34, .5); inst(HO, cV, x, y, -.10, 1, rz=u(0, 6.28), sc=(s_, s_, s_ * .6))
    # clipped hedge on the south-west road, ball shrubs at the corners
    A = np.array([55.4, -45.6]); B = np.array([68.2, -57.6]); H = [A + (B - A) * t for t in np.linspace(0, 1, 9)]
    for a, b in zip(H, H[1:]): cs_hedge(E, cV, *a, *b, .9, .75, r)
    for x, y, s_ in ((54., -44.2, 1.4), (59.3, -25.6, 1.4), (55.8, -27.3, 1.3), (62.9, -26.2, 1.3), (81.2, -53.2, 1.3)): inst(E.BU[0], cV, x, y, -.03, 1, rz=u(0, 6.28), sc=(s_, s_, s_ * .95))
    # grass under the new beds and stones
    e = _kill(cV, lambda p, n_: n_.startswith('Grass') and math.dist(p, BED) < 1.3); print('campus_gd: Mengxi Yuan, %d parts moved, %d benches, %d tufts out of the beds' % (k, len(at), e), flush=True)


def cs_hedge(E, cV, x0, y0, x1, y1, w, h, r):
    """hedge() of campus_s with its own random numbers"""
    a, b = np.array([x0, y0]), np.array([x1, y1]); L = np.linalg.norm(b - a); m = max(1, round(L / 1.2)); k = max(1, round(w / 1.2)); t = math.atan2(*(b - a)[::-1]); nn = np.array([-(b - a)[1], (b - a)[0]]) / L
    for i in range(m):
        for j in range(k): c = a + (b - a) * (i + .5) / m + nn * (w / k * (j + .5) - w / 2); inst(E.HE, cV, *c, -.04, 1, rz=t, sc=(L / m * 1.03, w / k, h * float(r.uniform(.94, 1.06))))


def _state(v): return {'bit_generator': 'PCG64', 'state': {'state': v[0], 'inc': v[1]}, 'has_uint32': v[2], 'uinteger': v[3]}


def kit2_state(s=None):
    import kit2
    if s is None: return kit2.RG.bit_generator.state
    kit2.RG.bit_generator.state = s


def cameras(E):
    look = E.look; O = bpy.data.objects
    gw.cameras(look, O)
    look('Campus_LibraryApron', (-71.5, 3.2, 1.7), (-52., -17., 1.0), 24, (1500, 1000))
    look('Campus_MengxiBack', (62.5, -30., 1.6), (52.2, -38., 1.5), 26, (1600, 900)); O['Campus_MengxiBack']['ev'] = .2      # BV1eu4y1B77N 00:50, back of the stele
    look('Campus_MengxiBenches', (56.2, -31.2, 1.6), (66.3, -41., 1.6), 25, (1600, 900)); O['Campus_MengxiBenches']['ev'] = .2      # BV1eu4y1B77N 00:52
    look('Campus_GardensAir', (-10., -128., 74.), (-8., -20., 0.), 24, (1600, 900))
