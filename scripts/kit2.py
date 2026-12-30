# Close-up kit: see-through glazing with rooms behind it, window joinery, weathering, stone, doors, rails.
# Overrides facade / mat_tile from kit.py (same call signature, extra options).
import bpy, math
import numpy as np
from kit import *
from kit import _nt
RG = np.random.default_rng(77)

# ---------------------------------------------------------------- shader helpers
def _n(N, t, **k):
    n = N.new('ShaderNode' + t)
    for a, v in k.items(): setattr(n, a, v)
    return n
def _noise(N, L, vec, scale, detail=6, rough=.5):
    n = _n(N, 'TexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
    if vec is not None: L.new(vec, n.inputs['Vector'])
    return n.outputs['Fac']
def _map(N, L, v, a, b, c, d):
    m = _n(N, 'MapRange'); L.new(v, m.inputs['Value'])
    for k, x in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b, c, d)): m.inputs[k].default_value = x
    return m.outputs['Result']
def _math(N, L, op, a, b=None):
    m = _n(N, 'Math', operation=op)
    for i, v in enumerate((a, b)):
        if v is None: continue
        if hasattr(v, 'links') or hasattr(v, 'node'): L.new(v, m.inputs[i])
        else: m.inputs[i].default_value = v
    return m.outputs[0]
def _mul(N, L, col, fac):
    m = _n(N, 'Mix', data_type='RGBA', blend_type='MULTIPLY'); m.inputs['Factor'].default_value = 1; L.new(col, m.inputs['A']); L.new(fac, m.inputs['B']); return m.outputs['Result']
def _uv(N): u = _n(N, 'UVMap'); u.uv_map = 'UVMap'; return u.outputs['UV']
def _brick(N, L, uv, w, h, mortar, c1, c2, seam, offset=0., smooth=.1, bias=0.):
    b = _n(N, 'TexBrick'); b.offset = offset; b.squash = 1
    for k, v in (('Scale', 1), ('Mortar Size', mortar), ('Mortar Smooth', smooth), ('Bias', bias), ('Brick Width', w), ('Row Height', h)): b.inputs[k].default_value = v
    for k, v in (('Color1', c1), ('Color2', c2), ('Mortar', seam)): b.inputs[k].default_value = (*v, 1)
    L.new(uv, b.inputs['Vector']); return b

def mat_tile(name, c1, c2, seam, w, h, mortar=.012, rough=.4, offset=0., streak=.10, bump=.25, speck=.05, blotch=0., u0=0., v0=0., relief=0., grime=.16):
    """stone / tile cladding. UVs in metres. Joints, per-tile tone and gloss, fine grain, dirt creeping out of the joints, rain streaks or blotches"""
    m, nt, b = _nt(name)
    if nt is None: return m
    N, L = nt.nodes, nt.links; raw = _uv(N); mp = _n(N, 'Mapping'); mp.inputs['Location'].default_value = (-u0, -v0, 0); L.new(raw, mp.inputs['Vector']); uv = mp.outputs[0]
    br = _brick(N, L, uv, w, h, mortar, c1, c2, seam, offset); rnd = _brick(N, L, uv, w, h, mortar, (0, 0, 0), (1, 1, 1), (.5, .5, .5), offset); near = _brick(N, L, uv, w, h, min(w, h) * .11, (0, 0, 0), (0, 0, 0), (1, 1, 1), offset, 1.)
    col = br.outputs['Color']
    if speck: col = _mul(N, L, col, _map(N, L, _noise(N, L, uv, 150, 2, .6), .3, .7, 1 - speck, 1 + speck * .6))
    if grime: col = _mul(N, L, col, _map(N, L, _math(N, L, 'MULTIPLY', near.outputs['Fac'], _noise(N, L, uv, 2.3, 5)), 0, .6, 1, 1 - grime))
    if streak:
        s = _n(N, 'Mapping'); s.inputs['Scale'].default_value = (1.3, .07, 1); L.new(raw, s.inputs['Vector']); col = _mul(N, L, col, _map(N, L, _noise(N, L, s.outputs[0], 1, 7), .35, .7, 1, 1 - streak * 2))
    if blotch:
        col = _mul(N, L, col, _map(N, L, _noise(N, L, raw, .22, 9, .62), .35, .68, 1.04, 1 - blotch)); col = _mul(N, L, col, _map(N, L, _noise(N, L, raw, 1.9, 8, .7), .52, .74, 1, 1 - blotch * .8))
    L.new(col, b.inputs['Base Color']); L.new(_map(N, L, rnd.outputs['Color'], 0, 1, max(.02, rough - .07), rough + .08), b.inputs['Roughness'])
    hgt = _math(N, L, 'MULTIPLY', br.outputs['Fac'], -1.)
    if relief: hgt = _math(N, L, 'ADD', hgt, _math(N, L, 'MULTIPLY', _noise(N, L, uv, 9, 8, .65), relief))
    bp = _n(N, 'Bump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02; L.new(hgt, bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def mat_pane(name, tint, base=.05, gain=1.7, gloss=(1, 1, 1), wob=.005, dust=.035):
    """thin see-through glazing: mirror part by angle, tinted view of the room behind; every pane sits at a slightly different angle"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); out = _n(N, 'OutputMaterial')
    geo = _n(N, 'NewGeometry'); a = _n(N, 'Attribute'); a.attribute_name = 'rnd'; wn = _n(N, 'TexWhiteNoise', noise_dimensions='1D'); L.new(a.outputs['Fac'], wn.inputs['W'])
    nz = _n(N, 'TexNoise'); nz.inputs['Scale'].default_value = .85; nz.inputs['Detail'].default_value = 1; L.new(geo.outputs['Position'], nz.inputs['Vector'])
    def cen(c, k): s = _n(N, 'VectorMath', operation='SUBTRACT'); L.new(c, s.inputs[0]); s.inputs[1].default_value = (.5, .5, .5); q = _n(N, 'VectorMath', operation='SCALE'); L.new(s.outputs[0], q.inputs[0]); q.inputs['Scale'].default_value = k; return q.outputs[0]
    v = _n(N, 'VectorMath', operation='ADD'); L.new(cen(wn.outputs['Color'], wob * 1.6), v.inputs[0]); L.new(cen(nz.outputs['Color'], wob * 1.5), v.inputs[1])
    w = _n(N, 'VectorMath', operation='ADD'); L.new(geo.outputs['Normal'], w.inputs[0]); L.new(v.outputs[0], w.inputs[1]); nn = _n(N, 'VectorMath', operation='NORMALIZE'); L.new(w.outputs[0], nn.inputs[0]); nrm = nn.outputs[0]
    fr = _n(N, 'Fresnel'); fr.inputs['IOR'].default_value = 1.5; fac = _n(N, 'Math', operation='MULTIPLY_ADD', use_clamp=True); L.new(fr.outputs[0], fac.inputs[0]); fac.inputs[1].default_value = gain; fac.inputs[2].default_value = base
    t = _n(N, 'BsdfTransparent'); t.inputs[0].default_value = (*tint, 1); g = _n(N, 'BsdfAnisotropic'); g.inputs['Roughness'].default_value = .0; g.inputs['Color'].default_value = (*gloss, 1); L.new(nrm, g.inputs['Normal'])
    mx = _n(N, 'MixShader'); L.new(fac.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2]); src = mx.outputs[0]
    if dust:
        d = _n(N, 'BsdfDiffuse'); d.inputs[0].default_value = (.42, .39, .34, 1); m2 = _n(N, 'MixShader'); L.new(_map(N, L, _noise(N, L, geo.outputs['Position'], 1.7, 6, .65), .35, .75, dust * .25, dust * 2), m2.inputs[0]); L.new(src, m2.inputs[1]); L.new(d.outputs[0], m2.inputs[2]); src = m2.outputs[0]
    L.new(src, out.inputs['Surface']); return m

def mat_stain(name, color, strength, splash=False):
    """dirt decal hung 4 mm in front of the wall. UV: u metres (random start), v 0..1 bottom->top"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); out = _n(N, 'OutputMaterial')
    uv = _uv(N); sp = _n(N, 'SeparateXYZ'); L.new(uv, sp.inputs[0]); v = sp.outputs['Y']; s = _n(N, 'Mapping'); s.inputs['Scale'].default_value = (1.2, 1.2, 1) if splash else (9, .55, 1); L.new(uv, s.inputs['Vector'])
    if splash: a = _math(N, L, 'MULTIPLY', _math(N, L, 'POWER', _math(N, L, 'SUBTRACT', 1., v), 1.8), _map(N, L, _noise(N, L, s.outputs[0], 1.6, 8, .7), .3, .7, .15, 1.))
    else:
        s2 = _n(N, 'Mapping'); s2.inputs['Scale'].default_value = (1.1, .3, 1); L.new(uv, s2.inputs['Vector'])
        a = _math(N, L, 'MULTIPLY', _math(N, L, 'POWER', v, 1.5), _math(N, L, 'MULTIPLY', _map(N, L, _noise(N, L, s.outputs[0], 1, 4, .6), .46, .72, .04, 1.), _map(N, L, _noise(N, L, s2.outputs[0], 1, 3), .35, .65, .25, 1.)))
    d = _n(N, 'BsdfDiffuse'); d.inputs[0].default_value = (*color, 1); t = _n(N, 'BsdfTransparent'); mx = _n(N, 'MixShader'); L.new(_math(N, L, 'MULTIPLY', a, strength), mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(d.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface']); return m

def mat_emit(name, color, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = (*color, 1); b.inputs['Emission Strength'].default_value = strength; return m

def mat_cloth(name, color, trans=.45):
    m, nt, b = _nt(name)
    if nt is None: return m
    N, L = nt.nodes, nt.links; setp(b, color=color, rough=.9, spec=.15); t = _n(N, 'BsdfTranslucent'); t.inputs[0].default_value = (*color, 1); mx = _n(N, 'MixShader'); mx.inputs[0].default_value = trans; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); L.new(b.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface']); return m

def mat_bronze(name):
    """painted cast bronze: dark in the folds, rubbed bright on the ridges"""
    m, nt, b = _nt(name); N, L = nt.nodes, nt.links; g = _n(N, 'NewGeometry'); r = _n(N, 'ValToRGB'); e = r.color_ramp.elements; e[0].position = .44; e[0].color = (.075, .028, .010, 1); e[1].position = .56; e[1].color = (.52, .24, .070, 1); q = e.new(.50); q.color = (.29, .115, .030, 1)
    L.new(g.outputs['Pointiness'], r.inputs[0]); n = _noise(N, L, g.outputs['Position'], 3.5, 8, .6); L.new(_mul(N, L, r.outputs[0], _map(N, L, n, .3, .7, .72, 1.18)), b.inputs['Base Color']); L.new(_map(N, L, n, .3, .7, .30, .52), b.inputs['Roughness']); setp(b, metal=.45); return m

def mat_books(name):
    m, nt, b = _nt(name); N, L = nt.nodes, nt.links; uv = _uv(N); a = _brick(N, L, uv, .045, .36, .003, (0, 0, 0), (1, 1, 1), (.02, .02, .02), .3); r = _n(N, 'ValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements
    for i, (x, c) in enumerate(((0, (.35, .07, .05)), (.2, (.08, .14, .28)), (.38, (.55, .50, .40)), (.55, (.08, .22, .15)), (.7, (.45, .30, .10)), (.85, (.20, .20, .22)))): q = e[0] if i == 0 else (e[1] if i == 1 else e.new(x)); q.position = x; q.color = (*c, 1)
    L.new(a.outputs['Color'], r.inputs[0]); L.new(_mul(N, L, r.outputs[0], _map(N, L, a.outputs['Fac'], 0, 1, 1, .1)), b.inputs['Base Color']); setp(b, rough=.6); return m

def mat_asphalt(name, c=(.075, .075, .077)):
    m, nt, b = _nt(name); N, L = nt.nodes, nt.links; g = _n(N, 'NewGeometry'); p = g.outputs['Position']; setp(b, rough=.88)
    v = _n(N, 'TexVoronoi'); v.inputs['Scale'].default_value = 110; L.new(p, v.inputs['Vector']); rgb = _n(N, 'RGB'); rgb.outputs[0].default_value = (*c, 1); s = _n(N, 'SeparateColor'); L.new(v.outputs['Color'], s.inputs[0])
    col = _mul(N, L, rgb.outputs[0], _map(N, L, s.outputs[0], 0, 1, .6, 1.65)); col = _mul(N, L, col, _map(N, L, _noise(N, L, p, .35, 9, .62), .33, .7, .78, 1.28))
    w = _n(N, 'TexNoise'); w.inputs['Scale'].default_value = .9; w.inputs['Detail'].default_value = 6; L.new(p, w.inputs['Vector']); ad = _n(N, 'Mix', data_type='RGBA'); ad.inputs['Factor'].default_value = .35; L.new(p, ad.inputs['A']); L.new(w.outputs['Color'], ad.inputs['B'])
    k = _n(N, 'TexVoronoi', feature='DISTANCE_TO_EDGE'); k.inputs['Scale'].default_value = .33; L.new(ad.outputs['Result'], k.inputs['Vector']); cr = _map(N, L, k.outputs['Distance'], .0015, .006, 0, 1); gate = _map(N, L, _noise(N, L, p, .12, 3), .5, .56, 1, 0)
    col = _mul(N, L, col, _map(N, L, _math(N, L, 'MAXIMUM', cr, gate), 0, 1, .35, 1)); L.new(col, b.inputs['Base Color']); bp = _n(N, 'Bump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .01; L.new(v.outputs['Distance'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal']); return m

# ---------------------------------------------------------------- geometry helpers in wall coordinates (t, z, d)
def pbox(mb, P, t0, t1, z0, z1, d0, d1, mat, seg=0, skip=''):
    n = max(1, int(math.ceil((t1 - t0) / seg))) if seg else 1; tt = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
    for a, b in zip(tt, tt[1:]):
        if 'F' not in skip: mb.face([P(a, z0, d1), P(b, z0, d1), P(b, z1, d1), P(a, z1, d1)], mat, [(a, z0), (b, z0), (b, z1), (a, z1)])
        if 'T' not in skip: mb.face([P(a, z1, d1), P(b, z1, d1), P(b, z1, d0), P(a, z1, d0)], mat, [(a, d1), (b, d1), (b, d0), (a, d0)])
        if 'B' not in skip: mb.face([P(a, z0, d0), P(b, z0, d0), P(b, z0, d1), P(a, z0, d1)], mat, [(a, d0), (b, d0), (b, d1), (a, d1)])
    if 'L' not in skip: mb.face([P(t0, z0, d0), P(t0, z0, d1), P(t0, z1, d1), P(t0, z1, d0)], mat, [(d0, z0), (d1, z0), (d1, z1), (d0, z1)])
    if 'R' not in skip: mb.face([P(t1, z0, d1), P(t1, z0, d0), P(t1, z1, d0), P(t1, z1, d1)], mat, [(d1, z0), (d0, z0), (d0, z1), (d1, z1)])

def curtain(cu, P, ta, tb, z0, z1, d, mat, tied=False, fold=.085, amp=.032):
    """pleated drape; tied ones are pulled towards ta (their outer edge)"""
    n = max(6, int(abs(tb - ta) / fold) * 4); rows = [(z1, 1.)] + ([(z0 + (z1 - z0) * .62, .86), (z0 + (z1 - z0) * .40, .38), (z0 + (z1 - z0) * .28, .46)] if tied else [(z0 + (z1 - z0) * .5, .97)]) + [(z0, .62 if tied else 1.)]
    ph = RG.random() * 6; q = lambda i, r: P(ta + (tb - ta) * r[1] * i / n, r[0], d + amp * math.sin(i * math.pi / 2 + ph + .3 * math.sin(i * .37)))
    for r, s in zip(rows, rows[1:]):
        for i in range(n): cu.face([q(i, s), q(i + 1, s), q(i + 1, r), q(i, r)], mat, [(i, s[0]), (i + 1, s[0]), (i + 1, r[0]), (i, r[0])])

class Rooms:
    """collects everything behind the glass of one building"""
    def __init__(s, name, mats, clear, cur=.6, lit=.3, depth=5., sill=.9, head=.38, tied=.4, kind='class', open_=.05): s.b, s.c, s.M, s.clear = MB(name), MB(name + 'Curtains'), mats, clear; s.k = dict(cur=cur, lit=lit, depth=depth, sill=sill, head=head, tied=tied, kind=kind, open_=open_, rw=None)
    def lamps(s, P, t0, t1, z, d0, d1, lit, step=1.9):
        n = max(1, int((t1 - t0) / step));
        for i in range(n):
            t = t0 + (t1 - t0) * (i + .5) / n
            for d in np.arange(d0 - 1.0, d1 + .8, -2.2): pbox(s.b, P, t - .62, t + .62, z - .09, z - .02, d - .09, d + .09, s.M['on'] if lit and RG.random() < .7 else s.M['off'])
    def hall(s, P, t0, t1, z0, z1, d0, depth, wall=None, lit=None, floor='floor', seg=0, lamps=True, back=True):
        b, M = s.b, s.M; d1 = d0 - depth; w = wall or M['wall'][int(RG.integers(len(M['wall'])))]; n = max(1, int(math.ceil((t1 - t0) / seg))) if seg else 1; tt = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
        for a, c in zip(tt, tt[1:]):
            b.face([P(a, z0, d0), P(c, z0, d0), P(c, z0, d1), P(a, z0, d1)], M[floor], [(a, d0), (c, d0), (c, d1), (a, d1)]); b.face([P(a, z1, d1), P(c, z1, d1), P(c, z1, d0), P(a, z1, d0)], M['ceil'], [(a, d1), (c, d1), (c, d0), (a, d0)])
            if back: b.face([P(a, z0, d1), P(c, z0, d1), P(c, z1, d1), P(a, z1, d1)], w)
        b.face([P(t0, z0, d1), P(t0, z0, d0), P(t0, z1, d0), P(t0, z1, d1)], w); b.face([P(t1, z0, d0), P(t1, z0, d1), P(t1, z1, d1), P(t1, z1, d0)], w)
        if lamps: s.lamps(P, t0, t1, z1, d0, d1, RG.random() < s.k['lit'] if lit is None else lit)
        return d1
    def window(s, P, o, a, b, c, d, e):
        k = {**s.k, **o.get('room', {})}; M = s.M; rw = (k['rw'] or (b - a) + 1.1) / 2; tm = (a + b) / 2; t0, t1 = tm - rw, tm + rw; z0, z1 = c - k['sill'], d + k['head']; d0 = e - .01; d1 = s.hall(P, t0, t1, z0, z1, d0, k['depth'])
        u = RG.random()
        if k['kind'] == 'lib' and u < .75:      # book stacks across the room
            for x in np.arange(t0 + .5, t1 - .3, 1.35): pbox(s.b, P, x, x + .42, z0, z0 + 2.15, d1 + .3, d0 - 1.3, M['books'])
        elif u < .8:
            x = t0 + .3 + RG.random() * .5; pbox(s.b, P, x, x + .95, z0, z0 + 2.1, d1, d1 + .05, M['door']); x += 1.3; pbox(s.b, P, x, min(x + 1.6, t1 - .05), z0, z0 + 1.9, d1, d1 + .42, M['cab'])
            if u < .3: pbox(s.b, P, t0 + .02, t0 + .24, z1 - .62, z1 - .3, d0 - 2.6, d0 - 1.7, M['off'])      # split air-conditioner
        for x in (t0 + .4, t1 - 1.6): pbox(s.b, P, x, x + 1.3, z0 + .70, z0 + .75, d0 - 1.35, d0 - .7, M['desk'])
        for _ in range(int(RG.integers(0, 4)) if RG.random() < .35 else 0): x = RG.uniform(a + .1, b - .4); pbox(s.b, P, x, x + RG.uniform(.12, .3), c, c + RG.uniform(.08, .3), d0 - .26, d0 - .08, M['stuff'][int(RG.integers(len(M['stuff'])))])
        r = RG.random(); w = b - a; dc = d0 - .16
        if r < k['cur']:
            m = M['cur'][int(np.searchsorted((.62, .86), RG.random()))]; td = RG.random() < k['tied']; f = (RG.uniform(.24, .5), RG.uniform(.24, .5)) if w > 1.3 else (RG.uniform(.45, 1.), 0)
            if RG.random() < .16 and not td: f = (.5, .5) if w > 1.3 else (1., 0)
            if RG.random() < .3: f = f[::-1]
            if f[0] > .05: curtain(s.c, P, a - .06, a + w * f[0], c - .12, d + .06, dc, m, td)
            if f[1] > .05: curtain(s.c, P, b + .06, b - w * f[1], c - .12, d + .06, dc, m, td)
        elif r < k['cur'] + .16: zb = d - (d - c) * RG.uniform(.25, .85); s.b.face([P(a - .05, zb, dc), P(b + .05, zb, dc), P(b + .05, d + .05, dc), P(a - .05, d + .05, dc)], M['blind'])
    def build(s, coll, loc=(0, 0, 0)): return s.b.build(coll, loc), s.c.build(coll, loc, smooth=False)

def _lites(o, a, b, c, d):
    """-> panes (p,q,r,u,kind) and inner bars (vertical x,z0,z1 / horizontal z,x0,x1)"""
    st = o.get('style'); w, h = b - a, d - c
    if st == 'T3': zt, xm, x1, x2 = c + h * .70, (a + b) / 2, a + w * .25, b - w * .25; return [(a, xm, zt, d, 0), (xm, b, zt, d, 0), (a, x1, c, zt, 'L'), (x1, x2, c, zt, 0), (x2, b, c, zt, 'R')], [(xm, zt, d), (x1, c, zt), (x2, c, zt)], [(zt, a, b)]
    if st == 'N2': zt = c + h * .72; return [(a, b, zt, d, 0), (a, b, c, zt, 'L')], [], [(zt, a, b)]
    nx, nz = o.get('mull', (2, 1)); xs = o.get('xs') or [i / nx for i in range(nx + 1)]; zs = o.get('zs') or [i / nz for i in range(nz + 1)]; X, Z = [a + w * i for i in xs], [c + h * i for i in zs]
    return [(p, q, r, u, 0) for p, q in zip(X, X[1:]) for r, u in zip(Z, Z[1:])], [(x, c, d) for x in X[1:-1]], [(z, a, b) for z in Z[1:-1]]

def joinery(mb, P, o, a, b, c, d, g, frame, glass, seg=0, pop=0.):
    fw = o.get('fw', .06); fd = o.get('fd', .05); L_, V, H = _lites(o, a, b, c, d); xs = sorted({round(v, 4) for l in L_ for v in l[:2]})
    for p, q, r, u, k in L_:
        if k and RG.random() < pop:      # opened casement
            th = math.radians(RG.uniform(16, 38)); hx, sg, wd = (p, 1, q - p) if k == 'L' else (q, -1, q - p); T = lambda s, z, n: P(hx + sg * (math.cos(th) * s - math.sin(th) * n), z, g + fd + math.sin(th) * s + math.cos(th) * n)
            f = [T(0, r, 0), T(wd, r, 0), T(wd, u, 0), T(0, u, 0)]; mb.face(f if sg > 0 else f[::-1], glass)
            for s0, s1, z0, z1 in ((0, .055, r, u), (wd - .055, wd, r, u), (0, wd, r, r + .055), (0, wd, u - .055, u)):
                for n in (-.018, .018): mb.face([T(s0, z0, n), T(s1, z0, n), T(s1, z1, n), T(s0, z1, n)], frame)
                mb.face([T(s1, z0, -.018), T(s1, z0, .018), T(s1, z1, .018), T(s1, z1, -.018)], frame)
            continue
        mb.face([P(p, r, g), P(q, r, g), P(q, u, g), P(p, u, g)], o['alt'](p, r) or glass if 'alt' in o else glass)
        if k:      # sash ring standing proud of the fixed frame
            e = fw * .5;
            for x0, x1, z0, z1 in ((p + e, p + e + .05, r + e, u - e), (q - e - .05, q - e, r + e, u - e), (p + e, q - e, r + e, r + e + .05), (p + e, q - e, u - e - .05, u - e)): pbox(mb, P, x0, x1, z0, z1, g, g + fd + .016, frame)
    if o.get('lite'): return
    for x0, x1 in ((a, a + fw), (b - fw, b)): pbox(mb, P, x0, x1, c, d, g, g + fd, frame)
    for x0, x1 in zip(xs, xs[1:]):
        for z0, z1 in ((c, c + fw), (d - fw, d)): pbox(mb, P, x0, x1, z0, z1, g, g + fd, frame, skip='LR')
    for x, z0, z1 in V: pbox(mb, P, x - fw / 2, x + fw / 2, z0, z1, g, g + fd + .004, frame)
    for z, x0, x1 in H:
        q = [x for x in xs if x0 - 1e-3 <= x <= x1 + 1e-3]
        for u, v in zip(q, q[1:]): pbox(mb, P, u, v, z - fw / 2, z + fw / 2, g, g + fd + .008, frame, skip='LR')

def facade(mb, P, t0, t1, z0, z1, wall, ops, frame, seg=0, topf=None, uvf=None, rooms=None, dirt=None, cuts=()):
    """wall with real recessed openings. rooms: Rooms collector -> glazing becomes transparent; dirt: stain material under sills"""
    ts, zs = {round(t0, 3), round(t1, 3)}, {round(z0, 3), round(z1, 3)}; uvf = uvf or (lambda t, z: (t, z))
    for o in ops:
        for v in (o['t'] - o['w'] / 2, o['t'] + o['w'] / 2): ts.add(round(min(max(v, t0), t1), 3))
        for v in (o['z'] - o['h'] / 2, o['z'] + o['h'] / 2): zs.add(round(min(max(v, z0), z1), 3))
    zs |= {round(z, 3) for z in cuts if z0 < z < z1}
    if seg:
        for v in np.arange(t0, t1, seg): ts.add(round(float(v), 3))
    ts, zs = sorted(ts), sorted(zs); ts = [t for i, t in enumerate(ts) if i == 0 or t - ts[i - 1] > 1e-3]
    B = [(o['t'] - o['w'] / 2, o['t'] + o['w'] / 2, o['z'] - o['h'] / 2, o['z'] + o['h'] / 2) for o in ops]
    for a, b in zip(ts, ts[1:]):
        for c, d in zip(zs, zs[1:]):
            tm, zm = (a + b) / 2, (c + d) / 2
            if any(q[0] < tm < q[1] and q[2] < zm < q[3] for q in B): continue
            mb.face([P(a, c, 0), P(b, c, 0), P(b, d, 0), P(a, d, 0)], wall, [uvf(a, c), uvf(b, c), uvf(b, d), uvf(a, d)])
    for o, (a, b, c, d) in zip(ops, B):
        e = -o.get('deep', .22); rv = o.get('reveal', frame); n = max(1, int(round((b - a) / seg))) if seg else 1; tt = [a + (b - a) * i / n for i in range(n + 1)]; U = lambda t, z, q: (uvf(t, z)[0] + q, uvf(t, z)[1])
        mb.face([P(a, c, e), P(a, c, 0), P(a, d, 0), P(a, d, e)], rv, [U(a, c, e), U(a, c, 0), U(a, d, 0), U(a, d, e)]); mb.face([P(b, c, 0), P(b, c, e), P(b, d, e), P(b, d, 0)], rv, [U(b, c, 0), U(b, c, e), U(b, d, e), U(b, d, 0)])
        for p, q in zip(tt, tt[1:]):
            mb.face([P(p, d, 0), P(q, d, 0), P(q, d, e), P(p, d, e)], rv); mb.face([P(p, c, e), P(q, c, e), P(q, c + .0, 0), P(p, c, 0)], rv)
        if o.get('hole'): continue
        see = rooms is not None and o.get('room', 1) is not False; gl = rooms.clear.get(o['glass'].name, o['glass']) if see else o['glass']
        joinery(mb, P, o, a, b, c, d, e, o.get('frame', frame), gl, seg, rooms.k['open_'] if see else 0.)
        if see and o.get('room') != 'none': rooms.window(P, o, a, b, c, d, e)
        if o.get('sill'): f = .05; mb.face([P(a - .04, c + .03, e), P(b + .04, c + .03, e), P(b + .04, c + .005, f), P(a - .04, c + .005, f)], o['sill']); mb.face([P(a - .04, c - .035, f), P(b + .04, c - .035, f), P(b + .04, c + .005, f), P(a - .04, c + .005, f)], o['sill']); mb.face([P(a - .04, c - .035, 0), P(b + .04, c - .035, 0), P(b + .04, c - .035, f), P(a - .04, c - .035, f)], o['sill'])
        if dirt is not None and o.get('stain', True): stain(mb, P, a - .12, b + .12, c - .02, RG.uniform(.9, 2.1), dirt, seg)

def stain(mb, P, a, b, ztop, h, mat, seg=0, d=.004, up=False):
    n = max(1, int(math.ceil((b - a) / seg))) if seg else 1; u0 = RG.random() * 90; v = (0, 1)
    for i in range(n): p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; mb.face([P(p, ztop - h, d), P(q, ztop - h, d), P(q, ztop, d), P(p, ztop, d)], mat, [(u0 + p - a, 0), (u0 + q - a, 0), (u0 + q - a, 1), (u0 + p - a, 1)])

def doors(mb, P, t0, t1, z0, zd, d, n, frame, glass, steel, w_rail=.075):
    """n pairs of glazed swing doors between t0 and t1, z0..zd, with pulls, kick rails and floor springs"""
    W = (t1 - t0) / n
    for i in range(n):
        for s in (0, 1):
            a = t0 + W * (i + s / 2) + .012; b = a + W / 2 - .024; mb.face([P(a, z0 + .02, d), P(b, z0 + .02, d), P(b, zd - .01, d), P(a, zd - .01, d)], glass)
            for x0, x1, y0, y1 in ((a, a + w_rail, z0 + .015, zd - .01), (b - w_rail, b, z0 + .015, zd - .01), (a, b, z0 + .015, z0 + .20), (a, b, zd - .10, zd - .01)): pbox(mb, P, x0, x1, y0, y1, d - .022, d + .022, frame)
            h = b - .14 if s == 0 else a + .14
            for off in (.075, -.075):
                mb.tube(P(h, z0 + .72, d + off), P(h, z0 + 1.52, d + off), .016, steel, 8)
            for z in (.82, 1.42): mb.tube(P(h, z0 + z, d - .075), P(h, z0 + z, d + .075), .009, steel, 6)
        pbox(mb, P, t0 + W * i - .03, t0 + W * i + .03, z0, zd, d - .04, d + .04, frame)
    pbox(mb, P, t1 - .03, t1 + .03, z0, zd, d - .04, d + .04, frame); pbox(mb, P, t0, t1, zd - .01, zd + .07, d - .04, d + .04, frame)

def handrail(mb, pts, mat, h=.92, r=.024, mids=1, post=None):
    """stainless rail along ground points"""
    P = [np.asarray(p, float) for p in pts]
    for p, q in zip(P, P[1:]):
        mb.tube(p + (0, 0, h), q + (0, 0, h), r, mat, 10)
        for k in range(mids): mb.tube(p + (0, 0, h * (k + 1) / (mids + 1.0)), q + (0, 0, h * (k + 1) / (mids + 1.0)), r * .6, mat, 8)
        n = max(1, int(np.linalg.norm(q - p) / 1.35))
        for i in range(n + 1): b = p + (q - p) * i / n; mb.tube(b, b + (0, 0, h), r * .9, mat, 8); mb.cyl(b[0], b[1], .05, .05, b[2], b[2] + .012, mat, 10)
    for p in P: mb.ball(p[0], p[1], p[2] + h, r * 1.02, mat, 10)

def stairs(mb, X, w0, w1, n, rise, run, z_top, y_top, tread, riser, nose=.02, th=.035):
    """straight flight of n risers going down towards -y; X maps local coordinates"""
    for k in range(n):
        z, yb = z_top - rise * k, y_top - run * k; ya = yb + (run + .03 if k else .42); mb.box(w0, w1, yb - nose, ya, z - th, z + (.0 if k else .001), tread, X=X, bottom=True)
        mb.face([X(w0, yb, z - rise), X(w1, yb, z - rise), X(w1, yb, z - th), X(w0, yb, z - th)], riser)

def stair_tower(I, cx, cy, r, floors, M, fh, zb, zt):
    """dog-leg stair with landings, seen through the glazed cylinder"""
    r2 = r - .22; I.face([(cx - r2, cy + 1.95, zb), (cx + r2, cy + 1.95, zb), (cx + r2, cy + 1.95, zt), (cx - r2, cy + 1.95, zt)], M['cream']); a = [2 * math.pi * i / 40 for i in range(40)]
    I.face([(cx + r2 * math.cos(t), cy + r2 * math.sin(t), zt) for t in a[::-1]], M['ceil'])
    def landing(z, side):
        xl = 1.9; an = math.acos(xl / r2); ang = np.linspace(-an, an, 14); p = [(cx + side * r2 * math.cos(t), cy + min(1.94, r2 * math.sin(t))) for t in ang]; p = p if side > 0 else p[::-1]; I.prism(p, z - .30, z, M['slab'], M['floor'], bottom=True)
        q = [(x, y) for x, y in p if y < 1.2]
        for u, v in zip(q, q[1:]):
            uu, vv = [(cx + (w[0] - cx) * .96, cy + (w[1] - cy) * .96) for w in (u, v)]; I.tube((*uu, z + 1.0), (*vv, z + 1.0), .028, M['rail'], 6); I.tube((*uu, z), (*uu, z + 1.0), .012, M['rail'], 4)
    n = 14; dx = 3.8 / n; hr = fh / 2 / n
    for z in floors:
        landing(z, -1); landing(z - fh / 2, 1)
        for k in range(n):
            for row, (x, zz) in enumerate(((-1.9 + dx * k, z - hr * (k + 1)), (1.9 - dx * (k + 1), z - fh / 2 - hr * (k + 1)))):
                y0, y1 = (cy - 1.75, cy - .12) if row == 0 else (cy + .12, cy + 1.9); I.box(cx + x, cx + x + dx, y0, y1, zz - hr, zz, M['slab'], M['floor'])
                if k % 2 == 0: ye = y0 + .06 if row == 0 else y0 + .05; I.tube((cx + x + dx / 2, ye, zz), (cx + x + dx / 2, ye, zz + .95), .011, M['rail'], 4)
        for row, (xa, za, xb, zb_) in enumerate(((-1.9, z, 1.9, z - fh / 2), (1.9, z - fh / 2, -1.9, z - fh))):
            y0, y1 = (cy - 1.75, cy - .12) if row == 0 else (cy + .12, cy + 1.9); q = [(cx + xa, za - .02), (cx + xb, zb_ - .0), (cx + xb, zb_ - .30), (cx + xa, za - .34)]
            for y in (y0, y1): I.face([(x, y, zz) for x, zz in q], M['slab'])
            I.face([(q[3][0], y0, q[3][1]), (q[2][0], y0, q[2][1]), (q[2][0], y1, q[2][1]), (q[3][0], y1, q[3][1])], M['cream'])
            for y in ((-1.66, -.18) if row == 0 else (.17,)): I.tube((cx + xa, cy + y, za + .92), (cx + xb, cy + y, zb_ + .92), .03, M['rail'], 6)
        for sx in (-1.0, 1.2): I.box(cx + sx - .5, cx + sx + .5, cy + 1.90, cy + 1.93, z - fh / 2 + .02 if sx > 0 else z + .02, (z - fh / 2 if sx > 0 else z) + 2.15, M['door'])

def camera_dome(mb, P, t, z, white, black):
    """wall-mounted dome camera on an arm (visible on the library facade photo)"""
    pbox(mb, P, t - .06, t + .06, z - .1, z + .1, 0, .05, white); mb.tube(P(t, z, .04), P(t, z + .05, .42), .022, white, 8); x, y, zz = P(t, z + .05, .42); mb.cyl(x, y, .085, .085, zz - .16, zz + .02, white, 16); mb.ball(x, y, zz - .17, .075, black, 14)

def flood(mb, x, y, z, ang, body, pole):
    """slim white floodlight on the parapet"""
    c, s = math.cos(ang), math.sin(ang); X = lambda u, v, w: (x + u * c - v * s, y + u * s + v * c, z + w); mb.tube(X(0, 0, 0), X(0, -.18, .42), .018, pole, 6)
    for q in ((-.11, .11, -.30, -.12, .30, .92),): mb.box(q[0], q[1], q[2], q[3], q[4], q[5], body, X=X, bottom=True)

def cable(mb, a, b, sag, mat, r=.011, n=10):
    a, b = np.asarray(a, float), np.asarray(b, float); f = lambda t: a + (b - a) * t - np.array([0, 0, 4 * sag * t * (1 - t)])
    for i in range(n): mb.tube(f(i / n), f((i + 1) / n), r, mat, 5)

def bicycle(mb, X, frame, black, steel):
    """city bike; X maps (along, across, up)"""
    def wheel(cx, r=.33, n=26):
        p = [(cx + r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n) + r + .02) for i in range(n)]
        for i in range(n): u, v = p[i], p[(i + 1) % n]; mb.tube(X(u[0], 0, u[1]), X(v[0], 0, v[1]), .02, black, 5)
        for i in range(0, n, 2): mb.tube(X(cx, 0, r + .02), X(p[i][0], 0, p[i][1]), .002, steel, 3)
        mb.tube(X(cx, -.05, r + .02), X(cx, .05, r + .02), .025, steel, 8)
        for i in range(2, 11): u, v = [(cx + (q[0] - cx) * 1.1, .35 + (q[1] - .35) * 1.1) for q in (p[i], p[i + 1])]; mb.face([X(u[0], -.03, u[1]), X(u[0], .03, u[1]), X(v[0], .03, v[1]), X(v[0], -.03, v[1])], frame)
    wheel(-.52); wheel(.55); bb, st, hd = (-.08, .28), (-.22, .78), (.36, .86)
    for a, b, r in ((bb, st, .018), (bb, (.40, .74), .022), ((-.2, .72), hd, .018), (bb, (-.52, .35), .011), ((-.21, .74), (-.52, .35), .010), (hd, (.55, .35), .016), (st, (-.25, .92), .013), (hd, (.33, 1.02), .013)): mb.tube(X(a[0], 0, a[1]), X(b[0], 0, b[1]), r, frame, 8)
    mb.tube(X(.30, -.28, 1.04), X(.33, 0, 1.02), .012, steel, 6); mb.tube(X(.33, 0, 1.02), X(.30, .28, 1.04), .012, steel, 6)
    for q in (-.28, .28): mb.tube(X(.30, q, 1.04), X(.18, q, 1.03), .017, black, 6)
    mb.box(-.38, -.10, -.07, .07, .92, .97, black, X=lambda a, b, c: X(a, b, c)); mb.tube(X(-.08, -.09, .28), X(-.08, .09, .28), .05, black, 10)
    for a, b, c, d in ((.50, .76, .78, .80), (.50, .76, .98, 1.0)): pass
    for u in np.linspace(.42, .76, 5): mb.tube(X(u, -.13, .98), X(u, -.11, .74), .004, steel, 4); mb.tube(X(u, .13, .98), X(u, .11, .74), .004, steel, 4)
    for q in (-.13, .13):
        for z in (.98, .86, .74): mb.tube(X(.42, q, z), X(.76, q, z), .005, steel, 4)
    for u in (.42, .76):
        for z in (.98, .86, .74): mb.tube(X(u, -.13, z), X(u, .13, z), .005, steel, 4)
    mb.tube(X(-.08, .03, .28), X(-.18, .16, .02), .008, steel, 5)
