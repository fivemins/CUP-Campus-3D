# Late corrections II, TRUE metres, called in build.py after campus_d2 (nothing before it sees other random numbers).
# Measured on three Esri images (2024-01, 2025-04, 2026-08) registered on the flat lines of the sports ground; lean of the roofs from tower A.
# 1. gymnasium(): the two half drums slide past each other along the split SW-NE (film BV16G4y1Z7oD 00:15-00:18, p01_16): centre (-96.4, -107.9), radius 25, each half 2.8 m from the centre. It used to be one round drum of 24 m
#    with its centre 3 m too far north and roof discs that were too small. The wall, its windows and doors keep their design; the roof is new.
# 2. junction(): wide asphalt in front of the School of Science with rounded kerbs (BV1V5hk6QEc5 00:54-00:56; images).
# 3. shops(): commercial blocks in the north-west corner: tall part in the north, single-storey sheds in the south. 推测: all fronts, storeys within one, the light well.
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix
import kit2, campus_n, campus_gy
from kit2 import *
from kit import line
from campus_b import rc, inset, inside
C0 = np.array([campus_gy.GX, campus_gy.GY]); R0, H = campus_gy.R, 14.6
CM, R1, OFF = np.array([-96.4, -107.9]), 25., 2.0      # OFF: per axis, i.e. 2.8 m along the split
CNW, CSE = CM + OFF, CM - OFF; JE, JW = 114., -45.      # ends of the south-east half, azimuth from south, + to the east
pol = lambda c, r, a: (c[0] + r * math.sin(math.radians(a)), c[1] - r * math.cos(math.radians(a)))
DRUM = [pol(CNW, R1, a) for a in np.linspace(JE, 308., 60)] + [pol(CSE, R1, a) for a in np.linspace(JW, JE, 50)]      # counter-clockwise footprint

T_ = (-73.6, 1.0)
def _bez(a, t, b, n=16): return [tuple((1 - u) ** 2 * np.array(a) + 2 * u * (1 - u) * np.array(t) + u * u * np.array(b)) for u in np.linspace(0, 1, n)]
KW = _bez((-79.4, 6.5), T_, (-65.4, 17.1)); KE = [(-61.5, 6.7), (-60.3, 8.8), (-59.2, 11.1), (-58.6, 13.4), (-58.35, 15.8), (-58.2, 18.)]      # new kerb lines
FILLW = [(-79.9, 6.1), (-73.4, .3), (-64.9, 16.9)] + KW[::-1]; FILLE = [(-67.4, -1.4), (-66.9, -1.3)] + KE + [(-58.9, 17.9)]

SHOPS = [      # name, outline, height, storeys, wall, roof
    ('ShopN_Tower', rc(-227.5, -201., 129.5, 139.8), 18.5, 5, 'beige', 'sky'), ('ShopN_West', rc(-238., -227.6, 127.5, 138.5), 14., 4, 'beige', 'rfd'), ('ShopN_White', rc(-238., -227., 116., 126.), 14.5, 4, 'beige', 'white'), ('ShopN_Low', rc(-238., -227., 107.6, 115.9), 11., 3, 'beige', 'rfd'),
    ('ShopM_NorthEast', rc(-222., -200.2, 107.5, 127.), 11., 3, 'beige', 'rfd'), ('ShopM_SouthEast', rc(-218.7, -200.2, 90., 107.45), 11., 3, 'beige', 'rfd'), ('ShopM_West', rc(-238., -227.4, 90., 107.5), 11., 3, 'beige', 'rfd'), ('ShopM_Bridge', rc(-227.35, -218.75, 99.6, 107.45), 11., 3, 'beige', 'rfd'), ('ShopM_Front', rc(-227.35, -218.75, 90., 93.), 11., 3, 'beige', 'rfd'),
    ('ShopS_RowW', rc(-239., -234.1, 77., 86.), 4.2, 1, 'white', 'lbm'), ('ShopS_Row', rc(-234., -211.6, 77., 86.3), 4.6, 1, 'grey', 'rfd'), ('ShopS_RowE', rc(-211.5, -202., 76.6, 84.6), 4.2, 1, 'white', 'white'),
    ('ShopS_W1', rc(-238., -232.3, 59.5, 74.5), 4., 1, 'grey', 'rfd'), ('ShopS_W2', rc(-238., -228.6, 42.8, 58.8), 4., 1, 'grey', 'rfd'), ('ShopS_Blue', rc(-228.4, -222.6, 41.5, 55.5), 3.8, 1, 'white', 'lbm'), ('ShopS_E', rc(-213., -203.7, 45., 71.2), 3.9, 1, 'grey', 'rfd')]
FOOT = [DRUM] + [q for _, q, *_ in SHOPS]


def gymnasium(c, E):
    M, coll = c.M, c.coll; o = bpy.data.objects['Gymnasium']; me = o.data; mats = [m.name for m in me.materials]; k = R1 / R0
    q = math.radians(138.); V = np.array([math.sin(q), -math.cos(q)]); U = np.array([math.cos(q), math.sin(q)]); g = math.radians(-59.); Vp = np.array([math.sin(g), -math.cos(g)]); Up = np.array([math.cos(g), math.sin(g)])
    ent = CNW + V * R1 - (C0 + V * R0); rot = lambda p, d: np.array([[math.cos(d), -math.sin(d)], [math.sin(d), math.cos(d)]]) @ p
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len(e.link_faces) > 1]); kill = []; n = dict(entrance=0, low=0, pier=0, se=0, nw=0)
    for f in bm.faces:
        P = np.array([v.co[:] for v in f.verts]); p = P[:, :2].mean(0) - C0; z = P[:, 2]; nm = mats[f.material_index]
        if nm in ('GymBlue', 'GymRib', 'RoofFelt') or z.min() > 19.: kill.append(f); continue
        az = math.degrees(math.atan2(p[0], -p[1])); t, d = p @ U, p @ V - R0; tp, dp = p @ Up, p @ Vp - R0; ro = (P[:, :2] - C0)
        flat = np.ptp(ro @ Vp) < 1e-3 or np.ptp(ro @ Up) < 1e-3 or z.min() > H + .2
        if -17.6 < t < -9.75 and d > -1.6 and np.all(ro @ V - R0 > -1.52) and (d > -.9 or np.all(ro @ U > -17.51)) and np.ptp(ro @ V) + np.ptp(ro @ U) > 0 and np.all(ro @ U < -9.79) : w = 'low'      # low block beside the wing stays
        elif -9.81 < t < 3. and d > -2.52 and (np.ptp(ro @ V) < 1e-3 or np.ptp(ro @ U) < 1e-3 or z.max() - z.min() < 1e-3 or d > .2): w = 'entrance'
        elif abs(tp) < 3.41 and -2.51 < dp < 2.3 and flat and (z.max() > H + .2 or dp > 1.): w = 'pier'
        elif -45.5 > az > -52.01 or (az >= -52.01 and az < JW): kill.append(f); continue
        else: w = 'se' if JW <= az < JE else 'nw'
        n[w] += 1
        for v, r in zip(f.verts, ro):
            if w == 'low': continue
            if w == 'entrance': x = C0 + r + ent
            elif w == 'pier': x = CSE + rot(r, math.radians(22.3)) * 1. + rot(Vp, math.radians(22.3)) * (R1 - R0)
            elif w == 'se': x = CSE + (rot(r, math.radians(-12.5)) if nm == 'GyFluted' and 72. < az < 84. else r) * k      # the column at 78 deg gives way to the east door
            else: x = CNW + r * k
            v.co.x, v.co.y = x
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free(); me.update()
    m = MB('GymRoof')
    for a, b in ((pol(CNW, R1, 308.), pol(CSE, R1, JW)), (pol(CSE, R1, JE), pol(CNW, R1, JE))): P, L = line(a, b); m.face([P(0, 0, 0), P(L, 0, 0), P(L, H, 0), P(0, H, 0)], M['gym'], [(0, 0), (L, 0), (L, H), (0, H)])      # end walls of the halves along the split
    rim = [tuple(p) for p in inset(DRUM, -.15)]; inn = inset(DRUM, .45); N = len(DRUM)
    for i in range(N): j = (i + 1) % N; m.face([(*rim[i], H), (*rim[j], H), (*rim[j], H + .35), (*rim[i], H + .35)], M['rd']); m.face([(*rim[i], H + .35), (*rim[j], H + .35), (*inn[j], H + .35), (*inn[i], H + .35)], M['rd']); m.face([(*inn[j], H + .05), (*inn[i], H + .05), (*inn[i], H + .35), (*inn[j], H + .35)], M['rd'])
    for half, cen in ((np.linspace(JE, 308., 60), CNW), (np.linspace(JW, JE, 50), CSE)):      # gutter level: two fans and the strip between them
        r = [pol(cen, R1 - .4, a) for a in half]; [m.face([(*cen, H + .05), (*p, H + .05), (*q_, H + .05)], M['rd']) for p, q_ in zip(r, r[1:])]
    for a in ((CNW, pol(CNW, R1 - .4, 308.), pol(CSE, R1 - .4, JW), CSE), (CSE, pol(CSE, R1 - .4, JE), pol(CNW, R1 - .4, JE), CNW)):
        s = sum(p[0] * q_[1] - q_[0] * p[1] for p, q_ in zip(a, [*a[1:], a[0]])); m.face([(*p, H + .055) for p in (a if s > 0 else a[::-1])], M['rd'])
    nr, na, rb, rm = 34, 40, 23.2, 2.2      # tent halves: almost flat at the gutter, steep at the top; widths from p01_16 (4.5 m at the top, 17 m 13 m below it)
    for half, (cen, ht) in enumerate(((CNW, 18.), (CSE, 21.))):
        a0 = math.radians(45 + 180 * half); rr_ = [(rm + (rb - rm) * (1 - u) ** 2.6, H + .3 + ht * u ** .96) for u in np.linspace(0, 1, nr) ** 1.25]; tilt = (.9, 0.)[half]; pt = lambda i, j: (cen[0] + rr_[i][0] * math.cos(a0 + math.pi * j / na), cen[1] + rr_[i][0] * math.sin(a0 + math.pi * j / na), rr_[i][1] + tilt * math.cos(math.pi * j / na) * (i / (nr - 1)) ** 6)      # p02_07: top of the rear (north-west) spire rises to the north-east, the front one is level
        for i in range(nr - 1):
            for j in range(na): u = math.pi * j / na * 16; m.face([pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)], M['gbl'], [(u, i), (u + math.pi / na * 16, i), (u + math.pi / na * 16, i + 1), (u, i + 1)])
            m.face([pt(i, na), pt(i, 0), pt(i + 1, 0), pt(i + 1, na)], M['gbl'])
            for j in range(0, na + 1, 4): m.tube(pt(i, j), pt(i + 1, j), .055, M['grib'], 4)
        m.face([pt(nr - 1, j) for j in range(na + 1)], M['gbl']); x, y, z = pt(nr - 1, na // (4 - 2 * half)); m.tube((x, y, z), (x, y, z + 2.4), .03, M['fr'], 5)
    m.build(coll)
    for o in bpy.data.objects:
        if o.name in ('Sign_体', 'Sign_育', 'Sign_馆') and (o.matrix_world.translation.xy - Vector((-72.5, -89.5))).length < 4: o.matrix_world = Matrix.Translation((*ent, 0)) @ o.matrix_world; n[o.name] = 1
    # outside stairs: the east one already stood where the images show it, only its door follows the wall; the south one moves with the wall
    me = bpy.data.objects['GymStairs'].data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len(e.link_faces) > 1])
    for f in bm.faces:
        p = np.array([v.co[:2] for v in f.verts]); m_ = p.mean(0); r = np.linalg.norm(m_ - C0); z = min(v.co.z for v in f.verts); az = math.degrees(math.atan2(m_[0] - C0[0], C0[1] - m_[1]))
        door = z > 2.8 and r < R0 - campus_gy.REC + .3 and np.all(np.abs(np.linalg.norm(p - C0, axis=1) - (R0 - campus_gy.REC)) < .35) and min(abs(az - 66.5), abs(az + 3.5)) < 4.5
        unit = me.materials[f.material_index].name in ('GyWhite', 'WinFrameDark') and max(v.co.z for v in f.verts) < 1.52 and -94.2 < m_[0] < -88.9 and m_[1] > -131.2      # condensers: used to stand in the flight
        for v, x in zip(f.verts, p):
            if door: y = x - C0; y = rot(y, math.radians(12.9)) if az > 30 else y; w = CSE + y * (R1 - campus_gy.REC * k) / (R0 - campus_gy.REC); v.co.x, v.co.y = w
            elif m_[1] < -125.5 and m_[0] < -86.: v.co.x += -1.4; v.co.y += -4.55 if unit else -5.9
    bm.to_mesh(me); bm.free(); me.update(); return n


def _strips(m, poly, z, mat, step=1.):
    """flat polygon cut into strips along y so that it follows the slope of campus_n.dz"""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((*p, 0.)) for p in poly]); ys = [p[1] for p in poly]
    for y in np.arange(math.floor(min(ys)) + step, max(ys), step): bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-5, plane_co=(0, y, 0), plane_no=(0, 1, 0))
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for f in bm.faces: q = [v.co for v in f.verts]; q = q if (q[1] - q[0]).cross(q[2] - q[0]).z > 0 else q[::-1]; m.face([(v.x, v.y, z + campus_n.dz(v.x, v.y)) for v in q], mat, [(v.x, v.y) for v in q])
    bm.free()


def _kerb(m, L, mat):
    L = [np.array(p) for p in L]
    for a, b in zip(L, L[1:]):
        for s0, s1 in ((a, b),) if np.linalg.norm(b - a) < 1.2 else [(a + (b - a) * i / 3, a + (b - a) * (i + 1) / 3) for i in range(3)]:
            d = (s1 - s0) / np.linalg.norm(s1 - s0); n = np.array([-d[1], d[0]]) * .075; q = [s0 - n, s1 - n, s1 + n, s0 + n]; z = [campus_n.dz(*p) for p in q]; m.face([(*p, h + .075) for p, h in zip(q, z)], mat)
            for i in range(4): j = (i + 1) % 4; m.face([(*q[i], z[i] - .12), (*q[j], z[j] - .12), (*q[j], z[j] + .075), (*q[i], z[i] + .075)], mat)


def junction(E, cS, cols):
    o = bpy.data.objects['CampusGround']; me = o.data; k = [i for i, m in enumerate(me.materials) if m and m.name == 'Kerb']; bm = bmesh.new(); bm.from_mesh(me); near = lambda p, F: inside(p, F) or any(inside((p[0] + a, p[1] + b), F) for a, b in ((.2, 0), (-.2, 0), (0, .2), (0, -.2)))
    F = [f for f in bm.faces if f.material_index in k and -81 < f.calc_center_median().x < -57 and -3 < f.calc_center_median().y < 19 and any(near(f.calc_center_median()[:2], q) for q in (FILLW, FILLE))]; n = len(F); bmesh.ops.delete(bm, geom=F, context='FACES'); bm.to_mesh(me); bm.free(); me.update()
    m = MB('ScienceJunction'); kerb = me.materials[k[0]]
    for q in (FILLW, FILLE): _strips(m, q, -.040, E.asphalt)
    _kerb(m, KW, kerb); _kerb(m, KE, kerb); m.build(cS); g = 0
    for col in cols:
        for o in list(col.objects):
            if o.type != 'MESH' or o.data.users < 2: continue
            x, y = o.matrix_world.translation[:2]
            if not (-81 < x < -56 and -3 < y < 20) or not any(near((x, y), q) for q in (FILLW, FILLE)): continue
            if o.data.name.startswith('Lamp'): a = (-59.0, 8.2); o.matrix_world = Matrix.Translation((a[0] - x, a[1] - y, campus_n.dz(*a) - campus_n.dz(x, y))) @ o.matrix_world
            elif o.data.name[:4] not in ('Auto', 'Bicy'): bpy.data.objects.remove(o); g += 1
    return n, g


def shops(c, E, cS):
    M, coll = c.M, c.coll
    for o in list(coll.objects):
        if o.name.startswith(('ShopNW', 'ShopSheds')): bpy.data.objects.remove(o)
    for nm, q, h, fl, wall, top in SHOPS:
        cx, cy = np.mean(q, 0); ob, _ = c.bld(nm, q, h, c.punch(wall, 3.6, fl, 3.5 if fl > 1 else 3.2, 2.2, 1.7, ac=.25 if fl > 1 else 0.), top=top, lean=False, stuff=0, par=.5 if fl > 1 else .12, reg=False); ob.location.z += campus_n.dz(cx, cy)
    m = MB('ShopN_RoofBars'); z = 18.5 + campus_n.dz(-214, 134)      # white bars across the panel roof
    for x in np.arange(-225.6, -202., 2.3): m.box(x - .12, x + .12, 130.3, 139., z - .5, z + .12, M['white'])
    m.build(coll); m = MB('ShopYard'); _strips(m, rc(-239.6, -201.6, 40.6, 89.6), -.02, E.asphalt, 8.); m.build(cS)


def clear(cols):
    """plants, cars and lamps out of the new footprints"""
    F = [inset(DRUM, -.9)] + [inset(q, -.7) for _, q, *_ in SHOPS]; yard = rc(-239.6, -201.6, 40.6, 89.6); n = 0
    for col in cols:
        for o in list(col.objects):
            if o.type != 'MESH' or o.data.users < 2: continue
            x, y = o.matrix_world.translation[:2]
            if not (-242 < x < -66 and -142 < y < 142): continue
            tree = o.data.name[:2] in ('CG', 'CB', 'CP', 'CC', 'CM')
            if any(inside((x, y), f) for f in F) or (o.data.name.startswith(('Grass', 'Bush', 'Shrub', 'Hedge')) and inside((x, y), yard)) or (tree and any(inside((x, y), inset(f, -1.8)) for f in F)): bpy.data.objects.remove(o); n += 1
    return n


def build(E, c, cols, cS):
    old = set(bpy.data.materials); bpy.context.view_layer.update(); st = kit2.RG.bit_generator.state; cols = list(dict.fromkeys(cols)); g = gymnasium(c, E); j = junction(E, cS, cols); shops(c, E, cS); bpy.context.view_layer.update(); k = clear(cols); kit2.RG.bit_generator.state = st
    new = [x for x in bpy.data.materials if x not in old]; new and E.add_haze((.55, .66, .80), 8000., .62, only=new)
    print('campus_d3: gymnasium faces', g, '| junction: %d kerb faces, %d plants removed | %d plants out of the new footprints | %d new materials' % (*j, k, len(new)), flush=True)
