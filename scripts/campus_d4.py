# Late corrections III, TRUE metres, called in build.py after campus_d3 (earlier random numbers untouched). Evidence and confidence: README, entry of 2026-12-29.
#  1 westroad(): the road east of the natatorium lies 6 m further east, between the wall and the road there is a planted strip (images 2024-01, 2026-08; BV1V5hk6QEc5 02:51-03:09)
#  2 swimmer(): steel sculpture 《走向世界》 in that strip   3 youth(): 《青春》 rebuilt on its bent bench   4 monument(): crew, load, flag stand, derrick colour of the Dongfeng monument
#  5 student(): glazing and lobby of the student centre   6 training(): ground floor of 工训中心   7 dormA(): rounded corner with the door of 学生公寓A   8 emblem(): roof sign with the school emblem on tower B
# 推测: back of the swimmer, its exact size; interior of the lobby; which gallery carries the 工训 plates (north block, from the light and the open east end); everything hidden in the load behind the crew
import bpy, bmesh, math, os, numpy as np
from mathutils import Vector, Matrix, noise
import kit2, campus_n, campus_t, campus_e
from kit2 import *
from kit import line, inst
from campus_b import rc, inset, inside
from campus_d3 import _kerb
from figures import figure
R4 = np.random.default_rng(20261229)
T = Matrix.Translation; Rz = lambda a: Matrix.Rotation(a, 4, 'Z'); X_ = {}

ROAD = [(-37., -209.5), (-31.4, -209.5), (-32.6, -197.), (-33., -188.), (-33., -96.2), (-38.6, -102.4), (-38.6, -190.), (-37.6, -199.)]
BED = [(-45.45, -190.), (-40.6, -190.), (-39.2, -189.3), (-38.6, -187.8), (-38.6, -121.2), (-39.2, -119.6), (-40.6, -119.), (-45.45, -119.)]
SWIM = (-41.7, -138.5); YOUTH = campus_e.YOUTH_POS; TURN = math.radians(27.); BX = -2.2
ARC = (-101., -1.5, 6.); L1 = 8.; L2_ = L1 + ARC[2] * math.pi / 2; LN = L2_ + 8.5
CORNER = [(-109.5, -9.5), (-95., -9.5)] + [(ARC[0] + 6 * math.cos(a), ARC[1] + 6 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 13)] + [(-109.5, 4.5)]
APRON = [(-95., -5.7), (-88.6, -5.7), (-88.6, 9.5), (-94., 13.3), (-96.6, 8.8), (-94.2, 4.), (-94.9, 0.)]
FOOT = [CORNER]


def mats(c):
    if X_: return X_
    g = lambda n: bpy.data.materials[n]; p, t = mat_plain, mat_tile
    X_.update(silver=g('E_SilverSculpt'), beam=g('E_IBeam'), brick=g('E_PlinthTile'), bronze=g('MonBronze'), wood=g('CampBenchWood'), cop=g('Coping'), black=g('MonBlack'), white=g('WhitePaint'), kerb=g('Kerb'), sred=g('SignCrimson'), soil=g('GD_BedSoil'), ac=g('ACWhite'),
        steel=p('D4_PolishedSteel', (.74, .73, .70), .09, 1., var=.04), slab=p('D4_SlabDark', (.085, .088, .092), .7, var=.15), tile=t('D4_PlinthTop', (.105, .115, .125), (.09, .10, .11), (.19, .19, .185), .30, .10, .008, .35, streak=.03), burg=p('D4_SignBurgundy', (.34, .018, .05), .5, var=.05), pale=p('D4_SignPale', (.55, .53, .52), .5),
        blue=p('D4_PlazaBlue', (.17, .255, .325), .85, var=.35, scale=1.5), derrick=p('D4_DerrickPale', (.40, .41, .33), .55, .2, var=.12), oxide=p('D4_BoxBrown', (.27, .10, .055), .6, var=.2),
        gpale=mat_glass('D4_GlassPaleGreen', (.045, .070, .072), (.23, .285, .28), .45, .035, .1), lamp=p('D4_LanternDark', (.05, .045, .04), .5, .4), stone=t('D4_RoughStone', (.115, .108, .108), (.085, .080, .082), (.045, .043, .043), .62, .30, .022, .9, .5, streak=.10, blotch=.2, relief=1.), deck=t('D4_DeckTile', (.40, .36, .31), (.36, .325, .28), (.22, .20, .175), .20, .10, .006, .6, streak=.06), shelf=p('D4_ShelfBlue', (.025, .13, .42), .45, var=.08), rail=g('BrushedSteel'),
        pink=p('D4_PilasterPink', (.36, .205, .165), .75, var=.12), trim=g('WinFrameWhite'), logo=g('SignCrimson')); return X_


def _sheet(m, poly, z, mat):
    """flat polygon cut where the slope of the ground changes, laid z above campus_n.dz"""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((*p, 0.)) for p in poly]); P = np.array(poly)
    for a, vals in ((1, [*campus_n.YN, *np.arange(math.floor(P[:, 1].min()) + 1, P[:, 1].max(), 4.)]), (0, [s * v for v in campus_n.XN for s in (-1, 1)])):
        for v in vals:
            if P[:, a].min() < v < P[:, a].max(): bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-5, plane_co=(v, 0, 0) if a == 0 else (0, v, 0), plane_no=(1, 0, 0) if a == 0 else (0, 1, 0))
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for f in bm.faces: q = [v.co for v in f.verts]; q = q if (q[1] - q[0]).cross(q[2] - q[0]).z > 0 else q[::-1]; m.face([(v.x, v.y, z + campus_n.dz(v.x, v.y)) for v in q], mat, [(v.x, v.y) for v in q])
    bm.free()


def _cut(name, test):
    """delete the faces of an object for which test(points in world axes, material name) holds"""
    o = bpy.data.objects[name]; me = o.data; W = o.matrix_world; bm = bmesh.new(); bm.from_mesh(me); k = [x.name if x else '' for x in me.materials]; F = []; out = []
    for f in bm.faces:
        P = np.array([W @ v.co for v in f.verts])
        if test(P, k[f.material_index]): F.append(f); out.append(P)
    bmesh.ops.delete(bm, geom=F, context='FACES'); bm.to_mesh(me); bm.free(); me.update(); return out


def _drop(cols, polys, only=None, skip=()):
    n = 0
    for col in cols:
        for o in list(col.objects):
            if o.type != 'MESH' or o.data.users < 2 or (only and not o.data.name.startswith(only)) or o.data.name.startswith(skip): continue
            x, y = o.matrix_world.translation[:2]
            if any(inside((x, y), q) for q in polys): bpy.data.objects.remove(o); n += 1
    return n


def signpost(X, coll, x, y, rz, name):
    m = MB(name); m.box(-.06, .06, -.05, .05, 0, 2.75, X['white']); m.box(-.03, .03, -.056, .056, .25, 2.6, X['burg'])
    for s, n, z0 in ((-1, 4, 2.0), (1, 5, 1.72)):      # names on the plates cannot be read in the film: left blank, pale lines only
        a, b = sorted((s * .08, s * .78)); m.box(a, b, -.018, .018, z0, z0 + .155 * n, X['burg'], bottom=True)
        for i in range(n): u, v = sorted((s * .22, s * (.50 + .05 * (i % 3)))); z = z0 + .155 * (i + .5); [m.box(u, v, d - .002, d + .002, z - .022, z + .022, X['pale'], bottom=True) for d in (-.02, .02)]
    o = m.build(coll); o.matrix_world = T((x, y, -.06 + campus_n.dz(x, y))) @ Rz(rz); return o


def westroad(E, X, cS, cV, cols):
    m = MB('WestRoad_New'); _sheet(m, ROAD, -.036, E.asphalt); b = MB('NatatoriumBed'); _sheet(b, BED, -.012, X['soil'])
    k = 0
    for nm in ('CampusGround', 'SouthPlaza'): k += len(_cut(nm, lambda P, n: (n == 'Kerb' or n.startswith('Manhole')) and -46.5 < P[:, 0].min() and P[:, 0].max() < -31. and any(inside(tuple(P[:, :2].mean(0)), q) or inside((P[:, 0].mean() + .12, P[:, 1].mean()), q) or inside((P[:, 0].mean() - .12, P[:, 1].mean()), q) for q in (ROAD, BED))))
    _kerb(b, BED[:0:-1][::-1][:6] + [(-42., -119.)], X['kerb']); _kerb(b, [(-45.3, -119.), (-42., -119.)], X['kerb']); _kerb(b, [(-45.3, -190.), (-40.6, -190.)], X['kerb']); _kerb(b, [(-32.95, y) for y in range(-188, -98, 6)] + [(-32.95, -99.6)], X['kerb']); m.build(cS); b.build(cS)
    for o in list(bpy.data.objects):
        if o.name.startswith('ILoveCUP') or o.name == 'Campus_ILoveCUP': o.matrix_world = T((4.6, 0, 0)) @ o.matrix_world
    MOVE = {(-37.0, -153.0): (-41.4, -152.6), (-37.1, -123.4): (-41.0, -122.6), (-37.6, -175.2): (-41.2, -175.2), (-37.9, -160.4): (-41.4, -162.2), (-37.3, -130.8): (-41.6, -127.6), (-37.9, -145.6): (-42.2, -144.0), (-37.1, -108.6): None, (-36.8, -116.0): None, (-30.8, -134.0): (-30.9, -130.4), (-31.0, -141.8): (-31., -143.4), (-38.9, -168.0): (-32.3, -168.), (-38.9, -141.2): (-32.3, -145.5), (-38.9, -114.3): (-32.3, -114.3)}; mv = 0
    for col in cols:
        for o in list(col.objects):
            if o.type != 'MESH' or o.data.users < 2 or o.data.name.startswith(('Grass', 'Leaf', 'Litter')): continue
            p = o.matrix_world.translation; q = next((v for a, v in MOVE.items() if math.dist(a, p[:2]) < .12), 0)
            if q == 0: continue
            mv += 1
            if q is None: bpy.data.objects.remove(o)
            else: o.matrix_world = T((q[0] - p.x, q[1] - p.y, campus_n.dz(*q) - campus_n.dz(p.x, p.y))) @ o.matrix_world
    sign = rc(-32., -29.2, -141., -132.4); g = _drop(cols, [ROAD, sign], ('Grass', 'Bush', 'Shrub', 'Hedge')) + _drop(cols, [BED], ('Grass', 'Leaf', 'Litter', 'Bush'))
    H = bpy.data.meshes['GD_Hosta']; pine = [bpy.data.meshes[n] for n in ('CCPineW0', 'CCPineW1')]; keep = [(SWIM[0], SWIM[1], .95, 1.35), (-40.2, -157., .75, 2.1)]; n = 0; t = 1.
    for x in np.arange(-45., -38.9, .60):
        for y in np.arange(-189.2, -119.6, .60):
            a, c = x + R4.uniform(-.2, .2), y + R4.uniform(-.2, .2)
            if not inside((a, c), inset(BED, .32)) or any(abs(a - u) < r and abs(c - v) < s for u, v, r, s in keep) or noise.noise((a * .22, c * .22, 3.)) > .33: continue
            s = R4.uniform(.8, 1.25); inst(H, cV, a, c, -.02, 1, rz=R4.uniform(0, 6.28), sc=(s * 1.15, s * 1.15, s * R4.uniform(.8, 1.1))); n += 1
    for i, (x, y, s) in enumerate(((-42.1, -134.2, .92), (-41.9, -148.4, .85), (-41.6, -168.8, .95))): inst(pine[i % 2], cV, x, y, -.06, 1, rz=1.7 * i, sc=(s,) * 3)
    signpost(X, cS, -39.35, -130.9, math.radians(20), 'WestRoad_Signpost'); m = MB('NatatoriumBench'); x, y = -40.2, -157.; m.box(x - .30, x + .30, y - 1.8, y + 1.8, -.06, .40, X['cop'])
    for i in range(5): m.box(x - .27 + .112 * i, x - .175 + .112 * i, y - 1.78, y + 1.78, .40, .445, X['wood'])
    m.build(cS); return dict(kerb_faces=k, moved=mv, grass=g, hosta=n)


def swimmer(X, cS):
    sc = 1.82; z = 2.12; x, y = SWIM; f = (1, 0, .40); u = (0, 1, .02); F = Vector(f).normalized(); E_ = Vector(u).normalized().cross(F); q = lambda s, a, b: tuple(Vector((0, b, 0)) + F * a + E_ * s)
    P = [('ell', q(s * .075, .085, .40), (.088, .040, .070), f, u) for s in (-1, 1)] + [('ell', q(s * .045, .098, .28 - .072 * i), (.042, .024, .034), f, u) for s in (-1, 1) for i in range(3)]
    o = figure('Swimmer_Body', cS, X['steel'], dict(pel=(0, 0, 0), up=u, f=f, hf=(.6, .1, .8), nk=(0, 1, .12), slim=1.06, hair='bald', kn=(q(-.10, .3, -.45), q(.10, .3, -.45)), an=((.05, -.86, .10), (-.02, -.80, -.08)), to=((0, -1, 0), (0, -1, 0)), armk=(1.42, 1.1), ha=((.10, -.24, .50), (-.10, .98, -.06)), el=((.05, .25, .95), (.2, .8, -.2)), hands=((.1, -1, -.12), None), props=P), T((x, y, z)), sc, fold=0)
    m = MB('Swimmer_Stand'); m.box(x - .48, x + .48, y - 1.22, y + 1.22, -.08, .26, X['slab'])
    for i, (yt, zt, yb) in enumerate(((-.85, 1.96, .02), (-.10, 1.86, .42), (.42, 1.84, 1.0))):      # three S-shaped pipes, top to bottom towards the head
        L = [np.array([x + (-.12, .10, -.04)[i], y + yt + (yb - yt) * (.5 - .5 * math.cos(math.pi * t)) * 1.12 - (yb - yt) * .12 * t ** 3 + .05 * math.sin(2 * math.pi * t), zt + (.26 - zt) * t]) for t in np.linspace(0, 1, 28)]; [m.tube(a, b, .032, X['steel'], 12) for a, b in zip(L, L[1:])]
        k, r, sd = ((21, .27, -1), (13, .16, -1), (8, .17, 1))[i]; c = L[k] + np.array([0, sd * (r + .03), 0]); ring = [c + np.array([0, r * math.cos(a), r * math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 33)]; [m.tube(a, b, .024, X['steel'], 10) for a, b in zip(ring, ring[1:])]
    m.tube((x + .1, y - .62, z + .02), (x + .16, y - .50, z + .86), .030, X['steel'], 12); m.tube((x + .02, y + .05, z + .15), (x + .04, y + .52, z + 1.32), .030, X['steel'], 12); m.build(cS, smooth=False); return o


def _bent(off):
    """line parallel to the bent bench at distance off to the north (+): west end, bend, east end"""
    d = np.array([-math.cos(TURN), math.sin(TURN)]); n = np.array([math.sin(TURN), math.cos(TURN)]); B = np.array([BX, 0.]) + np.array([math.tan(TURN / 2) * off, off]); W = np.array([BX, 0.]) + d * 3.05 + n * off; return W, B, d


def youth(X, E, cS, cV):
    cx, cy = YOUTH; bpy.data.objects.remove(bpy.data.objects['E_YouthSculpture']); zp, zt = .50, 1.061; m = MB('E_YouthSculpture'); S_, N_ = _bent(-1.0), _bent(1.55); out = lambda e: [tuple(np.array(p) + (cx, cy)) for p in (_bent(-1. - e)[0] + S_[2] * e, _bent(-1. - e)[1], (5. + e, -1. - e), (5. + e, 1.55 + e), _bent(1.55 + e)[1], _bent(1.55 + e)[0] + N_[2] * e)]
    q = out(0.); m.prism(q, -.12, zp - .05, X['brick'], X['tile']); m.prism(out(.03), zp - .05, zp, X['slab'], X['tile'])
    W, B, d = _bent(0.); d2 = np.array([1., 0.])
    def beam(a, b):
        a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); u = (b - a) / L; v = np.array([-u[1], u[0]]); Q = lambda s, w, z: (cx + a[0] + u[0] * s + v[0] * w, cy + a[1] + u[1] * s + v[1] * w, z)
        for w0, w1, z0, z1 in ((-.20, .20, zt - .025, zt), (-.02, .02, zt - .215, zt - .025), (-.20, .20, zt - .24, zt - .215)): m.box(0, L, w0, w1, z0, z1, X['beam'], X=Q, bottom=True)
        return Q, L
    Q, L = beam(W, B + d * .02); Q2, L2 = beam(B - d2 * .02, (4.55, 0.)); post = lambda Q, s: m.box(s - .12, s + .12, -.12, .12, zp, zt - .24, X['beam'], X=Q); post(Q, .35); post(Q, L - .30); [post(Q2, s) for s in (2.4, 4.4, 6.3)]; m.build(cS)
    at = lambda s, w=0.: np.array([cx + s, cy + w]); on = lambda s: np.array([cx, cy]) + B + d * s; pi = math.pi; sv = X['silver']; put = lambda p, r: T((p[0], p[1], zt)) @ Rz(pi + r)
    figure('E_Youth_Guitar', cS, sv, dict(pel=(0, 0, .10), up=(0, .10, 1), nk=(.12, -.10, 1), hf=(.55, -.8, .28), kn=((-.25, -.7, .5), (.27, -.7, .5)), an=((-.22, -.42, -.41), (.24, -.50, -.41)), ha=((-.02, -.27, .25), (.46, -.31, .43)), el=((-.55, .15, .30), (.45, .0, .0)), props=(('ell', (-.10, -.25, .19), (.165, .035, .125), (0, -1, .1), (.1, 0, 1)), ('ell', (.07, -.26, .25), (.115, .034, .095), (0, -1, .1), (.1, 0, 1)), ('cap', (.05, -.28, .26), (.60, -.34, .50), .020, .017), ('box', (.66, -.345, .525), (.14, .022, .06), (0, -1, 0), (-.4, 0, 1)))), put(at(-.4), 0.), 1.1, seed=1)
    figure('E_Youth_Crouch', cS, sv, dict(pel=(0, .10, .25), up=(0, -.30, 1), nk=(.10, -.35, 1), hf=(.65, -.6, -.35), hair='capback', kn=((-.35, -.7, .8), (.50, -.7, .2)), an=((-.17, -.10, .10), (.17, .03, .12)), ha=((-.20, -.47, .52), (.24, -.50, .36)), el=((-.55, -.1, .35), (.55, -.1, .45)), tails=(((-.09, -.06, 0), (-.10, -.10, -.10), .11, .07), ((.09, -.06, 0), (.10, -.10, -.10), .11, .07)), props=(('box', (-.20, -.55, .54), (.21, .03, .15), (0, -1, .5), (0, .5, 1)),)), put(at(.30), .10), 1.1, seed=2)
    figure('E_Youth_Handstand', cS, sv, dict(pel=(.02, 0, 1.06), up=(-.06, 0, -1), up1=(-.12, 0, -1), nk=(-.22, -.15, -1), hf=(0, -1, .1), kn=((.45, -.1, 1.75), (-.40, -.1, 1.4)), an=((.60, -.06, 1.22), (-.42, .05, 1.86)), to=((.75, -.5, -.3), (-.3, -.3, 1)), ha=((.10, 0, .05), (-.50, -.08, .84)), el=((.4, .1, .3), (-.35, .1, .3)), hands=((.1, -1, -.05), None), tails=(((0, .06, .02), (0, .17, .32), .11, .07), ((.08, -.08, .02), (.10, -.15, .30), .10, .06))), put(at(1.65), 0.), 1.1, seed=3)
    figure('E_Youth_Backpack', cS, sv, dict(pel=(0, 0, .10), up=(0, -.16, 1), hf=(.25, -1, -.15), kn=((-.22, -.7, .5), (.25, -.7, .4)), an=((-.14, -.48, -.41), (.20, -.34, -.41)), ha=((-.13, -.40, .23), (.15, -.38, .23)), el=((-.5, .15, .3), (.5, .15, .3)), props=(('box', (0., .22, .33), (.33, .17, .43), (0, 1, .16), (0, -.16, 1)), ('cap', (-.13, -.13, .58), (-.13, .10, .60), .02, .02), ('cap', (.13, -.13, .58), (.13, .10, .60), .02, .02))), put(at(4.0), .75), 1.1, seed=4)
    figure('E_Youth_Beanie', cS, sv, dict(pel=(0, 0, .13), up=(.10, .02, 1), f=(.25, -1, 0), f1=(.6, -.8, 0), nk=(.12, -.10, 1), hf=(.75, -.5, -.35), hair='long', knit=True, boots=True, slim=.92, kn=((-.12, -.7, .4), (.35, -.7, .7)), an=((-.12, -.36, -.41), (.10, -.46, -.12)), ha=((.0, -.34, .24), (.34, -.12, .14)), el=((-.45, .0, .25), (.5, .1, .4)), tails=(((-.09, -.05, .02), (-.10, -.10, -.03), .11, .08), ((.09, -.05, .02), (.10, -.10, -.03), .11, .08))), put(on(1.05), -TURN), 1.1, seed=5)
    figure('E_Youth_Laptop', cS, sv, dict(pel=(0, 0, .10), up=(0, .28, 1), nk=(0, -.15, 1), hf=(0, -1, -.35), hair='bob', slim=.92, boots=True, kn=((-.12, -.4, .8), (.12, -.4, .8)), an=((-.09, -.80, .10), (.10, -.81, .11)), to=((-.1, -.25, 1), (.1, -.25, 1)), ha=((-.19, -.33, .30), (.19, -.33, .30)), el=((-.5, .1, .2), (.5, .1, .2)), props=(('box', (0, -.42, .40), (.42, .024, .30), (0, -1, -.25), (0, -.25, 1)),)), put(on(1.78), -TURN + pi / 2), 1.1, seed=6)
    # hedge: one continuous belt of forsythia on the south side, loose bushes and roses at the foot
    n = _drop([cV, cS], [rc(cx - 6.4, cx + 6.6, cy - 4.4, cy + 4.6)], ('E_Forsythia', 'Bush', 'Rust', 'Broad', 'Shrub', 'Grass')); F = bpy.data.meshes['E_ForsythiaBush']; ro = bpy.data.meshes['E_RoseBushR']
    for r, w in ((0, -2.0), (1, -2.75), (2, -3.5)):
        for x in np.arange(-5.8, 6.2, .72): s = R4.uniform(.86, 1.08); inst(F, cV, cx + x + .24 * r + R4.uniform(-.12, .12), cy + w + R4.uniform(-.12, .12), -.08, 1, rz=R4.uniform(0, 6.28), sc=(s * 1.1, s * 1.1, s * (.82 + .05 * r)))
    for x in np.arange(-4.6, 5., 1.15): w = _bent(1.55)[1][1] + .45 + (max(0., BX - x) * math.tan(TURN)); s = R4.uniform(.5, .72); inst(ro, cV, cx + x, cy + w, -.08, 1, rz=R4.uniform(0, 6.28), sc=(s, s, s))
    return n


def monument(E, X):
    import monument as mo
    c = E.cMain; hull = bpy.data.objects['MonumentHull'].matrix_world.copy(); br = X['bronze']; q90 = math.pi / 2
    for o in list(c.objects):
        if o.name.startswith('Crew'): bpy.data.objects.remove(o)
    zd = lambda a: mo.ztop(a) - .09; ZB = 3.38
    put = lambda a, b, r, z=None: hull @ T((a, b, zd(a) - .02 if z is None else z)) @ Rz(q90 + r)
    st = lambda w=.13, a=-.04, b=.10: dict(an=((-w, a, .10), (w, b, .10)), kn=((-w * 1.1, -.4, .5), (w * 1.1, -.3, .5)))      # standing legs
    coat = (((-.09, -.02, -.02), (-.13, -.03, -.26), .115, .085), ((.09, -.02, -.02), (.13, -.03, -.26), .115, .085), ((0, -.06, -.02), (0, -.08, -.26), .11, .08)); skirt = (.56, .235, .165); D = {}      # work coats end above the knee
    D['Lead'] = (dict(st(), hair='brim', robe=skirt, up1=(0, .05, 1), ha=((-.05, -.27, 1.18), (.44, -.46, 1.52)), el=((-.55, .0, 1.1), (.45, .05, 1.3)), hands=(None, (.55, -.8, .30)), props=(('cap', (-.07, -.30, 1.02), (-.02, -.27, 1.52), .040, .040),)), (7.55, -.05, .10, zd(7.55) + .34), 1.86)
    D['Shovel'] = (dict(st(.12, -.10, .06), hair='cap', ha=((-.33, -.24, 1.12), (.20, -.20, 1.05)), el=((-.55, .1, 1.1), (.5, .1, 1.1)), props=(('cap', (-.34, -.28, .10), (-.34, -.22, 1.48), .018, .018), ('box', (-.34, -.29, .12), (.17, .03, .24), (0, -1, 0), (0, 0, 1)))), (6.95, -.80, -.12), 1.72)
    D['Young'] = (dict(st(.13, .10, -.12), hair='short', hf=(-.25, -1, .05), ha=((-.22, -.26, 1.02), (.18, -.26, 1.12)), el=((-.55, .1, 1.1), (.55, .1, 1.1))), (6.05, -.95, .0), 1.72)
    D['Haul1'] = (dict(pel=(0, .05, .78), up=(0, -.42, 1), nk=(0, -.45, 1), hf=(0, -1, .1), hair='short', an=((-.16, .66, .13), (.17, -.42, .10)), kn=((-.15, -.2, .2), (.2, -.8, .6)), tails=coat[:2], ha=((-.34, .22, .80), (.26, -.50, .72)), el=((-.55, .25, 1.1), (.55, -.1, .9))), (6.75, .95, .12), 1.74)
    D['Sheaf'] = (dict(pel=(0, .05, .84), up=(0, -.30, 1), nk=(.05, -.3, 1), hf=(.2, -1, 0), hair='scarf', slim=.95, an=((-.18, .52, .12), (.18, -.32, .10)), kn=((-.15, -.2, .3), (.2, -.7, .6)), tails=coat[:2], ha=((-.05, -.42, 1.10), (.32, .06, .84)), el=((-.55, -.1, 1.0), (.6, .2, 1.1)), props=[('cap', (-.06, -.40, 1.06), (-.06 + .17 * math.cos(t), -.50 + .06 * math.sin(3 * t), 1.12 + .19 * math.sin(t)), .022, .014) for t in np.linspace(.2, 6.0, 13)]), (5.45, 1.02, .22), 1.72)
    D['Bundle'] = (dict(st(.12, .06, -.10), hair='cap', ha=((-.10, -.30, 1.25), (.12, -.30, 1.10)), el=((-.55, .0, 1.05), (.55, .0, 1.05)), props=(('ell', (.0, -.30, 1.18), (.15, .10, .24), (0, -1, 0), (.3, 0, 1)),)), (4.75, -.62, .15), 1.72)
    D['Hat'] = (dict(st(.14, -.08, .12), hair='brim', robe=skirt, ha=((-.12, -.26, 1.16), (.22, -.28, 1.20)), el=((-.55, .1, 1.05), (.55, .1, 1.05))), (4.25, -.98, .30), 1.84)
    D['Staff'] = (dict(pel=(0, .10, .84), up=(0, -.95, .62), nk=(0, -1, .15), hf=(0, -.6, -.8), hair='short', an=((-.15, .30, .10), (.16, -.20, .10)), kn=((-.2, -.3, .5), (.25, -.6, .5)), ha=((-.18, -.62, .62), (.30, -.62, .72)), el=((-.45, -.2, .75), (.5, -.2, .85)), props=(('cap', (.34, -.66, .06), (.29, -.60, 1.16), .017, .017),)), (4.35, .98, .35), 1.72)
    D['Bent'] = (dict(pel=(0, .06, .80), up=(0, -.70, .80), nk=(0, -.7, .7), hf=(0, -1, -.1), hair='scarf', an=((-.16, .40, .12), (.16, -.25, .10)), kn=((-.15, -.3, .3), (.2, -.7, .5)), tails=coat[2:], ha=((-.20, -.52, .72), (.20, -.52, .72)), el=((-.5, -.1, .8), (.5, -.1, .8)), props=(('ell', (0, -.02, 1.22), (.23, .15, .17), (0, -.7, .8), (0, .8, .7)),)), (1.75, -.62, -.05, ZB), 1.70)
    D['Camera'] = (dict(st(.17, -.05, .06), hair='cap', ha=((-.15, -.22, 1.12), (.17, -.22, 1.12)), el=((-.60, .05, 1.1), (.60, .05, 1.1)), props=(('cap', (-.12, -.13, 1.45), (.14, -.17, 1.06), .012, .012), ('box', (.02, -.20, 1.10), (.15, .08, .10), (0, -1, 0), (0, 0, 1)))), (1.45, .82, .75, ZB), 1.72)
    D['Mother'] = (dict(st(.12, .0, .04), hair='long', robe=(.12, .36, .20), up1=(0, -.08, 1), hf=(-.1, -1, -.15), ha=((-.14, -.27, 1.10), (.12, -.28, 1.02)), el=((-.5, .1, 1.0), (.5, .1, 1.0)), props=(('ell', (0, .10, 1.20), (.26, .10, .30), (0, 1, 0), (0, 0, 1)),)), (.25, -.05, .25, ZB + .10), 2.02)
    D['Child'] = (dict(st(.10, .0, .05), hair='bob', slim=.9, ha=((-.15, -.26, 1.0), (.18, -.16, .95)), el=((-.5, .1, 1.0), (.5, .1, 1.0))), (.75, -.92, .10, ZB), 1.28)
    for i, (k, (p, w, s)) in enumerate(D.items()): figure('Crew_' + k, c, br, p, put(*w), s, vox=.0105, seed=20 + i)
    # load between the crew (its shape is only seen as a smooth hump under harness straps), blocks under the figures, box of the rear group
    for nm, ctr, r, top in (('Front', (5.75, .02), (1.55, .80), 1.55), ('Rear', (1.55, .02), (.95, .72), 1.05)):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1); z0 = zd(ctr[0]) - .1 if nm == 'Front' else ZB - .05
        for v in bm.verts: p = v.co.copy(); n_ = .07 * noise.noise(p * 2.1 + Vector((3, 1, 5))) + .03 * noise.noise(p * 6.); k = 1 + n_; v.co = (p.x * r[0] * k, p.y * r[1] * k * (1 + .12 * (1 - p.z)), max(0., (max(p.z, -.05) + .05) ** .62 * top * k))
        me = bpy.data.meshes.new('MonumentLoad' + nm); bm.to_mesh(me); bm.free(); me.materials.append(br); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new(me.name, me); c.objects.link(o); o.matrix_world = hull @ T((*ctr, z0))
    m = MB('MonumentCrewBase'); z = zd(7.55); m.prism([(6.98, -.42), (7.2, -.62), (7.95, -.62), (8.18, -.36), (8.18, .32), (7.95, .55), (7.2, .55), (6.98, .35)], z - .05, z + .34, br); m.box(-1.0, 2.35, -1.32, 1.32, 2.5, ZB, X['oxide']); m.prism([(-.2, -.5), (.75, -.5), (.75, .42), (-.2, .42)], ZB, ZB + .12, br)
    zt = zd(6.6) + 1.42      # harness
    for y in (-.32, .30): L = [np.array([7.15 - 1.5 * t, y + .10 * math.sin(5 * t), zt + .32 * (1 - t) ** 2 - .10 * math.sin(math.pi * t)]) for t in np.linspace(0, 1, 14)]; [m.tube(a, b, .030, X['black'], 7) for a, b in zip(L, L[1:])]
    m.tube((6.5, -.36, zt + .02), (6.35, .34, zt), .028, X['black'], 7); m.tube((5.95, -.30, zt), (5.8, .30, zt), .028, X['black'], 7)
    for sd in (-1, 1):      # rails beside the lower deck
        L = [(a, sd * (abs(mo.hull_pt(sd, 1 - (a + 2.2) / 13.6, 1)[1]) - .08), mo.ztop(a)) for a in np.linspace(-1.6, 2.9, 7)]
        for p, q in zip(L, L[1:]): [m.tube((*p[:2], p[2] + h), (*q[:2], q[2] + h), .016, X['derrick'], 6) for h in (.24, .46)]
        for p in L: m.tube(p, (*p[:2], p[2] + .46), .016, X['derrick'], 6)
    o = m.build(c); o.matrix_world = hull.copy()
    # derrick: pale paint above the deck
    o = bpy.data.objects['MonumentWorks']; me = o.data; me.materials.append(X['derrick']); k = len(me.materials) - 1; r = [i for i, a in enumerate(me.materials) if a and a.name == 'MonRust'][0]; n = 0
    for f in me.polygons:
        if f.material_index == r and abs(f.center.x + 7.05) < 1.15 and abs(f.center.y - .35) < 1.15: f.material_index = k; n += 1
    # flag stand: white balustrade with eight posts instead of the white block; blue bands painted on the plaza round it
    fl = bpy.data.objects['Flag']; W = fl.matrix_world; a = [i for i, x in enumerate(fl.data.materials) if x.name == 'Silver'][0]; P = np.array([W @ fl.data.vertices[i].co for f in fl.data.polygons if f.material_index == a for i in f.vertices]); fx, fy = (P[:, :2].min(0) + P[:, :2].max(0)) / 2; _cut('Flag', lambda P, n: n in ('WhitePaint', 'SignRed'))
    rot = math.atan2(W[1][0], W[0][0]); m = MB('FlagStand'); w = X['white']; h = 1.2
    m.box(-h - .14, h + .14, -h - .14, h + .14, 0, .12, w); m.box(-h + .1, h - .1, -h + .1, h - .1, .12, .14, X['slab']); m.box(-.55, -.12, -.45, .10, .14, .50, X['slab'])
    for x in (-h, 0, h):
        for y in (-h, 0, h):
            if x or y: m.box(x - .07, x + .07, y - .07, y + .07, .12, .72, w); m.box(x - .05, x + .05, y - .05, y + .05, .72, .80, w)
    for s in (-1, 1): m.box(-h, h, s * h - .035, s * h + .035, .12, .52, w); m.box(s * h - .035, s * h + .035, -h, h, .12, .52, w)
    o = m.build(c); o.matrix_world = T((fx, fy, 0)) @ Rz(rot); m = MB('PlazaBlueBands'); r0, r1, z = 4.75, 5.2, .014; A = np.linspace(0, math.pi, 41)
    for u, v in zip(A, A[1:]): m.face([(r0 * math.cos(u), r0 * math.sin(u), z), (r1 * math.cos(u), r1 * math.sin(u), z), (r1 * math.cos(v), r1 * math.sin(v), z), (r0 * math.cos(v), r0 * math.sin(v), z)], X['blue'])
    for s in (-1, 1): a, b = sorted((s * r0, s * r1)); m.box(a, b, -6.4, 0, .004, z, X['blue'])
    m.box(-9., -1.35, -.22, .22, .004, z - .002, X['blue']); m.box(1.35, 9., -.22, .22, .004, z - .002, X['blue']); o = m.build(c); o.matrix_world = T((fx, fy, 0)) @ Rz(rot); return len(D), n


def student(c, E, X):
    M, coll = campus_t.mats(c), c.coll; x0, x1, yS, h, zg = 41.8, 98.3, -189.4, 18.8, 8.; IM = E.IM; clear = E.CLEAR['WindowGlass']; fr = M['fr']
    D = _cut('StudentCentre', lambda P, n: P[:, 0].min() < 57.4 and P[:, 0].min() > 41.7 and P[:, 1].min() > yS - .16 and P[:, 1].max() < yS + .3 and P[:, 2].min() > zg - .01 and n != 'Coping'); t1 = max(P[:, 0].max() for P in D) - x0; n = len(D)
    m = MB('StudentCentre_FrontGlass'); P, L = line((x0, yS), (x1, yS)); z0, z1 = zg + .32, h - .55; b = (12.9, 14.3)
    facade(m, P, 0, t1, zg, h - .16, M['ptile'], [dict(t=(.42 + 15.62) / 2, z=(z0 + z1) / 2, w=15.2, h=z1 - z0, glass=X['gpale'], frame=fr, mull=(17, 8), deep=.10, fw=.055, fd=.07, lite=True, alt=lambda p, z: M['gt'] if b[0] < z < b[1] - .5 else None)], M['ptile'])
    for i in range(18): t = .42 + 15.2 * i / 17; pbox(m, P, t - .028, t + .028, z0, z1, -.10, -.03, fr)
    for i in range(9): z = z0 + (z1 - z0) * i / 8; pbox(m, P, .42, 15.62, z - .028, z + .028, -.10, -.025, fr)
    near = lambda P, a, v: abs(P[:, a] - v).max() < .7
    n += len(_cut('StudentCentre_Ground', lambda P, k: P[:, 2].max() < 8.05 and ((near(P, 1, -181.6) and P[:, 0].min() > 46.3 and P[:, 0].max() < 57.7) or (near(P, 0, 57.5) and P[:, 1].max() < -181.) or (near(P, 0, 46.6) and P[:, 1].max() < -171.3 and P[:, 1].min() > -181.9))))
    # lobby front: six modules, three of them glazed double doors 2.45 m high, two fixed tiers above
    P, L = line((46.6, -181.6), (57.4, -181.6)); w = L / 6; f0, zd = .30, 2.78; full = lambda t, wd, zz0, zz1, mu, zs=None: dict(t=t, z=(zz0 + zz1) / 2, w=wd, h=zz1 - zz0, glass=clear, frame=fr, mull=mu, zs=zs, deep=.10, fw=.07, fd=.08, lite=True)
    drs = (0, 2, 3); facade(m, P, 0, L, 0, zg, fr, [full(L / 2, L - .12, zd + .08, zg - .12, (6, 3), [0, .30, .52, 1])] + [full(w * (i + .5), w - .10, f0 + .02, zd, (1, 2), [0, .42, 1]) if i not in drs else dict(t=w * (i + .5), z=(f0 + zd) / 2, w=w - .10, h=zd - f0, hole=True, deep=.10, glass=clear) for i in range(6)], fr)
    for i in drs: doors(m, P, w * i + .05, w * (i + 1) - .05, f0, zd, -.05, 1, fr, clear, X['rail'])
    grid = lambda P, L, k: [pbox(m, P, L * i / k - .035 if i else 0, L * i / k + .035 if i < k else L, f0, zg - .1, -.10, -.01, fr) for i in range(k + 1)] + [pbox(m, P, 0, L, z - .035, z + .035, -.10, -.005, fr) for z in (f0 + .04, 1.35, zd + .04, 4.30, 5.45, zg - .14)]
    for i in range(1, 6): pbox(m, P, w * i - .035, w * i + .035, zd, zg - .1, -.10, -.01, fr)
    for z in (4.30, 5.45): pbox(m, P, 0, L, z - .035, z + .035, -.10, -.005, fr)
    Q, l = line((46.6, -171.4), (46.6, -181.6)); facade(m, Q, 0, l, 0, zg, fr, [full(l / 2, l - .12, f0 + .02, zg - .12, (5, 1))], fr); grid(Q, l, 5)
    Q, l = line((57.40, -181.6), (57.40, yS)); facade(m, Q, 0, l, 0, zg, fr, [dict(full(l / 2, l - .12, f0 + .02, zg - .12, (4, 1)), glass=M['gd'], deep=.05)], fr); [pbox(m, Q, l * i / 4 - .035, l * i / 4 + .035, f0, zg - .1, -.045, .02, fr) for i in range(1, 4)]; [pbox(m, Q, 0, l, z - .035, z + .035, -.045, .025, fr) for z in (1.35, zd + .04, 4.30, 5.45)]
    m.build(coll); m = MB('StudentCentre_Lobby'); wa, wb = IM['wall'][0], IM['wall'][1]      # 推测: everything behind the glass
    m.face([(57.3, -172.1, .3), (46.7, -172.1, .3), (46.7, -172.1, zg), (57.3, -172.1, zg)], wa); m.face([(57.3, -181.4, .3), (57.3, -172.1, .3), (57.3, -172.1, zg), (57.3, -181.4, zg)][::-1], wb)
    m.box(46.8, 57.3, -175.2, -172.1, 4.05, 4.35, IM['ceil'], IM['floor'], bottom=True); [m.tube((46.8, -175.15, 4.35 + a), (57.3, -175.15, 4.35 + a), .022, X['rail'], 8) for a in (.35, .7, 1.05)]; [m.tube((x, -175.15, 4.35), (x, -175.15, 5.4), .02, X['rail'], 6) for x in np.arange(47.2, 57.3, 1.25)]
    [m.cyl(x, -175.6, .30, .30, .3, zg, IM['ceil'], 20) for x in (50.2, 54.)]; m.box(50.6, 53.8, -174.3, -173.6, .3, 1.38, IM['wall'][2], X['cop'])
    for x in np.arange(47.8, 57., 2.1): m.box(x - .6, x + .6, -178.9, -178.75, zg - .12, zg - .04, IM['on'], bottom=True); m.box(x - .6, x + .6, -173.8, -173.65, 3.95, 4.04, IM['on'], bottom=True)
    for i, x in enumerate((47.6, 49.0, 55.0, 56.4)): m.box(x - .45, x + .45, -172.2, -172.12, 1.3, 3.2, X['burg'] if i % 2 else X['pale'])
    for x, y in ((42.42, -188.8), (49.75, -188.8), (42.42, -183.9), (42.42, -178.6), (42.42, -173.4)):      # panel joints and steel foot of the round columns
        [m.cyl(x, y, .5235, .5235, z - .012, z + .012, M['fd'], 28, cap=False) for z in (2.05, 3.75, 5.45, 7.15)]; m.cyl(x, y, .530, .530, .30, .44, X['rail'], 28, cap=False)
    m.build(coll); return n


def training(E, X, coll):
    """south side of the north block of the lecture halls: raised gallery, rough stone base, large dark windows, 工训中心 on white plates"""
    fr = bpy.data.materials['E_FrameDark']; dark = bpy.data.materials['E2_HallDark']; w = bpy.data.materials['E2_White']; gl = E.CLEAR['WindowGlass']; IM = E.IM; x0, x1, yw = 378.5, 416.5, -514.; top = 4.825; zp = .60; n = 7; p = (x1 - x0) / n
    k = len(_cut('E2_HallN', lambda P, m: P[:, 2].max() < top + .02 and P[:, 1].min() > yw - .02 and P[:, 1].max() < -513.4 and P[:, 0].min() > x0 - .01 and P[:, 0].max() < x1 + .01)); m = MB('E2_HallN_Training'); P, L = line((x0, yw), (x1, yw)); door = (3, 6)
    facade(m, P, 0, L, 0, top, w, [dict(t=p * (i + .5), z=1.83, w=p - .62, h=1.36, glass=gl, frame=fr, mull=(4, 1), deep=.20, fw=.07) if i not in door else dict(t=p * (i + .5), z=1.555, w=p - .62, h=1.91, glass=gl, frame=fr, mull=(4, 1), deep=.20, fw=.08) for i in range(n)], fr)
    for i in range(n):
        a, b = p * i + .24, p * (i + 1) - .24
        if i in door: pbox(m, P, a, a + .07, 0, zp, 0, .02, X['stone'])
        else: pbox(m, P, a, b, 0, 1.07, 0, .11, X['stone']); pbox(m, P, a - .02, b + .02, 1.07, 1.15, 0, .15, X['cop'])
        for j in range(3): m.box(x0 + a + 1.55 * j + .3, x0 + a + 1.55 * j + 1.5, -511.2, -511.05, 3.0, 3.08, IM['on'], bottom=True)
    for i in range(n + 1): pbox(m, P, p * i - .30 if i else 0., p * i + .30 if i < n else L, 0, 1.10, .32, .40, X['stone'])      # stone socles of the columns
    m.face([P(0, .62, -6.), P(L, .62, -6.), P(L, 3.3, -6.), P(0, 3.3, -6.)], IM['wall'][0]); m.face([P(0, .62, -.25), P(L, .62, -.25), P(L, .62, -6.), P(0, .62, -6.)], IM['floor']); m.face([P(0, 3.3, -6.), P(L, 3.3, -6.), P(L, 3.3, -.25), P(0, 3.3, -.25)], IM['ceil'])      # room behind the glass, 推测
    for i in range(6): m.box(x0 + 2 + 6 * i, x0 + 5 + 6 * i, -510.6, -509.4, .62, 1.45, IM['desk'], IM['cab'])
    xa = x0 + p + .3; m.box(xa, x1, -517.8, yw - .0, 0, zp, X['stone'], X['deck'])
    for i in range(3): m.box(xa - .32 * (i + 1), xa - .32 * i, -517.8, yw - .12, 0, zp - .15 * (i + 1), X['deck'])
    for a, b in ((394.9, 399.7), (411.1, 416.5)): [m.box(a, b, -517.8 - .32 * (i + 1), -517.8 - .32 * i, 0, zp - .15 * (i + 1), X['deck']) for i in range(3)]
    def rail(a, b, z):
        a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b - a); u = (b - a) / l; [m.tube((*a, z + h_), (*b, z + h_), .022, X['rail'], 8) for h_ in (.10, .95)]; [m.tube((*(a + u * s), z + .10), (*(a + u * s), z + .95), .010, X['rail'], 5) for s in np.arange(.06, l, .13)]
    rail((xa + .1, -517.72), (394.8, -517.72), zp); rail((399.8, -517.72), (411., -517.72), zp); rail((416.4, -517.6), (416.4, -514.2), zp)
    for i, ch in enumerate('工训中心'):
        t = p + 1.6 + 2.15 * i; pbox(m, P, t - .29, t + .29, 2.545, 3.115, 0, .035, X['white']); o = campus_e._text(E, ch, .46, X['sred'], coll, P(t, 2.60, .045), (math.pi / 2, 0, 0), ext=.006); o.name = 'E2_Training_' + ch
        for a, b in ((-.29, 2.545), (.25, 2.545), (-.29, 3.075), (.25, 3.075)): pbox(m, P, t + a, t + a + .04, b, b + .04, .035, .038, X['sred'])
    for t0 in (p + 1.3, 2 * p + 1.):      # blue shelves
        for a in (0, 1.75): [m.box(x0 + t0 + a, x0 + t0 + a + .05, yw - d - .05, yw - d, zp, zp + 1.75, X['shelf']) for d in (.17, .62)]
        [m.box(x0 + t0, x0 + t0 + 1.8, yw - .67, yw - .17, zp + z, zp + z + .05, X['shelf'], bottom=True) for z in (.12, .62, 1.12, 1.62)]
    for i in (1, 3, 5): x = x0 + .2 + (x1 - x0 - .4) / 7 * i; m.box(x - .02, x + .02, -517.72, -517.5, 2.62, 2.66, X['lamp'], bottom=True); m.box(x - .09, x + .09, -517.6, -517.42, 2.22, 2.56, X['lamp'], bottom=True); m.cyl(x, -517.51, .14, .02, 2.56, 2.68, X['lamp'], 6)
    m.build(coll); return k


def dormA(c, E, X, cS, cols):
    M, coll = c.M, c.coll; bpy.data.objects.remove(bpy.data.objects['IntlDorm_Corner']); r = ARC[2]
    def P(t, z, d):      # east wall, quarter circle, north wall
        if t <= L1: return (-95. + d, -9.5 + t, z)
        if t <= L2_: a = (t - L1) / r; return (ARC[0] + (r + d) * math.cos(a), ARC[1] + (r + d) * math.sin(a), z)
        return (ARC[0] - (t - L2_), 4.5 + d, z)
    m = MB('IntlDorm_Corner'); H = 12.4; fr = M['fr']; win = lambda t, z, w, h, mu, zs=(0, .66, 1): dict(t=t, z=z + h / 2, w=w, h=h, glass=M['gw'], frame=fr, mull=mu, zs=list(zs), deep=.14, fw=.06, sill=M['cop'])
    ops = [win(1.95, 1.1 + 3.75 * k, 2.4, 2.1, (3, 2)) for k in range(3)] + [win(6.1, 4.85 + 3.75 * k, 3.2, 2.0, (4, 2)) for k in range(2)] + [win(12.0, 4.85 + 3.75 * k, 5.6, 2.0, (7, 2)) for k in range(2)] + [win(11.4, 1.15, 4.2, 1.8, (5, 2)), dict(t=6.1, z=1.62, w=3.6, h=2.64, hole=True, deep=.16, glass=M['gd'])] + [win(t, 1.1 + 3.75 * k, 2.6, 2.1, (4, 2)) for t in (20.2, 23.6) for k in range(3)]
    facade(m, P, 0, LN, 0, H, M['white'], ops, fr, seg=.75, dirt=E.stM); doors(m, P, 4.35, 7.85, .30, 2.45, -.08, 2, fr, M['gd'], X['rail']); pbox(m, P, 4.3, 7.9, 2.52, 2.94, -.14, -.05, M['gw']); pbox(m, P, 4.3, 7.9, .30, 2.94, -.60, -.55, M['gd'])
    Q, l = line((-109.5, 4.5), (-109.5, -9.5)); c.blank('white')(m, Q, l, 0, H); Q, l = line((-109.5, -9.5), (-95., -9.5)); c.punch('white', 3.75, 3, 3.5, 2.4, 2.1, sill=1.1, frame='fr', glass='gw', plinth=0)(m, Q, l, 0, H)
    q = inset(CORNER, .3); n = len(q); m.face([(*v, H - .5) for v in q], M['rd'])
    for i in range(n): j = (i + 1) % n; a, b = CORNER[i], CORNER[j]; m.face([(*a, H), (*b, H), (*q[j], H), (*q[i], H)], M['cop']); m.face([(*q[j], H - .5), (*q[i], H - .5), (*q[i], H), (*q[j], H)], M['white'])
    pil = lambda P, t, d=.32, w=.28, h=H + .12: pbox(m, P, t - w, t + w, 0, h, 0, d, X['pink'], skip='B')
    pil(P, .30); pil(P, 3.75); pil(P, L2_ - .05, .55, .30); t = np.arange(4.05, L2_ - .3, .5)
    pbox(m, P, 4.05, L2_ - .35, 3.12, 3.78, 0, 1.25, X['pink'], seg=.5); [pbox(m, P, 4.05, L2_ - .35, z, z + .10, 0, .05, M['cop'], seg=.5) for z in (7.4, 11.2)]
    for i, (d, z) in enumerate(((1.75, .30), (2.1, .15))): pbox(m, P, 4.05 - .0 * i, L2_ - .5, 0, z, 0, d, E.granite, seg=.5)
    m.tube(P(4.2, .1, .12), P(4.2, H, .12), .06, fr, 8)
    for t in (1.35,): [c.acunit(m, P, t + .5, .35 + 3.75 * k) for k in range(3)]
    Q, l = line((-94., -37.5), (-94., -9.5))      # pink pilasters and condensers of the long east front
    for t in (1.75, 8.75, 15.75, 22.75, 26.25): pil(Q, t, h=12.9)
    for i in range(7):
        for k in range(3):
            if R4.random() < .62: c.acunit(m, Q, 3.5 + 3.5 * i + .45, .35 + 3.75 * k)
    dz = campus_n.dz(-101., -2.); o = m.build(coll); o.location.z += dz; s = campus_e._text(E, '学生公寓A', .62, X['sred'], coll, (P(6.5, 0, 1.27)[0], P(6.5, 0, 1.27)[1], 3.17 + dz), (math.pi / 2, 0, math.pi / 2), ext=.03, space=1.08); s.name = 'IntlDorm_Name'
    m = MB('IntlDorm_Apron'); _sheet(m, APRON, -.035, E.asphalt); k = len(_cut('CampusGround', lambda P, n: n == 'Kerb' and P[:, 0].min() > -100 and P[:, 0].max() < -87. and any(inside((P[:, 0].mean() + a, P[:, 1].mean() + b), APRON) for a, b in ((0, 0), (-.25, 0), (0, -.25), (0, .25))))); _kerb(m, [(-94.6, -5.7), (-88.9, -5.7)], X['kerb']); _kerb(m, [(-94.6, 13.), (-96.6, 8.8), (-94.6, 5.)], X['kerb']); m.build(cS)
    for col in cols:
        for o in list(col.objects):
            if o.type != 'MESH' or o.data.users < 2: continue
            p = o.matrix_world.translation
            if math.dist(p[:2], (-90.4, -1.7)) < .12: o.matrix_world = T((-.6, -6.0, campus_n.dz(-91., -7.7) - campus_n.dz(p.x, p.y))) @ o.matrix_world
            elif math.dist(p[:2], (-91.1, 6.2)) < .12: bpy.data.objects.remove(o)
    return k + _drop(cols, [APRON, inset(CORNER, -.3)], ('Grass', 'Bush', 'Shrub', 'Hedge', 'Leaf', 'Litter', 'E_Rose'))


def emblem(c, E, X):
    """p07_00: roof sign on the south edge of tower B (road below, east campus behind); places from the perspective of the letters: emblem 9.6 m, first character 13.7 m from the west end, 4.15 m apart"""
    coll = c.coll; x0, y0, z0 = 118.4, -262., 60.5; P = lambda t, z, d: (x0 + t, y0 - d, z); m = MB('MainTowerB_RoofSign'); red, w = X['logo'], X['white']; te, zc = 9.6, 63.7
    for i, ch in enumerate('中国石油大学'): o = E.text(ch, 4.3, X['sred'], coll, .12); o.location = P(13.7 + 4.15 * i, 61.4, -1.0); o.rotation_euler = (math.pi / 2, 0, 0); o.name = 'TowerB_Sign_%d' % i
    for t in np.arange(7.4, 36.9, 2.05):      # lattice trestles
        for a, b in (((t, 59.3, -1.25), (t, 65.2, -1.25)), ((t, 59.3, -3.3), (t, 65.2, -1.35)), ((t, 61.3, -1.25), (t, 60.6, -2.8)), ((t, 63.2, -1.25), (t, 62., -2.3))): m.tube(P(*a), P(*b), .06, X['lamp'], 5)
    for z in (60.6, 62.4, 64.2): m.tube(P(7.2, z, -1.25), P(36.6, z, -1.25), .05, X['lamp'], 5)
    disc = lambda r, d, mat: m.face([P(te + r * math.cos(a), zc + r * math.sin(a), d) for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)], mat); R = 2.45; k = R / 1.36
    for a, b in zip(np.linspace(0, 2 * math.pi, 65), np.linspace(0, 2 * math.pi, 65)[1:]): m.face([P(te + R * math.cos(a), zc + R * math.sin(a), -1.1), P(te + R * math.cos(b), zc + R * math.sin(b), -1.1), P(te + R * math.cos(b), zc + R * math.sin(b), -.90), P(te + R * math.cos(a), zc + R * math.sin(a), -.90)], red)
    disc(R, -.90, red); disc(1.27 * k, -.89, w); disc(.92 * k, -.88, red); disc(.89 * k, -.87, w)
    def ribbon(pts, w0, w1, sx):
        p = np.array(pts, float) * sx; d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; q = np.c_[-d[:, 1], d[:, 0]] * (np.linspace(w0, w1, len(p)) / 2)[:, None]
        for i in range(len(p) - 1): m.face([P(te + k * u, zc + k * v, -.85) for u, v in (p[i] - q[i], p[i + 1] - q[i + 1], p[i + 1] + q[i + 1], p[i] + q[i])], red)
    for sx in (-1, 1):      # the simplified strokes of the emblem on the library
        th = np.radians(np.linspace(100, 262, 20)); ribbon(np.c_[-.09 + .40 * np.cos(th), .02 + .36 * np.sin(th)], .16, .07, sx); ribbon([(-.16, .30), (-.15, .62)], .14, .14, sx); th = np.radians(np.linspace(168, 0, 14)); ribbon(np.r_[[(-.15, -.62), (-.15, -.32), (-.14, -.08)], np.c_[.02 + .16 * np.cos(th), .06 + .19 * np.sin(th)]], .14, .10, sx)
    m.build(coll); lat = bpy.data.fonts.load(r'C:\Windows\Fonts\times.ttf', check_existing=True)
    def ring(s, a0, a1, size, font, flip):
        for i, ch in enumerate(s):
            if ch == ' ': continue
            a = math.radians(a0 + (a1 - a0) * i / (len(s) - 1)); cu = bpy.data.curves.new('TowerB_Emblem', 'FONT'); cu.body = ch; cu.size = size; cu.extrude = .01; cu.align_x = cu.align_y = 'CENTER'; cu.materials.append(red); cu.font = font or cu.font; o = bpy.data.objects.new('TowerB_Emblem', cu); coll.objects.link(o)
            o.matrix_world = T(P(te + 1.09 * k * math.cos(a), zc + 1.09 * k * math.sin(a), -.87)) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Rz(a + (math.pi / 2 if flip else -math.pi / 2))
    ring('CHINA UNIVERSITY OF PETROLEUM', 197, -17, .42, lat, False); ring('中国石油大学·北京', 218, 322, .44, bpy.data.objects['TowerB_Sign_0'].data.font, True)


def build(E, c, cols, cS, cV):
    old = set(bpy.data.materials); bpy.context.view_layer.update(); st = kit2.RG.bit_generator.state; cols = list(dict.fromkeys(cols)); X = mats(c); r = {}; e2 = bpy.data.objects['E2_HallN'].users_collection[0]
    for k, f in (('westroad', lambda: westroad(E, X, cS, cV, cols)), ('swimmer', lambda: swimmer(X, cS) and 1), ('youth', lambda: youth(X, E, cS, cV)), ('monument', lambda: monument(E, X)), ('student', lambda: student(c, E, X)), ('training', lambda: training(E, X, e2)), ('dormA', lambda: dormA(c, E, X, cS, cols)), ('emblem', lambda: emblem(c, E, X))): r[k] = f(); bpy.context.view_layer.update()
    kit2.RG.bit_generator.state = st; new = [x for x in bpy.data.materials if x not in old]; new and E.add_haze((.55, .66, .80), 8000., .62, only=new); print('campus_d4:', r, '| %d new materials' % len(new), flush=True)
