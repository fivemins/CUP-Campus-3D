# 工程东楼 Engineering East: four storeys in three parts, flat roof, two stair towers on the west side, open landings recessed into the east side, top floor of the north part overhanging on the east. TRUE metres, ground z = 0.
# Plan: Esri Wayback 2022-2026, moved (+1.5, +2 + LEAN x height). The pitched sheet roof in the images up to 2022 and in the official 3D map is gone since the 2024 image: flat roof here.
# West side: official drone film BV16G4y1Z7oD, 79.5 s (paired windows, storey 3.7 m, ledge on top of the lower floors, towers, dark slots beside them, vertical sign on the north tower).
# East side: oblique Esri image of 2025-04 (window rows, three open landings in each recess) and official 3D map (sign, tall windows at the north end, three windows in the south wall).
# Height 17.2 +-1 m: 2.6 m from the head of the top windows to the coping, four storeys of 3.7 m, and the ratio of the shadows of building and tower (16-18 m).
# 推测: 底层、门和台阶、北面门厅、西北小平房的门窗、北立面、西侧绿棚的用途。西面竖牌只能看清「油」「工」等笔画，按官方图上的院名补全。
import bpy, math, numpy as np
from kit2 import *
from kit import line, inst
from campus_b import rc, inside, inset
X0, X1, H, FL, OUT = 211.5, 226.4, 17.2, 3.7, 1.3
YS, YT1, YT2, YN = -83.9, (-60.3, -58.5, -54.5), (-33.6, -31.8, -27.8), -4.2      # south end; slot, tower and next part (twice); north end
ZL = 11.6                                                                          # ledge under the overhanging floor
BAYN = 3.0
S_, M_, N_ = rc(X0, X1, YS, YT1[0]), rc(X0, X1, YT1[2], YT2[0]), rc(X0 - OUT - .9, X1, YT2[2], YN)      # on the west the lower floors stand 0.9 m in front of the top floor (window offset in the film)
NUP = [(X0 - OUT, YT2[2]), (X1 + OUT, YT2[2]), (X1 + OUT, YN - BAYN), (X1, YN - BAYN), (X1, YN), (X0 - OUT, YN)]
core = lambda y: [(X0 + 1.4, y[0]), (X1, y[0]), (X1, y[1] + .4), (X1 - 2.4, y[1] + .4), (X1 - 2.4, y[1] + 2.8), (X1, y[1] + 2.8), (X1, y[2]), (X0 + 1.4, y[2])]
TOWER = lambda y: rc(X0 - 1.5, X0 + 7., y[1], y[2])
LOBBY, BOX, HUT, SHED = rc(X0, X1, YN, -2.4), rc(227.8, 230.4, -7., -2.6), rc(203., 206.5, -18., -2.8), rc(204.9, 208., -84., -70.)
FOOT = [S_, M_, NUP, N_, core(YT1), core(YT2), TOWER(YT1), TOWER(YT2), LOBBY, BOX, HUT, SHED]
ROAD = [(190, 1), (190, -6), (197.5, -20), (201, -34), (201.5, -67)]
GEO = dict(petro=[ROAD], east=[[(38.2, -283), (38.2, -113), (42, -97), (60, -77), (80, -57), (104, -44), (128, -35), (160, -33), (201, -33)]])
SKIP_OPEN = ('pet',)      # the car park west of the building: the images and the official map show trees, grass and a narrow strip


def build(c, E):
    M, coll = c.M, c.coll; W, G, fr, fd, D = M['white'], M['gb'], M['fr'], M['fd'], M['duct']; r = np.random.default_rng(3107)
    zs = [2.75 + FL * k for k in range(4)]
    win = lambda t, z, w=1.9, h=1.5, g=G, m=(2, 1): dict(t=t, z=z, w=w, h=h, glass=g, frame=fr, deep=.14, fw=.06, mull=m, zs=[0, .68, 1])
    def fill(mb, P, L, z0, z1, ops, p=0.):
        ops = [o for o in ops if o['z'] - o['h'] / 2 > z0 and o['z'] + o['h'] / 2 < z1]; facade(mb, P, 0, L, z0, z1, W, ops, fd)
        for o in ops:
            if o['h'] < 2: pbox(mb, P, o['t'] - o['w'] / 2 - .1, o['t'] + o['w'] / 2 + .1, o['z'] - o['h'] / 2 - .07, o['z'] - o['h'] / 2, 0, .09, M['grey'])
            if r.random() < p: c.acunit(mb, P, o['t'] - .3, o['z'] - o['h'] / 2 - .95)
        if z0 == 0: pbox(mb, P, 0, L, 0, .5, 0, .04, M['grey'])
    def west(mb, P, L, z0, z1): b = L / 4; fill(mb, P, L, z0, z1, [win(b * (i + .5) + s, z) for i in range(4) for s in (-b * .235, b * .235) for z in zs], .3)
    def east(e1=0.):
        def f(mb, P, L, z0, z1):
            b = (L - e1) / 8; ops = [win(b * (i + .5), z) for i in range(8) for z in zs]
            if e1: ops += [win(L - e1 / 2, z + .2, 2.1, 2.3, M['gd'], (2, 2)) for z in zs[1:] if z0 <= z <= z1]
            fill(mb, P, L, z0, z1, ops, .12)
        return f
    south = lambda mb, P, L, z0, z1: fill(mb, P, L, z0, z1, [win(L * .47, z, 1.3, 1.5) for z in zs[1:]])
    north = lambda mb, P, L, z0, z1: fill(mb, P, L, z0, z1, [win(L * f, z) for f in (.2, .5) for z in zs[1:]])
    blank = lambda mb, P, L, z0, z1: facade(mb, P, 0, L, z0, z1, W, [], fd)
    big = lambda mb, P, L, z0, z1: fill(mb, P, L, z0, z1, [win(L / 2, zs[3] + .2, 2.1, 2.3, M['gd'], (2, 2))])
    kw = dict(stuff=0, lean=False, reg=False)
    c.bld('EngEast_South', S_, H, [south, east(), blank, west], **kw); c.bld('EngEast_Middle', M_, H, [blank, east(), blank, west], **kw)
    c.bld('EngEast_North', N_, ZL, [blank, east(BAYN), north, west], par=.1, **kw); c.bld('EngEast_NorthTop', NUP, H - ZL, [blank, east(), blank, big, north, west], z0=ZL, **kw)
    # ---- parts beside the towers: a dark slot on the west, open landings on the east
    m = MB('EngEast_Details'); m.box(X0 - OUT, X1 + OUT, YT2[2], YN - BAYN, ZL - .25, ZL, W, bottom=True); m.box(X0 - OUT, X1, YN - BAYN, YN, ZL - .25, ZL, W, bottom=True)
    for n, y in (('A', YT1), ('B', YT2)):
        q = core(y)
        def slot(mb, P, L, z0, z1): a = L - (y[1] - y[0]); facade(mb, P, 0, L, z0, z1, W, [dict(t=a + (L - a) / 2, z=2.4 + FL * k, w=(L - a) - .25, h=2.9, glass=M['gd'], frame=fd, deep=.1, fw=.06, mull=(2, 2)) for k in range(4)], fd)
        def back(mb, P, L, z0, z1): facade(mb, P, 0, L, z0, z1, W, [dict(t=L / 2, z=(z + 1.3), w=1.7, h=2.45, glass=M['gd'], frame=fd, deep=.1, fw=.07, mull=(2, 1), zs=[0, .8, 1]) for z in (.3, 4.8, 8.5, 12.2)], fd)
        c.bld('EngEast_Core' + n, q, H, [blank, blank, blank, back, blank, blank, blank, slot], **kw)
        a, b = y[1] + .4, y[1] + 2.8; x = X1 - 2.4
        for z in (4.8, 8.5, 12.2): m.box(x, X1, a, b, z - .25, z, W, bottom=True); m.box(X1 - .15, X1, a, b, z, z + 1.0, W); m.tube((X1 - .08, a, z + 1.12), (X1 - .08, b, z + 1.12), .025, D, 6)
        m.box(x, X1, a, b, H - .5, H - .02, W, bottom=True); m.box(x, X1 - .02, a - .3, b + .3, H - .02, H + 1.1, W, M['cop'])
        for k in range(2): m.box(x, X1 + .35 * (2 - k), a + .02, b - .02, .15 * k, .15 * (k + 1), E.granite)
        m.box(X1, X1 + 1.5, a - .3, b + .3, 3.35, 3.55, W, bottom=True)
        T = TOWER(y); dz = 2.4
        def tw(mb, P, L, z0, z1): facade(mb, P, 0, L, z0, z1, W, [dict(t=L / 2, z=1.45, w=1.8, h=2.5, glass=M['gd'], frame=fd, deep=.2, fw=.07, mull=(2, 1), zs=[0, .8, 1])], fd); pbox(mb, P, L / 2 - 1.5, L / 2 + 1.5, 3.05, 3.25, 0, 1.2, W); pbox(mb, P, L / 2 - 1.3, L / 2 + 1.3, 0, .15, 0, 1.1, E.granite)
        c.bld('EngEast_Tower' + n, T, H + dz, [blank, blank, blank, tw], par=.35, **kw)
        if n == 'B': m.box(X0 + 2.1, X0 + 7., y[1] - 3., y[1], H - .9, H + 1.3, W, M['cop']); m.box(X0 + 3., X0 + 3.7, y[1] - 4.3, y[1] - 3., H - .9, H + .6, D); m.tube((X0 + 3.3, y[1] - 3.7, H + .5), (X0 + 1., y[1] - 3.7, H + .5), .16, D, 10)
        P, L = line(T[3], T[0]); [m.tube(P(u, .1, .09), P(u, H + 1.6, .09), .045, D, 8) for u in (.3,)]
        if n == 'B':
            for i, ch in enumerate('石油工程学院'): c.sign(ch, 1.25, P, L * .52, H + .35 - 1.45 * i, .1, 'fd')
    P, L = line(NUP[1], NUP[2])
    for i, ch in enumerate('石油工程学院'): c.sign(ch, 1.6, P, L * (.24 + .115 * i), 15.1, .12)
    # ---- roof frame of the south part, pipes
    a, b, y0, y1, z = 216.5, 221.5, -76.5, -70.5, H - .9
    for x in (a, b):
        for y in (y0, y0 + 2.2, y1 - 2.2, y1): m.tube((x, y, z), (x, y, z + 2.1), .07, D, 8)
        for u, v in ((y0, y0 + 2.2), (y1 - 2.2, y1)): m.tube((x, u, z + 1.5), (x, v, z + 1.5), .06, D, 8)
    for y in (y0 + 2.2, y1 - 2.2): m.tube((a, y, z + 1.5), (b, y, z + 1.5), .06, D, 8); m.box(a + .8, b - .8, y - .35, y + .35, z + .5, z + 1.4, M['ac'])
    m.tube((a, y0 + 2.2, z + .4), (a, y1 - 2.2, z + .4), .09, D, 8)
    # ---- low parts: glazed lobby in the north, box at the north-east corner, one-storey hut in the north-west, light shed in the south-west
    P, L = line(LOBBY[2], LOBBY[3]); facade(m, P, 0, L, 0, 3.2, W, [dict(t=L * (i + .5) / 6, z=1.6, w=L / 6 - .3, h=2.6, glass=M['gd'], frame=fr, deep=.1, fw=.06, mull=(3, 1), zs=[0, .75, 1]) for i in range(6)], fr); m.box(X0, X1, YN, -2.2, 3.2, 3.42, M['cop'], M['sky'], bottom=True)
    for u, v in ((LOBBY[1], LOBBY[2]), (LOBBY[3], LOBBY[0])): P, L = line(u, v); facade(m, P, 0, L, 0, 3.2, W, [], fr)
    x0, x1, y0, y1 = 227.8, 230.4, -7., -2.6; [m.box(*q, 0, 3., W) for q in ((x0, x1, y0, y0 + .2), (x0, x1, y1 - .2, y1), (x0, x0 + .2, y0 + .2, y1 - .2), (x1 - .2, x1, y0 + .2, y1 - .2))]
    m.build(coll)
    c.bld('EngEast_Hut', HUT, 3.4, [blank, lambda mb, P, L, z0, z1: facade(mb, P, 0, L, z0, z1, W, [win(t, 1.9, 1.5, 1.3) for t in np.arange(1.8, L - 1.2, 3.4)], fr), blank, lambda mb, P, L, z0, z1: facade(mb, P, 0, L, z0, z1, W, [win(t, 1.9, 1.5, 1.3) for t in np.arange(1.8, L - 1.2, 3.4)], fr)], par=.25, **kw)
    m = MB('EngEast_Shed'); x0, x1, y0, y1 = 204.9, 208., -84., -70.; teal = mat_plain('ShedTeal', (.09, .20, .19), .6, var=.10); m.face([(x0, y0, 2.35), (x1, y0, 2.7), (x1, y1, 2.7), (x0, y1, 2.35)], teal); m.face([(x0, y1, 2.31), (x1, y1, 2.66), (x1, y0, 2.66), (x0, y0, 2.31)], teal)
    for y in np.linspace(y0 + .2, y1 - .2, 6): m.cyl(x1 - .1, y, .045, .045, 0, 2.66, D, 10); m.cyl(x0 + .1, y, .045, .045, 0, 2.32, D, 10); m.tube((x0, y, 2.28), (x1, y, 2.63), .04, D, 6)
    m.build(coll)


def site(E, cS, cV):
    from campus_s import dist
    big = ('CG', 'CB', 'CP', 'CC', 'CM'); road = np.array(ROAD, float); lane = lambda p: dist(np.array(p, float), road); walls = [(inset(q, -.6), inset(q, -1.9)) for q in FOOT]; n = 0; paths = [rc(X1, 231., -35.8, -30.2), rc(X1, 231., -58.9, -54.9)]
    for o in list(cV.objects) + list(cS.objects):
        if o.type != 'MESH' or o.data.users < 2: continue
        p, k = o.location[:2], o.data.name; b = k[:2] in big
        if not (168 < p[0] < 231.5 and -96 < p[1] < 1): continue
        if o.name in cS.objects: bad = k.startswith('Auto') and p[1] < -36 or k.startswith('LampStreet') and (lane(p) < 2.6 or any(inside(p, w[0]) for w in walls))
        else: bad = any(inside(p, w[1] if b else w[0]) for w in walls) or lane(p) < (3.4 if b else 2.5) or any(inside(p, q) for q in paths)
        if bad: bpy.data.objects.remove(o); n += 1
    g = MB('EngEast_Paving'); [g.face([(*p, -.03) for p in q], bpy.data.materials['PavingPale']) for q in paths]; g.build(cS)
    # trees and shrubs on the former car park, own random numbers
    r = np.random.default_rng(3108); have = [o.location[:2] for o in cV.objects if o.data and o.data.name[:2] in big and 160 < o.location[0] < 232 and -105 < o.location[1] < -25]
    trees = sorted({o.data.name for o in cV.objects if o.data and o.data.name.startswith(('CBroad', 'CPlane', 'CGinkgo'))}); low = sorted({o.data.name for o in cV.objects if o.data and o.data.name.startswith('Shrub')}); k = 0
    import campus_ew
    near = [inset(q, -2.6) for q in FOOT + campus_ew.FOOT]
    for _ in range(900):
        if k >= 26: break
        x, y = r.uniform(171, 208), r.uniform(-90, -38)
        if lane((x, y)) < 4. or any(inside((x, y), q) for q in near) or any(math.dist((x, y), h) < 5.2 for h in have): continue
        inst(bpy.data.meshes[trees[int(r.integers(len(trees)))]], cV, x, y, -.05, rz=r.uniform(0, 6.28), sc=(r.uniform(.8, 1.02),) * 3); have.append((x, y)); k += 1
    j = 0
    for _ in range(400):
        if j >= 34 or not low: break
        x, y = r.uniform(171, 210), r.uniform(-91, -37)
        if lane((x, y)) < 2.9 or any(inside((x, y), inset(q, 1.6)) for q in near) or any(math.dist((x, y), h) < 1.3 for h in have): continue
        inst(bpy.data.meshes[low[int(r.integers(len(low)))]], cV, x, y, -.05, rz=r.uniform(0, 6.28), sc=(r.uniform(.7, 1.),) * 3); have.append((x, y)); j += 1
    print('engineering east: %d general instances removed, %d trees and %d shrubs planted' % (n, k, j))


def cameras(E):
    E.look('Campus_EngEast', (233.5, -84., 1.7), (226.6, -45., 8.), 20, (1600, 1000)); E.look('Campus_EngEastWest', (184., -62., 20.), (212., -37., 8.5), 24, (1600, 1000)); E.look('Campus_EngEastAir', (276., -112., 44.), (218., -44., 5.), 32, (1600, 1000))
