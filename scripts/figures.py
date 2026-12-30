# Clothed human figures for sculptures, posed by joint targets: overlapping volumes -> voxel remesh -> cloth folds (same recipe as monument.figure, which only knows standing trunks).
# One figure is written for a body of 1.72 m; `sc` enlarges it. Axes of a pose are free: `f` says where the chest faces, `up` where the trunk points, so a figure may sit, squat, lie or stand on its hands.
# Faces are generalised: no portrait.
import bpy, bmesh, math
import numpy as np
from mathutils import Matrix, Vector, noise
THIGH, SHIN, UPPER, FORE = .43, .42, .275, .25


def ik(a, b, hint, l1, l2):
    """middle joint and reachable end of a two-bone limb from a towards b, bent towards hint"""
    a, b, hint = Vector(a), Vector(b), Vector(hint); d = b - a; L = max(1e-4, d.length); u = d / L; L = min(max(L, abs(l1 - l2) + .02), l1 + l2 - .004); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0., l1 * l1 - x * x)); n = hint - a; n -= u * n.dot(u)
    if n.length < 1e-4: n = u.orthogonal()
    return a + u * x + n.normalized() * h, a + u * L


def figure(name, coll, mat, pose, M=None, sc=1., vox=.0095, fold=1., seed=1):
    """pose: pel, up, up1 (chest), f, f1, hf (face), nk (neck -> head); kn/an/el/ha pairs (side -1 = right hand of the figure, +1 = left), to = toe directions, hair, coat, skirt, sleeves, props"""
    p = dict(pel=(0, 0, .93), up=(0, 0, 1), up1=None, f=(0, -1, 0), f1=None, hf=None, nk=None, kn=((0, 0, 0),) * 2, an=((0, 0, 0),) * 2, el=((0, 0, 0),) * 2, ha=((0, 0, 0),) * 2, to=None, hair='short', tails=(), boots=False, slim=1., robe=None, props=(), hands=(None, None), armk=(1., 1.)); p.update(pose)
    bm = bmesh.new(); V = Vector; keep = []
    def frame(f, u): u = V(u).normalized(); f = V(f); f = (f - u * f.dot(u)).normalized(); return u.cross(f), f, u      # left side, front, up
    def ell(c, r, F=None):
        R = Matrix(F).transposed().to_4x4() if F else Matrix.Identity(4); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1, matrix=Matrix.Translation(c) @ R @ Matrix.Diagonal((*r, 1)))
    def cap(a, b, r0, r1):
        a, b = V(a), V(b); d = b - a
        if d.length > 1e-4: bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=r0, radius2=r1, depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
        ell(a, (r0,) * 3); ell(b, (r1,) * 3)
    def box(c, s, F): bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(c) @ Matrix(F).transposed().to_4x4() @ Matrix.Diagonal((*s, 1)))
    F0 = frame(p['f'], p['up']); F1 = frame(p['f1'] or p['f'], p['up1'] or p['up']); e0, f0, u0 = F0; e, f, u = F1; pel = V(p['pel']); w = p['slim']
    wa = pel + u0 * .17; ch = wa + u * .19; sh = wa + u * .295; nb = wa + u * .33
    ell(pel + u0 * .02, (.180 * w, .135, .13), F0); ell(wa, (.165 * w, .120, .16), F1); ell(ch, (.192 * w, .125, .185), F1); ell(nb, (.165 * w, .085, .07), F1)
    nk = V(p['nk'] or (u + f * .10)).normalized(); hc = nb + nk * .235; cap(nb, nb + nk * .13, .060, .054); H = frame(p['hf'] or f, nk); he, hf, hu = H; at = lambda a, b, c: hc + he * a + hf * b + hu * c
    ell(hc, (.074, .092, .108), H); ell(at(0, .012, -.058), (.060, .076, .058), H); ell(at(0, .093, -.016), (.0125, .019, .028), H); ell(at(0, .070, .024), (.052, .024, .014), H); ell(at(0, .080, -.060), (.019, .011, .007), H); ell(at(0, .066, -.094), (.028, .022, .020), H)
    for s in (-1, 1): ell(at(s * .077, -.008, -.01), (.012, .024, .034), H); ell(at(s * .034, .049, -.034), (.034, .032, .034), H)
    k = p['hair']
    if k == 'short': ell(at(0, -.022, .040), (.083, .092, .088), H); ell(at(.012, .040, .078), (.062, .046, .030), H)
    elif k == 'bald': ell(at(0, -.012, .028), (.079, .094, .092), H)
    elif k == 'brim': ell(at(0, -.005, .062), (.100, .115, .085), H); ell(at(0, 0, .050), (.165, .180, .012), H)
    elif k == 'helmet': ell(at(0, -.005, .060), (.108, .125, .088), H); ell(at(0, .005, .042), (.135, .160, .013), H)
    elif k in ('cap', 'capback'): q = 1 if k == 'cap' else -1; ell(at(0, -.008, .072), (.093, .110, .058), H); ell(at(0, q * .125, .060), (.066, .075, .010), H)
    elif k == 'scarf': ell(at(0, -.02, .02), (.100, .108, .122), H); ell(at(0, -.02, -.12), (.105, .085, .10), H); ell(at(0, -.10, -.16), (.075, .05, .14), H)
    elif k == 'long': ell(at(0, -.03, .025), (.095, .102, .112), H); [ell(at(s * .085, -.03 + .012 * j, -.05 - .075 * j), (.045, .060 - .004 * j, .075), H) for s in (-1, 1) for j in range(5)]
    elif k == 'bob': ell(at(0, -.02, .020), (.094, .100, .112), H); [ell(at(s * .078, -.02, -.045), (.026, .058, .075), H) for s in (-1, 1)]
    if p.get('knit'): ell(at(0, -.015, .070), (.106, .118, .078), H)
    for s in (-1, 1): cap(nb + e * s * .02 + f * .07 + u * .035, nb + e * s * .085 + f * .068 - u * .01, .018, .012)      # collar
    J = []; H_ = []
    for i, s in enumerate((-1, 1)):
        hip = pel + e0 * s * .095 - u0 * .01; kn, an = ik(hip, p['an'][i], p['kn'][i], THIGH, SHIN); cap(hip, kn, .098, .076); cap(kn, an, .075, .066 if p['boots'] else .070); t = V(p['to'][i]) if p['to'] else f0 - V((0, 0, f0.z)); t = t.normalized() if t.length > .01 else V((0, 0, 1)); sl = -(an - kn).normalized(); T = frame(t, sl if abs(sl.dot(t)) < .92 else hu); T = (T[0], t, t.cross(T[0]) * (-1 if t.cross(T[0]).dot(sl) < 0 else 1))
        ell(an + t * .075 - T[2] * .055, (.050, .135, .046), T); ell(an - T[2] * .035, (.054, .064, .060), T); H_.append(an + t * .07)
        if p['boots']: cap(kn.lerp(an, .28), kn.lerp(an, .36), .084, .084)
        S = sh + e * s * .185 * w; el, ha = ik(S, p['ha'][i], p['el'][i], UPPER * p['armk'][i], FORE * p['armk'][i]); ell(S, (.070,) * 3); cap(S, el, .067, .054); cap(el, ha, .052, .036); d = V(p['hands'][i]).normalized() if p['hands'][i] else (ha - el).normalized(); pr = d.orthogonal().normalized(); q = frame(pr, d)
        ell(ha + d * .055, (.040, .024, .058), q); [cap(ha + d * .09 + q[0] * (j - 1.5) * .018, ha + d * (.165 - abs(j - 1.6) * .012) + q[0] * (j - 1.5) * .022, .011, .008) for j in range(4)]; cap(ha + d * .02 + q[0] * .03, ha + d * .085 + q[0] * .062, .013, .009); cap(ha - (ha - el).normalized() * .035, ha - (ha - el).normalized() * .005, .050, .050); J += [kn, el]; H_.append(ha + d * .06)
    for a, b, r0, r1 in p['tails']: cap(pel + e0 * a[0] + f0 * a[1] + u0 * a[2], pel + e0 * b[0] + f0 * b[1] + u0 * b[2], r0, r1)      # skirts of coats, hanging shirts
    if p['robe']: z0, r0, r1 = p['robe']; c = pel + u0 * .05; bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=r0, radius2=r1, depth=c.z - z0, matrix=Matrix.Translation((c.x, c.y, (c.z + z0) / 2)) @ Matrix.Diagonal((1, .82, 1, 1)))
    for q in p['props']:
        if q[0] == 'cap': cap(*q[1:])
        elif q[0] == 'box': box(V(q[1]), q[2], frame(q[3], q[4]))
        elif q[0] == 'ell': ell(V(q[1]), q[2], frame(q[3], q[4]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); coll.objects.link(o)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; r.use_smooth_shade = True; s_ = o.modifiers.new('s', 'SMOOTH'); s_.factor = .5; s_.iterations = 4 if fold else 10
    bpy.context.view_layer.update(); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = bpy.data.meshes.new_from_object(ev); o.modifiers.clear(); o.data = m2; bpy.data.meshes.remove(me); m2.name = name
    if fold:
        n = len(m2.vertices); co = np.empty(n * 3, np.float32); no = np.empty(n * 3, np.float32); m2.vertices.foreach_get('co', co); m2.vertices.foreach_get('normal', no); co, no = co.reshape(-1, 3), no.reshape(-1, 3); sd = seed * 7.31
        bare = np.linalg.norm(co - np.array(hc), axis=1) < .165
        for h in H_: bare |= np.linalg.norm(co - np.array(h), axis=1) < .115
        for q in p['props']: bare |= np.linalg.norm(co - np.array(q[1]), axis=1) < .10 if q[0] != 'cap' else (np.linalg.norm(np.cross(co - np.array(q[1]), co - np.array(q[2])), axis=1) / max(1e-3, (V(q[2]) - V(q[1])).length) < max(q[3], q[4]) + .02)
        j = np.min([np.linalg.norm(co - np.array(q), axis=1) for q in (*J, pel, wa)], axis=0); D = np.stack([co @ np.array(v) for v in (e, f, u)], 1)
        F = np.array([0. if b else noise.noise((a * 11 + sd, c * 11, z * 3.2)) for (a, c, z), b in zip(D.tolist(), bare.tolist())]); G = np.array([noise.noise((a * 5 + sd, c * 5, z * 24 + a * 14)) if d < .2 and not b else 0. for (a, c, z), d, b in zip(D.tolist(), j.tolist(), bare.tolist())]); rg = lambda v: 1 - np.abs(v) * 2.2
        co = co + no * (fold * (.016 * (rg(F) - .62) + .012 * np.clip(1 - j / .2, 0, 1) * (rg(G) - .5) * (j < .2)) * ~bare)[:, None]; m2.vertices.foreach_set('co', co.astype(np.float32).ravel())
    m2.materials.clear(); m2.materials.append(mat); m2.polygons.foreach_set('material_index', [0] * len(m2.polygons)); m2.polygons.foreach_set('use_smooth', [True] * len(m2.polygons)); m2.update()
    o.matrix_world = (M or Matrix.Identity(4)) @ Matrix.Scale(sc, 4); return o
