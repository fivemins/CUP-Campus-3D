# 理学院 B 座东入口 School of Science, block B: chamfered corner block with the vertical red sign, set-back east front, low canopy and entrance. TRUE metres, ground z = 0.
# Main source: video BV1V5hk6QEc5 00:55, camera solved on the block and the window band (243.5 deg, 20 mm, residual < 6 px).
# Scale: one image leaves it open. K = 1.235 follows from the height of the front in p01_10 (15.8 m) and the roof outline in the Esri image; the eye is then 2.0 m up (phone held high: the head of a passer-by is below the horizon).
# The numbers inside the façade functions and the entrance are the solution for an eye of 1.6 m and are multiplied by K.
# Sign: BV1vf4y1q7s8 01:10. North end of the east front: official photo p01_10.
# 推测: 东立面底层（被树挡住）、门厅内部、切角两层窗的分格、南北两面和西面。
import bpy, math, numpy as np
from kit2 import *
from kit import line, inst
from campus_b import rc, inside, inset
K = 1.235
XE, Y0, YN = -70., 25.58, 64.58; sx, sy = lambda x: XE + K * (x - XE), lambda y: Y0 + K * (y - Y0); XR, Y1, H = sx(-72.24), sy(32.6), 15.8      # block front, set-back front, chamfer end, north end of the block, north end of the building, height
POLY = [(-96., 19.58), (-76., 19.58), (XE, Y0), (XE, Y1), (XR, Y1), (XR, YN), (-96., YN)]
YL = sy(39.6)                                                        # north end of the entrance lobby
APRON = [(-69.9, 33.1), (-66.2, 33.5), (-63.7, 35.2), (-60.2, 31.), (-59.2, 31.), (-56.4, 37.), (-54.6, 42.2), (-58.6, 42.8), (-65., 45.1), (-72.7, 45.5)]
FOOT = [rc(-72.7, -67.1, Y1, 44.8)]
open_ = lambda p: inside(p, inset(APRON, -.25))


def build(c, E, rb):
    """replaces the plain block; the caller restores the random state"""
    M, coll = c.M, c.coll; fd = M['fd']; gb = M['gb']; blk = mat_plain('SB_BlockGrey', (.255, .275, .285), .6, var=.07, scale=.5); pan = mat_plain('SB_PanelGrey', (.33, .35, .36), .55, var=.06, scale=.5); lt = mat_plain('SB_FrontPanel', (.44, .455, .46), .55, var=.06, scale=.5)
    jo = mat_plain('SB_Joint', (.12, .125, .13), .8); wh = M['white']; G = E.CLEAR['WindowGlass']
    hj = lambda mb, P, a, b, z, d=.006: mb.face([P(a, z - .012, d), P(b, z - .012, d), P(b, z + .012, d), P(a, z + .012, d)], jo); vj = lambda mb, P, t, a, b, d=.006: mb.face([P(t - .012, a, d), P(t + .012, a, d), P(t + .012, b, d), P(t - .012, b, d)], jo)
    def chamfer(mb, P, L, z0, z1):
        ops = [dict(t=L / 2 + .1, z=z + 1.15, w=L - 1.5, h=2.3, glass=gb, frame=fd, mull=(5, 2), zs=[0, .68, 1], deep=.16) for z in (4.5, 8.6)] + [dict(t=L / 2, z=1.65, w=L - .5, h=3.1, glass=M['gd'], frame=fd, mull=(4, 1), deep=1.5)]
        facade(mb, P, 0, L, z0, z1, pan, ops, blk); [hj(mb, P, a, b, z) for z in np.arange(3.6, 12.6, .92) for a, b in ((0, .8), (L - .6, L)) + (((.8, L - .6),) if not 4.4 < z < 6.9 and not 8.5 < z < 11. else ())]
    def front(mb, P, L, z0, z1):
        a = 2.6; facade(mb, P, 0, L, z0, z1, blk, [], blk); pbox(mb, P, 0, a, 3.07, z1, 0, .09, pan, skip='T'); [hj(mb, P, 0, a, z, .097) for z in np.arange(3.07 + .885, 12.6, .885)]
        mb.tube(P(a + .10, .1, .10), P(a + .10, z1, .10), .06, fd, 10); [mb.box(-.10, .10, -.05, .05, -.02, .02, fd, X=lambda u, v, w, z=z: P(a + .10 + u, z + w, .06 + v)) for z in (3.2, 6., 9., 12.)]
        [vj(mb, P, t, 0, z1) for t in (3.57, 6.13)]; [hj(mb, P, a + .2, L, z) for z in (3.9, 8.13)]
    def ovals(mb, P, L, z0, z1):
        facade(mb, P, 0, L, z0, z1, blk, [], blk); [hj(mb, P, 0, L, z) for z in (3.9, 8.13)]; t0 = L / 2
        for z in (9.70, 5.65):
            e = [(t0 + .62 * math.cos(u), z + .80 * math.sin(u)) for u in np.linspace(0, 2 * math.pi, 33)]; mb.face([P(t, q, .008) for t, q in e[:-1]], gb)
            for p, q in zip(e, e[1:]): mb.tube(P(*p, .02), P(*q, .02), .05, fd, 6)
            mb.tube(P(t0, z - .8, .02), P(t0, z + .8, .02), .025, fd, 5); mb.tube(P(t0 - .58, z + .25, .02), P(t0 + .58, z + .25, .02), .025, fd, 5)
    def long(mb, P, L, z0, z1):
        w = L - .7; n = round(w / 1.15); ops = [dict(t=.12 + w / 2, z=z + .705, w=w, h=1.41, glass=gb, frame=fd, mull=(n, 2), zs=[0, .66, 1], deep=.14, fw=.06) for z in (9.06, 5.06)]
        ops += [dict(t=t, z=1.75, w=2.0, h=1.5, glass=M['gw'], frame=fd, mull=(2, 2), zs=[0, .66, 1], deep=.16) for t in np.arange(10.2, L - 1.5, 3.4)]; facade(mb, P, 0, L, z0, z1, lt, ops, lt)
        for z in (11.68, 7.35, 3.6): hj(mb, P, 0, L, z)
        for t in np.arange(2.25, L - .3, 2.25): [vj(mb, P, t, a, b) for a, b in ((10.5, z1), (6.5, 8.2), (0 if t > 7. else 2.9, .95), (2.6, 4.05))]
        for z in (8.23, 4.10):      # white louvre bands under the windows
            for i in range(8): mb.box(0, L - .6, -.04, .04, -.018, .018, wh, X=lambda u, v, q, z=z + .06 + .098 * i: P(u, z + q, .22 + v), bottom=True)
            for t in np.linspace(.03, L - .63, 15): pbox(mb, P, t - .025, t + .025, z, z + .80, 0, .27, wh)
    big = lambda st: lambda mb, P, L, z0, z1: st(mb, lambda t, z, d: P(K * t, K * z, K * d), L / K, z0 / K, z1 / K)
    ob, q = c.bld('ScienceB', POLY, H, [rb, big(chamfer), big(front), big(ovals), big(long), rb, rb], stuff=3, lean=False, reg=False)
    # ---- lobby under the canopy
    Y1, YL, XR = 32.6, 39.6, -72.24; m = MB('ScienceB_Entrance'); st = E.silver; zf, zt = .30, 2.62; xg = XE - .25; cream = mat_plain('SB_LobbyTile', (.55, .53, .40), .35, var=.04); P, L = line((xg, Y1), (xg, YL))
    can = [(XE - .02, 29.5), (-68.45, 29.5), (-68.45, 40.3), (-70.6, 42.3), (XR + .01, 42.3), (XR + .01, Y1), (XE - .02, Y1)]; m.prism(can, zt, zt + .52, blk, M['rg'], bottom=True)
    for k in range(2): m.prism([(XR, Y1 - .4), (-68.3 + .34 * k, Y1 - .4), (-68.3 + .34 * k, 41.2), (XR, 41.2)], -.06, zf - .15 * k, E.granite, E.granite)
    m.box(XR + .02, XR + .06, Y1 + 3.6, YL, zf, zt, cream); m.box(XR + .02, XR + .05, Y1 + .1, Y1 + 3.4, zf, zf + 2.2, M['gd']); m.box(XR + .02, xg, YL, YL + .16, zf, zt, pan); m.face([(x, y, zt - .03) for x, y in rc(XR, xg, Y1, YL)[::-1]], E.IM['ceil'])
    for y in (Y1 + 1.6, Y1 + 4.4): m.box(xg - 1.2, xg - .9, y, y + .3, zt - .08, zt - .05, E.IM['on'], bottom=True)
    bay = [0, 1.05, 2.1, 4.5, 5.6, L]
    for t in bay: pbox(m, P, max(t - .05, 0), min(t + .05, L), zf, zt, -.06, .06, st)
    for i in (0, 1, 3, 4):
        a, b = bay[i], bay[i + 1]; m.face([P(a, zf, 0), P(b, zf, 0), P(b, zt, 0), P(a, zt, 0)], G); [pbox(m, P, a, b, z - .03, z + .03, -.04, .04, st) for z in (zf + .03, zf + 2.05)]; m.face([P(a + .06, zf + 1.0, .004), P(b - .06, zf + 1.0, .004), P(b - .06, zf + 1.16, .004), P(a + .06, zf + 1.16, .004)], wh)
    pbox(m, P, bay[2], bay[3], zf + 2.05, zt, -.05, .05, st); doors(m, P, bay[2] + .06, bay[3] - .06, zf, zf + 2.05, 0, 1, st, G, st)
    Pf, _ = line((XE, Y0), (XE, Y1)); pbox(m, Pf, 6.27, 6.77, 1.38, 1.74, 0, .03, wh); e_ = m.build(coll)
    for v in e_.data.vertices: v.co = (sx(v.co.x), sy(v.co.y), K * v.co.z)      # name plate left blank
    # ---- red letters: vertical on the block, English on the canopy edge
    red = mat_plain('SB_Red', (.55, .015, .045), .35); f1, f2 = bpy.data.fonts.load(r'C:\Windows\Fonts\simhei.ttf', check_existing=True), bpy.data.fonts.load(r'C:\Windows\Fonts\arialbd.ttf', check_existing=True)
    def put(s, size, f, y, z, x): o = E.text(s, size * K, red, coll, .05); o.data.bevel_depth = .006; o.data.font = f; o.location = (sx(x), sy(y), K * z); o.rotation_euler = (math.pi / 2, 0, math.pi / 2)
    for ch, z in zip('理学院', (11.13, 9.79, 8.45)): put(ch, .84, f1, 31.2, z - .32, XE + .06)
    put('School of Science', .42, f2, 32.35, zt + .12, -68.39)


def site(E, cS, cV, P):
    r = np.random.default_rng(1055); mats = bpy.data.materials; ker = mats['Kerb']; n = 0
    ap = inset(APRON, -.9); fr = [(-72.8, 28.), (-65.6, 28.), (-65.6, 47.), (-72.8, 47.)]; lamp = None
    for col in (cV, cS):
        for o in list(col.objects):
            if o.type != 'MESH' or o.data.users < 2: continue
            x, y = o.location[:2]
            if not (-74 < x < -53 and 26 < y < 49): continue
            if o.data.name.startswith('LampStreet'): lamp = o; continue
            if o.data.name.startswith('Auto') and not inside((x, y), APRON): continue
            if inside((x, y), ap) or inside((x, y), fr) or (col == cV and o.data.name[:2] in ('CG', 'CB', 'CP', 'CC', 'CM') and 28 < y < 48 and x > -66): bpy.data.objects.remove(o); n += 1
    if lamp is not None and inside(lamp.location[:2], inset(APRON, -1.)): lamp.location.x, lamp.location.y = -61.6, 30.6
    for o in [o for c_ in bpy.data.collections for o in c_.objects if o.type == 'MESH' and o.data.name.startswith('Bicycle')]:
        x, y = o.matrix_world.translation[:2] if o.parent else o.location[:2]
        if -72 < x < -55 and 27 < y < 49: bpy.data.objects.remove(o); n += 1
    print('science B: %d general instances replaced' % n)
    g = MB('ScienceB_Apron'); g.face([(*p, -.049) for p in APRON], E.asphalt)
    for ln in (APRON[1:4], APRON[6:10]):
        for a, b in zip(ln, ln[1:]):
            a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a); o = np.array([d[1], -d[0]]) * .15; q = [a + o, b + o, b, a]; g.face([(*p, .075) for p in q], ker)
            for u, v in ((q[0], q[1]), (q[2], q[3])): g.face([(*u, -.06), (*v, -.06), (*v, .075), (*u, .075)], ker)
    g.build(cS); BK = [m for m in bpy.data.meshes if m.name.startswith('Bicycle')]
    def bikes(a, b, ang):
        a, b = np.array(a, float), np.array(b, float); k = int(np.linalg.norm(b - a) / .56)
        for i in range(k + 1):
            if r.random() < .12: continue
            p = a + (b - a) * i / k + r.normal(0, .04, 2); inst(BK[int(r.integers(len(BK)))], cS, *p, -.045, 1, rz=ang + r.normal(0, .07), sc=(1, 1, 1))
    bikes((-60.6, 32.6), (-63.4, 36.1), math.radians(45)); bikes((-58.6, 42.0), (-61.0, 42.7), math.radians(75)); bikes((-64.8, 44.0), (-61.6, 43.0), math.radians(78))
    tr = P['MP']
    for x, y, s in ((-60.2, 45.6, .72), (-64.2, 48.0, .78)): inst(tr[int(r.integers(len(tr)))], cV, x, y, -.03, 1, rz=r.uniform(0, 6.283), sc=(s, s, s * .92))
    for x, y, s in ((-65.4, 31.4, 1.9), (-68.2, 30.6, 1.5), (-68.4, 27., 1.3), (-67.2, 47.4, 1.6), (-70.2, 48.6, 1.3), (-63.2, 46.0, 1.3)): inst(E.BU[int(r.integers(len(E.BU)))], cV, x, y, -.03, 1, rz=r.uniform(0, 6.283), sc=(s, s, s * .85))


def cameras(E):
    e = (sx(-44.74), sy(40.76), 1.6 * K); E.look('Campus_Science', e, tuple(a + 20 * b for a, b in zip(e, (-.8944, -.4468, -.0184))), 20.4, (1920, 1080)); bpy.data.objects['Campus_Science']['ev'] = .15
