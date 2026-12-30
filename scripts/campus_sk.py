# Bronze of Shen Kuo in Mengxi Yuan (p00_07; back view BV1eu4y1B77N 00:48 and p12_14).
# Seen on p00_07: long plain robe hanging in vertical folds, his left arm straight down inside a long sleeve that ends in a hanging point (hand not visible), right arm bent up to the beard
# with the wide sleeve falling almost to the shins, soft wrapped cap with a knot and a short tail at the back, lean face, thin long beard.
# 推测: the exact folds of the back and the right hand. Own code only, no shared random stream.
import bpy, bmesh, math, numpy as np
from mathutils import Euler
S = 2.32 / 1.75          # modelled as a 1.75 m man, cast 2.32 m high


def figure(name, coll, mat, loc, yaw, turn=math.radians(-8)):
    TAU = 2 * math.pi; VV, FF, nv = [], [], 0; ico = {}
    for sub in (2, 3): b_ = bmesh.new(); bmesh.ops.create_icosphere(b_, subdivisions=sub, radius=1); ico[sub] = (np.array([v.co[:] for v in b_.verts]), [[v.index for v in q.verts] for q in b_.faces]); b_.free()
    def add(P, F):
        nonlocal nv; VV.append(np.asarray(P, float)); FF.extend([[i + nv for i in q] for q in F]); nv += len(P)
    def ell(p, r, rot=None, sub=2): V, F = ico[sub]; V = V * np.array(r); add((V @ np.array(Euler(rot).to_matrix()).T if rot else V) + np.array(p), F)
    def loft(R):
        n = len(R[0]); add(np.array(R, float).reshape(-1, 3), [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(R) - 1) for k in range(n)] + [list(range(n))[::-1], [(len(R) - 1) * n + k for k in range(n)]])
    lerp = lambda z, tab: [np.interp(z, [q[0] for q in tab], [q[k] for q in tab]) for k in range(1, len(tab[0]))]
    def cord(pts, r, n=28):          # smooth ridge through points
        P = np.array(pts, float); s = np.linspace(0, len(P) - 1, n); Q = np.stack([np.interp(s, range(len(P)), P[:, a]) for a in range(3)], 1)
        for i, p in enumerate(Q): ell(tuple(p), (r, r, r * 1.5))
    # ---- robe: front = -Y, his left = +X
    tab = [(0., .150, .140, .012), (.06, .149, .139, .012), (.30, .153, .138, .010), (.55, .164, .140, .006), (.80, .174, .140, .0), (.98, .178, .138, -.002), (1.15, .184, .138, .0), (1.26, .190, .132, .004), (1.33, .178, .118, .008), (1.39, .140, .100, .012), (1.44, .098, .084, .014), (1.475, .074, .072, .012)]
    A = np.linspace(0, TAU, 168, endpoint=False); rings = []
    folds = [(-.45, .10, .030, 0., 1.20), (.10, .075, .026, 0., .92), (.62, .12, .034, 0., 1.05), (1.15, .09, .028, .0, .80), (1.75, .11, .030, .0, 1.0), (2.35, .12, .034, 0., 1.20), (2.95, .11, .036, 0., 1.28), (3.55, .11, .034, 0., 1.22), (4.15, .12, .032, 0., 1.10), (4.80, .10, .026, .0, .95), (5.35, .10, .028, 0., .85)]
    for z in np.linspace(0, 1.475, 110):
        rx, ry, cy = lerp(z, tab); r = np.zeros_like(A)
        for a0, w, d, z0, z1 in folds:          # hanging folds: rounded ridge with a sharp valley on one side, dying out upwards
            c = a0 + .10 * math.sin(2.2 * z + a0 * 3); u = (A - c + math.pi) % TAU - math.pi; e = np.clip((z1 - z) / .35, 0, 1) * (1 - .25 * z)
            r += .62 * d * e * (1.35 if 1.9 < a0 < 4.4 else .8) * (np.exp(-(u / w) ** 2) - .85 * np.exp(-((u - 1.7 * w) / (.55 * w)) ** 2))
        # outer front edge: runs from the crossed collar down his right side, one step in the cloth; the lit panel of p00_07
        c = .02 - .30 * np.clip(z - .55, 0, 1); u = (A - c + math.pi) % TAU - math.pi; r += .016 * np.clip(1 - z / 1.30, .35, 1) * (np.tanh(u / .035) * np.exp(-(u / .42) ** 2))
        # drag folds across the hips and under the left arm
        r += .0075 * np.exp(-((z - .92) / .28) ** 2) * np.sin(17 * z + 2.6 * np.sin(A - .7) + 1.1) + .006 * np.exp(-((z - 1.18) / .12) ** 2) * np.sin(38 * z - 3.5 * A)
        r += .0024 * np.sin(150 * z + 16 * np.sin(A - .5) + 3 * np.sin(9 * z)) * (.45 + .55 * np.sin(5 * A + 11 * z) * np.sin(23 * z - 3 * A)) * np.clip((1.40 - z) / .2, 0, 1)          # raking tool strokes
        r += .034 * np.exp(-(((A - .02 + math.pi) % TAU - math.pi - .26) / .30) ** 2) * np.clip((1.25 - z) / .5, 0, 1) * .55          # flat lit panel to the left of the front edge
        rings.append([((rx + d) * math.sin(a), cy - (ry + d) * math.cos(a), z) for a, d in zip(A, r)])
    loft(rings)
    front = lambda x, z: lerp(z, tab)[2] - lerp(z, tab)[1] * math.sqrt(max(0., 1 - (x / lerp(z, tab)[0]) ** 2))
    # crossed collar bands
    for sx, zb, xb in ((1, 1.02, -.120), (-1, 1.17, .020)):
        for off in (0., .017): cord([(sx * .070, .030, 1.486), (sx * .064, -.045, 1.452)] + [(sx * .060 + (xb - sx * .060) * u + sx * off, front(sx * .060 + (xb - sx * .060) * u, 1.41 + (zb - 1.41) * u) - .004, 1.41 + (zb - 1.41) * u) for u in np.linspace(0, 1, 7)], .0105, 46)
    # ---- arms: elliptic sleeves along a path. station = centre, half width across, half width fore-aft
    def sleeve(st, amp, ph, n=60, m=72):
        K = np.array(st, float); s = np.linspace(0, len(K) - 1, m); T = np.stack([np.interp(s, range(len(K)), K[:, a]) for a in range(5)], 1)
        for _ in range(3): T[1:-1] = (T[:-2] + 2 * T[1:-1] + T[2:]) / 4
        D = np.gradient(T[:, :3], axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; out = []; B = np.linspace(0, TAU, n, endpoint=False)
        for (x, y, z, a, b), d, v in zip(T, D, s / s[-1]):
            e1 = np.cross((0, 1, 0), d); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); q = amp * (np.sin(4 * B + 5 * v + ph) * .7 + np.sin(7 * B - 7 * v + 2 * ph) * .5) * (.35 + .65 * v) + amp * .6 * np.sin(26 * v + 2 * np.sin(B + ph)) * (1 - v) ** .5
            out.append([tuple(np.array((x, y, z)) + e1 * (a + t) * math.cos(k) + e2 * (b + t) * math.sin(k)) for k, t in zip(B, q)])
        loft(out)
    sleeve([(.080, .014, 1.372, .046, .060), (.150, .018, 1.318, .058, .076), (.186, .032, 1.18, .054, .080), (.204, .044, 1.00, .052, .088), (.208, .052, .84, .050, .096), (.204, .064, .72, .043, .088), (.198, .086, .625, .028, .056), (.194, .102, .575, .010, .020)], .0095, .4)
    # right arm up to the beard
    sleeve([(-.080, .012, 1.372, .046, .060), (-.152, .004, 1.315, .056, .074), (-.192, -.030, 1.215, .054, .072), (-.200, -.075, 1.130, .054, .066), (-.165, -.128, 1.145, .050, .058), (-.110, -.158, 1.205, .044, .048), (-.075, -.166, 1.240, .034, .036)], .008, 1.7)
    # its wide sleeve, a heavy flat cloth hanging from the forearm
    R = []
    for z in np.linspace(1.17, .335, 64):
        v = (1.17 - z) / .835; hw = np.interp(v, (0, .15, .5, .85, .96, 1), (.090, .112, .122, .112, .088, .050)); th = np.interp(v, (0, .3, .9, 1), (.040, .034, .030, .016)); cx, cy = -.188 - .016 * math.sin(3 * v) + .02 * v, -.085 + .030 * v; r = []
        for k in np.linspace(0, TAU, 72, endpoint=False):
            f = .011 * (.3 + v) * math.sin(5.5 * math.cos(k) * 1.6 + 2.2 * v) ; r.append((cx + th * math.sin(k) + f, cy - hw * math.cos(k), z + .030 * math.cos(k) * v))
        R.append(r)
    loft(R)
    # hand at the beard
    ell((-.054, -.160, 1.262), (.024, .018, .034), (0, .75, 0)); [ell((-.030 + .002 * k, -.163 - .003 * k, 1.288 - .0135 * k), (.026, .0080, .0080), (0, .25, .35)) for k in range(4)]
    # ---- neck and head (own turn), built round (0, .0, 1.60)
    n0 = nv; ell((0, .010, 1.480), (.054, .058, .085))
    HD = [(1.494, .016, -.070, -.030), (1.503, .032, -.082, -.012), (1.518, .043, -.088, .018), (1.540, .053, -.0885, .050), (1.565, .061, -.088, .072), (1.595, .067, -.086, .088), (1.625, .071, -.088, .096), (1.655, .073, -.0885, .100), (1.685, .071, -.082, .098), (1.712, .060, -.064, .086), (1.732, .038, -.038, .060), (1.740, .012, -.010, .030)]
    G = lambda x, z, x0, z0, a, b: np.exp(-((x - x0) / a) ** 2 - ((z - z0) / b) ** 2); R = []; K = np.linspace(0, TAU, 120, endpoint=False)
    for z in np.concatenate([np.linspace(1.494, 1.500, 3), np.linspace(1.503, 1.650, 74), np.linspace(1.656, 1.740, 14)]):
        rx, yf, yb = lerp(z, HD); x = rx * np.sign(np.sin(K)) * np.abs(np.sin(K)) ** .92; cy = .012; y = cy + np.where(np.cos(K) > 0, (yf - cy) * np.abs(np.cos(K)) ** .86, (yb - cy) * np.abs(np.cos(K)) ** .95); X = np.abs(x); d = np.zeros_like(x)
        nz = np.interp(z, (1.566, 1.572, 1.580, 1.600, 1.618, 1.632), (0, .0195, .0235, .0165, .0090, 0)); d += nz * np.exp(-(X / np.interp(z, (1.57, 1.585, 1.61), (.0125, .0100, .0080))) ** 2) + .0075 * G(X, z, .0125, 1.5745, .0060, .0065)       # nose, wings
        d += -.0190 * G(X, z, .031, 1.6085, .0175, .0105) + .0090 * G(X, z, .030, 1.6270, .0240, .0065) + .0100 * G(X, z, .030, 1.6090, .0110, .0058) - .0045 * G(X, z, .030, 1.6080, .0120, .0022) + .0038 * G(X, z, .030, 1.6145, .0145, .0022)       # sockets, brow, eyeball, lids
        d += +.0095 * G(X, z, .045, 1.5870, .0170, .0100) - .0115 * G(X, z, .040, 1.5520, .0140, .0160) + .0070 * G(X, z, .0, 1.5450, .0230, .0040) + .0062 * G(X, z, .0, 1.5335, .0190, .0042) - .0060 * G(X, z, .0, 1.5395, .0230, .0022) + .0050 * G(X, z, .0, 1.5060, .0160, .0090)       # cheekbone, hollow cheek, lips, chin
        d -= .0028 * G(X, z, .0265 + .25 * (1.575 - z), 1.5620, .0040, .0140); d += -.0016 * np.exp(-(X / .035) ** 2) * (np.exp(-((z - 1.650) / .0022) ** 2) + np.exp(-((z - 1.664) / .0022) ** 2)); y = np.where(np.cos(K) > 0, y - d, y); R.append(np.stack([x, y, np.full_like(x, z)], 1))
    loft(R)
    for sx in (-1, 1): ell((sx * .0715, .016, 1.600), (.0075, .017, .030), (.15, 0, 0), 3); cord([(sx * .005, -.0945, 1.5530), (sx * .018, -.0900, 1.5490), (sx * .029, -.0800, 1.5330), (sx * .033, -.0760, 1.5120)], .0030, 22)       # ears, moustache
    for u in np.linspace(0, 1, 30): ell((.003 * math.sin(7 * u), -.082 - .036 * u - .018 * u * u, 1.506 - .165 * u), (.0165 * (1 - .72 * u), .0110 * (1 - .50 * u), .012))      # long thin beard, held in the right hand
    # wrapped cap: band low on the forehead, crown swept back, knot and falling tail
    R = []; K = np.linspace(0, TAU, 72, endpoint=False)
    for v in np.linspace(0, 1, 26):
        z0 = 1.684 + .066 * math.sin(v * math.pi / 2); g = math.cos(v * math.pi / 2) ** .62; r = []
        for k in K: cr = .0045 * math.sin(6 * k + 9 * v) * (1 - v) + .0030 * math.sin(11 * k - 5 * v); r.append(((.0775 * g + cr) * math.sin(k), .012 + .024 * v - (.0920 * g + cr) * math.cos(k), z0 - .034 * (1 - math.cos(k)) * (1 - v) + .010 * v * (1 - math.cos(k)) * .5))
        R.append(r)
    loft(R); cord([(.0780 * math.sin(k), .012 - .0925 * math.cos(k), 1.6850 - .034 * (1 - math.cos(k))) for k in np.linspace(0, TAU, 26)], .0050, 110)
    ell((0, .088, 1.724), (.034, .032, .030)); ell((.010, .108, 1.706), (.026, .022, .024)); cord([(-.055, .050, 1.728), (-.02, .085, 1.728), (.024, .104, 1.712)], .009, 24)
    for sx, l in ((.018, .062), (-.020, .046)):
        for u in np.linspace(0, 1, 16): ell((sx + .008 * u * np.sign(sx), .108 + .012 * math.sin(2.6 * u), 1.700 - l * u), (.0140 + .006 * u, .0080, .011), (0, 0, .15 * np.sign(sx)))
    V = np.concatenate(VV); hv = V[n0:]; w = np.where(hv[:, 1] > -.05, np.clip((hv[:, 2] - 1.44) / .06, 0, 1), np.clip((hv[:, 2] - 1.30) / .15, 0, 1))[:, None]; ct, st = math.cos(turn), math.sin(turn); hv += w * (hv @ np.array([[ct, st, 0], [-st, ct, 0], [0, 0, 1]]) - hv)
    me = bpy.data.meshes.new(name + 'Raw'); me.from_pydata(V.tolist(), [], FF); me.update(); o = bpy.data.objects.new(name, me); coll.objects.link(o)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .0036; r = o.modifiers.new('s', 'SMOOTH'); r.iterations = 2; r.factor = .5
    # tool marks in the clay: short strokes across the folds (p00_07)
    for nm, sc, k in (('ShenStroke', .030, .0035), ('ShenLump', .11, .0060)):
        tx = bpy.data.textures.new(nm, 'CLOUDS'); tx.noise_scale = sc; d = o.modifiers.new(nm, 'DISPLACE'); d.texture = tx; d.strength = k; d.mid_level = .5
    dg = bpy.context.evaluated_depsgraph_get(); mf = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = mf; bpy.data.meshes.remove(me); mf.name = name
    mf.materials.clear(); mf.materials.append(mat); mf.polygons.foreach_set('use_smooth', [True] * len(mf.polygons)); o.location = loc; o.rotation_euler = (0, 0, yaw); o.scale = (S, S, S)
    return o


def patina(name='ShenBronze'):
    """slate-blue bronze: near-black in the hollows, blue on the folds, pale grey-green where rain runs"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord')
    def noise(sc, vec, det=5):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = vec; L.new(tc.outputs['Object'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; L.new(mp.outputs[0], n.inputs[0]); return n.outputs[0]
    def ramp(src, stops):
        r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for x, (p, c) in zip(e, stops): x.position = p; x.color = (*c, 1)
        L.new(src, r.inputs[0]); return r.outputs[0]
    def mix(f, a, c, mode='MIX'):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = mode; s = [i for i in x.inputs if i.enabled or i.type == 'RGBA']; A = [i for i in x.inputs if i.type == 'RGBA']; F = x.inputs[0]
        if isinstance(f, (int, float)): F.default_value = f
        else: L.new(f, F)
        L.new(a, A[0]); L.new(c, A[1]); return [o for o in x.outputs if o.type == 'RGBA'][0]
    base = ramp(noise(3.2, (1, 1, .55)), [(.32, (.050, .082, .122)), (.55, (.115, .172, .232)), (.75, (.205, .270, .315))]); run = ramp(noise(7., (1, 1, .16), 6), [(.50, (0, 0, 0)), (.68, (.75, .75, .75))]); pale = ramp(noise(2., (1, 1, 1)), [(0, (.30, .39, .41)), (1, (.46, .53, .54))]); c = mix(run, base, pale)
    ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .07; ao.samples = 8; c = mix(1., c, ramp(ao.outputs['AO'], [(.25, (.16, .17, .20)), (.85, (1, 1, 1))]), 'MULTIPLY'); L.new(c, b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = .35; b.inputs['Roughness'].default_value = .52; bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = .004; L.new(noise(48., (.7, .7, 1.3), 5), bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); return m
