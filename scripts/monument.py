# The "Dongfeng" ship-bow monument on the main plaza, after the photos supplied by the user (whole monument from the south, June-like
# drone view, and the south gate) and the official photo p00_11 (bow seen from the east).  Local frame in true metres: a = east, b = north, the bow points
# east, ground z = 0; sizes measured with the camera solved from the window grid of the building behind it.
import bpy, bmesh, math
import numpy as np
from mathutils import Matrix, Vector, noise
from kit2 import *
G_ = np.random.default_rng(1953)

def soften(o, w=.012, seg=2, ang=32):
    """weld the loose quads and round the edges so that they catch the light"""
    a = o.modifiers.new('weld', 'WELD'); a.merge_threshold = .0008; b = o.modifiers.new('bevel', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(ang); b.harden_normals = False; return o

# ---------------------------------------------------------------- bronze figures: overlapping volumes -> voxel remesh -> cloth folds
def figure(name, coll, mat, pose, loc, rz, scale):
    bm = bmesh.new()
    def ell(c, r, rot=(0, 0, 0)):
        M = Matrix.Translation(c) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Diagonal((*r, 1)); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1, matrix=M)
    def cap(p, q, r0, r1, fl=1.):
        p, q = Vector(p), Vector(q); d = q - p; R = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=r0, radius2=r1, depth=d.length, matrix=Matrix.Translation((p + q) / 2) @ R @ Matrix.Diagonal((1, fl, 1, 1))); ell(p, (r0,) * 3); ell(q, (r1,) * 3)
    def box(c, s, rot=(0, 0, 0)): bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Diagonal((*s, 1)))
    p = dict(hip=(0, 0, .93), kn=((-.12, -.05, .50), (.12, -.03, .50)), an=((-.14, .02, .10), (.14, .04, .10)), el=((-.30, .02, 1.16), (.30, .02, 1.16)), ha=((-.27, -.16, .96), (.27, -.16, .96)), hat=None, coat=.0, skirt=0., lean=0., head=0.); p.update(pose); hx, hy, hz = p['hip']; ln = p['lean']
    B = lambda x, y, z: (x + hx, y + hy - ln * (z - .93), z + hz - .93)      # upper body follows the hips and the lean
    ell(B(0, 0, 1.30), (.195, .125, .19)); ell(B(0, .0, 1.12), (.172, .122, .17)); ell(B(0, 0, .95), (.182, .135, .13)); ell(B(0, .01, 1.43), (.17, .085, .07)); cap(B(0, .005, 1.44), B(0, -.015, 1.56), .062, .055)
    if p['coat']: ell(B(0, .02, .86), (.205, .15, .19)); [ell(B(s * .15, .06, .74), (.075, .14, .26 + p['coat'] * .3), (0, -s * .10, 0)) for s in (-1, 1)]
    if p['skirt']: bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=.27, radius2=.17, depth=.52, matrix=Matrix.Translation(B(0, 0, .74)) @ Matrix.Diagonal((1, .8, 1, 1)))
    for s, i in ((-1, 0), (1, 1)):
        k, a = p['kn'][i], p['an'][i]; cap(B(s * .095, 0, .92), k, .098, .080); cap(k, (a[0], a[1], a[2] + .04), .078, .072); ell((a[0], a[1] - .075, a[2] - .045), (.052, .135, .055)); ell((a[0], a[1], a[2] - .01), (.056, .065, .07))
        e, h = p['el'][i], p['ha'][i]; S_ = B(s * .185, .005, 1.405); ell(S_, (.078, .078, .078)); cap(S_, e, .068, .056); cap(e, h, .055, .040); d = (Vector(h) - Vector(e)).normalized(); ell(Vector(h) + d * .055, (.042, .034, .062), (0, 0, 0));
        for f in range(4): ell(Vector(h) + d * .125 + Vector(((f - 1.5) * .016, 0, 0)), (.010, .012, .042) if abs(d.z) > .6 else (.012, .040, .012))
        ell(Vector(h) + d * .07 + Vector((-s * .045, -.01, 0)), (.014, .016, .036)); cap(Vector(h) - d * .03, Vector(h) + d * .005, .052, .052)      # thumb, cuff
    c = Vector(B(0, -.03, 1.665)); ell(c, (.074, .092, .108)); ell(c + Vector((0, -.012, -.058)), (.060, .076, .058)); ell(c + Vector((0, -.093, -.016)), (.0125, .019, .028)); ell(c + Vector((0, -.070, .024)), (.052, .024, .014)); ell(c + Vector((0, -.080, -.060)), (.019, .011, .007)); ell(c + Vector((0, -.066, -.094)), (.028, .022, .020))
    for s in (-1, 1): ell(c + Vector((s * .077, .008, -.01)), (.012, .024, .034)); ell(c + Vector((s * .034, -.049, -.034)), (.034, .032, .034))
    hat = p['hat']
    if hat == 'helmet': ell(c + Vector((0, .005, .060)), (.108, .125, .088)); ell(c + Vector((0, -.005, .042)), (.135, .160, .013))
    elif hat == 'cap': ell(c + Vector((0, .008, .078)), (.092, .108, .050)); ell(c + Vector((0, -.10, .055)), (.060, .055, .009))
    elif hat == 'bob': ell(c + Vector((0, .02, .020)), (.094, .100, .112)); [ell(c + Vector((s * .078, .02, -.045)), (.026, .058, .075)) for s in (-1, 1)]
    else: ell(c + Vector((0, .022, .040)), (.083, .092, .088)); ell(c + Vector((.02, -.045, .092)), (.060, .050, .026), (0, .2, 0))
    for s in (-1, 1): cap(B(s * .02, -.075, 1.475), B(s * .085, -.07, 1.43), .018, .012)      # collar
    cap(B(0, -.126, 1.42), B(0, -.128, .98), .008, .008); [box(B(s * .095, -.118, 1.30), (.085, .02, .085)) for s in (-1, 1)]; ell(B(0, 0, 1.02), (.180, .130, .022))
    for q in p.get('props', ()): (cap if q[0] == 'cap' else box)(*q[1:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); coll.objects.link(o)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .0095; r.use_smooth_shade = True; s_ = o.modifiers.new('s', 'SMOOTH'); s_.factor = .5; s_.iterations = 4
    bpy.context.view_layer.update(); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = bpy.data.meshes.new_from_object(ev); o.modifiers.clear(); o.data = m2; bpy.data.meshes.remove(me); m2.name = name
    n = len(m2.vertices); co = np.empty(n * 3, np.float32); no = np.empty(n * 3, np.float32); m2.vertices.foreach_get('co', co); m2.vertices.foreach_get('normal', no); co, no = co.reshape(-1, 3), no.reshape(-1, 3); sd = float(G_.random() * 50); hd = np.array(c); keep = np.linalg.norm(co - hd, axis=1) < .17
    hands = np.min([np.linalg.norm(co - (np.array(h) + 0), axis=1) for h in p['ha']], axis=0) < .13; joint = np.min([np.linalg.norm(co - np.array(j), axis=1) for j in (*p['kn'], *p['el'], (hx, hy, hz))], axis=0)
    f = np.array([noise.noise((a * 11 + sd, b_ * 11, z * 3.2)) if not k else 0. for (a, b_, z), k in zip(co.tolist(), (keep | hands).tolist())]); g = np.array([noise.noise((a * 5 + sd, b_ * 5, z * 24 + a * 14)) if j < .2 and not k else 0. for (a, b_, z), j, k in zip(co.tolist(), joint.tolist(), (keep | hands).tolist())])
    ridge = lambda v: (1 - np.abs(v) * 2.2); co += no * (.017 * (ridge(f) - .62) + .012 * np.clip(1 - joint / .2, 0, 1) * (ridge(g) - .5) * (joint < .2))[:, None] * (~(keep | hands))[:, None]
    m2.vertices.foreach_set('co', co.ravel()); m2.materials.clear(); m2.materials.append(mat); m2.polygons.foreach_set('material_index', [0] * len(m2.polygons)); m2.polygons.foreach_set('use_smooth', [True] * len(m2.polygons)); m2.update()
    o.location = loc; o.rotation_euler = (0, 0, rz); o.scale = (scale * 1.13, scale * 1.10, scale); return o

# ---------------------------------------------------------------- hull (true metres): bow to +a
TIP, STERN, KEEL = 11.4, -2.2, .30
def ztop(a): return float(np.interp(a, [-2.2, 1.1, 3.6, 11.4], [2.55, 2.75, 4.05, 4.40]))
def hull_pt(sd, u, v):
    """u 0 at the stem, 1 at the stern; v 0 at the keel, 1 at the bulwark"""
    a0 = 8.35 + (TIP - 8.35) * v ** .85; a = a0 + (STERN - a0) * u; w = (1.50 + .72 * v ** 1.2) * (1 - (1 - min(1, u * 1.9)) ** 2.2) ** .80; return np.array([a, sd * w, KEEL + v * (ztop(a) - KEEL)])
def hull_nrm(sd, u, v):
    u = min(max(u, .002), .985); a, b, c = hull_pt(sd, u, v), hull_pt(sd, u + .01, v), hull_pt(sd, u, v + .01 if v < .98 else v - .01); n = np.cross(b - a, c - a); n /= np.linalg.norm(n) + 1e-9; return n if n[1] * sd > 0 else -n

def truck(mb, X, M, k=0):
    grn, blk, glass, chrome = M['green'], M['tyre'], M['cglass'], M['chrome']; B = lambda a0, a1, b0, b1, c0, c1, m: mb.box(a0, a1, b0, b1, c0, c1, m, X=X, bottom=True)
    def ext(pr, b0, b1, m):
        n = len(pr); mb.face([X(a, b0, c) for a, c in pr], m); mb.face([X(a, b1, c) for a, c in pr[::-1]], m)
        for i in range(n): (a, c), (a2, c2) = pr[i], pr[(i + 1) % n]; mb.face([X(a, b1, c), X(a2, b1, c2), X(a2, b0, c2), X(a, b0, c)], m)
    def wheel(a, b, r=.44, w=.22):
        n = 36; pt = lambda q, i, bb: X(a + q * math.cos(2 * math.pi * i / n), bb, r + .02 + q * math.sin(2 * math.pi * i / n)); s = 1 if b > 0 else -1
        for i in range(n):
            j = i + 1; e = .012 if i % 2 else 0
            for (q0, b0), (q1, b1) in (((r - e, b - w / 2), (r - e, b + w / 2)), ((r - e, b + s * w / 2), (r * .62, b + s * w * .52)), ((r * .62, b + s * w * .52), (r * .58, b + s * w * .30))): mb.face([pt(q0, i, b0), pt(q0, j, b0), pt(q1, j, b1), pt(q1, i, b1)], blk)
            mb.face([pt(r * .58, i, b + s * w * .30), pt(r * .58, j, b + s * w * .30), pt(r * .2, j, b + s * w * .16), pt(r * .2, i, b + s * w * .16)], grn); mb.face([pt(r * .2, i, b + s * w * .16), pt(r * .2, j, b + s * w * .16), pt(r * .13, j, b + s * w * .5), pt(r * .13, i, b + s * w * .5)], grn); mb.face([pt(r * .13, i, b + s * w * .5), pt(r * .13, j, b + s * w * .5), X(a, b + s * w * .5, r + .02)], grn)
        for i in range(8): t = 2 * math.pi * i / 8; c_ = X(a + r * .4 * math.cos(t), b + s * w * .25, r + .02 + r * .4 * math.sin(t)); mb.ball(*c_, .022, blk, 6)
    for a in (1.28, -1.25):
        for b in (-.66, .66): wheel(a, b)
    B(-2.2, 2.0, -.34, .34, .52, .66, blk); B(2.02, 2.12, -.80, .80, .50, .66, grn)
    sec = [(-.44, .72), (-.46, 1.16), (-.40, 1.34), (-.24, 1.44), (0, 1.47), (.24, 1.44), (.40, 1.34), (.46, 1.16), (.44, .72)]
    for (a0, s0), (a1, s1) in (((.52, 1.06), (1.2, 1.0)), ((1.2, 1.0), (1.86, .92))):
        for (b, c), (b2, c2) in zip(sec, sec[1:]): f = lambda b_, c_, s_: (b_ * s_, .72 + (c_ - .72) * s_); mb.face([X(a0, *f(b, c, s0)), X(a1, *f(b, c, s1)), X(a1, *f(b2, c2, s1)), X(a0, *f(b2, c2, s0))][::-1], grn)
    mb.face([X(1.86, b * .92, .72 + (c - .72) * .92) for b, c in sec], grn)
    for i in range(9): b = (i - 4) * .075; B(1.862, 1.875, b - .02, b + .02, .80, 1.30 - .0 * i, blk)
    for s in (-1, 1):
        for i in range(5): B(.72, 1.55, *sorted((s * .458, s * .472)), .86 + i * .075, .895 + i * .075, blk if i % 2 == 0 else grn)
        n = 12; ar = [(1.28 + .60 * math.cos(t), .46 + .62 * math.sin(t)) for t in np.linspace(-.05, math.pi * 1.02, n)]      # front fenders
        for (a0, c0), (a1, c1) in zip(ar, ar[1:]): b0, b1 = sorted((s * .42, s * .84)); mb.face([X(a0, b0, c0), X(a0, b1, c0), X(a1, b1, c1), X(a1, b0, c1)], grn); mb.face([X(a0, b0, c0 - .03), X(a1, b0, c1 - .03), X(a1, b1, c1 - .03), X(a0, b1, c0 - .03)], grn); e = s * .84; mb.face([X(a0, e, c0 - .06), X(a1, e, c1 - .06), X(a1, e, c1), X(a0, e, c0)], grn)
        B(-.5, .66, *sorted((s * .5, s * .84)), .50, .55, grn); c_ = X(1.80, s * .60, 1.20); mb.ball(*c_, .105, grn, 14); d_ = X(1.875, s * .60, 1.20); mb.ball(*d_, .082, chrome, 12)
    cab = [(-.46, .66), (.58, .66), (.58, 1.44), (.40, 1.98), (.28, 2.07), (-.34, 2.10), (-.46, 2.0)]; ext(cab, -.68, .68, grn)
    mb.face([X(.592, -.60, 1.50), X(.592, -.03, 1.50), X(.42, -.03, 1.95), X(.42, -.56, 1.95)], glass); mb.face([X(.592, .03, 1.50), X(.592, .60, 1.50), X(.42, .56, 1.95), X(.42, .03, 1.95)], glass)
    for s in (-1, 1):
        mb.face([X(-.30, s * .686, 1.44), X(.44, s * .686, 1.44), X(.32, s * .686, 1.92), X(-.30, s * .686, 1.92)][::s], glass); B(-.37, -.355, *sorted((s * .68, s * .69)), .75, 2.0, blk); B(.50, .515, *sorted((s * .68, s * .69)), .75, 1.44, blk); B(-.26, -.12, *sorted((s * .69, s * .72)), 1.30, 1.33, chrome)
    B(-2.3, -.56, -.74, .74, .84, .92, grn)
    for b0, b1 in ((-.76, -.70), (.70, .76)):
        B(-2.3, -.56, b0, b1, .92, 1.50, grn)
        for i in range(6): a = -2.26 + i * .325; B(a, a + .05, b0 - .025, b1 + .025, .84, 1.52, grn)
        for c in (1.10, 1.30): B(-2.3, -.56, b0 - .008, b1 + .008, c, c + .015, blk)
    B(-.62, -.56, -.74, .74, .92, 1.62, grn); B(-2.3, -2.24, -.74, .74, .92, 1.50, grn)

def build_monument(coll, loc, MT, font, SC=1.1826):
    """whole monument; everything is written in true metres and enlarged by SC because the caller works in the older unit"""
    objs = []; add = lambda m, **k: (objs.append(m.build(coll, (0, 0, 0), **k)), objs[-1])[1]
    beige_, maroon, bronze_, redc, green, dgreen, black, gold_, wheat, rope, white, turf, skirt, brownp, rust = (MT[k] for k in ('beige', 'maroon', 'bronze', 'redc', 'green', 'dgreen', 'black', 'gold', 'wheat', 'rope', 'white', 'turf', 'skirt', 'brown', 'rust'))
    yel, orange, ladle, steel = MT['yellow'], MT['orange'], MT['ladle'], MT['molten']
    # ---------------- hull shell, deck, lip
    H = MB('MonumentHull'); us, vs = np.linspace(0, 1, 44) ** 1.5, np.linspace(0, 1, 16)
    for sd in (-1, 1):
        for a, b in zip(us, us[1:]):
            for c, d in zip(vs, vs[1:]): q = [hull_pt(sd, a, c), hull_pt(sd, b, c), hull_pt(sd, b, d), hull_pt(sd, a, d)]; q = q if sd > 0 else q[::-1]; H.face(q, maroon if d < .10 else beige_, [(p[0], p[2]) for p in q])
    hu = H.build(coll, (0, 0, 0), smooth=True); objs.append(hu); wm = hu.modifiers.new('weld', 'WELD'); wm.merge_threshold = .0008; sm = hu.modifiers.new('solid', 'SOLIDIFY'); sm.thickness = .07
    D = MB('MonumentDeck'); dk = np.array((0, 0, .06)); ring = [hull_pt(-1, u, 1) for u in us[::-1]] + [hull_pt(1, u, 1) for u in us[1:]]
    for a, b in zip(us, us[1:]): D.face([hull_pt(-1, b, 1) - dk, hull_pt(-1, a, 1) - dk, hull_pt(1, a, 1) - dk, hull_pt(1, b, 1) - dk], beige_)
    for p, q in zip(ring, ring[1:]): D.tube(p, q, .035, beige_, 8)
    # ---------------- lawn, plinth, stern platform with a rounded west end
    D.box(-15.5, 11.6, -4.9, 4.9, 0, .035, turf); D.box(-15.62, 11.72, -5.02, 5.02, 0, .02, white)
    rnd = lambda x0, x1, w, n=14: [(x0 + w * .62 + w * .62 * math.cos(t), w * math.sin(t)) for t in np.linspace(math.pi / 2, 3 * math.pi / 2, n)] + [(x1, -w), (x1, w)]
    D.prism(rnd(-12.9, 1.2, 3.0), .03, .36, skirt, black); D.prism(rnd(-12.4, .2, 2.35), .36, 2.32, beige_, beige_); D.prism(rnd(-9.9, 1.2, 1.75), 2.32, 2.62, beige_, beige_)
    D.box(-2.6, 1.4, -1.6, 1.6, 2.62, 2.92, yel, beige_); D.prism([(a, sd * abs(w)) for sd in (-1, 1) for a, w in ((-2.2, 1.45), (8.2, 1.25), (8.6, .3))[::sd]], .03, .32, skirt); add(D)
    # ---------------- derrick, flag, satellites
    U = MB('MonumentWorks'); dx, dy, z0_, zt = -7.05, .35, 2.32, 11.75; lv = [z0_ + (zt - z0_) * i / 11 for i in range(12)]; hw = lambda z: .92 - .60 * (z - z0_) / (zt - z0_); C4 = ((-1, -1), (1, -1), (1, 1), (-1, 1)); at = lambda c, z: (dx + c[0] * hw(z), dy + c[1] * hw(z), z)
    for a, b in zip(lv, lv[1:]):
        for i in range(4):
            c, d = C4[i], C4[(i + 1) % 4]; U.tube(at(c, a), at(c, b), .052, rust, 6); U.tube(at(c, b), at(d, b), .034, rust, 6); U.tube(at(c, a), at(d, b), .022, rust, 5); U.tube(at(d, a), at(c, b), .022, rust, 5)
    for k in (4, 7): z = lv[k]; w = hw(z) + .10; U.box(dx - w, dx + w, dy - w, dy + w, z - .03, z + .05, rust, bottom=True); [U.face([at(C4[i], z + .05), at(C4[(i + 1) % 4], z + .05), at(C4[(i + 1) % 4], z + .50), at(C4[i], z + .50)], rust) for i in range(4) if k == 4]
    U.box(dx - .42, dx + .42, dy - .42, dy + .42, zt, zt + .08, rust, bottom=True); U.box(dx - .20, dx + .20, dy - .20, dy + .20, zt + .08, zt + .42, dgreen); U.tube((dx - .3, dy, zt), (dx - .3, dy, zt + 1.35), .022, white, 6)
    fl = [[(dx - .32 - .82 * i / 8, dy + .07 * math.sin(i * 1.3) * i / 8, zt + 1.30 - .58 * j - (.20 - .20 * j) * i / 8) for i in range(9)] for j in range(2)]
    for i in range(8): U.face([fl[1][i + 1], fl[1][i], fl[0][i], fl[0][i + 1]], redc)
    bc = np.array([dx + .62, dy - .1, zt + 1.55]); U.ball(*bc, .30, dgreen, 18); mast = [np.array([dx + .1, dy, zt + .1]) + (bc - np.array([dx + .1, dy, zt + .1])) * np.array([t ** 1.6, t, t ** .8]) for t in np.linspace(0, .9, 9)]; [U.tube(p, q, .022, rust, 6) for p, q in zip(mast, mast[1:])]
    for v_ in ((-.85, .25, .42), (.9, -.2, -.42), (-.2, -.5, -.9), (.35, .3, .85)): d = np.array(v_) / np.linalg.norm(v_); U.tube(bc + d * .26, bc + d * 1.25, .010, rust, 5)
    dp = np.array([dx + 1.05, dy - .5, zt - 1.05]); U.ball(*dp, .20, orange, 14); U.tube((dx + .3, dy - .3, zt - 1.0), dp, .018, rust, 5)
    for k in range(3): t = 2.1 * k; pr = [dp + np.array([.42 * math.cos(s) * math.cos(t), .42 * math.cos(s) * math.sin(t), .42 * math.sin(s)]) for s in np.linspace(0, 2 * math.pi, 22)]; [U.tube(p, q, .010, white, 5) for p, q in zip(pr, pr[1:])]
    # ---------------- tilting ladle: a wide drum on its side pouring to the east, trunnion, bail arm; the stream of steel
    lc = np.array([-4.65, .2, 6.15]); ax = np.array([.93, 0, -.37]); ax /= np.linalg.norm(ax); up_ = np.array([-ax[2], 0, ax[0]]); sdv = np.array([0, 1., 0]); n = 40
    rg = lambda s, r, i: lc + ax * s + (up_ * math.cos(2 * math.pi * i / n) + sdv * math.sin(2 * math.pi * i / n)) * r
    prof = ((-1.42, .0), (-1.42, .78), (-1.25, .92), (-.3, 1.05), (-.25, 1.12), (-.05, 1.12), (0, 1.05), (1.05, 1.20), (1.08, 1.27), (1.22, 1.27), (1.22, 1.08), (-.9, .84), (-.9, .0))
    for j, ((s0, r0), (s1, r1)) in enumerate(zip(prof, prof[1:])):
        for i in range(n): U.face([rg(s0, r0, i), rg(s1, r1, i), rg(s1, r1, i + 1), rg(s0, r0, i + 1)], steel if j == 11 else ladle)
    for sd in (-1, 1):
        for r, y0, y1 in ((.46, 1.0, 1.30), (.24, 1.28, 1.52)):
            ci = [(lc[0] + r * math.cos(2 * math.pi * i / 28), lc[2] + r * math.sin(2 * math.pi * i / 28)) for i in range(28)]
            for (a, z), (a2, z2) in zip(ci, ci[1:] + ci[:1]): U.face([(a, sd * y0 + lc[1], z), (a2, sd * y0 + lc[1], z2), (a2, sd * y1 + lc[1], z2), (a, sd * y1 + lc[1], z)], ladle)
            U.face([(a, sd * y1 + lc[1], z) for a, z in ci[::sd]], ladle)
        U.box(lc[0] - .20, lc[0] + .26, *sorted((lc[1] + sd * 1.32, lc[1] + sd * 1.48)), lc[2] - .15, 8.05, ladle)      # bail arms
    U.box(lc[0] - .28, lc[0] + .34, lc[1] - 1.5, lc[1] + 1.5, 7.95, 8.35, ladle, bottom=True)
    for sd in (-1, 1): U.tube((lc[0] - .1, lc[1] + sd * 1.05, 2.3), (lc[0] - .1, lc[1] + sd * 1.05, lc[2] - .3), .10, ladle, 10); U.tube((lc[0] - 1.1, lc[1] + sd * 1.05, 2.3), (lc[0] - .2, lc[1] + sd * 1.05, 5.2), .06, ladle, 8)
    lip = lc + ax * 1.2 - up_ * .85; st = [lip + np.array([1.15 * t ** .62, 0, .10 * math.sin(t * 3) - (lip[2] - 2.92) * t ** 2.1]) for t in np.linspace(0, 1, 60)]
    for i, (p, q) in enumerate(zip(st, st[1:])): U.tube(p, q, .25 + .003 * i, steel, 24)
    # refinery pipes under the ladle
    for y in (-1.35, -.95, 1.2):
        for x0, x1, z in ((-5.9, -5.1, 5.35), (-5.1, -3.9, 4.15), (-3.9, -2.85, 4.45)):
            U.tube((x0, y, 2.6), (x0, y, z), .085, rust, 10); U.tube((x0, y, z), (x1, y, z), .085, rust, 10); U.tube((x1, y, z), (x1, y, 2.6), .085, rust, 10); [U.cyl(xx, y, .13, .13, zz, zz + .07, rust, 12) for xx in (x0, x1) for zz in (3.0, z - .45)]
    for z in (3.05, 3.65): U.tube((-5.9, -1.35, z), (-2.85, -1.35, z), .05, rust, 8)
    for x in (-4.9, -4.2): U.cyl(x, -1.35, .20, .20, 3.55, 3.75, rust, 16); U.tube((x, -1.35, 3.75), (x, -1.35, 4.02), .03, rust, 6)
    # long rays of rice ears rising behind the stream
    for i in range(30):
        a0 = np.array([-1.7 + G_.normal(0, .18), G_.uniform(-.8, .8), 2.85]); th = G_.uniform(.30, 2.05); az = G_.normal(0, .30); L_ = G_.uniform(3.4, 5.9) * (1 if i % 3 else 1.12); d = np.array([math.cos(th) * math.cos(az), math.sin(az) * .6, math.sin(th)]); dr = np.array([.9 * np.sign(d[0] + .15), 0, -1.]) * G_.uniform(.25, .9)
        pp = [a0 + d * L_ * t + dr * t ** 2.6 for t in np.linspace(0, 1, 9)]; [U.tube(p, q, .018, wheat, 5) for p, q in zip(pp, pp[1:])]
        for t in np.linspace(.74, 1, 9): c = a0 + d * L_ * t + dr * t ** 2.6; U.ball(c[0] + G_.normal(0, .015), c[1] + G_.normal(0, .015), c[2], .034, wheat, 6)
    soften(add(U), .008)
    # ---------------- wheat: solid yellow stalks below, ears bent to the east above, along both sides and round the west end
    W = MB('MonumentWheat'); path = [(.9, -2.85), (-11.2, -2.85)] ; arcw = [(-11.0 - 1.75 * math.sin(t), -2.85 * math.cos(t)) for t in np.linspace(0, math.pi, 18)]; line_ = [(1.0 - i * .20, -2.85) for i in range(61)] + arcw + [(-11.0 + i * .20, 2.85) for i in range(61)]
    for (x, y), (x2, y2) in zip(line_, line_[1:]):
        d = np.array([x2 - x, y2 - y]); l = np.linalg.norm(d)
        if l < .02: continue
        nn = np.array([d[1], -d[0]]) / l; nn = nn if nn @ np.array([x + 6., y]) > 0 else -nn; h = 1.35 + .10 * math.sin(x * 3.1 + y)
        W.face([(x, y, .36), (x2, y2, .36), (x2, y2, h), (x, y, h)] if (d[0] * nn[1] - d[1] * nn[0]) < 0 else [(x2, y2, .36), (x, y, .36), (x, y, h), (x2, y2, h)], yel); W.face([(x, y, h), (x2, y2, h), (x2 - nn[0] * .42, y2 - nn[1] * .42, h - .02), (x - nn[0] * .42, y - nn[1] * .42, h - .02)], yel)
        gap = min(abs(x + 9.6), abs(x + 3.1)) < .45      # plain yellow blocks between the sheaves
        if gap: continue
        for _ in range(4):
            u = G_.random(); b = np.array([x + d[0] * u, y + d[1] * u, 0]) + np.array([nn[0], nn[1], 0]) * G_.uniform(-.25, .10); hh = G_.uniform(1.45, 2.05); lean = G_.uniform(.35, .85); pp = [b + np.array([lean * t ** 2.2 - .12 * t, 0, .36 + hh * (t - .16 * t ** 4)]) + np.array([nn[0], nn[1], 0]) * .16 * t ** 2 for t in np.linspace(0, 1, 7)]
            for p, q in zip(pp, pp[1:]): W.tube(p, q, .020, yel, 4)
            t_ = pp[-1] - pp[-2]; t_ /= np.linalg.norm(t_)
            for k in range(7): c = pp[-1] + t_ * .055 * k + np.array([0, 0, -.006 * k * k]); W.ball(*c, .050 - abs(k - 3) * .006, wheat, 6)
    add(W)
    # ---------------- crawler tractor on the stern, two trucks beside the hull
    T_ = MB('MonumentTrucks'); MM = dict(green=green, tyre=black, cglass=MT['cglass'], chrome=MT['chrome']); K = 1.40
    f = lambda a: a if a > -.56 else (-.56 + (a + .56) * 2.6 if a > -.78 else (a - .352 if a > -1.74 else -2.092 + (a + 1.74) * 1.55))      # longer cargo bed, wheels stay round
    for sd in (-1, 1): truck(T_, lambda a, b, c, sd=sd: (3.95 + K * f(a), sd * 3.35 + K * b, .03 + K * c), MM)
    tx = -8.0; B = lambda a0, a1, b0, b1, z0, z1, m: T_.box(tx + a0, tx + a1, b0, b1, 2.32 + z0, 2.32 + z1, m, bottom=True)
    for sd in (-1, 1):
        b0, b1 = sorted((sd * .55, sd * .98)); n = 9; tr_ = [(-1.35 + .30 * math.cos(t), .30 + .30 * math.sin(t)) for t in np.linspace(math.pi / 2, 3 * math.pi / 2, n)] + [(.85 + .30 * math.cos(t), .30 + .30 * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, n)]; cen = (-.25, .30)
        for (a, z), (a2, z2) in zip(tr_, tr_[1:] + tr_[:1]): T_.face([(tx + a, b0, 2.32 + z), (tx + a, b1, 2.32 + z), (tx + a2, b1, 2.32 + z2), (tx + a2, b0, 2.32 + z2)], black)
        for bb in (b0, b1): T_.face([(tx + a, bb, 2.32 + z) for a, z in (tr_ if (bb == b1) else tr_[::-1])], black)
        for a in np.linspace(-1.35, .85, 6): [T_.tube((tx + a, sd * .97, 2.62), (tx + a, sd * 1.02, 2.62), .17, redc, 14)]
    B(-1.5, .9, -.5, .5, .32, .75, rust); B(-.15, 1.45, -.42, .42, .75, 1.38, redc); B(1.45, 1.50, -.38, .38, .78, 1.34, black); B(-1.45, -.15, -.62, .62, .75, 1.15, orange); B(-1.40, -.20, -.58, .58, 1.15, 1.85, MT['cglass']); B(-1.50, -.08, -.68, .68, 1.85, 1.95, orange)
    for a in (-1.42, -.24):
        for b in (-.60, .54): B(a, a + .08, b, b + .06, 1.15, 1.85, orange)
    for k in range(7): B(.0 + .18 * k, .09 + .18 * k, -.435, .435, .86, 1.26, maroon)
    T_.tube((tx + 1.0, 0, 3.65), (tx + 1.0, 0, 4.35), .045, black, 8); soften(add(T_), .010)
    # ---------------- red silk: along both bulwarks from the stem, on the trucks and the bail of the ladle
    R_ = MB('MonumentSilk')
    def garland(f, nrm, n, wid, seed):
        pr = None
        for i in range(n + 1):
            t = i / n; c, nn = f(t), nrm(t); tg = f(min(1, t + .01)) - f(max(0, t - .01)); tg /= np.linalg.norm(tg) + 1e-9; up = np.cross(nn, tg); up /= np.linalg.norm(up) + 1e-9; w = wid * (.62 + .38 * math.sin(t * 9 + seed))
            row = [c + up * w * s + nn * (.075 + .055 * math.sin(s * 8 + t * 11 + seed) + .05 * (1 - s * s)) for s in np.linspace(-1, 1, 17)]
            if pr is not None: [R_.face([pr[k], pr[k + 1], row[k + 1], row[k]], redc) for k in range(16)]
            pr = row
    def flower(c, nn, r):
        nn = nn / np.linalg.norm(nn); a = np.cross(nn, (0, 0, 1)); a /= np.linalg.norm(a) + 1e-9; b = np.cross(nn, a)
        for k in range(5):
            m = 8 + 4 * k
            for i in range(m):
                t = 2 * math.pi * (i + .5 * (k % 2)) / m + G_.normal(0, .05); q = math.sin((k + .6) / 5 * math.pi / 2); d = a * math.cos(t) + b * math.sin(t); p0 = c + d * r * q * .55 + nn * r * (1 - q) * .55; tip = c + d * r * q * 1.02 + nn * r * (1.05 - q * .75); s = np.cross(tip - p0, nn); s /= np.linalg.norm(s) + 1e-9; w = r * .26; mid = (p0 + tip) / 2 + nn * r * .10
                g = [[p0 - s * w * .4, p0, p0 + s * w * .4], [mid - s * w, mid + nn * r * .06, mid + s * w], [tip - s * w * .7 - nn * .02, tip, tip + s * w * .7 - nn * .02]]
                for x in range(2):
                    for y in range(2): R_.face([g[x][y], g[x][y + 1], g[x + 1][y + 1], g[x + 1][y]], redc)
    for sd in (-1, 1):
        sw = lambda t: (.012 + .47 * t, .82 - .22 * t + .055 * math.sin(t * math.pi * 5)); garland(lambda t: hull_pt(sd, *sw(t)), lambda t: hull_nrm(sd, *sw(t)), 90, .20, sd * 1.7); flower(hull_pt(sd, .03, .80) + hull_nrm(sd, .03, .80) * .05, hull_nrm(sd, .03, .80), .30)
        xf = 3.95 + K * 1.90; garland(lambda t: np.array([xf + .05, sd * 3.35 + (t - .5) * 2.1, 1.55 - .16 * math.sin(math.pi * t)]), lambda t: np.array([1., 0, .1]), 30, .12, 1.); flower(np.array([xf + .10, sd * 3.35, 1.42]), np.array([1., 0, .15]), .22)
        garland(lambda t: np.array([xf - 2.7 * t, sd * (3.35 + K * .86), 1.42 - .16 * abs(math.sin(math.pi * t * 2)) + .10 * t]), lambda t: np.array([0, float(sd), .1]), 40, .12, 2.)
    for y in (-1.45, -.5, .5, 1.45): garland(lambda t: np.array([lc[0] + .45 - 2.6 * t, lc[1] + y * (1 - .25 * t), 8.55 - .75 * t ** 1.5 + .10 * math.sin(t * 9 + y)]), lambda t: np.array([.12, .15 * np.sign(y), 1.]), 30, .38, y * 2)
    s_ = add(R_, smooth=True); s_.modifiers.new('weld', 'WELD').merge_threshold = .0008; s_.modifiers.new('th', 'SOLIDIFY').thickness = .012
    # ---------------- anchors, chain posts round the lawn, lectern, floodlights
    A_ = MB('MonumentAnchor')
    for sd in (-1, 1):
        ua, va = .20, .50; c, nn = hull_pt(sd, ua, va), hull_nrm(sd, ua, va); tg = hull_pt(sd, ua + .02, va) - c; tg /= np.linalg.norm(tg); vup = np.cross(nn, tg); vup *= np.sign(vup[2]); q = lambda a, b, e=.07: c + tg * a + vup * b + nn * e; A_.tube(q(0, -.42), q(0, .34), .040, black, 8); A_.tube(q(-.20, .26), q(.20, .26), .030, black, 8); ar = [q(.30 * math.sin(t), -.12 - .30 * math.cos(t)) for t in np.linspace(-1.25, 1.25, 12)]; [A_.tube(a, b, .040, black, 8) for a, b in zip(ar, ar[1:])]
        for a, s in ((ar[0], -1), (ar[-1], 1)): A_.tube(a, a - tg * s * .09 - vup * .10, .05, black, 6); A_.tube(a, a + vup * .12, .03, black, 6)
        rg_ = [q(.075 * math.cos(t), .42 + .075 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14)]; [A_.tube(a, b, .016, black, 6) for a, b in zip(rg_, rg_[1:])]
    x0, x1, y0, y1 = -15.2, 11.3, -4.6, 4.6; nx, ny = 23, 8; pts = [(x0 + (x1 - x0) * i / nx, y0) for i in range(nx)] + [(x1, y0 + (y1 - y0) * i / ny) for i in range(ny)] + [(x1 - (x1 - x0) * i / nx, y1) for i in range(nx)] + [(x0, y1 - (y1 - y0) * i / ny) for i in range(ny)]
    for i, (x, y) in enumerate(pts):
        A_.cyl(x, y, .14, .14, .035, .06, gold_, 18); A_.cyl(x, y, .14, .03, .06, .09, gold_, 18, cap=False); A_.tube((x, y, .05), (x, y, .92), .020, gold_, 10); A_.cyl(x, y, .036, .036, .84, .90, gold_, 12); A_.ball(x, y, .955, .042, gold_, 12); x2, y2 = pts[(i + 1) % len(pts)]; cable(A_, (x, y, .86), (x2, y2, .86), .24, rope, .017, 9)
    lx, ly = 9.9, -1.9; A_.box(lx - .24, lx - .02, ly - .32, ly + .32, .0, .88, white); L_ = lambda u, v, e: (lx + .16 - v * .80 + e * .55, ly + u, .86 + v * .55 + e * .8); quad = lambda u0, u1, v0, v1, e, m: A_.face([L_(u0, v0, e), L_(u1, v0, e), L_(u1, v1, e), L_(u0, v1, e)], m); quad(-.88, .88, 0, .70, .05, white); quad(.88, -.88, 0, .70, .0, white); quad(-.88, .88, .63, .70, .054, maroon); quad(-.42, .42, .53, .57, .054, maroon)
    for u0, u1, v0, v1, e0, e1 in ((-.88, .88, 0, 0, 0, .05), (-.88, .88, .7, .7, .05, 0)): A_.face([L_(u0, v0, e0), L_(u1, v0, e0), L_(u1, v1, e1), L_(u0, v1, e1)], white)
    for k in range(9): quad(-.74, .74 - (.5 if k in (3, 8) else 0), .06 + k * .048, .068 + k * .048, .054, skirt)
    for x, y in ((-13.6, -4.1), (-3., -4.2), (8.6, -4.2), (10.6, 3.6), (-3., 4.2)): A_.box(x - .16, x + .16, y - .09, y + .09, .12, .32, black, bottom=True); A_.tube((x, y, .03), (x, y, .14), .02, black, 6)
    add(A_)
    for sd in (-1, 1):
        for ch, siz, a, z in (('东风', .62, 7.55, 3.80), ('DONGFENG', .23, 7.55, 3.38)):
            cu = bpy.data.curves.new('Hull_' + ch, 'FONT'); cu.body = ch; cu.font = font if ch == '东风' else MT['latin']; cu.size = siz; cu.extrude = .02; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.materials.append(black); o = bpy.data.objects.new('Hull_' + ch, cu); coll.objects.link(o)
            v = (z - KEEL) / (ztop(a) - KEEL); a0 = 8.35 + (TIP - 8.35) * v ** .85; u = (a - a0) / (STERN - a0); c, nn = hull_pt(sd, u, v), hull_nrm(sd, u, v); up = Vector((0, 0, 1)) - Vector(nn) * nn[2]; up.normalize(); rt = up.cross(Vector(nn)); o.matrix_world = Matrix.Translation(Vector(c + nn * .05)) @ Matrix((rt, up, Vector(nn))).transposed().to_4x4(); objs.append(o)
    # ---------------- bronze crew: the front group on the fore deck, the seated and standing group on the stern deck (poses and faces generalised)
    br = bronze_; q90 = math.pi / 2
    F = [dict(hat='helmet', coat=1., el=((-.29, -.10, 1.18), (.36, -.03, 1.66)), ha=((-.05, -.24, 1.22), (.45, -.10, 1.94)), an=((-.15, .02, .10), (.17, -.10, .10)), kn=((-.13, -.05, .50), (.15, -.12, .52)), props=(('cap', (-.10, -.26, 1.02), (.02, -.25, 1.46), .028, .028),), lean=.03),
         dict(hat=None, an=((-.20, .16, .10), (.16, -.22, .10)), kn=((-.15, .03, .50), (.14, -.22, .54)), el=((-.33, .06, 1.16), (.34, .05, 1.15)), ha=((-.31, -.05, .92), (.31, -.04, .93)), lean=.10),
         dict(hat=None, coat=1., el=((-.28, -.02, 1.15), (.25, .02, 1.14)), ha=((-.10, -.22, 1.10), (.05, -.19, 1.05)), props=(('box', (-.02, -.23, 1.12), (.20, .05, .27), (.2, .1, .3)),)),
         dict(hat='cap', an=((-.13, .10, .10), (.13, -.16, .10)), kn=((-.12, .0, .50), (.12, -.20, .55)), el=((-.33, -.02, 1.17), (.30, .10, 1.16)), ha=((-.20, -.20, 1.30), (.16, .17, 1.00)), props=(('cap', (-.24, .10, 1.0), (-.18, .02, 1.75), .016, .010),)),
         dict(hat='bob', skirt=1., an=((-.11, .04, .10), (.12, -.10, .10)), kn=((-.10, -.02, .50), (.12, -.12, .52)), el=((-.28, -.02, 1.14), (.29, .02, 1.16)), ha=((-.10, -.21, 1.04), (.24, -.12, .94))),
         dict(hat='cap', coat=1., el=((-.29, .0, 1.15), (.29, -.04, 1.15)), ha=((-.25, -.14, .95), (.08, -.22, 1.16)))]
    KN = dict(hat='cap', hip=(0, .10, .52), kn=((-.13, -.26, .52), (.14, -.12, .12)), an=((-.13, -.22, .10), (.14, .30, .12)), el=((-.30, -.10, .80), (.29, -.12, .80)), ha=((-.18, -.34, .72), (.14, -.34, .70)), lean=.35)
    zd = lambda a: ztop(a) - .08
    for i, (k, a, b, r, sc) in enumerate(((0, 8.35, .05, .05, 1.90), (1, 7.75, -.72, -.12, 1.75), (2, 7.35, .72, .20, 1.72), (5, 6.55, -.40, -.25, 1.72), (4, 5.95, .75, .15, 1.62), (3, 4.90, .10, .0, 1.78), (1, 4.15, -.80, -.2, 1.55))): objs.append(figure('Crew%d' % i, coll, br, F[k], (a, b, zd(a) - .03), q90 + r, sc))
    for i, (k, a, b, r, sc) in enumerate(((5, 1.35, -.35, -.5, 1.88), (3, 2.45, .45, -.3, 1.82))): objs.append(figure('CrewStern%d' % i, coll, br, F[k], (a, b, max(2.90, zd(a)) - .02), q90 + r, sc))
    for i, (a, b, r, sc) in enumerate(((.35, -.75, -.9, 1.75), (2.60, -.85, -.5, 1.70), (5.45, -.85, -.1, 1.55))): objs.append(figure('CrewKneeling%d' % i, coll, br, KN, (a, b, max(2.90 if a < 2 else 0, zd(a)) - .02), q90 + r, sc))
    P = Matrix.Translation(loc) @ Matrix.Scale(SC, 4)
    for o in objs: o.matrix_world = P @ (Matrix.LocRotScale(o.location, o.rotation_euler, o.scale) if o.type == 'MESH' else o.matrix_world)
    return objs
