# 原学子餐厅（现为实验室，建筑外形未变）: long low flat-roofed hall between the 管院公寓 and 理学院. TRUE metres, ground z = 0.
# Plan: Esri Wayback images 2018-2026 (2024-01-18 shows every edge), moved like the science blocks (+1.5, +2 and LEAN x height). Height 7.2 m from the shadow length (+-1 m).
# Colour of the walls, the single row of square windows in the east wall and the canopy at the south-west corner: official 3D map (a drawing, not a survey).
# Changes seen in the images: blue shed on the east side gone by 2024; south-west canopy red in 2018, pale now; ribbed light canopy on the east side in 2026.
# 推测: 西、南、北立面的门窗，附楼全部门窗，东侧轻钢棚的高度。实验室名称未查到，不立招牌。
import bpy, math, numpy as np
from kit2 import *
from kit import line
from campus_b import rc, inside, inset
H, HA = 7.2, 5.0
MAIN = [(-114.6, 53.6), (-107., 53.6), (-107., 65.), (-104.5, 65.), (-104.5, 97.4), (-106.6, 97.4), (-106.6, 100.), (-117., 100.), (-117., 56.2)]
ANNEX = rc(-110.6, -103.6, 34., 53.55)                 # single storey, two roof levels, party line at y = 40
LINK = rc(-104.5, -97.05, 87.4, 91.3)                  # covered way to the west end of block A
PORCH, SHED = rc(-114.4, -110.7, 48., 53.5), rc(-107., -103.7, 54.4, 64.9)
FOOT = [MAIN, ANNEX, LINK, PORCH, SHED]
LANE = [(-118.1, 32.9), (-110.75, 32.9), (-110.75, 53.4), (-114.6, 53.4), (-116.85, 56.), (-116.85, 106.), (-123.3, 106.), (-122.9, 76.), (-125., 73.5), (-121.9, 58.), (-120.2, 52.4), (-118.1, 52.4)]      # paved lane along the west side (satellite)
COURT = [(-107., 54.), (-102.05, 54.), (-102.05, 80.05), (-97.3, 80.05), (-97.3, 87.4), (-104.4, 87.4), (-104.4, 65.), (-107., 65.)]      # paving between the hall and the service road
DOOR = 78.                                             # y of the west door


def build(c, E):
    M, coll = c.M, c.coll; fd, W, G = M['fr'], M['white'], E.CLEAR['WindowGlass']; r = np.random.default_rng(1977)
    sq = lambda t, z, w=1.5, h=1.5, m=(2, 1): dict(t=t, z=z, w=w, h=h, glass=M['gw'], frame=fd, deep=.14, fw=.06, mull=m, zs=[0, .68, 1])
    def row(first, pitch, ups=(5.0,), lows=(), hole=None, w=1.5, lw=2.1, lh=1.9, lz=1.95):
        def f(mb, P, L, z0, z1):
            ops = []
            for k in range(int((L - first - 1.) / pitch) + 1):
                t = first + pitch * k
                ops += [sq(t, z, w) for z in ups]
                if lows and not (hole and abs(t - hole) < 2.9): ops.append(sq(t, lz, lw, lh, (3, 1)))
            facade(mb, P, 0, L, z0, z1, W, ops, fd); pbox(mb, P, 0, L, 0, .45, 0, .03, M['grey']); pbox(mb, P, 0, L, z1 - .42, z1 - .30, 0, .06, M['grey'])
            for o in ops:
                pbox(mb, P, o['t'] - o['w'] / 2 - .08, o['t'] + o['w'] / 2 + .08, o['z'] - o['h'] / 2 - .07, o['z'] - o['h'] / 2, 0, .09, M['grey'])
        return f
    plain = row(2., 90., ups=()); east = row(2.4, 4.2); west = row(2.6, 4.2, lows=True, hole=100. - DOOR)
    c.bld('LabXuezi', MAIN, H, [row(2.2, 3.6), row(2.4, 4.2), plain, east, plain, plain, row(2.6, 3.9), west, plain], stuff=0, lean=False, reg=False, par=.55)
    c.bld('LabXuezi_Annex', ANNEX, HA, [row(1.9, 3.2, ups=(2.3,)), row(2., 3.9, ups=(2.3,)), plain, row(2., 3.9, ups=(2.3,))], stuff=0, lean=False, reg=False, par=.35)
    m = MB('LabXuezi_Details'); mt = M['duct']
    m.box(-116.72, -107.28, 64.9, 65.1, H - .56, H - .36, M['grey'], bottom=False); m.box(-110.3, -103.9, 39.9, 40.1, HA - .36, HA + .02, M['grey'])      # roof lines in the satellite image
    # south-west porch
    x0, x1, y0, y1 = PORCH[0][0], PORCH[1][0], PORCH[0][1], PORCH[2][1]; m.box(x0 - .2, x1, y0 - .2, y1, 3.15, 3.42, W, bottom=True); P, L = line((x0, y1), (x0, y0)); P2, L2 = line((x0, y0), (x1, y0))
    pbox(m, P, 0, .5, 0, 3.15, -.24, 0, W); pbox(m, P, L - .3, L, 0, 3.15, -.24, 0, W); pbox(m, P, .5, L - .3, 2.62, 3.15, -.2, -.02, W); doors(m, P, .5, L - .3, .12, 2.6, -.1, 2, fd, G, E.silver); pbox(m, P, -.0, L, 0, .12, 0, 1.2, E.granite)
    facade(m, P2, 0, L2, 0, 3.15, W, [sq(L2 / 2, 1.85, 2.2, 1.5, (3, 1))], fd); m.box(x0, x1, y0, y1, 0, .1, E.granite)
    # covered way to block A
    x0, x1, y0, y1 = LINK[0][0], LINK[1][0], LINK[0][1], LINK[2][1]; m.box(x0, x1, y0, y1, 3.2, 3.5, W, bottom=True)
    for x in (x0 + 1.2, (x0 + x1) / 2, x1 - 1.2):
        for y in (y0 + .3, y1 - .3): m.box(x - .15, x + .15, y - .15, y + .15, 0, 3.2, W)
    # ribbed light canopy on the east side
    x0, x1, y0, y1 = SHED[0][0], SHED[1][0], SHED[0][1], SHED[2][1]; m.face([(x0, y0, 3.5), (x1, y0, 3.1), (x1, y1, 3.1), (x0, y1, 3.5)], mt); m.face([(x0, y1, 3.46), (x1, y1, 3.06), (x1, y0, 3.06), (x0, y0, 3.46)], mt)
    for y in np.arange(y0, y1 + .01, .7): m.tube((x0, y, 3.53), (x1, y, 3.13), .035, mt, 5)
    for y in np.linspace(y0 + .2, y1 - .2, 4): m.cyl(x1 - .15, y, .05, .05, 0, 3.1, mt, 10); m.tube((x0, y, 3.42), (x1, y, 3.02), .04, mt, 6)
    # west door with steps and flat canopy, rain pipes, split units
    P, L = line(MAIN[7], MAIN[8]); t = MAIN[7][1] - DOOR; pbox(m, P, t - 1.9, t + 1.9, .3, 2.95, -.02, .05, fd); doors(m, P, t - 1.75, t + 1.75, .31, 2.6, .10, 2, fd, G, E.silver); pbox(m, P, t - 2.5, t + 2.5, 3.1, 3.35, 0, 1.5, W); c.steps(m, P, t - 2.4, t + 2.4, 2, landing=1.1)
    for u in (.35, 14.9, 31.6, L - .35): m.tube(P(u, .1, .1), P(u, H - .5, .1), .05, mt, 8)
    for k in range(9):
        if r.random() < .6: c.acunit(m, P, 2.6 + 4.2 * k + 1.2, 3.35)
    P, L = line(MAIN[3], MAIN[4]); [m.tube(P(u, .1, .1), P(u, H - .5, .1), .05, mt, 8) for u in (.35, 17.1, L - .35)]
    m.build(coll)


def site(E, cS, cV):
    n = 0; big = ('CG', 'CB', 'CP', 'CC', 'CM'); lane = [inset(LANE, .2), inset(COURT, .2)]
    for o in list(cV.objects):
        if o.type != 'MESH' or o.data.users < 2: continue
        p = o.location[:2]
        if -128 < p[0] < -93 and 29 < p[1] < 108 and (any(inside(p, q) for q in lane) or any(inside(p, inset(q, -(1.5 if o.data.name[:2] in big else .5))) for q in FOOT)): bpy.data.objects.remove(o); n += 1
    g = MB('LabXuezi_Paving'); ker = bpy.data.materials['Kerb']; [g.face([(*p, -.049) for p in q], E.asphalt) for q in (LANE, COURT)]
    for a, b in zip(LANE[6:10], LANE[7:11]):
        a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a); o = np.array([d[1], -d[0]]) * .15; q = [a + o, b + o, b, a]; g.face([(*p, .075) for p in q], ker)
        for u, v in ((q[0], q[1]), (q[2], q[3])): g.face([(*u, -.06), (*v, -.06), (*v, .075), (*u, .075)], ker)
    g.build(cS); print('lab xuezi: %d plants removed from the walls and the lane' % n)


def cameras(E):
    E.look('Campus_LabXuezi', (-117.2, 36.5, 1.7), (-115., 68., 5.), 22, (1600, 1000)); E.look('Campus_LabXueziAir', (-92., 52., 40.), (-112., 75., 0.), 26, (1600, 1000))
