# Late corrections IV, TRUE metres, called in build.py after campus_d4 (earlier random numbers untouched). Places without reference photographs that could not be right. README, entry of 2026-12-29 (4).
#  1 cityroads(): 亢山路 is straight (centre x = 266) south of the campus, 中石路 and the southern city road reach it, stub roads joined   2 fillers(): background blocks off the carriageways
#  3 southeast(): the six placeholder blocks SE1-SE6 replaced by the real plan of the housing area   4 huicai(): the six bars moved 6 m east, 10.5 m north
#  5 eastground(): main road of the east campus 10 m wide with kerbs, lawns, yards, lanes   6 doorways(): entrances and paths of buildings that had none   7 aprons(): concrete strip along the walls
#  8 sweep(): nothing grows or stands on a carriageway
# Plans: Esri Wayback 2024-01-18 and 2026-08-05 (ground = image + (1.5, 2) - offset of the year - lean x height). 推测: every facade of the housing area, all door positions and shapes, parking bays, planting.
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import kit2, campus_n, campus_e, campus_e2, campus_z2
from kit2 import *
from kit import line, inst
from campus_b import rc, inset, inside
from campus_d4 import _sheet, _cut, _drop
from campus_rd import SY, WS, WN
from campus_s import dist, resample, normals
R5 = np.random.default_rng(20261230); T = Matrix.Translation; X_ = {}; dz = campus_n.dz
smooth = lambda t: (lambda u: u * u * (3 - 2 * u))(min(1., max(0., t)))
KX = lambda y: 258. + 8. * smooth((-200. - y) / 125.)      # centre line of 亢山路
HC = (6., 10.5); HCROW = (505.4, 666.8)      # shift of the Huicai bars
SE = (('SE_A1', rc(97., 143., -315.3, -302.8), 'pink'), ('SE_A2', rc(86.3, 96.9, -341.6, -308.5), 'cream'), ('SE_B1', rc(94., 126.6, -363.3, -351.8), 'pink'), ('SE_B2', rc(126.7, 158.6, -370.3, -356.8), 'pink'),
      ('SE_C1', rc(110., 126., -403.8, -393.8), 'cream'), ('SE_C2', rc(126.1, 158.5, -410.3, -398.8), 'cream'), ('SE_D1', rc(153., 167.5, -318.8, -304.8), 'cream'), ('SE_D2', rc(180., 194.5, -317.8, -301.8), 'cream'),
      ('SE_E1', rc(203., 235.3, -312.3, -301.2), 'pink'), ('SE_E2', rc(235.4, 245.6, -340.3, -307.8), 'cream'), ('SE_F', rc(171., 234.5, -357.3, -345.8), 'pink'), ('SE_G', rc(170., 234.5, -411.8, -399.8), 'cream'), ('SE_H', rc(235.6, 246., -405.8, -355.8), 'pink'))
SEZONE = rc(78., 250., -424., -297.6)
SEROADS = [([(80., -301.), (80., -343.), (88., -365.), (103., -398.), (107.5, -420.8)], 4.6), ([(147.6, -301.), (148.6, -321.), (159., -337.), (164.6, -350.), (164.6, -417.5)], 4.8), ([(105.4, -417.5), (256., -417.5)], 7.),
           ([(99., -329.), (153., -329.)], 5.), ([(91.5, -380.), (164.6, -380.)], 5.), ([(153., -325.), (231., -325.)], 5.4), ([(164.6, -378.), (232.5, -378.)], 5.4)]
SEBAYS = [(102., 141., -326.5, -321.3), (104., 156., -377.5, -372.4), (180., 230., -333., -327.7), (174., 230., -375.3, -370.2)]
EROAD = [(276.5, -424.), (364., -424.), (640., -419.2), (686., -419.2)]; EW = 10.
FOOT = [q for _, q, _ in SE]


def mats():
    if X_: return X_
    g = lambda n: bpy.data.materials[n]
    X_.update(kerb=g('Kerb'), pave=g('PavingGrey'), city=g('AsphaltCity'), white=g('RoadPaint'), yel=g('PaintYellow'), grass=g('CampusGrassGround'), lawn=g('LawnGreen'), slab=g('E2_Slab'), frame=g('WinFrameDark'), glass=g('GlassDark'), steel=g('Galv') if 'Galv' in bpy.data.materials else g('WinFrameWhite'),
              apron=mat_tile('D5_ApronConcrete', (.27, .262, .245), (.245, .238, .222), (.13, .126, .118), 2.0, 5., .012, .85, 0, streak=0, blotch=.3, speck=.08), wall=mat_tile('D5_PorchTile', (.36, .345, .32), (.335, .32, .295), (.20, .19, .175), .6, .3, .006, .6, streak=.10, blotch=.12),
              cop=g('Coping'), door=mat_plain('D5_SteelDoor', (.17, .19, .20), .45, .35, var=.08), roll=mat_tile('D5_RollerDoor', (.36, .37, .37), (.33, .34, .34), (.14, .145, .15), 60., .11, .016, .45, streak=.08), red=mat_tile('D5_HipRoof', (.37, .115, .085), (.33, .10, .075), (.19, .06, .045), .32, .42, .02, .7, .5, streak=.08, blotch=.12))
    return X_


# ---------------------------------------------------------------- drawing on the ground
def poly_(P, step=4.): return resample(np.array(P, float), step)[0]

def rounded(P, r=7.):
    from campus_s import fillet
    return poly_(fillet(P, r, 7), 3.)

def ribbon(m, P, a, b, z, mat, on=None):
    """strip between the offsets a < b (to the right of the line), z above the local ground"""
    N, _ = normals(P)
    for i in range(len(P) - 1):
        if on and not on(i): continue
        q = [P[i + 1] + N[i + 1] * b, P[i + 1] + N[i + 1] * a, P[i] + N[i] * a, P[i] + N[i] * b]; s = sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(q, q[1:] + q[:1])); q = q if s > 0 else q[::-1]; m.face([(p[0], p[1], z + dz(*p)) for p in q], mat, [tuple(p) for p in q])

def kerbs(m, P, w, skip, mat, sides=(1, -1), h=.09):
    P = resample(P, 1.2)[0]; N, _ = normals(P)
    for s in sides:
        for i in range(len(P) - 1):
            a, b = P[i] + N[i] * s * w / 2, P[i + 1] + N[i + 1] * s * w / 2; c = (a + b) / 2
            if skip(c + (N[i] * s) * .1): continue
            q = [a, b, b + N[i + 1] * s * .15, a + N[i] * s * .15]; q = q if s < 0 else q[::-1]; Z = [dz(*p) for p in q]
            m.face([(*p, k + h) for p, k in zip(q, Z)], mat); [m.face([(*q[j], Z[j] - .1), (*q[(j + 1) % 4], Z[(j + 1) % 4] - .1), (*q[(j + 1) % 4], Z[(j + 1) % 4] + h), (*q[j], Z[j] + h)], mat) for j in range(4)]

def net(m, roads, z, asphalt, X, extra=(), fil=6.):
    """crossing carriageways with one set of kerbs that opens at every junction and yard"""
    L = [(rounded(p, fil), w) for p, w in roads]
    for k, (P, w) in enumerate(L):
        ribbon(m, P, -w / 2, w / 2, z + .0012 * k, asphalt); kerbs(m, P, w, lambda c, k=k: any(j != k and dist(c, Q) < v / 2 + .05 for j, (Q, v) in enumerate(L)) or any(inside(tuple(c), e) for e in extra), X['kerb'])
    return L

def bays(m, x0, x1, y0, y1, z, E, X, cS, fill=.62, up=True):
    m.face([(*p, z) for p in rc(x0, x1, y0, y1)], E.asphalt, rc(x0, x1, y0, y1)); n = int((x1 - x0) / 2.6); w = (x1 - x0) / n; A = [bpy.data.meshes['Auto%d' % i] for i in range(8) if 'Auto%d' % i in bpy.data.meshes]
    for i in range(n + 1): x = x0 + w * i; m.face([(*p, z + .006) for p in rc(x - .05, x + .05, y0 + .1, y1 - .1)], X['white'])
    for i in range(n):
        if R5.random() < fill: inst(A[int(R5.integers(len(A)))], cS, x0 + w * (i + .5) + R5.normal(0, .05), (y0 + y1) / 2 + R5.normal(0, .12), z, 1, rz=math.pi / 2 * (1 if R5.random() < .5 else -1), sc=(1, 1, 1))

def zap(cols, polys, keep=('Grass',), only=None): return _drop(cols, polys, only, ())


# ---------------------------------------------------------------- 1, 2 city
def cityroads(E, X, cS, cV, cols):
    from campus_s import fillet
    old = resample(fillet([(258, 1000), (258, -230), (243, -305), (236, -420)], 30), 6.)[0]; K = {'AsphaltCity', 'PaintYellow', 'RoadPaint', 'PavingGrey', 'Kerb'}
    def mine(P, n):
        if n not in K or P[:, 1].max() > -196. or P[:, 0].min() < 214: return False
        c = P.mean(0)[:2]
        if P[:, 0].max() < 236.6 and abs(c[1] - SY(c[0])) < 9.95: return False
        return dist(c, old) < 15.5
    out = _cut('CampusGround', mine); y0 = max(p[:, 1].max() for p in out)
    def legacy(P, n):
        x, y = P[:, 0], P[:, 1]
        if n == 'Asphalt': return (x.min() > 215 and x.max() < 280 and y.min() < -900) or (x.min() < -100 and y.max() < -660) or (abs(x.min() - 364) < 2 and y.max() > -416 and y.min() > -437)
        return n == 'RoadPaint' and ((x.min() > 215 and x.max() < 285 and y.max() < -312) or (x.max() < 236 and y.max() < -655) or (x.min() > 360 and x.max() < 645 and y.min() > -437 and y.max() < -412))
    g = len(_cut('Ground', legacy)); m = MB('D5_CityRoads'); m.face([(x, y, -.017) for x, y in ((235., -709.5), (1067., -694.), (1067., -670.), (235., -685.5))], E.asphalt)
    m.face([(*p, -.0642) for p in rc(231.9, 250.6, -476., -297.)], X['grass'])
    P = np.array([(KX(y), y) for y in np.arange(-1048., y0 + .1, (y0 + 1048.) / 142)])[::-1]
    ribbon(m, P, -15.1, 15.1, -.047, X['pave']); ribbon(m, P, -10.5, 10.5, -.043, X['city']); [ribbon(m, P, o - .07, o + .07, -.031, X['yel']) for o in (-.22, .22)]
    cross = lambda i: not -716 < P[i][1] < -666
    for k in range(1, 6): o = -10. + 20. * k / 6; abs(o) > .8 and ribbon(m, P, o - .07, o + .07, -.031, X['white'], lambda i: i % 2 == 0 and cross(i))
    [ribbon(m, P, o - .07, o + .07, -.031, X['white'], cross) for o in (-10., 10.)]
    gates = [(-296.5, -274.), (-422., -413.), (-430.5, -417.), (-713., -667.)]; kerbs(m, P, 21., lambda c: (c[0] < KX(c[1]) and any(a < c[1] < b for a, b in (gates[0], gates[1], gates[3]))) or (c[0] > KX(c[1]) and any(a < c[1] < b for a, b in gates[2:])), X['kerb'])
    # 中石路 up to the new line, its pavements and kerbs
    q = [(234., SY(234)), (257., SY(257))]; Q = poly_(q, 3.); ribbon(m, Q, -9.8, 11., -.0265, X['pave']); ribbon(m, Q, -4.5, 4.5, -.0215, E.asphalt); kerbs(m, Q, 9., lambda c: c[0] < 236 or c[0] > KX(c[1]) - 10.6, X['kerb'])
    # southern city road: gentle bend between the western part (campus_x) and the eastern one, one road instead of two loose ends
    S = np.array([(x, -673.6 - 23.9 * smooth((x - 66.5) / 168.5) + .0195 * 0) for x in np.linspace(66.5, 236., 40)]); ribbon(m, S, -16., 16., -.052, X['pave']); ribbon(m, S, -11.7, 11.7, -.0405, X['city']); [ribbon(m, S, o - .08, o + .08, -.030, X['yel']) for o in (-.3, .3)]; [ribbon(m, S, o - .08, o + .08, -.030, X['white'], lambda i, o=o: abs(o) > 9 or i % 2 == 0) for o in (-10.9, -7.3, -3.7, 3.7, 7.3, 10.9)]
    # loose ends in the west: lane of the Runjie plot, two lanes of the Yangguang plot
    for q, w in (([(-306., -452.), (-263., -452.)], 5.5), ([(-369.2, 227.), (-369.2, 193.)], 7.), ([(-504.5, 230.), (-504.5, 193.)], 7.)): Q = poly_(q, 6.); ribbon(m, Q, -w / 2 - 1.5, w / 2 + 1.5, -.0465, X['pave']); ribbon(m, Q, -w / 2, w / 2, -.0245, X['city'])
    m.build(cS)
    # street planting and lamps of the straightened road
    n = _drop(cols, [rc(248.7, 283.2, -1048., -200.), rc(214., 250.6, -1048., -424.), rc(66., 236., -716., -655.), rc(232., 250., -297., -276.)], None, ('Auto', 'Filler', 'CityRow')); car = 0
    for col in cols:
        for o in list(col.objects):
            if o.type != 'MESH' or not o.data.name.startswith('Auto') or o.data.users < 2: continue
            p = o.matrix_world.translation; ox = float(np.interp(p.y, (-420., -305., -230., -200.), (236., 243., 258., 258.)))
            if p.y < -200 and abs(p.x - ox) < 11 and p.x > 224 and abs(p.y - SY(p.x)) > 5: o.matrix_world = T((KX(p.y) - ox, 0, 0)) @ o.matrix_world; car += 1
    lamp = bpy.data.meshes['LampStreet']; no = lambda y, s: any(a - 4 < y < b + 4 for a, b in (gates[0], gates[3])) or (s < 0 and -425 < y < -410) or (s > 0 and -434 < y < -414)
    for s in (-1, 1):
        for i, y in enumerate(np.arange(-204., -1000., -7.6)):
            if no(y, s): continue
            if i % 4 == 2: inst(lamp, cS, KX(y) + s * 11.3, y, -.05, 1, rz=0. if s < 0 else math.pi, sc=(1, 1, 1))
            else: L = E.protos[('BR', 'PL')[int(R5.integers(2))]]; k = float(R5.uniform(.72, .9)); inst(L[int(R5.integers(len(L)))], cV, KX(y) + s * 12.6, y + R5.normal(0, .3), -.05, 1, rz=R5.uniform(0, 6.283), sc=(k, k, k))
    return dict(old_faces=len(out), y0=round(y0, 1), legacy=g, plants=n, cars=car)


def fillers(hc):
    """background blocks: shifted sideways off the carriageways, or dropped where there is no room"""
    bpy.context.view_layer.update(); yx = lambda y: -254. if y > -284 else -254. - 4. * (-284 - y) / 616.
    F = [o for c in ('04_Context', '05_Vegetation') for o in bpy.data.collections[c].objects if o.type == 'MESH' and o.data.name.startswith(('Filler', 'CityRow')) and not o.hide_render]; W = {o.name: Vector((0, 0, 0)) for o in F}
    def bb(o): b = [o.matrix_world @ Vector(v) for v in o.bound_box]; return [min(v.x for v in b), max(v.x for v in b), min(v.y for v in b), max(v.y for v in b)]
    B = {o.name: bb(o) for o in F}; hits = lambda b, a: b[0] < a[1] and b[1] > a[0] and b[2] < a[3] and b[3] > a[2]
    def bad(b):
        ym = (b[2] + b[3]) / 2
        if hits(b, (yx(ym) - 15.6, yx(ym) + 15.6, -900, 1000)) or (b[2] < 170 and hits(b, (KX(ym) - 17., KX(ym) + 17., -1048, 180))): return True
        c = -697.5 + .0186 * (b[0] + b[1] - 470) / 2 if b[1] > 235 else -673.6 - 23.9 * smooth(((b[0] + b[1]) / 2 - 66.5) / 168.5)
        if b[1] > 66 and b[0] < 1067 and hits(b, (b[0], b[1], c - 16., c + 16.)): return True
        return any(hits(b, a) for a in ((74, 252, -428, -296), (495, 690, -290, -272), (-306, -262, -458, -446), (-376, -362, 190, 232), (-511, -498, 190, 232)))
    mv = rm = 0
    for o in F:
        b = B[o.name]
        if not bad(b): continue
        for d in sorted([s * k for k in range(1, 27) for s in (-1, 1)], key=abs):
            q = [b[0] + d, b[1] + d, b[2], b[3]]
            if not bad(q) and not any(n != o.name and hits([q[0] - 2, q[1] + 2, q[2], q[3]], v) for n, v in B.items() if n in W): o.matrix_world = T((d, 0, 0)) @ o.matrix_world; B[o.name] = q; mv += 1; break
        else: W.pop(o.name); bpy.data.objects.remove(o); rm += 1
    return mv, rm


# ---------------------------------------------------------------- entrances
class Wall:
    """finds the outer face of finished buildings by rays"""
    def __init__(s): s.c = {}
    def tree(s, n):
        if n not in s.c: o = bpy.data.objects[n]; s.c[n] = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(f.vertices) for f in o.data.polygons])
        return s.c[n]
    def find(s, names, x, y, n, w, slide=5., h=(.32, 1.2, 2.2)):
        n = np.array(n, float); t = np.array([-n[1], n[0]]); best = None
        for u in sorted(np.arange(-slide, slide + .1, .25), key=abs):
            D = []
            for v in np.linspace(-w / 2 - .3, w / 2 + .3, 5):
                for z in h:
                    a = np.array([x, y]) + t * (u + v) + n * 4.; r = [k[3] for nm in names for k in [s.tree(nm).ray_cast(Vector((*a, z + dz(x, y))), Vector((-n[0], -n[1], 0)), 9.)] if k[0]]; D.append(4. - min(r) if r else -9.)
            e = max(D) - min(D)
            if best is None or e < best[0] - .02: best = (e, u, max(D))
            if e < .24: break
        e, u, d = best; o = np.array([x, y]) + t * u + n * d; return o, t, n, e

def porch(m, X, W, names, x, y, n, w=2.4, kind='glass', log=None, canopy=1.5):
    o, t, n, e = W.find(names, x, y, n, w); g = dz(*o); P = lambda a, z, d: (o[0] + t[0] * a + n[0] * d, o[1] + t[1] * a + n[1] * d, z + g); h = w / 2; log is not None and log.append((names[0], round(float(o[0]), 1), round(float(o[1]), 1), round(e, 2)))
    if kind == 'roll':
        H = 3.8; pbox(m, P, -h - .25, h + .25, -.08, H + .3, -.3, .10, X['cop']); m.face([P(-h, .0, .115), P(h, .0, .115), P(h, H, .115), P(-h, H, .115)], X['roll']); pbox(m, P, -h - .3, h + .3, H + .3, H + .62, 0, .5, X['door']); return o, n
    pbox(m, P, -h - .30, h + .30, -.08, 2.92, -.3, .10, X['wall']); m.face([P(-h, .12, .108), P(h, .12, .108), P(h, 2.78, .108), P(-h, 2.78, .108)], X['frame'])
    if kind == 'glass':
        doors(m, P, -h + .06, h - .06, .15, 2.25, .16, max(1, round(w / 1.7)), X['frame'], X['glass'], X['steel']); m.face([P(-h + .08, 2.34, .13), P(h - .08, 2.34, .13), P(h - .08, 2.72, .13), P(-h + .08, 2.72, .13)], X['glass'])
    else:
        for a, b in ((-h + .06, -.015), (.015, h - .06)): pbox(m, P, a, b, .15, 2.30, .10, .15, X['door']); pbox(m, P, a + .14, b - .14, 1.35, 1.95, .15, .156, X['glass'])
        pbox(m, P, .06, .10, 1.0, 1.22, .15, .19, X['steel'])
    pbox(m, P, -h - .55, h + .55, 2.92, 3.10, 0, canopy, X['cop']); pbox(m, P, -h - .5, h + .5, -.10, .14, .10, canopy, X['cop']); pbox(m, P, -h - .3, h + .3, -.10, .03, canopy, canopy + .34, X['cop'])
    return o, n

def path(g, X, pts, w=2.2, z=-.0435, mat=None): P = poly_(pts, 1.5); ribbon(g, P, -w / 2, w / 2, z, mat or X['pave']); return P, w


# ---------------------------------------------------------------- 3 housing area south of 中石路
def southeast(E, c, X, cS, cV, cols, W, log):
    coll = c.coll; [bpy.data.objects.remove(o) for o in list(coll.objects) if o.name.startswith('Z2_SE')]; M = {}
    before = set(bpy.data.materials); M = campus_z2.mats(c); names = [n for n, *_ in SE]
    for o in list(bpy.data.objects):
        if o.name.startswith('Z2_PerimeterFence'): _cut(o.name, lambda P, n: P[:, 0].min() > 214. and P[:, 1].max() < -290.)
    f = MB('SE_Fence'); xe = 248.4; [campus_z2._fence_seg(f, M, a, b) for a, b in (((226., WS(226)), (xe, WS(xe))), ((xe, WS(xe)), (xe, -412.6)), ((xe, -422.4), (xe, -474.)))]; [f.box(xe - .5, xe + .5, y - .5, y + .5, -.1, 2.9, X['wall'], X['cop']) for y in (-412.4, -422.6)]; f.box(xe - 5.6, xe - 2.6, -412.2, -409.4, -.1, 2.7, X['wall'], X['cop']); f.box(xe - 5., xe - 3.2, -412.24, -412.19, 1., 2.1, X['glass']); f.build(cS)
    n = _drop(cols, [SEZONE], None, ('Auto', 'Filler', 'CityRow')); n += _drop(cols, [rc(78., 250., -424., -300.)], ('Auto',))
    for nm, q, tone in SE:
        H, fl = (15.6, 5) if nm != 'SE_H' else (12.4, 4); campus_z2._se_block(nm, q, H, tone, fl, M, E, coll); (x0, y0), (x1, y1) = q[0], q[2]
        if nm == 'SE_H':      # hipped tile roof (red on both images) instead of the flat one
            _cut('Z2_' + nm, lambda P, k: P[:, 2].min() > H - 1.05 and P[:, 0].min() > x0 + .3 and P[:, 0].max() < x1 - .3 or P[:, 2].min() > H + .1)
            r = MB('SE_H_Roof'); a, b, c0, d = x0 - .5, x1 + .5, y0 - .5, y1 + .5; xm, k = (x0 + x1) / 2, (b - a) / 2; z0, z1 = H, H + 3.4; u, v = (xm, c0 + k, z1), (xm, d - k, z1); A = (a, c0, z0), (b, c0, z0), (b, d, z0), (a, d, z0); L = d - c0; s = math.hypot(k, 3.4)
            r.face([A[0], A[1], u], X['red'], [(0, 0), (2 * k, 0), (k, s)]); r.face([A[1], A[2], v, u], X['red'], [(0, 0), (L, 0), (L - k, s), (k, s)]); r.face([A[2], A[3], v], X['red'], [(0, 0), (2 * k, 0), (k, s)]); r.face([A[3], A[0], u, v], X['red'], [(0, 0), (L, 0), (L - k, s), (k, s)]); r.face([p for p in A[::-1]], X['cop']); r.build(coll)
    bpy.context.view_layer.update()
    m = MB('SE_Doors'); g = MB('SE_Ground'); L = net(g, SEROADS, -.041, E.asphalt, X, [rc(a, b, c0 - .3, d + .3) for a, b, c0, d in SEBAYS] + [rc(246., 260., -425., -410.)]); pav = []
    for b in SEBAYS: bays(g, *b, -.0385, E, X, cS)
    # stair shafts got no openings in campus_z2: windows between the floors on the white strips
    for nm, q, tone in SE:
        (x0, y0), (x1, y1) = q[0], q[2]; fl = 2.9 if nm != 'SE_H' else 2.825; k = 5 if nm != 'SE_H' else 4
        for i in range(4):
            P, Ln = line(q[i], q[(i + 1) % 4])
            if Ln <= 34: continue
            cnt = max(2, int((Ln - 3.6) / 3.6) + 1); off = (Ln - (cnt - 1) * 3.6) / 2; ts = off + (cnt // 2) * 3.6; [(pbox(m, P, ts - .95, ts + .95, .85 + fl * j - .55, .85 + fl * j + .75, .60, .665, M['z2_se_win']), pbox(m, P, ts - .03, ts + .03, .85 + fl * j - .55, .85 + fl * j + .75, .66, .69, M['z2_se_band'])) for j in range(1, k)]
    D = dict(SE_A1=('S', 3), SE_A2=('E', 2), SE_B1=('S', 2), SE_B2=('S', 2), SE_C1=('N', 1), SE_C2=('N', 2), SE_D1=('S', 1), SE_D2=('S', 1), SE_E1=('S', 2), SE_E2=('W', 2), SE_F=('S', 4), SE_G=('N', 4), SE_H=('W', 3))
    lane = [np.array(p) for p, w in SEROADS]
    for nm, q, tone in SE:
        sd, k = D[nm]; (x0, y0), (x1, y1) = q[0], q[2]; v = {'S': (0, -1), 'N': (0, 1), 'E': (1, 0), 'W': (-1, 0)}[sd]
        for i in range(k):
            f_ = (i + .5) / k; x, y = (x0 + (x1 - x0) * f_, y0 if sd == 'S' else y1) if v[0] == 0 else (x1 if sd == 'E' else x0, y0 + (y1 - y0) * f_)
            o, n_ = porch(m, X, W, ['Z2_' + nm], x, y, v, 1.7, 'steel', log, 1.3); a = o + n_ * 1.3
            best = min(((dist(np.array(a) + n_ * s, P) - w / 2, s) for P, w in L for s in np.arange(.5, 26, .5) if dist(np.array(a) + n_ * s, P) < w / 2), default=None, key=lambda b: b[1]); s = best[1] if best else 3.
            pav.append(path(g, X, [tuple(a), tuple(a + n_ * s)], 1.7, -.0445))
    cr = [rc(100., 145., -345., -333.5), rc(178., 228., -342.5, -335.), rc(170., 228., -397.2, -383.), rc(112., 157., -392., -384.8)]
    for q in cr:      # planted middle of the courts
        g.face([(*p, -.055) for p in q], X['lawn'], q); [kerbs(g, poly_([a, b], 2.), 0., lambda c: False, X['kerb'], (1,)) for a, b in zip(q, q[1:] + q[:1])]
    g.build(cS); m.build(coll); tr = []; F = [inset(q, -2.6) for q in FOOT + [rc(23., 89., -418.5, -401.5)]]
    def tree(x, y, s, d=5.):
        if any(inside((x, y), f) for f in F) or any(dist(np.array([x, y]), P) < w / 2 + .9 for P, w in L) or any(dist(np.array([x, y]), P) < w / 2 + .6 for P, w in pav) or any(a - .8 < x < b + .8 and c0 - .8 < y < d_ + .8 for a, b, c0, d_ in SEBAYS) or any(math.dist((x, y), q) < d for q in tr): return
        K = E.protos[('BR', 'PL', 'GG', 'GK')[int(R5.integers(4))]]; tr.append((x, y)); inst(K[int(R5.integers(len(K)))], cV, x, y, -.055, 1, rz=R5.uniform(0, 6.283), sc=(s, s, s * R5.uniform(.95, 1.05)))
    for q in cr: [tree(R5.uniform(q[0][0] + 1.5, q[1][0] - 1.5), R5.uniform(q[0][1] + 1.2, q[2][1] - 1.2), R5.uniform(.5, .68), 6.) for _ in range(60)]
    for x in np.arange(84., 246., 7.5): tree(x, -299.6, .6); tree(x + 3, -413.1, .5); tree(x, -423., .7)
    for y in np.arange(-410., -302., 8.): tree(246.9 if y > -354 else 230., y, .55)
    for _ in range(60): tree(R5.uniform(80, 247), R5.uniform(-398, -302), R5.uniform(.45, .6), 7.)
    new = [k for k in bpy.data.materials if k not in before]; return n, len(tr), new


# ---------------------------------------------------------------- 4, 5 east campus
def huicai(cols):
    bpy.context.view_layer.update(); k = 0
    for o in bpy.data.objects:
        if o.name.startswith('E_Huicai_') or o.name == 'Campus_EastHuicai': o.matrix_world = T((HC[0], HC[1], 0)) @ o.matrix_world; k += 1
    bpy.context.view_layer.update(); return k

def hcfoot():
    out = []
    for o in bpy.data.objects:
        if o.name.startswith('E_Huicai_') and o.type == 'MESH': b = [o.matrix_world @ Vector(v) for v in o.bound_box]; x0, x1, y0, y1 = min(v.x for v in b), max(v.x for v in b), min(v.y for v in b), max(v.y for v in b); a, b_ = (o.name[-2] == 'S') * 4. + 1., (o.name[-2] != 'N') * 10.8 + 1.; out.append(rc(x0 + 1, x1 - 1, y0 + a, y1 - b_)); o.name[-2] != 'N' and out.append(rc(x1 - 17., x1 - 9., y1 - b_, y1 - 1))
    return out

def eastground(E, X, cS, cV, cols, W, log, coll):
    yr = lambda P, n: n == 'Asphalt' and ((P[:, 0].min() > 504 and P[:, 1].max() > -373 and P[:, 1].max() < -314 and P[:, 0].max() < 679) or (P[:, 0].min() < 284 and P[:, 1].max() > -419) or (abs(P[:, 0].min() - 638) < .1 and P[:, 1].max() > -419))
    k = len(_cut('E2_Roads', lambda P, n: yr(P, n) or (n == 'E_PondCoping' and P[:, 0].min() > 602 and P[:, 1].min() > -430.6 and P[:, 1].max() < -430.)))
    g = MB('E5_EastGround'); G0 = -.045
    for q in ([(284., -431.5), (364.3, -431.5), (364.3, -287.), (284., -287.)], [(364.3, -650.), (687.7, -650.), (687.7, -275.5), (497.4, -275.5), (497.4, -287.), (364.3, -287.)]): g.face([(*p, G0) for p in q], X['grass'], q)
    L = [(rounded(EROAD, 14.), EW)]; P = L[0][0]
    side = [([(598.3, -431.), (598.3, -423.)], 6.6), ([(467.75, -431.), (467.75, -423.)], 5.5), ([(682., -290.), (682., -276.)], 7.1), ([(589.6, -276.), (589.6, -417.)], 4.6), ([(499.4, -276.), (499.4, -417.)], 4.2), ([(499.4, -307.5), (680., -307.5)], 5.), ([(499.4, -362.), (680., -362.)], 4.), ([(424., -290.), (424., -287.)], 8.), ([(424., -314.), (486., -314.)], 5.), ([(486., -314.), (499.4, -314.)], 5.)]
    ribbon(g, P, -EW / 2, EW / 2, .0062, E.asphalt); ribbon(g, P, -.06, .06, .016, X['yel'], lambda i: i % 3 != 2)
    ex = [rc(420., 428., -424., -289.), rc(678.5, 685.6, -646., -280.), rc(364., 372.4, -440., -424.), rc(431., 479.5, -418., -398.)]
    for i, (p, w) in enumerate(side): q = poly_(p, 3.); ribbon(g, q, -w / 2, w / 2, .0068 + .0006 * i, E.asphalt); L.append((q, w))
    for q, z in ((rc(364., 372.4, -433., -427.), .0050), (rc(640., 678.5, -582.2, -574.3), .0245)): g.face([(*p, z) for p in q], X['pave'], q)      # paved roads run on in the same paving
    skip = lambda c, k: any(j != k and dist(c, Q) < v / 2 + .05 for j, (Q, v) in enumerate(L)) or any(inside(tuple(c), e) for e in ex) or c[0] < 284.5
    kerbs(g, P, EW, lambda c: skip(c, 0), X['kerb'])
    for i in (3, 4, 5, 6, 8, 9): kerbs(g, L[i + 1][0], L[i + 1][1], lambda c, i=i: skip(c, i + 1), X['kerb'])
    ribbon(g, P, -7.6, -5.2, .0025, X['pave'], lambda i: not (284 < P[i][0] < 286 or 419 < P[i][0] < 480 or 677 < P[i][0] or 586 < P[i][0] < 593 or 496 < P[i][0] < 503)); ribbon(g, P, 5.2, 7.0, .0025, X['pave'], lambda i: 373 < P[i][0] < 463 or 473 < P[i][0] < 593 or 604 < P[i][0] < 677)
    F = hcfoot(); front = [rc(505., 586.5, -412.6, -402.), rc(593., 678., -411.6, -402.)]
    for q in front: g.face([(*p, .0035) for p in q], X['slab'], q)      # forecourt along the southern bars, pale on every image
    # offices: west drive, north yard, lawn in the court, marked bays in the south yard
    for q, z in ((rc(288., 304.6, -375.2, -296.), .0080), (rc(304.6, 311., -330., -296.), .0076), (rc(311., 364., -303.4, -290.), .0074), (rc(364.8, 394., -353., -315.), .0070)): g.face([(*p, z) for p in q], X['slab'], q)
    for q in (rc(333., 362.5, -353.5, -331.), rc(383., 393., -352., -319.)): g.face([(*p, .0125) for p in q], X['lawn'], q); [kerbs(g, poly_([a, b], 2.), 0., lambda c: False, X['kerb'], (1,)) for a, b in zip(q, q[1:] + q[:1])]
    for x0 in (290.5, 300.):
        for y in np.arange(-404., -386., 2.6): g.face([(*p, .0125) for p in rc(x0, x0 + 5., y - .05, y + .05)], X['white'])
    g.build(cS); m = MB('E5_Doors'); paths = MB('E5_Paths'); pv = []
    J = [(['E2_OfficeLink'], 321.4, -338., (-1, 0), 3.4, 'glass', 0), (['E2_OfficeN'], 348., -329.1, (0, -1), 2.4, 'glass', 0), (['E2_OfficeS'], 313., -360.9, (0, 1), 2.4, 'glass', 5.), (['E2_OfficeE'], 348., -370.1, (0, -1), 1.7, 'steel', 4.),
         (['E2_DormL'], 394.5, -336., (-1, 0), 3.2, 'glass', 0), (['E2_DormL'], 390., -404.2, (0, -1), 3.2, 'glass', 12.), (['E2_DormL'], 415.7, -345., (1, 0), 1.7, 'steel', 4.), (['E2_BlueShed'], 720., -461.8, (0, 1), 4.6, 'roll', 0), (['E2_BlueShed'], 750., -461.8, (0, 1), 4.6, 'roll', 0)]
    for nm in ('S1', 'S2', 'M1', 'M2', 'N1', 'N2'):
        o = bpy.data.objects['E_Huicai_' + nm]; q = next(e for e in campus_e.__dict__.values() if isinstance(e, (list, tuple)) and e and isinstance(e[0], tuple) and e[0][0] == 'E_Huicai_S1'); r = next(e for e in q if e[0] == 'E_Huicai_' + nm); J.append((['E_Huicai_' + nm], (r[1] + r[2]) / 2 + HC[0], r[3] + HC[1] - 2., (0, -1), 2.6, 'glass', {'S': 0, 'M': 4.5, 'N': 3.}[nm[0]]))
    for nms, x, y, v, w, kd, ln in J:
        o, n = porch(m, X, W, nms, x, y, v, w, kd, log); ln and pv.append(path(paths, X, [tuple(o + n * 1.5), tuple(o + n * (1.5 + ln))], w, .0040))
    m.build(coll); paths.build(cS)
    # planting: out of the way of the shifted bars and new surfaces, then lines of trees
    n = _drop(cols, [inset(f, -1.4) for f in F] + front + [rc(288., 311., -375., -296.), rc(311., 364., -303.4, -290.)], None, ('Auto', 'Filler', 'CityRow'))
    tr = [tuple(o.matrix_world.translation[:2]) for o in cV.objects if o.data and o.data.name[:2] in ('CG', 'CB', 'CP', 'CC', 'CM') and o.matrix_world.translation.x > 284]; add = 0; B = [inset(f, -3.) for f in F + campus_e2.FOOT]
    def tree(k, x, y, s, d=4.5):
        nonlocal add
        if any(inside((x, y), f) for f in B) or any(dist(np.array([x, y]), Q) < v / 2 + .8 for Q, v in L + pv) or any(math.dist((x, y), q) < d for q in tr) or any(inside((x, y), e) for e in ex + front): return
        K = E.protos[k]; tr.append((x, y)); add += 1; inst(K[int(R5.integers(len(K)))], cV, x, y, -.045, 1, rz=R5.uniform(0, 6.283), sc=(s, s, s * R5.uniform(.95, 1.05)))
    for x0, x1 in ((508., 585.), (595., 671.)):
        for y0, y1 in ((-338., -312.), (-392., -367.)):
            for x in np.arange(x0, x1, 7.4): tree(('GK', 'BR')[int(x) % 2], x, y1 - 1.5, .55); tree('BR', x + 3., y0 + 3., .5)
    for x in np.arange(300., 676., 7.2): tree('GK', x, float(np.interp(x, [p[0] for p in P], [p[1] for p in P])) - EW / 2 - 3.4, .72)
    for x, y in ((339., -336.), (346., -343.), (355., -336.), (352., -350.), (338., -349.), (388., -324.), (388., -333.), (388., -343.), (287., -310.), (286.6, -325.), (286.6, -340.), (286.6, -356.)): tree('PL' if x > 300 else 'BR', x, y, .55)
    return dict(cut=k, plants=n, trees=add, foot=F)


# ---------------------------------------------------------------- 6, 7 north campus
def doorways(E, c, X, cS, cols, W, log):
    m = MB('D5_Doors'); g = MB('D5_Paths'); pv = []; coll = c.coll
    J = [(['ClinicM'], -144.9, 121.5, (1, 0), 3., 'glass', [(0, 0), (3., 0)]), (['ClinicE'], -137.5, 131.2, (0, -1), 1.7, 'steel', []),
         *[(['DormGuanS', 'DormGuanS_Bays'], x, 38., (0, -1), 2., 'glass', [(0, 0), (0, -2.8)]) for x in (-178., -155.5, -133.)], *[(['DormGuanN', 'DormGuanN_Bays'], x, 79., (0, -1), 2., 'glass', [(0, 0), (0, -3.4)]) for x in (-178., -157.5, -137.)],
         (['Dorm2', 'Dorm2_Top'], 38.2, -250.6, (0, 1), 2.8, 'glass', [(0, 0), (0, 4.6), (-5.5, 4.6)]), (['Dorm3'], -42.4, -252.3, (0, 1), 2.8, 'glass', [(0, 0), (0, 4.6), (6.5, 4.6)]), (['Dorm4_East'], -48.5, -215.5, (1, 0), 2.4, 'glass', [(0, 0), (10.3, 0)]),
         (['GuestHouse_B'], -195., 10.3, (0, 1), 3.4, 'glass', [(0, 0), (0, 5.)]), (['GuestHouse_D'], -147., 6.4, (0, 1), 2., 'glass', [(0, 0), (0, 9.)]), (['GuestHall_Dining'], -167., -19.4, (0, 1), 3.2, 'glass', [(0, 0), (0, 1.5)]),
         (['Substation'], 119., -1.8, (0, 1), 2.4, 'steel', [(0, 0), (0, 3.)]), (['ShopN_Tower'], -200.7, 134.5, (1, 0), 2.2, 'glass', []), (['ShopM_NorthEast'], -199.8, 117., (1, 0), 3.4, 'roll', []), (['ShopM_SouthEast'], -199.8, 99., (1, 0), 2.6, 'glass', []), (['GeologyShed'], 56., -417.8, (0, -1), 2.2, 'steel', [(0, 0), (0, -8.)])]
    for nm, x, y, v, w, kd, L in J:
        o, n = porch(m, X, W, nm, x, y, v, w, kd, log, .55 if nm[0].startswith('Shop') else 1.5); a = o + n * 1.5
        if L: pv.append(path(g, X, [tuple(a + np.array(q)) for q in L], w))
    pv.append(path(g, X, [(-196.7, 75.6), (-121.5, 75.6)], 2.4, -.0425))      # along the south side of the northern flats, between the two lanes
    _sheet(g, rc(-144.9, -129.6, 104., 131.), -.042, E.asphalt); _sheet(g, rc(-130., -124.6, 104., 108.5), -.0412, E.asphalt); pv.append(([np.array((-137.3, 104.)), np.array((-137.3, 131.))], 15.4)); pv.append(([np.array((-130., 106.2)), np.array((-124.6, 106.2))], 4.5))      # yard of the clinic with its drive (images)
    for y in np.arange(111., 128., 2.6): _sheet(g, rc(-134.6, -129.8, y - .05, y + .05), -.034, X['white'])
    _sheet(g, rc(-174., -137., -18., -9.), -.0415, X['pave']); pv.append(([np.array((-174., -13.5)), np.array((-137., -13.5))], 9.)); q = [(-153.6, -57.), (-153.6, -13.)]; Q = poly_(q, 3.); ribbon(g, Q, -1.75, 1.75, -.0405, E.asphalt); pv.append((Q, 3.5))      # yard between guest house and dining hall, lane to the south road
    m.build(coll); g.build(cS); n = 0
    for col in cols:
        for o in list(col.objects):
            if o.type != 'MESH' or o.data.users < 2 or o.data.name.startswith(('Auto', 'Leaf', 'Litter')): continue
            p = np.array(o.matrix_world.translation[:2]); d = .9 if o.data.name[:2] in ('CG', 'CB', 'CP', 'CC', 'CM') else .5
            if any(dist(p, np.array(Q)) < w / 2 + d for Q, w in pv if abs(p[0] - np.mean([q[0] for q in Q])) < 45 and abs(p[1] - np.mean([q[1] for q in Q])) < 32): bpy.data.objects.remove(o); n += 1
    n += _drop(cols, [rc(-194., -116., 15.9, 27.2)], ('CG', 'CB', 'CP', 'CC', 'CM', 'Bush', 'Shrub', 'Grass', 'Hedge', 'Flower', 'Leaf', 'Litter'))      # the images show one open car park, no planted strip in the middle
    return n, len(J)


def aprons(X, cS, cols):
    """0.8 m concrete strip at the foot of the walls, just above the soil and below every other surface"""
    g = MB('D5_Aprons'); seen = {}; box = lambda x, y: (-245 < x < 249 and -296 < y < 171) or (-245 < x < 251 and -474 < y < -297) or (284 < x < 688 and -650 < y < -275)
    for o in bpy.data.collections['07_CampusBuildings'].objects:
        if o.type != 'MESH' or o.data.users > 1 or o.hide_render: continue
        me = o.data; n = len(me.vertices)
        if n < 8: continue
        v = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; c = v[:, :2].mean(0); z0 = dz(*c)
        if v[:, 2].max() - z0 < 3.2 or not box(*c): continue
        for f in me.polygons:
            if abs(f.normal.z) > .2: continue
            p = v[list(f.vertices)]; lo = p[:, 2].min()
            if lo > dz(*p[0, :2]) + .06 or p[:, 2].max() - lo < .3: continue
            q = p[p[:, 2] < lo + .02]
            if len(q) < 2: continue
            a, b = q[0, :2], q[-1, :2]; L = np.linalg.norm(b - a)
            if L < .4: continue
            nn = np.array((M[:3, :3] @ np.array(f.normal))[:2]); nn /= np.linalg.norm(nn); t = np.array([-nn[1], nn[0]]); key = (round(math.atan2(nn[1], nn[0]), 2), round(float(nn @ a) / .35)); s = sorted((float(t @ a), float(t @ b))); seen.setdefault(key, []).append((*s, float(nn @ a), nn, t))
    k = 0; P = []
    for v in seen.values():
        v.sort(key=lambda e: e[0]); run = []
        for s0, s1, d, nn, t in v:
            if run and s0 < run[-1][1] + .6: run[-1][1] = max(run[-1][1], s1); run[-1][2] = max(run[-1][2], d)
            else: run.append([s0, s1, d, nn, t])
        for s0, s1, d, nn, t in run:
            if s1 - s0 < 2.: continue
            q = [t * (s0 - .8) + nn * (d - .1), t * (s1 + .8) + nn * (d - .1), t * (s1 + .8) + nn * (d + .8), t * (s0 - .8) + nn * (d + .8)]; a = sum(u[0] * w[1] - w[0] * u[1] for u, w in zip(q, q[1:] + q[:1])); q = q if a > 0 else q[::-1]
            z = -.0535 if q[0][0] < 255 else -.0385; _sheet(g, [tuple(map(float, p)) for p in q], z + .00005 * (k % 40), X['apron']); k += 1; P.append([tuple(p) for p in q])
    g.build(cS); cell = {}
    for q in P:
        x, y = [p[0] for p in q], [p[1] for p in q]
        for i in range(int(min(x) // 8), int(max(x) // 8) + 1):
            for j in range(int(min(y) // 8), int(max(y) // 8) + 1): cell.setdefault((i, j), []).append(q)
    n = 0
    for col in cols:
        for o in list(col.objects):
            if o.type == 'MESH' and o.data.users > 1 and o.data.name.startswith('Grass'):
                p = tuple(o.matrix_world.translation[:2])
                if any(inside(p, q) for q in cell.get((int(p[0] // 8), int(p[1] // 8)), ())): bpy.data.objects.remove(o); n += 1
    return k, n


# ---------------------------------------------------------------- 8
def sweep(cS, cV, cols):
    bpy.context.view_layer.update(); fl = []; G = ('Ground', 'Site', 'Roads', 'Lane', 'Yard', 'Parking', 'Junction', 'Apron', 'Paths', 'Beds', 'Bed', 'Plaza', 'WestRoad', 'Garden')
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.data.users > 1 or o.hide_render or not any(k in o.name for k in G): continue
        b = [o.matrix_world @ Vector(v) for v in o.bound_box]; fl.append((o, BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(f.vertices) for f in o.data.polygons]), min(v.x for v in b), max(v.x for v in b), min(v.y for v in b), max(v.y for v in b)))
    def under(x, y, z):
        q = None
        for o, t, a, b, c, d in fl:
            if a <= x <= b and c <= y <= d:
                h = t.ray_cast(Vector((x, y, z)), Vector((0, 0, -1)))
                if h[0] and (q is None or h[0].z > q[0]): q = (h[0].z, o.data.materials[o.data.polygons[h[2]].material_index].name)
        return q
    bad = lambda q: q and q[1].startswith(('Asphalt', 'X_Asphalt', 'RoadPaint')); n = {}; MOVE = {(-111.9, -135.9): (-112.4, -135.9), (-141.2, 22.4): (-141.2, 15.0), (-168., 22.4): (-168., 15.0), (230.3, -155.6): (229.2, -155.6), (598., -520.): (594., -520.), (462., -430.): (462., -431.5)}
    kinds = ('CB', 'CG', 'CP', 'CC', 'CM', 'Broad', 'Bush', 'Shrub', 'Hedge', 'Conifer', 'Ginkgo', 'Rust', 'E_Forsythia', 'E_Rose')
    bush = [tuple(o.matrix_world.translation[:2]) for o in bpy.data.objects if o.type == 'MESH' and o.data.name.startswith('Bush')]
    extra = [bpy.data.collections[k] for k in ('10_LibraryNorth', '12_DormitoryPlants') if k in bpy.data.collections]
    for col in list(dict.fromkeys(cols + extra)):
        for o in list(col.objects):
            if o.type != 'MESH' or o.data.users < 2 or o.hide_render: continue
            p = o.matrix_world.translation; k = o.data.name
            if k == 'LampStreet':
                q = next((v for a, v in MOVE.items() if math.dist(a, p[:2]) < .6), None)
                if q: o.matrix_world = T((q[0] - p.x, q[1] - p.y, dz(*q) - dz(p.x, p.y))) @ o.matrix_world; n['lamps'] = n.get('lamps', 0) + 1
            elif k.startswith(('Bin', 'E_Bin')) and bad(under(p.x, p.y, p.z + .9)) and p.x > 500: o.matrix_world = T((0, 4.2, 0)) @ o.matrix_world; n['bins'] = n.get('bins', 0) + 1
            elif k.startswith(kinds) and bad(under(p.x, p.y, p.z + .9)): bpy.data.objects.remove(o); n['plants'] = n.get('plants', 0) + 1
            elif k.startswith('Auto') and any(math.dist(p[:2], q) < 1.5 for q in ((-44., -218.), (-44., -238.), (-44., -243.6))): bpy.data.objects.remove(o); n['cars'] = n.get('cars', 0) + 1
            elif k.startswith('Broad') and any(math.dist(p[:2], q) < 1.5 for q in ((487., -455.), (501.8, -414.2))): bpy.data.objects.remove(o); n['plinth'] = n.get('plinth', 0) + 1      # in the plinth; around the moved camera Campus_EastHuicai
            elif k.startswith('E_Rose') and p.z > .1 and not any(math.dist(b, p[:2]) < .3 for b in bush):      # blossoms on a round bush stay at its height
                q = under(p.x, p.y, p.z + .9)
                if q and p.z - q[0] > .1: o.matrix_world = T((0, 0, q[0] - .03 - p.z)) @ o.matrix_world; n['roses'] = n.get('roses', 0) + 1
    return n


def cameras(E):      # close views of places that had none: position, azimuth (clockwise from north), pitch, lens
    for n, p, az, pi, f in (('Campus_SwimStatue', (-34.5, -145., 1.7), 312, 3, 32), ('Campus_EastTraining', (387.1, -524., 1.7), 10, 5, 20), ('Campus_DormA', (-88., 10., 1.), 236, 8, 22), ('Campus_Clinic', (-132., 110., .9), 322, 3, 24),
                            ('Campus_DormGuan', (-146., 18., 1.7), 333, 6, 24), ('Campus_SouthHousing', (140., -335., 1.7), 330, 7, 22), ('Campus_CityRoad', (277., -238., 1.7), 190, 2, 28)):
        az, pi = math.radians(az), math.radians(pi); E.look(n, p, (p[0] + 10 * math.sin(az) * math.cos(pi), p[1] + 10 * math.cos(az) * math.cos(pi), p[2] + 10 * math.sin(pi)), f, (1500, 1000)); bpy.data.objects[n]['ev'] = 1. if n == 'Campus_SwimStatue' else 0.


def build(E, c, cols, cS, cV):
    old = set(bpy.data.materials); bpy.context.view_layer.update(); st = kit2.RG.bit_generator.state; cols = list(dict.fromkeys(cols)); X = mats(); W = Wall(); log = []
    print('campus_d5: city', cityroads(E, X, cS, cV, cols), flush=True); se = southeast(E, c, X, cS, cV, cols, W, log); print('campus_d5: housing area, %d things cleared, %d trees' % se[:2], '| Huicai objects moved', huicai(cols), flush=True); print('campus_d5: background blocks moved / dropped', fillers(None), flush=True)
    e = eastground(E, X, cS, cV, cols, W, log, c.coll); print('campus_d5: east', {k: v for k, v in e.items() if k != 'foot'}, flush=True); print('campus_d5: north, plants removed / doors', doorways(E, c, X, cS, cols, W, log), '| aprons / grass', aprons(X, cS, cols), flush=True)
    print('campus_d5: sweep', sweep(cS, cV, cols), '| uneven wall behind door:', [l for l in log if l[3] > .3], flush=True); kit2.RG.bit_generator.state = st
    cameras(E)
    for o in cV.objects: o.display_type = 'BOUNDS'
    new = [x for x in bpy.data.materials if x not in old]; new and E.add_haze((.55, .66, .80), 8000., .62, only=new); return log
