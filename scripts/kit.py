# Geometry / material / tree helpers for the CUP campus sample (Blender 5.x, headless)
import bpy, math, random
import numpy as np

# ---------------------------------------------------------------- materials
def _nt(name):
    m = bpy.data.materials.get(name)
    if m: return m, None, None
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    return m, nt, b

def setp(b, **k):
    for a, v in k.items():
        n = {'color': 'Base Color', 'rough': 'Roughness', 'metal': 'Metallic', 'spec': 'Specular IOR Level', 'coat': 'Coat Weight', 'trans': 'Transmission Weight', 'ior': 'IOR'}[a]
        b.inputs[n].default_value = (*v, 1) if a == 'color' else v

def mat_plain(name, color, rough=.6, metal=0., var=.12, scale=.6, bump=0., bscale=8., coat=0.):
    """solid colour broken up by two octaves of world-space noise (dirt / weathering)"""
    m, nt, b = _nt(name)
    if nt is None: return m
    N, L = nt.nodes, nt.links; setp(b, rough=rough, metal=metal, coat=coat)
    g = N.new('ShaderNodeNewGeometry'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 6
    L.new(g.outputs['Position'], n.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7
    r.color_ramp.elements[0].color = (*[c * (1 - var) for c in color], 1); r.color_ramp.elements[1].color = (*[min(1, c * (1 + var)) for c in color], 1)
    L.new(n.outputs['Fac'], r.inputs['Fac']); L.new(r.outputs['Color'], b.inputs['Base Color'])
    if bump:
        n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = bscale; n2.inputs['Detail'].default_value = 5; L.new(g.outputs['Position'], n2.inputs['Vector'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .05
        L.new(n2.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def mat_tile(name, c1, c2, seam, w, h, mortar=.012, rough=.4, offset=0., streak=.10, bump=.25):
    """panel/tile cladding: UVs are in metres, so w/h are real tile sizes; vertical rain streaks on top"""
    m, nt, b = _nt(name)
    if nt is None: return m
    N, L = nt.nodes, nt.links; setp(b, rough=rough)
    uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    br = N.new('ShaderNodeTexBrick'); br.offset = offset; br.squash = 1; br.inputs['Scale'].default_value = 1
    for k, v in (('Color1', c1), ('Color2', c2), ('Mortar', seam)): br.inputs[k].default_value = (*v, 1)
    br.inputs['Mortar Size'].default_value = mortar; br.inputs['Mortar Smooth'].default_value = .1; br.inputs['Bias'].default_value = 0
    br.inputs['Brick Width'].default_value = w; br.inputs['Row Height'].default_value = h
    L.new(uv.outputs['UV'], br.inputs['Vector'])
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.3, .07, 1); L.new(uv.outputs['UV'], mp.inputs['Vector'])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = 7; L.new(mp.outputs['Vector'], n.inputs['Vector'])
    r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .35; r.inputs['From Max'].default_value = .7
    r.inputs['To Min'].default_value = 1.; r.inputs['To Max'].default_value = 1. - streak * 2; L.new(n.outputs['Fac'], r.inputs['Value'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
    L.new(br.outputs['Color'], mx.inputs['A']); L.new(r.outputs['Result'], mx.inputs['B']); L.new(mx.outputs['Result'], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.invert = True; bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02
    L.new(br.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def mat_glass(name, dark, light, frac=.25, rough=.04, metal=0., spec=.9):
    """opaque reflective glazing; the per-face random attribute picks drawn curtains / lit rooms"""
    m, nt, b = _nt(name)
    if nt is None: return m
    N, L = nt.nodes, nt.links; setp(b, rough=rough, metal=metal, spec=spec, coat=.6)
    b.inputs['Coat Roughness'].default_value = .02
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'rnd'
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color = (*[c * .6 for c in dark], 1); e[1].color = (*light, 1)
    e[0].position = 0; e[1].position = 1; k = e.new(1 - frac); k.color = (*dark, 1); k2 = e.new(min(.99, 1 - frac + .02)); k2.color = (*[(d + l) / 2 for d, l in zip(dark, light)], 1)
    L.new(a.outputs['Fac'], r.inputs['Fac']); L.new(r.outputs['Color'], b.inputs['Base Color'])
    return m

def mat_leaf(name, c0, c1, trans=.38):
    m, nt, b = _nt(name)
    if nt is None: return m
    N, L = nt.nodes, nt.links; setp(b, rough=.55, spec=.3)
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'rnd'; oi = N.new('ShaderNodeObjectInfo')
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .65; L.new(a.outputs['Fac'], ad.inputs[0])
    ml = N.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = .35; L.new(oi.outputs['Random'], ml.inputs[0]); L.new(ml.outputs[0], ad.inputs[2])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*c0, 1); r.color_ramp.elements[1].color = (*c1, 1)
    L.new(ad.outputs[0], r.inputs['Fac']); L.new(r.outputs['Color'], b.inputs['Base Color'])
    t = N.new('ShaderNodeBsdfTranslucent'); L.new(r.outputs['Color'], t.inputs['Color'])
    mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = trans
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); L.new(b.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    return m

def mat_rock(name):
    m, nt, b = _nt(name); N, L = nt.nodes, nt.links; setp(b, rough=.85)
    g = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (.5, .9, .3); L.new(g.outputs['Position'], mp.inputs['Vector'])
    mp.inputs['Scale'].default_value = (.55, 1., 1.5)
    w = N.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = .75; w.inputs['Detail'].default_value = 7; w.inputs['Roughness'].default_value = .55; w.inputs['Distortion'].default_value = 2.6; L.new(mp.outputs[0], w.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; A, B, C_ = (.37, .345, .285, 1), (.265, .25, .205, 1), (.135, .132, .105, 1)
    e[0].position = .28; e[0].color = B; e[1].position = .74; e[1].color = A
    for x, c in ((.34, A), (.385, C_), (.41, A), (.45, B), (.475, A), (.50, C_), (.52, A), (.555, B), (.59, A), (.615, C_), (.64, A), (.69, B)): q = e.new(x); q.color = c
    L.new(w.outputs['Fac'], r.inputs['Fac'])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.4; n.inputs['Detail'].default_value = 10; n.inputs['Roughness'].default_value = .65; L.new(g.outputs['Position'], n.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7; mr.inputs['To Min'].default_value = .62; mr.inputs['To Max'].default_value = 1.12; L.new(n.outputs['Fac'], mr.inputs['Value'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; L.new(r.outputs['Color'], mx.inputs['A']); L.new(mr.outputs['Result'], mx.inputs['B']); L.new(mx.outputs['Result'], b.inputs['Base Color'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 2.2; L.new(n.outputs['Fac'], ad.inputs[0]); ad.inputs[2].default_value = 0
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .6; bp.inputs['Distance'].default_value = .06; L.new(ad.outputs[0], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal']); return m

def mat_pool(name, tile, tile2, strip, pitch=.5, sw=.045, rowh=None):
    """small mosaic tiles inside a coarse grid of tan strips"""
    m, nt, b = _nt(name); N, L = nt.nodes, nt.links; setp(b, rough=.35); uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    def br(w, c1, c2, mo, ms, h=None):
        t = N.new('ShaderNodeTexBrick'); t.offset = 0; t.inputs['Scale'].default_value = 1; t.inputs['Brick Width'].default_value = w; t.inputs['Row Height'].default_value = h or w; t.inputs['Mortar Size'].default_value = ms; t.inputs['Mortar Smooth'].default_value = .05; t.inputs['Bias'].default_value = 0
        for q, v in (('Color1', c1), ('Color2', c2), ('Mortar', mo)): t.inputs[q].default_value = (*v, 1)
        L.new(uv.outputs['UV'], t.inputs['Vector']); return t
    a = br(.1, tile, tile2, tuple(c * .45 for c in tile), .004); c = br(pitch, (0, 0, 0), (0, 0, 0), (1, 1, 1), sw, rowh)
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .8; n.inputs['Detail'].default_value = 8; L.new(uv.outputs['UV'], n.inputs['Vector'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(c.outputs['Fac'], mx.inputs['Factor']); L.new(a.outputs['Color'], mx.inputs['A']); mx.inputs['B'].default_value = (*strip, 1)
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7; mr.inputs['To Min'].default_value = .72; mr.inputs['To Max'].default_value = 1.05; L.new(n.outputs['Fac'], mr.inputs['Value'])
    m2 = N.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs['Factor'].default_value = 1; L.new(mx.outputs['Result'], m2.inputs['A']); L.new(mr.outputs['Result'], m2.inputs['B']); L.new(m2.outputs['Result'], b.inputs['Base Color']); return m

def mat_ground(name, green, brown, scale=.05):
    """grass thinning out into bare soil / fallen leaves"""
    m, nt, b = _nt(name); N, L = nt.nodes, nt.links; setp(b, rough=.95, spec=.2); g = N.new('ShaderNodeNewGeometry')
    a = N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = scale; a.inputs['Detail'].default_value = 9; a.inputs['Roughness'].default_value = .68; L.new(g.outputs['Position'], a.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .36; e[1].position = .64; e[0].color = (*green, 1); e[1].color = (*brown, 1); q = e.new(.5); q.color = (*[(x + y) * .42 for x, y in zip(green, brown)], 1); L.new(a.outputs['Fac'], r.inputs['Fac'])
    f = N.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value = 5; f.inputs['Detail'].default_value = 8; L.new(g.outputs['Position'], f.inputs['Vector']); mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7; mr.inputs['To Min'].default_value = .6; mr.inputs['To Max'].default_value = 1.3; L.new(f.outputs['Fac'], mr.inputs['Value'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; L.new(r.outputs['Color'], mx.inputs['A']); L.new(mr.outputs['Result'], mx.inputs['B']); L.new(mx.outputs['Result'], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .05; L.new(f.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal']); return m

def add_haze(color, length, strength, only=None):
    """aerial perspective: camera rays fade towards the horizon colour with distance"""
    for m in only or bpy.data.materials:
        if not m.node_tree or m.name.startswith(('Dots', 'Pane', 'Stain')): continue
        nt = m.node_tree; N, L = nt.nodes, nt.links; out = next((n for n in N if n.type == 'OUTPUT_MATERIAL'), None)
        if not out or not out.inputs['Surface'].links: continue
        src = out.inputs['Surface'].links[0].from_socket; cd = N.new('ShaderNodeCameraData'); lp = N.new('ShaderNodeLightPath')
        d = N.new('ShaderNodeMath'); d.operation = 'DIVIDE'; d.inputs[1].default_value = -length; L.new(cd.outputs['View Distance'], d.inputs[0])
        e = N.new('ShaderNodeMath'); e.operation = 'EXPONENT'; L.new(d.outputs[0], e.inputs[0]); o = N.new('ShaderNodeMath'); o.operation = 'SUBTRACT'; o.inputs[0].default_value = 1; L.new(e.outputs[0], o.inputs[1])
        q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; L.new(o.outputs[0], q.inputs[0]); L.new(lp.outputs['Is Camera Ray'], q.inputs[1])
        em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*color, 1); em.inputs['Strength'].default_value = strength
        mx = N.new('ShaderNodeMixShader'); L.new(q.outputs[0], mx.inputs[0]); L.new(src, mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])

def make_litter(name, seed, n, size, leaf, mat):
    g = np.random.default_rng(seed); c = np.c_[g.uniform(-size / 2, size / 2, (n, 2)), g.uniform(.006, .05, n)]; a = g.uniform(0, 6.283, n); t = g.normal(0, .35, (n, 2)); s = leaf / 2 * g.uniform(.7, 1.3, (n, 1))
    u = np.c_[np.cos(a), np.sin(a), t[:, 0]] * s; w = np.c_[-np.sin(a), np.cos(a), t[:, 1]] * s * .8
    p0 = c - u; fan = [p0] + [p0 + 1.9 * (math.cos(q) * u + 1.25 * math.sin(q) * w) * r_ for q, r_ in ((-.85, .92), (-.30, 1.), (0, .88), (.30, 1.), (.85, .92))]      # fan-shaped ginkgo leaf with a notch
    v = np.stack(fan, 1).reshape(-1, 3); v[:, 2] = np.maximum(v[:, 2], .004); me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], np.arange(n * 6).reshape(-1, 6).tolist()); me.materials.append(mat)
    at = me.attributes.new('rnd', 'FLOAT', 'FACE'); at.data.foreach_set('value', g.random(n).astype(np.float32)); me.update(); return me

# ---------------------------------------------------------------- mesh builder
class MB:
    def __init__(s, name): s.name, s.v, s.f, s.m, s.uv, s.mats = name, [], [], [], [], []
    def mi(s, mat):
        if mat not in s.mats: s.mats.append(mat)
        return s.mats.index(mat)
    def face(s, pts, mat, uv=None):
        i = len(s.v); s.v += [tuple(p) for p in pts]; s.f.append(tuple(range(i, i + len(pts)))); s.m.append(s.mi(mat))
        if uv is None:
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = pts[0], pts[1], pts[2]; bx -= ax; by -= ay; bz -= az; cx -= ax; cy -= ay; cz -= az; nx, ny, nz = by * cz - bz * cy, bz * cx - bx * cz, bx * cy - by * cx
            if abs(nz) > max(abs(nx), abs(ny)): uv = [(p[0], p[1]) for p in pts]
            else: l = math.hypot(nx, ny) + 1e-9; hx, hy = -ny / l, nx / l; uv = [(p[0] * hx + p[1] * hy, p[2]) for p in pts]
        s.uv += [tuple(q) for q in uv]
    def box(s, x0, x1, y0, y1, z0, z1, mat, top=None, X=None, bottom=False):
        T = X or (lambda x, y, z: (x, y, z)); a = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for i in range(4):
            p, q = a[i], a[(i + 1) % 4]; s.face([T(*p, z0), T(*q, z0), T(*q, z1), T(*p, z1)], mat)
        s.face([T(*p, z1) for p in a], top or mat)
        if bottom: s.face([T(*p, z0) for p in a[::-1]], mat)
    def prism(s, poly, z0, z1, mat, top=None, bottom=False):
        n = len(poly)
        for i in range(n):
            p, q = poly[i], poly[(i + 1) % n]; s.face([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], mat)
        s.face([(*p, z1) for p in poly], top or mat)
        if bottom: s.face([(*p, z0) for p in poly[::-1]], mat)
    def cyl(s, cx, cy, r0, r1, z0, z1, mat, n=24, top=None, cap=True):
        a = [2 * math.pi * i / n for i in range(n)]
        for i in range(n):
            j = (i + 1) % n; c = lambda r, k, z: (cx + r * math.cos(a[k]), cy + r * math.sin(a[k]), z)
            w = 2 * math.pi * r0 / n; s.face([c(r0, i, z0), c(r0, j, z0), c(r1, j, z1), c(r1, i, z1)], mat, [(i * w, z0), ((i + 1) * w, z0), ((i + 1) * w, z1), (i * w, z1)])
        if cap: s.face([(cx + r1 * math.cos(t), cy + r1 * math.sin(t), z1) for t in a], top or mat)
    def tube(s, p, q, r, mat, n=6):
        px, py, pz = (float(v) for v in p); qx, qy, qz = (float(v) for v in q); dx, dy, dz = qx - px, qy - py, qz - pz; l = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; dx, dy, dz = dx / l, dy / l, dz / l
        ux, uy, uz = (dy, -dx, 0.) if abs(dz) < .9 else (0., dz, -dy); l = math.sqrt(ux * ux + uy * uy + uz * uz); ux, uy, uz = ux / l, uy / l, uz / l; wx, wy, wz = dy * uz - dz * uy, dz * ux - dx * uz, dx * uy - dy * ux
        c = [(ux * a + wx * b, uy * a + wy * b, uz * a + wz * b) for a, b in ((math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r) for i in range(n))]
        for i in range(n): a, b = c[i], c[(i + 1) % n]; s.face([(px + a[0], py + a[1], pz + a[2]), (px + b[0], py + b[1], pz + b[2]), (qx + b[0], qy + b[1], qz + b[2]), (qx + a[0], qy + a[1], qz + a[2])], mat)
    def ball(s, cx, cy, cz, r, mat, n=18):
        for j in range(n // 2):
            a, b = math.pi * j / (n // 2) - math.pi / 2, math.pi * (j + 1) / (n // 2) - math.pi / 2; s.cyl(cx, cy, r * math.cos(a) + 1e-4, r * math.cos(b) + 1e-4, cz + r * math.sin(a), cz + r * math.sin(b), mat, n, cap=False)
    def build(s, coll, loc=(0, 0, 0), smooth=False):
        me = bpy.data.meshes.new(s.name); me.from_pydata(s.v, [], s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.m)
        uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.asarray(s.uv, np.float32).ravel())
        at = me.attributes.new('rnd', 'FLOAT', 'FACE'); at.data.foreach_set('value', np.random.default_rng(7).random(len(s.f)).astype(np.float32))
        if smooth: me.polygons.foreach_set('use_smooth', [True] * len(s.f))
        me.update(); o = bpy.data.objects.new(s.name, me); o.location = loc; coll.objects.link(o); return o

def line(A, B, z=0.):
    """map (t along wall, z, d outward) -> xyz ; outward is to the right of A->B"""
    A, B = np.array(A, float), np.array(B, float); L = np.linalg.norm(B - A); t = (B - A) / L; n = np.array([t[1], -t[0]])
    return (lambda s, zz, d: (*(A + t * s + n * d), z + zz)), L

def arc(cx, cy, R, z=0.):
    """t = arc length measured from due south, positive to the east; d outward"""
    return lambda s, zz, d: (cx + (R + d) * math.sin(s / R), cy - (R + d) * math.cos(s / R), z + zz)

def facade(mb, P, t0, t1, z0, z1, wall, ops, frame, seg=0, topf=None):
    """wall with real recessed openings. ops: dict(t,z,w,h,glass,[deep],[mull],[hole],[sill])"""
    ts, zs = {round(t0, 3), round(t1, 3)}, {round(z0, 3), round(z1, 3)}
    for o in ops:
        for v in (o['t'] - o['w'] / 2, o['t'] + o['w'] / 2): ts.add(round(min(max(v, t0), t1), 3))
        for v in (o['z'] - o['h'] / 2, o['z'] + o['h'] / 2): zs.add(round(min(max(v, z0), z1), 3))
    if seg:
        for v in np.arange(t0, t1, seg): ts.add(round(float(v), 3))
    ts, zs = sorted(ts), sorted(zs)
    ts = [t for i, t in enumerate(ts) if i == 0 or t - ts[i - 1] > 1e-3]
    B = [(o['t'] - o['w'] / 2, o['t'] + o['w'] / 2, o['z'] - o['h'] / 2, o['z'] + o['h'] / 2) for o in ops]
    for a, b in zip(ts, ts[1:]):
        for c, d in zip(zs, zs[1:]):
            tm, zm = (a + b) / 2, (c + d) / 2
            if any(q[0] < tm < q[1] and q[2] < zm < q[3] for q in B): continue
            mb.face([P(a, c, 0), P(b, c, 0), P(b, d, 0), P(a, d, 0)], wall, [(a, c), (b, c), (b, d), (a, d)])
    for o, (a, b, c, d) in zip(ops, B):
        e = -o.get('deep', .22); rv = o.get('reveal', frame)
        n = max(1, int(round((b - a) / seg))) if seg else 1; tt = [a + (b - a) * i / n for i in range(n + 1)]
        mb.face([P(a, c, e), P(a, c, 0), P(a, d, 0), P(a, d, e)], rv); mb.face([P(b, c, 0), P(b, c, e), P(b, d, e), P(b, d, 0)], rv)
        for p, q in zip(tt, tt[1:]):
            mb.face([P(p, d, 0), P(q, d, 0), P(q, d, e), P(p, d, e)], rv); mb.face([P(p, c, e), P(q, c, e), P(q, c, 0), P(p, c, 0)], rv)
        if o.get('hole'): continue
        nx, nz = o.get('mull', (2, 1)); fw = o.get('fw', .055); g = e + .0
        for i in range(nx):
            for j in range(nz):
                p, q = a + (b - a) * i / nx, a + (b - a) * (i + 1) / nx; r, u = c + (d - c) * j / nz, c + (d - c) * (j + 1) / nz
                mb.face([P(p, r, g), P(q, r, g), P(q, u, g), P(p, u, g)], o['glass'])
        if o.get('lite'): continue
        def bar(p, q, r, u):
            f = g + .05; mb.face([P(p, r, f), P(q, r, f), P(q, u, f), P(p, u, f)], frame)
            mb.face([P(q, r, f), P(q, r, g), P(q, u, g), P(q, u, f)], frame); mb.face([P(p, r, g), P(p, r, f), P(p, u, f), P(p, u, g)], frame); mb.face([P(p, u, f), P(q, u, f), P(q, u, g), P(p, u, g)], frame)
        for i in range(nx + 1):
            x = a + (b - a) * i / nx; bar(max(a, x - fw / 2) if 0 < i else a, min(b, x + fw / 2) if i < nx else b, c, d) if 0 < i < nx else bar(*((a, a + fw) if i == 0 else (b - fw, b)), c, d)
        for j in range(nz + 1):
            y = c + (d - c) * j / nz; r, u = (c, c + fw) if j == 0 else ((d - fw, d) if j == nz else (y - fw / 2, y + fw / 2))
            for p, q in zip(tt, tt[1:]): bar(p, q, r, u)
        if o.get('sill'):
            f = .08; mb.face([P(a - .05, c, 0), P(b + .05, c, 0), P(b + .05, c, f), P(a - .05, c, f)][::-1], o['sill']); mb.face([P(a - .05, c - .1, f), P(b + .05, c - .1, f), P(b + .05, c, f), P(a - .05, c, f)], o['sill'])

def band(mb, P, t0, t1, z0, z1, d0, d1, mat, seg=0):
    """solid protruding strip (cornice, pilaster, fin)"""
    n = max(1, int(math.ceil((t1 - t0) / seg))) if seg else 1; tt = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
    for a, b in zip(tt, tt[1:]):
        mb.face([P(a, z0, d1), P(b, z0, d1), P(b, z1, d1), P(a, z1, d1)], mat, [(a, z0), (b, z0), (b, z1), (a, z1)])
        mb.face([P(a, z1, d1), P(b, z1, d1), P(b, z1, d0), P(a, z1, d0)], mat); mb.face([P(a, z0, d0), P(b, z0, d0), P(b, z0, d1), P(a, z0, d1)], mat)
    mb.face([P(t0, z0, d0), P(t0, z0, d1), P(t0, z1, d1), P(t0, z1, d0)], mat); mb.face([P(t1, z0, d1), P(t1, z0, d0), P(t1, z1, d0), P(t1, z1, d1)], mat)

# ---------------------------------------------------------------- trees (procedural, mesh leaves)
def _tubes(segs, sides=5):
    if not segs: return [], []
    P, Q = np.array([s[0] for s in segs], float), np.array([s[1] for s in segs], float); r0, r1 = np.array([s[2] for s in segs], float), np.array([s[3] for s in segs], float)
    d = Q - P; l = np.linalg.norm(d, axis=1); ok = l >= 1e-4; P, Q, r0, r1, d = P[ok], Q[ok], r0[ok], r1[ok], d[ok] / l[ok, None]
    u = np.cross(d, np.where(np.abs(d[:, 2:3]) < .9, (0, 0, 1.), (1., 0, 0))); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(d, u); a = 2 * np.pi * np.arange(sides) / sides
    ring = u[:, None] * np.cos(a)[None, :, None] + w[:, None] * np.sin(a)[None, :, None]; V = np.concatenate([P[:, None] + ring * r0[:, None, None], Q[:, None] + ring * r1[:, None, None]], 1).reshape(-1, 3)
    k = np.arange(sides); j = (k + 1) % sides; F = (np.stack([k, j, sides + j, sides + k], 1)[None] + (np.arange(len(P)) * 2 * sides)[:, None, None]).reshape(-1, 4)
    return V.tolist(), F.tolist()

def _grow_leader(g, kind, h, rad, base):
    """one continuous trunk; side limbs carry flat sprays (ginkgo, cedar)"""
    segs, sh = [], []; ced = kind == 'cedar'; n = 14; tr = np.zeros((n + 1, 3)); tr[:, 2] = np.linspace(0, h * .97, n + 1); tr[1:, :2] = np.cumsum(g.normal(0, .010 * h / 3, (n, 2)), 0) * .6; r0 = h * (.0145 if not ced else .013)
    at = lambda z: np.array([np.interp(z, tr[:, 2], tr[:, k]) for k in range(3)]); rz = lambda z: r0 * max(0, 1 - z / h) ** .85 + .010
    for a, b in zip(tr, tr[1:]): segs.append((a, b, rz(a[2]), rz(b[2])))
    if ced:
        lim = []; z = base; i = 0
        while z < h * .97:
            u = (z - base) / (h - base)
            for k in range(int(g.integers(4, 7)) if u < .8 else 3): lim.append((u, z + g.normal(0, .04), i * 2.399 + g.normal(0, .25))); i += 1
            z += (.50 - .28 * u) * h / 10 * g.uniform(.85, 1.2)
    else:
        nb = int(30 + h * .8); lim = [(u, base + (h * .95 - base) * u, i * 2.399 + g.normal(0, .4)) for i in range(nb) for u in ((i + g.random()) / nb,)]
    for u, z, az in lim:
        p = at(z); L = rad * ((max(0, 1 - u) ** .72 * .97 + .05) if ced else (math.sin(math.pi * (u * .78 + .19)) ** .85 + .07)) * g.uniform(.62, 1.16); el = (.16 - .10 * u if ced else .42 + .50 * u) + g.normal(0, .07 if ced else .12)
        d = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)]); m = max(4, int(L / (.26 if ced else .34))); st = L / m; rr = rz(z) * (.42 if not ced else .34) + .006; q = p.copy()
        for k in range(m):
            s = (k + 1) / m; d = d + g.normal(0, .055, 3) * (1, 1, .5) + (0, 0, -.030 if ced else .050 * (1 - u * .5)); d /= np.linalg.norm(d); e = q + d * st; segs.append((q, e, rr * (1 - k / m) ** .8 + .004, rr * max(0, 1 - s) ** .8 + .004))
            if s > .45: sh.append((q, e))
            side = np.cross(d, (0, 0, 1.)); side /= np.linalg.norm(side) + 1e-9
            if s > .16:
                for sg in (-1, 1):
                    if g.random() < .12: continue
                    l2 = L * (.42 * (1 - s) + .15) * g.uniform(.55, 1.2) * (1. if ced else .9); c = d * (.70 if ced else .78) + sg * side * .72 + np.array([0, 0, -.03 if ced else .16]) + g.normal(0, .10, 3) * (1, 1, .35 if ced else 1.); c /= np.linalg.norm(c); m2 = max(2, int(l2 / .22)); a = e.copy()
                    for j in range(m2):
                        c = c + g.normal(0, .07, 3) * (1, 1, .4) + (0, 0, -.05 if ced else .035); c /= np.linalg.norm(c); b = a + c * l2 / m2; segs.append((a, b, .30 * rr * (1 - j / m2) + .003, .30 * rr * (1 - (j + 1) / m2) + .003)); sh.append((a, b)); s3 = np.cross(c, (0, 0, 1.)); s3 /= np.linalg.norm(s3) + 1e-9
                        for s4 in (-1, 1):
                            if g.random() < (.25 if ced else .45): continue
                            f = c * .75 + s4 * s3 * .75 + g.normal(0, .16, 3) * (1, 1, .3 if ced else 1.); f /= np.linalg.norm(f); b2 = b + f * l2 * g.uniform(.16, .34); segs.append((b, b2, .005, .003)); sh.append((b, b2))
                        a = b
            q = e
    return segs, sh

def _grow_fork(g, kind, h, rad, base):
    """trunk divides again and again (scholar tree, plane, maple); the skeleton is then fitted to h / rad"""
    segs, sh = [], []; mp = kind == 'maple'; top = base * g.uniform(.9, 1.1); r0 = h * (.0165 if not mp else .012); tp = np.array([g.normal(0, .06), g.normal(0, .06), top]); lv = 6 if not mp else 5
    if mp: tp = np.array([0, 0, .25])
    else: segs.append((np.zeros(3), tp * (.5, .5, .55), r0 * 1.15, r0)); segs.append((tp * (.5, .5, .55), tp, r0, r0 * .92))
    def grow(p, d, L, r, k):
        m = 3; q = p
        for i in range(m):
            d = d + g.normal(0, .10, 3) + (0, 0, .035); d /= np.linalg.norm(d); e = q + d * L / m; segs.append((q, e, r * (1 - .10 * i), r * (1 - .10 * (i + 1)))); q = e
            if k >= 2 and i < 2 and g.random() < .65: s = d + g.normal(0, .75, 3); s /= np.linalg.norm(s); f = q + s * L * g.uniform(.30, .60); segs.append((q, f, r * .28 + .003, .004)); sh.append((q, f)); [sh.append((q + (f - q) * .6, q + (f - q) * .6 + (s + g.normal(0, .7, 3)) * L * .28)) for _ in range(2)]
        if k >= lv: sh.append((q - d * L / m * 1.5, q)); [sh.append((q, q + (d + g.normal(0, .65, 3)) * L * g.uniform(.45, .8))) for _ in range(4)]; return
        nc = 3 if g.random() < (.55 if k < 3 else .30) else 2; a0 = g.uniform(0, 6.283); u = np.cross(d, (0, 0, 1.) if abs(d[2]) < .95 else (1., 0, 0)); u /= np.linalg.norm(u); w = np.cross(d, u)
        for i in range(nc): th = g.uniform(.30, .66) * (1.15 if k == 0 else 1.); a = a0 + 2 * math.pi * i / nc + g.normal(0, .3); grow(q, d * math.cos(th) + (u * math.cos(a) + w * math.sin(a)) * math.sin(th), L * g.uniform(.66, .88), r * (.62 if nc == 3 else .72), k + 1)
    nl = int(g.integers(3, 5)); a0 = g.uniform(0, 6.283); L0 = (h - base) * .27
    for i in range(nl): a = a0 + 2 * math.pi * i / nl + g.normal(0, .25); th = g.uniform(.32, .70) if not mp else g.uniform(.25, .60); grow(tp, np.array([math.cos(a) * math.sin(th), math.sin(a) * math.sin(th), math.cos(th)]), L0 * g.uniform(.85, 1.15), r0 * .62, 1)
    P = np.array([x[1] for x in sh]); zt, rt = np.percentile(P[:, 2], 99.6), np.percentile(np.hypot(P[:, 0], P[:, 1]), 97); zb = tp[2]
    def fit(p): p = np.asarray(p, float); f = min(1., max(0., p[2] / zb)) if zb > .01 else 1.; k = rad / rt if p[2] > zb else 1 + (rad / rt - 1) * 0; return np.array([(p[0] - tp[0] * f) * k + tp[0] * f, (p[1] - tp[1] * f) * k + tp[1] * f, p[2] if p[2] <= zb else zb + (p[2] - zb) * (h - zb) / (zt - zb)])
    return [(fit(a), fit(b), r, s) for a, b, r, s in segs], [(fit(a), fit(b)) for a, b in sh]

def make_tree(name, kind, seed, h, rad, base, nleaf, leaf, bark, leafmat, coll=None):
    """kinds: ginkgo, cedar (single leader, layered sprays); broad, maple (forking). Leaves hug the shoots, so sky shows between sprays."""
    g = np.random.default_rng(seed); kind = {'cone': 'cedar'}.get(kind, kind); segs, sh = (_grow_leader if kind in ('ginkgo', 'cedar') else _grow_fork)(g, kind, h, rad, base)
    A, B = np.array([t[0] for t in sh]), np.array([t[1] for t in sh]); w = np.linalg.norm(B - A, axis=1) + .02; w *= g.uniform(.25, 1.6, len(w)); w /= w.sum(); nleaf = max(nleaf, 1); idx = g.choice(len(sh), nleaf, p=w)
    sig = {'ginkgo': .050, 'broad': .105, 'cedar': .035, 'maple': .075}[kind]; t = g.random((nleaf, 1)); c = A[idx] * (1 - t) + B[idx] * t + g.normal(0, sig, (nleaf, 3)) * ((1, 1, .6) if kind == 'cedar' else (1, 1, 1))
    nrm = g.normal(0, 1, (nleaf, 3)); nrm[:, 2] = np.abs(nrm[:, 2]) + {'ginkgo': .35, 'broad': .6, 'cedar': 1.2, 'maple': .8}[kind]; nrm /= np.linalg.norm(nrm, axis=1)[:, None]; ax = np.cross(nrm, g.normal(0, 1, (nleaf, 3)))
    if kind == 'cedar': ax = (B[idx] - A[idx]) / (np.linalg.norm(B[idx] - A[idx], axis=1)[:, None] + 1e-9) + g.normal(0, .55, (nleaf, 3)); ax -= nrm * (ax * nrm).sum(1)[:, None]
    ax /= np.linalg.norm(ax, axis=1)[:, None] + 1e-9; by = np.cross(nrm, ax); s = leaf * g.uniform(.65, 1.3, (nleaf, 1)); asp = {'ginkgo': (1., 1.05), 'broad': (1.2, .85), 'cedar': (1.9, .36), 'maple': (1.05, 1.)}[kind]
    a_, b_ = ax * s * asp[0] / 2, by * s * asp[1] / 2; fold = nrm * s * .14; lv = np.stack([c - a_, c + b_ * 1. + a_ * .25 + fold, c + a_, c - b_ + a_ * .25 + fold], 1).reshape(-1, 3)
    V, F = [], []
    for grp, sd in ((([x for x in segs if x[2] > .03]), 9), ([x for x in segs if .009 < x[2] <= .03], 5), ([x for x in segs if x[2] <= .009], 3)): v, f = _tubes(grp, sd); k = len(V); V += v; F += [tuple(i + k for i in q) for q in f]
    nv = len(V); lf = np.arange(nleaf * 4).reshape(-1, 4) + nv; me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in V] + lv.tolist(), [], F + lf.tolist()); me.materials.append(bark); me.materials.append(leafmat); me.polygons.foreach_set('material_index', [0] * len(F) + [1] * nleaf); me.polygons.foreach_set('use_smooth', [True] * len(F) + [False] * nleaf)
    hue = g.random(len(sh)) * .45; me.attributes.new('rnd', 'FLOAT', 'FACE').data.foreach_set('value', np.concatenate([np.zeros(len(F)), hue[idx] + g.random(nleaf) * .55]).astype(np.float32)); me.update(); return me

def make_row(name, seed, n, gap, nleaf, leaf, bark, leafmat):
    """row of simple crowns for the far city"""
    g = np.random.default_rng(seed); segs, C = [], []
    for i in range(n): x, y, h, r = (i - (n - 1) / 2) * gap + g.normal(0, .8), g.normal(0, 1.), g.uniform(8.5, 13), g.uniform(3., 4.4); segs.append((np.array([x, y, 0.]), np.array([x, y, h * .5]), .18, .10)); p = g.normal(0, 1, (nleaf, 3)); p /= np.linalg.norm(p, axis=1)[:, None]; p *= g.uniform(.55, 1., (nleaf, 1)); C.append(p * (r, r, h * .36) + (x, y, h * .64))
    c = np.concatenate(C); m = len(c); a = g.normal(0, 1, (m, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, g.normal(0, 1, (m, 3))); b /= np.linalg.norm(b, axis=1)[:, None]; s = leaf / 2 * g.uniform(.7, 1.3, (m, 1)); lv = np.stack([c - a * s, c + b * s, c + a * s, c - b * s], 1).reshape(-1, 3); V, F = _tubes(segs)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V] + lv.tolist(), [], F + (np.arange(m * 4).reshape(-1, 4) + len(V)).tolist()); me.materials.append(bark); me.materials.append(leafmat); me.polygons.foreach_set('material_index', [0] * len(F) + [1] * m); me.attributes.new('rnd', 'FLOAT', 'FACE').data.foreach_set('value', np.concatenate([np.zeros(len(F)), g.random(m)]).astype(np.float32)); me.update(); return me

def make_bush(name, seed, nleaf, leaf, leafmat, box=False):
    g = np.random.default_rng(seed); p = g.normal(0, 1, (nleaf, 3)); p /= np.linalg.norm(p, axis=1)[:, None]
    if box: p = g.uniform(-.5, .5, (nleaf, 3)); k = g.integers(0, 3, nleaf); p[np.arange(nleaf), k] = np.sign(p[np.arange(nleaf), k]) * .5; nr = np.zeros((nleaf, 3)); nr[np.arange(nleaf), k] = np.sign(p[np.arange(nleaf), k])
    else: nr = p.copy(); p = p * .5 * g.uniform(.86, 1.04, (nleaf, 1))
    p[:, 2] += .5; nr = nr + g.normal(0, .6, (nleaf, 3)); nr /= np.linalg.norm(nr, axis=1)[:, None]
    a = np.cross(nr, g.normal(0, 1, (nleaf, 3))); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(nr, a); s = leaf / 2 * g.uniform(.7, 1.3, (nleaf, 1))
    v = np.stack([p - a * s, p + b * s * .7, p + a * s, p - b * s * .7], 1).reshape(-1, 3)
    core = [(-.42, -.42, .02), (.42, -.42, .02), (.42, .42, .02), (-.42, .42, .02), (-.42, -.42, .94), (.42, -.42, .94), (.42, .42, .94), (-.42, .42, .94)]
    if not box: core = [(x * .72, y * .72, .15 + z * .72) for x, y, z in core]
    cf = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]; me = bpy.data.meshes.new(name)
    me.from_pydata(core + v.tolist(), [], cf + (np.arange(nleaf * 4).reshape(-1, 4) + 8).tolist()); me.materials.append(leafmat)
    at = me.attributes.new('rnd', 'FLOAT', 'FACE'); at.data.foreach_set('value', np.concatenate([np.zeros(5), g.random(nleaf)]).astype(np.float32)); me.update(); return me

def make_grass(name, seed, n, size, hgt, mat):
    g = np.random.default_rng(seed); p = np.c_[g.uniform(-size / 2, size / 2, (n, 2)), np.zeros(n)]; a = g.uniform(0, 2 * math.pi, n); d = np.c_[np.cos(a), np.sin(a), np.zeros(n)]
    h = hgt * g.uniform(.5, 1.3, (n, 1)); lean = np.c_[g.normal(0, .35, (n, 2)), np.ones(n)] * h; w = .0045
    v = np.stack([p - d * w, p + d * w, p + lean], 1).reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], np.arange(n * 3).reshape(-1, 3).tolist()); me.materials.append(mat)
    at = me.attributes.new('rnd', 'FLOAT', 'FACE'); at.data.foreach_set('value', g.random(n).astype(np.float32)); me.update(); return me

def inst(me, coll, x, y, z=0., s=1., rz=None, sc=None):
    o = bpy.data.objects.new(me.name, me); o.location = (x, y, z); o.rotation_euler = (0, 0, random.uniform(0, 6.283) if rz is None else rz)
    o.scale = sc or (s, s, s * random.uniform(.93, 1.07)); coll.objects.link(o); return o
