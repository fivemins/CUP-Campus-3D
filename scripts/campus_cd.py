# 化工楼 D 座 Chemistry building D: square three-storey block at 45 degrees, window bands running round the east corner, open corner with a square pillar and curved steps, glass pyramid, red sign. TRUE metres, ground z = 0.
# Plan and pyramid: Esri Wayback 2022-2026, moved (+1.5, +2 + LEAN x height). Facades at the east corner: BV1vf4y1q7s8 00:50 (whole corner with the sign) and the frame just before it (pillar, glass, steps);
# glazed left part of the ground floor: official 3D map, agrees with the oblique Esri image of 2025-04.
# Heights: storey 4.0, coping 13.6 +-0.8 m, from the panel rows and the pale doors next to the pillar; the lean between the Esri images gives 10.6-14.8.
# 推测: 西南、西北两面，东北面远端的底层，锥顶高度，与协同创新中心的连接体高度，门厅内部。
import bpy, math, numpy as np
from kit2 import *
from kit import line
from campus_b import inside, inset
CX, CY, A = 106.75, 140.55, 17.15
D_ = [(CX - A, CY), (CX, CY - A), (CX + A, CY), (CX, CY + A)]      # W, S, E, N corners
H, Z1, ZP, VOID = 13.6, 3.6, .6, 8.4      # coping, soffit of the overhang, platform, size of the open corner
_u, _v = np.array([1., 1.]) / math.sqrt(2), np.array([1., -1.]) / math.sqrt(2)      # along the south-east wall towards E, outwards from it
_E = np.array(D_[2])
p_ = lambda a, b: tuple(_E - _u * a - _v * b)      # a: back along the south-east wall, b: back along the north-east wall
GR = [D_[0], D_[1], p_(VOID, 0), p_(VOID, VOID), p_(0, VOID), D_[3]]      # ground floor without the open corner
LINK = [(92.2, 135.6), (97.6, 130.6), (99.4, 131.8), (93.4, 137.8)]
FOOT = [D_, LINK]


def build(c, E):
    M, coll = c.M, c.coll; W, fd, D = M['white'], M['fd'], M['duct']; r = np.random.default_rng(3141); m = MB('ChemD_Block'); zr = H - .8; zs = [6.55, 10.55]
    cur = mat_plain('CD_Curtain', (.33, .31, .29), .7, var=.06); pale = mat_plain('CD_PaleFrame', (.62, .63, .63), .4, .2)
    def rib(t0, t1, z, h=2.1, p=.22):
        k = max(1, round((t1 - t0) / 1.2)); on = r.random(k) < p; o = dict(t=(t0 + t1) / 2, z=z, w=t1 - t0, h=h, glass=M['gd'], frame=fd, deep=.14, fw=.06, mull=(k, 1), zs=[0, .66, 1]); o['alt'] = lambda a, b: cur if on[min(k - 1, max(0, int((a - t0) / (t1 - t0) * k + .5)))] else None; return o
    def bars(P, ts, z, h=2.1): [pbox(m, P, t - .07, t + .07, z - h / 2, z + h * .16, -.10, -.02, pale) for t in ts]      # pale sliding sashes
    L = line(D_[1], D_[2])[1]
    # ---- two upper storeys: edge 1 = south-east (sign), 2 = north-east; the bands meet at the east corner
    ops = {0: [[rib(.6, L - .6, z)] for z in zs], 1: [[rib(.6, L - 10.7, zs[0]), rib(L - 9.6, L, zs[0])], [rib(.6, L - 11.9, zs[1]), rib(L - 11.2, L, zs[1])]], 2: [[rib(0., L - .6, z)] for z in zs], 3: [[rib(.6, L - .6, z)] for z in zs]}
    for i in range(4):
        P, _ = line(D_[i], D_[(i + 1) % 4]); facade(m, P, 0, L, Z1, H, W, [o for k in ops[i] for o in k], fd); pbox(m, P, 0, L, H - .8, H, -.25, -.002, W); pbox(m, P, 0, L, H, H + .08, -.30, .05, M['cop'])
        for z in zs: pbox(m, P, 0, L, z - 1.12, z - 1.05, 0, .04, M['cop'])
    P, _ = line(D_[1], D_[2]); bars(P, [L - 9.4, L - 6.2, L - 3.6], zs[0]); bars(P, [L - 14., L - 8.4, L - 3.1], zs[1])
    for t, z in ((L - 7.2, 8.15), (L - 9.2, 8.0), (L - 5.4, 4.2), (L - 8.6, 4.2)): c.acunit(m, P, t, z)
    P, _ = line(D_[2], D_[3]); bars(P, [2.6, 6.4, 9.8], zs[0]); bars(P, [3.2, 5.9, 9.1], zs[1]); c.acunit(m, P, 5.2, 8.0); [m.tube(P(5.5, a, .06), P(5.5, b, .06), .03, W, 6) for a, b in ((8.7, 10.6),)]
    for z in zs: q = [p_(a, b) for a, b in ((.18, .18), (0.02, .18), (0.02, .02), (.18, .02))]; m.prism(q if np.cross(np.array(q[1]) - q[0], np.array(q[2]) - q[1]) > 0 else q[::-1], z - 1.05, z + 1.05, fd)      # slim corner post
    m.face([(*p, Z1) for p in D_[::-1]], M['cop']); m.prism(D_, zr - .2, zr, M['cop'], M['rg'], bottom=False)
    # ---- ground floor
    P, l = line(D_[1], GR[2]); facade(m, P, 0, l, 0, Z1, W, [rib(.6, l - .5, 2.05, 1.9)], fd); pbox(m, P, 0, l, 0, .5, 0, .05, M['grey'])
    P, l = line(GR[4], D_[3]); facade(m, P, 0, l, 0, Z1, W, [dict(t=t, z=2.1, w=1.6, h=1.7, glass=M['gd'], frame=fd, deep=.14, fw=.06, mull=(2, 1)) for t in (5.2, 8.6, 12., 15.2) if t < l - 1] + [dict(t=1.6, z=1.6, w=1.1, h=2.2, glass=M['gd'], frame=pale, deep=.12, fw=.07, mull=(1, 1))], fd); pbox(m, P, 0, l, 0, .5, 0, .05, M['grey'])
    for i, a, b, d in ((3, D_[3], D_[0], None), (0, D_[0], D_[1], 15.5)):
        P, l = line(a, b); o = [rib(.6, l - .6, 2.05, 1.9)] if d is None else [rib(6., d - 2., 2.05, 1.9), dict(t=d, z=1.3, w=2.4, h=2.4, glass=M['gd'], frame=fd, deep=.2, fw=.08, mull=(2, 1), zs=[0, .8, 1]), rib(d + 2., l - .6, 2.05, 1.9)]; facade(m, P, 0, l, 0, Z1, W, o, fd); pbox(m, P, 0, l, 0, .5, 0, .05, M['grey'])
    # ---- open corner: platform, glass on both inner sides with pale door frames near the pillar, square pillar at the corner
    m.prism([p_(VOID, 0), p_(0, 0), p_(0, VOID), p_(VOID, VOID)], -.1, ZP, E.granite)
    for a, b, dr in ((GR[2], GR[3], 4.6), (GR[3], GR[4], 3.4)):
        P, l = line(a, b); ze = [ZP, ZP + 1.0, ZP + 2.1, Z1]; n = round(l / 1.4); T = np.linspace(0, l, n + 1)
        for x, y in zip(T, T[1:]):
            for z0, z1 in zip(ze, ze[1:]): m.face([P(x, z0, 0), P(y, z0, 0), P(y, z1, 0), P(x, z1, 0)], M['gd'])
        for x in T: pbox(m, P, x - .035, x + .035, ZP, Z1, 0, .06, fd)
        for z in ze[1:-1]: pbox(m, P, 0, l, z - .03, z + .03, 0, .055, fd)
        for x in (dr - 1., dr, dr + 1.): pbox(m, P, x - .06, x + .06, ZP, ZP + 2.35, .06, .12, pale)
        pbox(m, P, dr - 1.06, dr + 1.06, ZP + 2.27, ZP + 2.39, .06, .12, pale); [m.face([P(x, ZP + .05, .07), P(x + .9, ZP + .05, .07), P(x + .9, ZP + 2.27, .07), P(x, ZP + 2.27, .07)], M['gd']) for x in (dr - .95, dr + .05)]
    q = [p_(a, b) for a, b in ((1.05, .15), (.15, .15), (.15, 1.05), (1.05, 1.05))]; m.prism(q, ZP, Z1, W)
    # ---- roof: kerb and glass pyramid, white ribs; vents; chimney on the north-east parapet
    q = [(CX - 9.7, CY), (CX, CY - 9.7), (CX + 9.7, CY), (CX, CY + 9.7)]; zb, zt = H + .1, H + 3.2; ap = np.array([CX, CY, zt]); m.prism(q, zr, zb, W); B = [np.array([*p, zb + .02]) for p in q]
    for i in range(4):
        u, v = B[i], B[(i + 1) % 4]; m.face([tuple(u), tuple(v), tuple(ap)], M['sky']); m.tube(tuple(u), tuple(ap), .09, D, 6); m.tube(tuple(u), tuple(v), .07, D, 6); o = (u + v) / 2
        for s in np.linspace(0, 1, 18)[1:-1]: p = u + (v - u) * s; e = p + (ap - o) * (1 - abs(2 * s - 1)); m.tube(tuple(p + [0, 0, .03]), tuple(e + [0, 0, .03]), .035, D, 5)
    P, _ = line(D_[2], D_[3]); x, y, _ = P(9.5, 0, -1.); m.cyl(x, y, .38, .20, zr, H + 1.3, M['grey'], 12); m.cyl(x, y, .34, .34, H + 1.3, H + 1.4, M['grey'], 12); pbox(m, P, 10.6, 11.4, zr, zr + .5, -5.4, -.4, D)
    # ---- link to the innovation centre
    for i in range(4):
        P, l = line(LINK[i], LINK[(i + 1) % 4]); facade(m, P, 0, l, 0, 8.6, W, [dict(t=l / 2, z=z, w=l - 1.2, h=1.8, glass=M['gd'], frame=fd, deep=.12, fw=.06, mull=(max(1, round((l - 1.2) / 1.1)), 1)) for z in (2.1, 6.2)] if l > 2.6 and i == 0 else [], fd)
    m.prism(LINK, 8.6, 8.75, M['cop'], M['rg'], bottom=True); m.build(coll)
    # ---- curved steps round the pillar: quarter rounds beyond the two edges of the platform
    s = MB('ChemD_Steps')
    for k in range(3):
        z = ZP - .15 * (k + 1); w = 1.6 + .36 * (k + 1); pts = [p_(VOID - .3, -w)] + [tuple(_E + _v * w * math.cos(t) + _u * w * math.sin(t)) for t in np.linspace(0, math.pi / 2, 15)] + [p_(-w, VOID - .3), p_(0., VOID - .3), p_(.02, .02), p_(VOID - .3, 0.)]; s.prism(pts, -.1, z, E.granite)
    w = 1.6; pts = [p_(VOID - .3, -w)] + [tuple(_E + _v * w * math.cos(t) + _u * w * math.sin(t)) for t in np.linspace(0, math.pi / 2, 15)] + [p_(-w, VOID - .3), p_(0., VOID - .3), p_(.02, .02), p_(VOID - .3, 0.)]; s.prism(pts, -.1, ZP, E.granite); s.build(coll)
    # ---- red sign, 1.4-6.7 m from the east corner
    P, _ = line(D_[1], D_[2]); o = E.text('化工楼D座', 1.12, mat_plain('CA_Red', (.55, .012, .030), .35), coll, .04); o.data.bevel_depth = .006; o.data.font = bpy.data.fonts.load(r'C:\Windows\Fonts\simhei.ttf', check_existing=True); o.name = 'ChemD_Sign'
    a, b = P(0, 0, 0), P(1, 0, 0); o.location = P(L - 4., 12.1, .06); o.rotation_euler = (math.pi / 2, 0, math.atan2(b[1] - a[1], b[0] - a[0]))


def site(E, cS, cV):
    big = ('CG', 'CB', 'CP', 'CC', 'CM'); n = 0; w = [(inset(q, -.6), inset(q, -1.9)) for q in FOOT]
    plaza = [p_(VOID + 1., -.05), p_(VOID + 1., -5.), p_(-2., -5.6), p_(-5.6, -2.), p_(-5., VOID + 1.), p_(-.05, VOID + 1.), p_(-.05, -.05)]
    for col in (cV, cS):
        for o in list(col.objects):
            if o.type != 'MESH' or o.data.users < 2 or 'Lamp' in o.data.name: continue
            p, k = o.location[:2], o.data.name; b = k[:2] in big
            if 80 < p[0] < 135 and 115 < p[1] < 165 and (any(inside(p, x[1] if b else x[0]) for x in w) or inside(p, inset(plaza, -1.) if b else plaza)): bpy.data.objects.remove(o); n += 1
    g = MB('ChemD_Paving'); g.prism(plaza, -.05, .05, bpy.data.materials['PavingPale'], bottom=False); g.build(cS)
    print('chemistry D: %d instances removed' % n)


def cameras(E):
    E.look('Campus_ChemD', (141., 137.2, 1.7), (118., 140.3, 6.2), 24, (1600, 1000)); E.look('Campus_ChemDSign', (147., 118.5, 1.8), (116.5, 137.5, 7.5), 32, (1600, 1000)); E.look('Campus_ChemDAir', (143., 100., 38.), (108., 139., 6.), 32, (1600, 1000))
    for n in ('Campus_ChemD', 'Campus_ChemDSign'): bpy.data.objects[n]['ev'] = .4
