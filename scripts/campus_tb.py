# 主楼 B 座门口 Entrance side of tower B: podium, big canopy, glazed hall, flat one-storey block, north-west end of block C. TRUE metres, ground z = 0.
# Plan: satellite outline. Heights and details: walk-round video BV1eu4y1B77N 00:14-00:20 (one frame solved: eye (144.2, -213.3, 1.6), 138 deg, 20 mm) and drone frame BV16G4y1Z7oD_0018.
# Seen: canopy and red sign, end wall with three posts, dark glass hall, aluminium door frame, steps, chequered paving, fin bands, open top storey of block C.
# Open question: in the video frame the canopy ends about 7-8 m further west against the windows of tower B than in the satellite outline; the outline is kept,
# the door is placed relative to the canopy end, and the camera is moved by the same amount.
# 推测: 门厅内部、雨篷西端洞口下的种植、C 座西北段朝南一面。
import bpy, math, numpy as np
from kit2 import *
from kit import line, inst
from campus_b import rc, inset
YW, YC = -235.6, -229.            # podium wall, canopy edge
CX0, CX1, CZ0, CZ1 = 134.95, 169., 6.4, 7.6
LOW = rc(171., 187.2, YW, -225.)  # flat one-storey block
FOOT = [LOW, rc(164.6, 169., YW, YC), rc(140., 164.6, YW, -231.)]


def build(c, E, finwall, M):
    coll = c.coll; W = M['twh']; G = M['gd']
    if 'tbsof' not in M: M['tbsof'] = mat_plain('CanopySoffit', (.10, .10, .102), .6, var=.05); M['tbroof'] = mat_plain('CanopyRoof', (.20, .205, .21), .85, var=.12, scale=.5)
    P, L = line((177.3, YW), (133.6, YW)); X = lambda x: 177.3 - x      # facing north, t runs west
    # ---- podium, three storeys: fins below only beside the canopy, one long band above it
    m = MB('PodiumB_North'); a = X(CX1)
    f1 = finwall(c, [(.5, 3.9), (5.4, 9.0)], .52, .13, .06, mat='fin', wall='twh', margin=.25, light=.0, glass='gd'); f2 = finwall(c, [(9.6, 12.1)], .80, .16, .06, mat='fin', wall='twh', margin=.35, light=.0, glass='gd')
    f1(m, P, a, 0, 9.3); facade(m, P, a, L, 0, 9.3, W, [dict(t=(a + 4.6 + L) / 2 - .4, z=3.42, w=L - a - 5.6, h=5.9, glass=G, frame=M['fd'], mull=(18, 5), zs=[0, .545, .70, .87, .999, 1], deep=.12, fw=.07, fd=.10)], W); f2(m, P, L, 9.3, 14.)
    for t0 in np.arange(X(CX1) + 1.0, L - 3, 5.3): facade(m, lambda t, z, d: P(t, z, d - .42), t0, t0 + 1.9, 10.0, 11.9, M['fd'], [dict(t=t0 + .95, z=10.95, w=1.8, h=1.8, glass=M['gw'], frame=M['fr'], mull=(2, 1), deep=.05)], M['fd'])
    for z, h, d in ((3.95, .95, .10), (4.95, .10, .06), (9.05, .55, .10), (12.1, 1.9, .10)): pbox(m, P, 0, L if z > 9 else a, z, z + h, 0, d, W)
    for A, B in (((177.3, -240.2), (177.3, YW)), ((133.6, YW), (133.6, -240.2))):
        Q, l = line(A, B); facade(m, Q, 0, l, 0, 14., W, [] if A[0] > 150 else [dict(t=l / 2, z=11.2, w=2.6, h=2.6, glass=G, frame=W, mull=(1, 1), deep=1.6)], W)
    m.face([(x, y, 13.) for x, y in rc(133.9, 177., -240., YW - .35)], M['rg'])
    for p, q in (((133.6, YW), (177.3, YW)), ((177.3, YW), (177.3, -240.2)), ((133.6, -240.2), (133.6, YW))): m.box(min(p[0], q[0]) - (.06 if p[0] == q[0] else 0), max(p[0], q[0]) + (.3 if p[0] == q[0] else 0), min(p[1], q[1]) - (.35 if p[1] == q[1] else 0), max(p[1], q[1]) + (.10 if p[1] == q[1] else 0), 13., 14.02, W, M['cop'])
    m.build(coll)
    # ---- canopy: 1.2 m stone edge, dark soffit, sunk dark roof, planted opening near the west end
    m = MB('PodiumB_Canopy'); hx0, hx1, hy0, hy1 = 136.4, 141.2, -234.4, -231.2
    for r in ((CX0, CX1, YC - .5, YC), (CX1 - .5, CX1, YW, YC), (CX0, CX0 + .5, YW, YC), (hx0 - .3, hx1 + .3, hy1, hy1 + .3), (hx0 - .3, hx1 + .3, hy0 - .3, hy0), (hx0 - .3, hx0, hy0, hy1), (hx1, hx1 + .3, hy0, hy1)): m.box(*r, CZ0, CZ1, W, M['cop'], bottom=True)
    for r in ((CX0, hx0, YW, YC - .5), (hx1, CX1 - .5, YW, YC - .5), (hx0, hx1, YW, hy0), (hx0, hx1, hy1, YC - .5)): q = rc(*r); m.face([(*p, 7.28) for p in q], M['tbroof']); m.face([(*p, CZ0 + .06) for p in q[::-1]], M['tbsof'])
    for x in np.arange(144., 164., 3.3):
        for y in (-231.2, -233.9): m.box(x - .13, x + .13, y - .13, y + .13, CZ0 + .03, CZ0 + .06, E.IM['off'], bottom=True)
    m.box(167.9, CX1, YW, YC, 0, CZ0, W); [m.box(x, x + .45, -232.6, YC - .15, 0, CZ0, W) for x in (164.65, 165.7, 166.75)]; [m.box(x, x + .20, YC - .75, YC - .1, 0, CZ0, W) for x in (143.7, 144.3)]
    # hall front: aluminium frame with four pairs of doors on three broad steps
    fr0, fr1 = X(163.2), X(156.0)
    pbox(m, P, fr0, fr1, 3.35, 3.75, .02, 1.05, E.silver); [pbox(m, P, u, v, .45, 3.35, .02, 1.05, E.silver) for u, v in ((fr0, fr0 + .32), (fr1 - .32, fr1))]; pbox(m, P, fr0 + .32, fr1 - .32, 2.75, 3.35, .86, .90, G); [pbox(m, P, t - .03, t + .03, 2.75, 3.35, .84, .96, M['fd']) for t in np.linspace(fr0 + .32, fr1 - .32, 9)]
    doors(m, P, fr0 + .32, fr1 - .32, .45, 2.75, .90, 4, M['fd'], E.CLEAR['WindowGlass'], E.silver); pbox(m, P, fr0 + .3, fr1 - .3, 3.2, 3.34, .1, .8, E.IM['ceil'], skip='T')
    for k in range(3): pbox(m, P, X(164.4), X(142.), 0, .45 - .15 * k, 0, 4.0 + .36 * k, E.granite, skip='B')
    # ---- flat one-storey block with a stone band over dark fins
    q = LOW; f = finwall(c, [(.35, 3.9)], .56, .13, .02, mat='fin', wall='twh', margin=.2, light=.0, glass='gd')
    for i in (1, 2, 3): Q, l = line(q[i], q[(i + 1) % 4]); f(m, Q, l, 0, 4.0); pbox(m, Q, -.12, l + .12, 3.95, 4.9, -.3, .12, W)
    m.face([(*p, 4.55) for p in q], M['rg']); m.build(coll)
    # ---- north-west end of block C: same height as C; stepped white band, open top storey with groups of blades
    m = MB('PodiumC_NorthWest'); H = 17.6; x0, x1, y0, y1 = 177.3, 196.2, -243.4, -233.6; P2, L2 = line((x1, y1), (x0, y1))
    finwall(c, [(.5, 3.9), (5.4, 9.0)], .52, .13, .06, mat='fin', wall='twh', margin=.25, light=.0, glass='gd')(m, P2, L2, 0, 9.3); finwall(c, [(9.9, 12.3)], .70, .13, .02, mat='fin', wall='twh', margin=.3, light=.0, glass='gd')(m, P2, L2, 9.3, 13.)
    pbox(m, P2, 0, L2, 3.95, 4.95, 0, .10, W); e = 13.4
    for a_, b_, za, zb in ((0, e, 9.05, 10.1), (0, e, 12.2, 13.02), (e - .95, e, 9.05, 13.02)): pbox(m, P2, a_, b_, za, zb, 0, .45, W)          # white frame, stepped down towards the corner
    for A, B in (((x0, y1), (x0, y0)), ((x0, y0), (x1, y0))): Q, l = line(A, B); facade(m, Q, 0, l, 0, 13., W, [dict(t=t, z=z, w=1.6, h=1.8, glass=M['gw'], frame=M['fd'], mull=(2, 1), deep=.2) for z in (2.2, 6.6, 10.9) for t in np.arange(2.5, l - 1.5, 3.9)] if l > 12 else [], W)
    m.face([(*p, 13.) for p in rc(x0, x1, y0, y1)], M['rg'])
    for r in ((x0, x1, y1 - .55, y1 + .10), (x0, x1, y0, y0 + .55), (x0, x0 + .55, y0, y1)): m.box(*r, 15.9, H, W, M['cop'], bottom=True)          # ring beam, sky inside
    for x in (183.4, 189.8): m.box(x, x + .4, y0, y1, 16.6, H - .1, W, M['cop'], bottom=True)
    for t0, n in ((.5, 5), (6.6, 6), (13.6, 6)):
        for i in range(n): pbox(m, P2, t0 + .62 * i, t0 + .62 * i + .14, 13., 15.95, -.42, .02, M['fin'])
    pbox(m, P2, .4, 3.4, 13., 15.9, -1.6, -1.5, G); m.box(x0, x0 + 1.9, y1 - .5, y1 + .10, 13., 15.95, W)          # stone end pier, opening in the west return
    m.box(x0, x0 + .5, y1 - 1.0, y1, 13., 15.95, W); m.box(x0, x0 + .5, y0, y1 - 3.4, 13., 15.95, W); m.box(x0, x0 + .5, y1 - 3.4, y1 - 1., 13., 13.7, W, M['cop']); m.box(x0, x0 + .5, y1 - 3.4, y1 - 1., 15., 15.95, W, bottom=True)
    Pw, Lw = line((190.4, -205.8), (190.4, -233.5)); pbox(m, Pw, 0, Lw, 15.25, 17.66, 0, .14, W)          # solid stone parapet on the court side of C, carries the sign (BV1eu4y1B77N 00:20)
    m.box(194.6, 195.4, -229.6, -228.8, 16.7, 19.3, W, M['cop']); m.box(194.6, 195.4, -227.9, -227.1, 16.7, 19.1, W, M['cop']); m.build(coll)          # two flues on the roof of C
    # ---- red signs
    fnt = bpy.data.fonts.load(r'C:\Windows\Fonts\simhei.ttf', check_existing=True)
    Pc, _ = line((CX1, YC), (CX0, YC))
    for txt, Q, t, z, d, s in (('主楼B座', Pc, 6.0, 6.55, .06, .98), ('主楼C座', Pw, 4.3, 15.95, .16, 1.05)):
        a_, b_ = np.array(Q(0, 0, 0)), np.array(Q(1, 0, 0)); o = E.text(txt, s, M['sred'], coll, .05); o.data.bevel_depth = .006; o.data.space_character = 1.06; o.data.font = fnt; o.location = Q(t, z, d); o.rotation_euler = (math.pi / 2, 0, math.atan2(*(b_ - a_)[:2][::-1]))


def site(E, cS, cV):
    """chequered paving in front of the steps, bicycles on both sides (own random stream)"""
    g = np.random.default_rng(227); m = MB('PodiumB_Paving'); ma, mb_ = mat_plain('TB_PaveLight', (.46, .46, .45), .8, var=.10, scale=2.), mat_plain('TB_PaveGrey', (.33, .335, .34), .8, var=.10, scale=2.); s = .94
    for i in range(37):
        for j in range(10):
            x, y = 134.95 + s * i, -235.55 + s * j
            if y < -231.6 and 141. < x < 164.4: continue
            m.face([(x, y, -.008), (x + s, y, -.008), (x + s, y + s, -.008), (x, y + s, -.008)], ma if (i // 2 + j + (i % 2) * int(g.random() < .4)) % 2 else mb_)
    m.box(134.95, 134.95 + 37 * s, -235.55 + 10 * s, -235.55 + 10 * s + .12, -.05, -.004, E.granite); m.build(cS)
    BK = [o for o in bpy.data.meshes if o.name.startswith('Bicycle')]
    for x0, n, y in ((160.6, 16, -227.3), (137.2, 26, -227.2), (160.4, 7, -228.6)):
        for i in range(n):
            if g.random() < .1: continue
            o = inst(BK[int(g.integers(len(BK)))], cS, x0 + .50 * i + g.normal(0, .04), y + g.normal(0, .06), -.008, 1, rz=math.pi / 2 + .18 + g.normal(0, .06), sc=(1, 1, 1)); o.rotation_euler[0] = .10 + g.normal(0, .02)
    for x, y, sc in ((137.6, -232.9, .9), (139.0, -232.5, .75), (140.2, -233.1, .85)): inst(E.BU[0], cV, x, y, 0., 1, rz=x, sc=(sc, sc, sc * 1.5))
