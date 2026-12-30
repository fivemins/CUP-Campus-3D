# 第二教学楼（现名安全科技楼） Teaching building 2, now "Safety science": four-storey L at 45 degrees north-east of the library, low laboratory hall at its north-east end, Cradle Stone in front. TRUE metres, ground z = 0.
# Heights, bays, sign, down pipes, street lamp, stone: solved from p06_04 (24 window corners, rms 3.6 px of 3000; three starts give the same camera). Scale: south-east wall 33 m (Esri 2026-08-05), eye height 0.65 m from the man walking on the road.
# Plan: Esri image 2026-08-05, moved (+1.5, +2 + LEAN x height); the 45-degree view of map.cup.edu.cn shows the same L, the slit, the plain low hall and the road that passes the south corner. Two fat white ducts on the south-east wall: Esri images 2025-2026.
# 推测: 朝院子的立面、西南面的门、低厅的门和屋面高度、石头背面。
import bpy, math, numpy as np
from kit2 import *
from kit import line, inst
from campus_b import inside, inset
S0, _e, _n = np.array([68.7, 59.5]), np.array([1., 1.]) / math.sqrt(2), np.array([-1., 1.]) / math.sqrt(2)
uv = lambda u, v: tuple(S0 + _e * u + _n * v)      # u from the south corner along the south-east wall, v along the south-west wall
H, PAR, FL, TOP, WW, WH = 16.9, .9, 4.04, 2.45, 2.06, 1.6      # TOP: head of the ground-floor windows
MAIN = [uv(*p) for p in ((0, 0), (33, 0), (33, 17), (20.6, 17), (20.6, 10), (17.6, 10), (17.6, 38.7), (13.7, 38.7), (13.7, 45.7), (0, 45.7))]
LAB = [uv(*p) for p in ((33, 0), (56.5, 0), (56.5, 17), (33, 17))]; HL, HR = 10.9, 8.6      # front strip, hall
STRIP = [uv(*p) for p in ((33, 0), (47, 0), (47, 3.4), (33, 3.4))]
_a = np.array([57., 103.15]); _d = np.array([32.5, 34.]) / math.hypot(32.5, 34.); _m = np.array([-_d[1], _d[0]])      # south corner of the Innovation block
LOW = [tuple(_a - _d * 3.7), tuple(_a), tuple(_a + _m * 14.6), tuple(_a + _m * 14.6 - _d * 3.7)]      # narrow annex on its end wall
FOOT = [MAIN, LAB]
ROCK = (72.03, 45.06)
LANE, LW = [(43.5, 46.8), (56, 48.2), (69, 50.6), (78, 53.6), (86, 59.5)], 5.2


def lane():
    from campus_s import fillet, resample
    return resample(fillet(LANE, 9.), 1.)[0]


def build(c, E):
    M, coll = c.M, c.coll; fd, D, cop = M['fd'], M['duct'], M['cop']; r = np.random.default_rng(6204); zr = H - PAR
    W = mat_tile('T2_Stone', (.50, .50, .485), (.475, .475, .46), (.20, .20, .19), 1.23, .67, .012, .32, streak=.05, blotch=.06); m = MB('Teach2_Block')
    cur = [mat_plain('T2_CurtainBlue', (.20, .29, .33), .8, var=.12), mat_plain('T2_Blind', (.50, .49, .45), .75, var=.06)]
    def win(t, z):
        k, side = r.random(), r.random() < .5; o = dict(t=t, z=z, w=WW, h=WH, glass=M['gw'], frame=fd, deep=.16, fw=.07, mull=(2, 2), zs=[0, .70, 1], sill=cop); mt = cur[0] if k < .28 else cur[1] if k < .45 else None
        if mt: o['alt'] = lambda a, b, t=t: mt if b < z + .2 and ((a < t) == side) else None
        return o
    def coping(P, L, z0, z): pbox(m, P, 0, L, z0, z, -.28, -.002, W); pbox(m, P, 0, L, z, z + .09, -.32, .05, cop)
    cols = {0: [5.33 + 3.62 * k for k in range(8)], 9: [45.7 - 5.59 - 3.74 * k for k in range(11)]}; n = len(MAIN); DOOR = 45.7 - 5.59 - 3.74 * 3
    for i in range(n):
        P, L = line(MAIN[i], MAIN[(i + 1) % n]); j = max(0, int((L - 2.6) / 3.7) + (L > 4)); ts = cols.get(i, [L / 2 + 3.7 * (a - (j - 1) / 2) for a in range(j)]); ops = []
        for k in range(4):
            for t in ts:
                z = TOP - WH / 2 + FL * k
                if i == 1 and z - 1. < HL: continue      # against the low hall
                if i == 9 and k == 0 and abs(t - DOOR) < .1: ops.append(dict(t=t, z=1.3, w=2.4, h=2.4, glass=M['gd'], frame=fd, deep=.2, fw=.08, mull=(4, 1), zs=[0, .82, 1])); continue
                ops.append(win(t, z))
                if i == 9 and k == 3 and t > 45.7 - 16: c.acunit(m, P, t - .4, 12.05)
                elif i in (0, 9) and k and r.random() < .2 and not (i == 0 and k == 3): c.acunit(m, P, t - .4, z - WH / 2 - .85)
        facade(m, P, 0, L, 0, H, W, ops, fd); pbox(m, P, 0, L, 0, .4, 0, .05, M['plinth']); coping(P, L, zr, H)
    m.prism(inset(MAIN, .2), zr - .25, zr, cop, M['rg'], bottom=False)
    # ---- south-east wall: air conditioners and pipes of the photograph, the two fat ducts of the recent images
    P, L = line(MAIN[0], MAIN[1])
    for t, z in ((31.4, 12.1), (31.6, 7.85)): c.acunit(m, P, t, z)
    for t in (18.2, 25.5): m.tube(P(t, 0, .09), P(t, 16.2, .09), .055, D, 10); [pbox(m, P, t - .09, t + .09, z, z + .04, 0, .16, D) for z in np.arange(1.4, 16, 2.9)]
    for t in (21.62, 28.86):
        q = [P(t, .9, .42), P(t, H + .7, .42), P(t, H + 1.1, .05), P(t, H + 1.1, -2.6)]; [m.tube(a, b, .27, D, 14) for a, b in zip(q, q[1:])]; [m.ball(*p, .27, D, 12) for p in q[1:3]]
        pbox(m, P, t - .45, t + .45, .06, .95, .02, .86, D); [pbox(m, P, t - .32, t + .32, z, z + .07, 0, .72, fd) for z in (3.2, 7.2, 11.2, 15.2)]; pbox(m, P, t - .7, t + .7, zr + .15, H + 1.5, -4.2, -2.6, D); m.tube(P(t, H + 1.1, -4.2), P(t, H + 1.1, -5.6), .3, D, 14)
    # ---- door on the south-west side: flat canopy, two steps
    P, L = line(MAIN[9], MAIN[0]); pbox(m, P, DOOR - 2.2, DOOR + 2.2, 2.85, 3.05, 0, 1.7, W); pbox(m, P, DOOR - 2., DOOR + 2., 0, .10, 0, 1.9, E.granite); pbox(m, P, DOOR - 2.3, DOOR + 2.3, 0, .05, 1.9, 2.25, E.granite)
    # ---- low hall: plain walls, higher strip along the front, wide door in the north-east end
    P, L = line(LAB[0], LAB[1]); facade(m, P, 0, 14., 0, HL, W, [], fd); facade(m, P, 14., L, 0, HR, W, [], fd); pbox(m, P, 0, L, 0, .4, 0, .05, M['plinth'])
    coping(lambda t, z, d: P(t + 14., z, d), L - 14., HR - .5, HR); coping(P, 14., HL - .4, HL)
    for i in (1, 2):
        P, L = line(LAB[i], LAB[i + 1]); facade(m, P, 0, L, 0, HR, W, [dict(t=L / 2, z=2.05, w=3.6, h=4., glass=M['gd'], frame=fd, deep=.2, fw=.09, mull=(4, 1), zs=[0, .75, 1])] if i == 1 else [dict(t=L * f, z=6., w=2.6, h=1.2, glass=M['gw'], frame=fd, deep=.16, fw=.06, mull=(3, 1)) for f in (.15, .38, .62, .85)], fd); pbox(m, P, 0, L, 0, .4, 0, .05, M['plinth']); coping(P, L, HR - .5, HR)
    m.prism(inset(LAB, .2), HR - .75, HR - .5, cop, M['rg'], bottom=False)
    for i in (1, 2): P, L = line(STRIP[i], STRIP[i + 1]); facade(m, P, 0, L, HR - .5, HL, W, [], fd); coping(P, L, HL - .4, HL)
    m.prism(inset(STRIP, .2), HL - .5, HL - .4, cop, M['rg'], bottom=False)
    # ---- roof plant (satellite image: small units, lightning rods)
    for u, v in ((4.2, 41.), (9.2, 33.), (12.6, 24.), (6., 14.), (13., 6.5), (27.5, 12.5)): x, y = uv(u, v); m.prism([uv(u + a, v + b) for a, b in ((-.5, -.4), (.5, -.4), (.5, .4), (-.5, .4))], zr + .12, zr + 1.05, M['ac'], bottom=True)
    q = inset(MAIN, .14)
    for a, b in zip(q, q[1:] + q[:1]):
        L = math.dist(a, b); k = max(1, round(L / 4.5))
        for i in range(k): s = i / k; x, y = a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s; m.tube((x, y, H), (x, y, H + .5), .012, M['fr'], 4)
    m.build(coll)
    # ---- narrow annex on the end wall of the Innovation block (Esri: 3.7 m wide, the first version was 9.9 m and stood in this building)
    m = MB('InnovationLow_Annex')
    for i in (0, 2, 3): P, L = line(LOW[i], LOW[(i + 1) % 4]); c.curt('white', glass='gt')(m, P, L, 0, 11.4); pbox(m, P, 0, L, 11.4, 11.5, -.3, .05, cop)
    m.face([(*p, 11.05) for p in LOW], M['rg']); m.build(coll)
    # ---- sign
    P, L = line(MAIN[0], MAIN[1]); red = mat_plain('T2_SignRed', (.62, .012, .014), .35, var=.04, coat=.4); hei = bpy.data.fonts.load(r'C:\Windows\Fonts\simhei.ttf', check_existing=True); a, b = np.array(P(0, 0, 0)), np.array(P(1, 0, 0)); an = math.atan2(*(b - a)[:2][::-1])
    for i, ch in enumerate('第二教学楼'): o = E.text(ch, 1.62, red, coll, .07); o.data.font = hei; o.data.offset = .022; o.location = P(1.66, 15.36 - 1.765 * i, .12); o.rotation_euler = (math.pi / 2, 0, an)


# ---------------------------------------------------------------- the stone
def _noise(p, seed, oct=4):
    g = np.random.default_rng(seed).uniform(-1, 1, (32, 32, 32)); out = np.zeros(p.shape[:-1]); amp = 1.
    for k in range(oct):
        q = p * 2. ** k + 7.3 * k + 11.; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); s = 0.
        for a in (0, 1):
            for b in (0, 1):
                for d in (0, 1): s = s + g[(i[..., 0] + a) % 32, (i[..., 1] + b) % 32, (i[..., 2] + d) % 32] * np.where(a, f[..., 0], 1 - f[..., 0]) * np.where(b, f[..., 1], 1 - f[..., 1]) * np.where(d, f[..., 2], 1 - f[..., 2])
        out += amp * s; amp *= .5
    return out


def _stone_mat():
    """smooth tan stone and dark porous stone, mixed by the vertex attribute 'rough'"""
    m = bpy.data.materials.new('CradleStone'); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .9; at = N.new('ShaderNodeAttribute'); at.attribute_name = 'rough'; tc = N.new('ShaderNodeTexCoord')
    def noise(sc, det=6): n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; L.new(tc.outputs['Object'], n.inputs['Vector']); return n.outputs[0]
    def ramp(src, stops):
        r = N.new('ShaderNodeValToRGB'); L.new(src, r.inputs[0]); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (x, c) in zip(e, stops): q.position = x; q.color = (*c, 1)
        return r.outputs[0]
    a = ramp(noise(1.5), [(.30, (.20, .145, .085)), (.45, (.40, .285, .165)), (.60, (.47, .355, .225)), (.72, (.42, .235, .10))]); c = ramp(noise(9.), [(.35, (.035, .020, .010)), (.52, (.135, .078, .038)), (.68, (.24, .155, .080))])
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(at.outputs['Fac'], x.inputs[0]); L.new(a, x.inputs[6]); L.new(c, x.inputs[7]); L.new(x.outputs[2], b.inputs['Base Color'])
    st = N.new('ShaderNodeMapRange'); L.new(at.outputs['Fac'], st.inputs[0]); st.inputs[3].default_value = .18; st.inputs[4].default_value = .95; bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .04; L.new(st.outputs[0], bp.inputs['Strength']); L.new(noise(14., 8), bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); return m


def _stone(coll, loc, h=.032):
    """implicit surface: blended ellipsoids placed on the outline of p06_04 (x right, y away from the camera), minus the hollow, plus noise; naive surface nets"""
    ax = [np.arange(a, b, h) for a, b in ((-4.1, 3.2), (-1.7, 1.7), (-.4, 3.95))]; X = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    X_ = X + .10 * np.stack([_noise(X * .9, s, 2) for s in (1, 2, 3)], -1)
    def ell(c, r): q = (X_ - c) / r; k = np.linalg.norm(q, axis=-1); return k * (k - 1) / np.maximum(np.linalg.norm(q / np.array(r), axis=-1), 1e-6)
    def join(a, b, k): t = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - t * t * k / 4
    up = ell((-3.12, .05, 1.55), (.50, .52, 1.26)); up = join(up, ell((-2.4, .05, 1.42), (.62, .6, .82)), .3)
    for c, r_ in (((-1.68, .0, 1.85), (.52, .55, 1.72)), ((-1.45, .05, 1.35), (1.15, .75, 1.30)), ((.95, .0, 1.75), (1.30, .85, 1.55)), ((-.4, .05, 1.35), (2.7, .85, .92))): up = join(up, ell(c, r_), .42)
    base = join(ell((-.55, .0, .66), (3.12, 1.15, .50)), ell((-.35, .05, .15), (2.6, .85, .42)), .2); hol = ell((-3.15, -.62, 1.05), (.75, .62, .26))
    f = join(up, base, .16); f = np.maximum(f, -hol); band = np.exp(-((X[..., 2] - .72) / .42) ** 4); f = f + .045 * _noise(X * 1.5, 4, 3) + band * (.035 * _noise(X * 4.5, 5, 3) + .12 * np.maximum(0, _noise(X * 6.5, 6, 2) - .2))
    s = f < 0; n = np.array(s.shape) - 1; cube = np.zeros(n); pos = np.zeros((*n, 3)); G = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1); cn = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]; at = lambda A, c: A[c[0]:c[0] + n[0], c[1]:c[1] + n[1], c[2]:c[2] + n[2]]
    for a in cn:
        for k in range(3):
            if a[k]: continue
            b = tuple(v + (i == k) for i, v in enumerate(a)); fa, fb = at(f, a), at(f, b); x = at(s, a) != at(s, b); t = np.where(x, fa / np.where(x, fa - fb, 1), 0); p = np.stack([np.full(t.shape, float(v)) for v in a], -1); p[..., k] = t; pos += p * x[..., None]; cube += x
    ok = cube > 0; idx = np.full(tuple(n), -1); idx[ok] = np.arange(ok.sum()); V = (G[ok] + pos[ok] / cube[ok][:, None]) * h + [a[0] for a in ax]; F = []
    for k in range(3):
        i, j = (k + 1) % 3, (k + 2) % 3; d = np.eye(3, dtype=int); C = np.argwhere((s != np.roll(s, -1, k))); C = C[(C[:, i] > 0) & (C[:, j] > 0) & np.all(C < n, 1)]; q = np.stack([idx[tuple((C - d[i] * a - d[j] * b).T)] for a, b in ((1, 1), (0, 1), (0, 0), (1, 0))], 1); fl = ~s[tuple(C.T)]; q[fl] = q[fl][:, ::-1]; F.append(q)
    F = np.concatenate(F); me = bpy.data.meshes.new('CradleStone'); me.from_pydata(V.tolist(), [], F.tolist())
    nz = .16 * _noise(V * 1.6, 8, 3) + .10 * _noise(V * 9., 9, 2); z = V[:, 2] - .05 * V[:, 0]; ss = lambda x: np.clip(x, 0, 1); fac = ss((1.16 + nz - z) / .05 + .5) * ss((z - .30 - nz) / .05 + .5)
    a = me.attributes.new('rough', 'FLOAT', 'POINT'); a.data.foreach_set('value', fac.astype(np.float32)); me.materials.append(_stone_mat()); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update()
    o = bpy.data.objects.new('CradleStone', me); o.location = (*loc, -.05); coll.objects.link(o); print('cradle stone', len(V)); return o


def site(E, cS, cV):
    import campus_s as cs, bmesh; from campus_cc import GEO as GC; import campus_ne, campus_t, campus_pe
    big = ('CG', 'CB', 'CP', 'CC', 'CM'); n = 0; Q = lane(); N, _ = cs.normals(Q); w = [(inset(q, -.6), inset(q, -1.9)) for q in (*FOOT, LOW)]
    geo = {**campus_t.GEO, **campus_ne.GEO, **campus_pe.GEO, **GC, **__import__('campus_rd').GEO}; old = [(cs.resample(cs.fillet(q, 11.), 1.)[0], wd) for nm, p, wd, mt, kb in cs.ROADS if mt == 'a' for q in geo.get(nm, [p])]; old = [(q, wd) for q, wd in old if min(np.linalg.norm(q - np.array(S0), axis=1)) < 60]
    for o in list(cV.objects):
        if o.type != 'MESH' or o.data.users < 2: continue
        p, k = o.location[:2], o.data.name; b = k[:2] in big
        if not (25 < p[0] < 125 and 30 < p[1] < 125): continue
        if any(inside(p, x[1] if b else x[0]) for x in w) or cs.dist(np.array(p), Q) < LW / 2 + (1.3 if b else .35) or abs(p[0] - ROCK[0]) < (4.6 if b else 3.3) and -6.5 * b - 1.2 < p[1] - ROCK[1] < 1.3 + b: bpy.data.objects.remove(o); n += 1
    asp, ker = E.asphalt, bpy.data.materials['Kerb']; g = MB('Teach2_Lane'); hw = LW / 2
    def flat(q, z, mt): a = sum(p[0] * s[1] - s[0] * p[1] for p, s in zip(q, q[1:] + q[:1])); g.face([(*p, z) for p in (q if a > 0 else q[::-1])], mt)
    for i in range(len(Q) - 1): flat([Q[i] + N[i] * hw, Q[i + 1] + N[i + 1] * hw, Q[i + 1] - N[i + 1] * hw, Q[i] - N[i] * hw], -.028, asp)
    for sg in (-1, 1):
        X = Q + N * sg * hw; Y = X + N * sg * .15
        for i in range(len(Q) - 1):
            for s, t in ((0, .5), (.5, 1)):
                a, b, c, d = X[i] + (X[i + 1] - X[i]) * s, X[i] + (X[i + 1] - X[i]) * t, Y[i] + (Y[i + 1] - Y[i]) * t, Y[i] + (Y[i + 1] - Y[i]) * s
                if any(cs.dist((a + b) / 2, q) < wd / 2 + .05 for q, wd in old): continue
                flat([a, b, c, d], .075, ker); [g.face([(*p, -.06), (*q, -.06), (*q, .075), (*p, .075)], ker) for p, q in ((a, b), (b, a), (c, d), (d, c))]
    k = 0      # open the kerbs of the two old roads where the lane meets them
    for o in cS.objects:
        if o.type != 'MESH' or 'Kerb' not in o.data.materials: continue
        mi = o.data.materials.find('Kerb'); bm = bmesh.new(); bm.from_mesh(o.data); dl = []
        for f in bm.faces:
            if f.material_index != mi: continue
            x, y, z = o.matrix_world @ f.calc_center_median()
            if 38 < x < 92 and 40 < y < 66 and cs.dist(np.array((x, y)), Q) < hw - .02: dl.append(f)
        if dl: k += len(dl); bmesh.ops.delete(bm, geom=dl, context='FACES'); bm.to_mesh(o.data)
        bm.free()
    P, L = line(MAIN[9], MAIN[0]); t = 45.7 - 5.59 - 3.74 * 3; far = min(range(len(Q)), key=lambda i: abs((Q[i] - np.array(P(t, 0, 0)[:2])) @ _n) + (Q[i][1] > 60) * 99)      # path from the door straight to the lane
    pv = bpy.data.materials['PavingPale']; b = np.array(P(t, 0, 2.2)[:2]); e = b - _e * 30; s = next((x for x in np.arange(0, 30, .25) if cs.dist(b - _e * x, Q) < hw + .1 or any(cs.dist(b - _e * x, q) < wd / 2 + .1 for q, wd in old)), 8.); e = b - _e * s; flat([b + _n * 1.1, b - _n * 1.1, e - _n * 1.1, e + _n * 1.1], -.040, pv); g.build(cS)
    for o in list(cV.objects):
        if o.type == 'MESH' and o.data.users > 1 and 25 < o.location[0] < 125:
            d = np.array(o.location[:2]) - b; big_ = o.data.name[:2] in big
            if -s < d @ _e < .5 and abs(d @ _n) < (2.2 if big_ else 1.3): bpy.data.objects.remove(o); n += 1
    lamp = bpy.data.meshes['LampStreet']
    for o in list(cS.objects):
        if o.type == 'MESH' and o.data is lamp and (cs.dist(np.array(o.location[:2]), Q) < hw + .3 or any(inside(o.location[:2], x[0]) for x in w)): print('lamp removed', [round(v, 1) for v in o.location[:2]]); bpy.data.objects.remove(o)
    inst(lamp, cS, 69.4, 54.3, -.05, 1, rz=math.pi * .94, sc=(1, 1, 1)); _stone(cS, ROCK)
    print('teaching 2: %d plants removed, %d kerb faces opened' % (n, k))


def cameras(E):
    E.look('Campus_Teaching2', (72., 39.12, .65), (72.14, 58.1, 6.96), 22.83, (1500, 1001)); E.look('Campus_Teaching2Air', (92., 26., 40.), (77., 80., 5.), 28, (1600, 1000))      # the first is solved from p06_04
