# West side of the library campus and two leftovers in the north-east: fitness hall / natatorium, 青年园 3、4 号楼, guest houses, international centre, 留学生公寓, 协同创新中心, 东配电房. TRUE metres.
# Plans: Esri image 2026-08-05, moved (+1.5, +2 + .28 x height). Fronts: drone film BV16G4y1Z7oD 00:16-00:18 (from the north-east and from the south-west), promotion film BV1Ke4y1s7Bp 00:09-00:18 and the stills at 03:00.
# Section of the fitness hall: ridge height from the sideways shift between the 2024 and 2026 images (about 8 m above the eaves), +-1 m.
# 推测: ground floors behind the trees, north sides of the guest houses, heights within one storey, everything about 协同创新中心 except its plan and storeys.
import bpy, math, random, numpy as np
from kit2 import *
from kit import line
from campus_b import rc, inside, inset

HALL = rc(-105.8, -45.8, -183.4, -144.8)
D4, D4E, D3 = rc(-100., -56.5, -220.7, -205.), rc(-56.5, -48.6, -219.4, -204.4), rc(-91.5, -21., -265.7, -252.7)
D4L = rc(-106.5, -91.5, -264.4, -221.6)
G1, G2, G3, G4 = rc(-236.8, -218.8, -3.3, 13.2), rc(-215., -174.5, -6.1, 9.9), rc(-174.5, -157., -1., 8.), rc(-157., -138.2, -3.1, 6.)
GA, GB, GN = rc(-215.6, -207.4, 4., 12.4), rc(-181.5, -173., 1.3, 11.), rc(-218.8, -215., -1.5, 11.)
WALLB = rc(-136.6, -134., -6.5, 4.6)
I1, I2, I3 = rc(-134., -109.5, -10.5, 4.5), rc(-109.5, -95., -9.5, 4.5), rc(-107., -94., -37.5, -9.5)
C1, C2, C3 = rc(-128.5, -95.5, -51.5, -37.5), rc(-145.5, -128.5, -53.8, -37.8), rc(-151., -145.5, -47.8, -36.8)
H1, H2, H3, H4 = rc(-236., -211., -53.1, -31.1), rc(-210.5, -193.5, -61.6, -41.), rc(-193.5, -178.5, -52.1, -30.6), rc(-178.5, -156., -49., -19.5)
INN = [(43.5, 114.2), (55.5, 103.6), (81.8, 129.2), (87.5, 123.), (94.5, 131.5), (77.5, 147.2)]
S1, S2, S3, S4 = rc(96., 142., -11.3, -1.8), rc(96., 103., -20., -11.3), rc(128.5, 143., -23.5, -11.3), rc(105., 117.5, -22.5, -15.5)
FOOT = [HALL, D4, D4E, D4L, D3, G1, G2, G3, G4, GA, GB, GN, WALLB, I1, I2, I3, C1, C2, C3, H1, H2, H3, H4, INN, S1, S2, S3, S4]
OLD = ('FitnessHall', 'FitnessRoof', 'Dorm3', 'Dorm4', 'DormStairs', 'GuestHouse', 'GuestHall', 'IntlCentre', 'IntlDorm', 'Innovation', 'Substation')


def build(c, E):
    M, coll = c.M, c.coll; [bpy.data.objects.remove(o) for o in list(coll.objects) if o.name.startswith(OLD)]
    M['wpink'] = mat_tile('WS_PinkTile', (.40, .335, .285), (.375, .31, .265), (.24, .20, .175), .60, .20, .008, .55, streak=.12, blotch=.14)
    M['wtan'] = mat_tile('WS_Tan', (.42, .355, .285), (.40, .34, .27), (.24, .20, .165), 1.2, .60, .010, .6, streak=.12, blotch=.12)
    M['wcop'] = mat_plain('WS_OrangeCoping', (.40, .20, .115), .7, var=.10); M['wlou'] = mat_tile('WS_RoofRib', (.055, .056, .058), (.068, .069, .070), (.018, .018, .018), .60, 60., .05, .7, streak=.05, blotch=.12)
    M['wsheet'] = mat_tile('WS_PaleSheet', (.40, .40, .385), (.375, .375, .36), (.18, .18, .17), 1.0, 60., .015, .55, streak=.12, blotch=.18); M['wred'] = mat_tile('WS_RedRoof', (.36, .105, .070), (.33, .095, .065), (.20, .06, .04), 1.0, 60., .02, .7, streak=.08, blotch=.16)
    fr, fd = M['fr'], M['fd']; r = np.random.default_rng(7101)
    def rows(wall, n, fl, z, w, h, pitch, glass='gw', mull=(2, 2), margin=1., ac=.0, zs=(0, .66, 1), frame=fr, deep=.14, plinth=.5, dark=None, top=None):
        """regular windows; `top` = coloured band under the roof"""
        def f(mb, P, L, z0, z1):
            m = max(1, int((L - 2 * margin - w) / pitch + 1e-6) + 1); of = (L - (m - 1) * pitch) / 2; ops = [dict(t=of + j * pitch, z=z0 + z + k * fl + h / 2, w=w, h=h, glass=M[glass], frame=frame, mull=mull, zs=list(zs) if mull[1] == len(zs) - 1 else None, deep=deep, fw=.06, sill=M['cop']) for k in range(n) for j in range(m)]
            facade(mb, P, 0, L, z0, z1, M[wall], ops, fr, dirt=E.stM)
            for o in ops:
                if r.random() < ac: c.acunit(mb, P, o['t'] + w / 2 - .85, o['z'] - h / 2 - .72)
            pbox(mb, P, 0, L, z0 - .3, z0 + plinth, 0, .05, M['plinth'], skip='B')
            if top: pbox(mb, P, 0, L, z1 - 1.1, z1 - .15, 0, .07, M[top], skip='LR')
        return f
    B = lambda name, q, h, sty, par=.8, top='rd', z0=0.: c.bld(name, q, h, sty, z0=z0, par=par, top=top, lean=False, stuff=0, reg=False)
    roof = MB('WS_RoofGear')
    def tower(q, z, h, mat='wtile', cop=.0): roof.prism(q, z, z + h, M[mat], M['rd']); roof.prism(inset(q, -.10), z + h, z + h + .12, M['cop'], M['rd'])
    def units(x, y, z, n, dx=1.3, big=True):
        for k in range(n): s = .85 if big else .45; roof.box(x + dx * k - s * .55, x + dx * k + s * .55, y - s * .55, y + s * .55, z, z + (1.6 if big else 1.), M['ac'], M['acg'])
    def louv(x0, x1, y0, y1, z, n):      # ridges of roof lights
        for k in range(n): a = y0 + (y1 - y0) * k / n; b = a + (y1 - y0) / n * .62; roof.face([(x0, a, z), (x1, a, z), (x1, b, z + .9), (x0, b, z + .9)], M['sky']); roof.face([(x1, b, z), (x0, b, z), (x0, b, z + .9), (x1, b, z + .9)], M['fr']); roof.face([(x0, b, z), (x0, a, z), (x0, b, z + .9)], M['fr']); roof.face([(x1, a, z), (x1, b, z), (x1, b, z + .9)], M['fr'])
    # ---- fitness hall: two dark ribbed slopes of different length, glazed step between them
    m = MB('FitnessHall'); (x0, y0), (x1, y1) = HALL[0], HALL[2]; yr = -171.5; ze, zb, zt = 6.6, 11.6, 13.5; zn = 6.3; prof = [(y0, 0), (y0, ze), (yr, zb), (yr, zt), (y1, zn), (y1, 0)]
    for x, s in ((x0, -1), (x1, 1)):
        q = [(x, y, z) for y, z in prof]; m.face(q[::-1] if s > 0 else q, M['ftile']); P, L = line((x, y1), (x, y0)) if s < 0 else line((x, y0), (x, y1)); u = lambda y: (y1 - y) if s < 0 else (y - y0); top = lambda y: ze + (zb - ze) * (y - y0) / (yr - y0) if y < yr else zt + (zn - zt) * (y - yr) / (y1 - yr)
        for y in np.arange(y0 + 2.2, y1 - 1, 3.0): pbox(m, P, u(y) - .04, u(y) + .04, .4, top(y) - .5, 0, .05, M['grey'])      # frame of the tile field
        for z in np.arange(2.2, 12., 1.9): ys = [y for y in np.arange(y0 + .3, y1 - .2, .2) if top(y) > z + .5]; ys and pbox(m, P, min(u(ys[0]), u(ys[-1])), max(u(ys[0]), u(ys[-1])), z - .04, z + .04, 0, .045, M['grey'])
        for (a, za), (b, zb_) in ((prof[1], prof[2]), (prof[3], prof[4])):      # white verge
            xa, xb = sorted((x - .35 * s, x + .12 * s)); v = [(xa, a, za - .35), (xb, a, za - .35), (xb, b, zb_ - .35), (xa, b, zb_ - .35)]; w = [(p[0], p[1], p[2] + .75) for p in v]
            m.face(w, M['cop']); [m.face([v[i], v[(i + 1) % 4], w[(i + 1) % 4], w[i]], M['cop']) for i in range(4)]; m.face(v[::-1], M['cop'])
        m.box(min(x - .35 * s, x + .12 * s), max(x - .35 * s, x + .12 * s), yr - .25, yr + .05, zb - .3, zt + .4, M['cop'])
    P, L = line((x1, y1), (x0, y1)); facade(m, P, 0, L, 0, zn, M['ftile'], [dict(t=t, z=3.2, w=3.6, h=2.6, glass=M['gt'], frame=fr, mull=(3, 2), zs=[0, .7, 1], deep=.14) for t in np.arange(16.5, L - 4, 6.)], fr); pbox(m, P, 0, L, zn - .1, zn + .3, -.4, .2, M['cop'])
    s1, s2 = math.hypot(yr - y0, zb - ze), math.hypot(y1 - yr, zt - zn); l = x1 - x0
    m.face([(x0, y0, ze), (x1, y0, ze), (x1, yr, zb), (x0, yr, zb)], M['wlou'], [(0, 0), (l, 0), (l, s1), (0, s1)]); m.face([(x1, y1, zn), (x0, y1, zn), (x0, yr - .5, zt + .15), (x1, yr - .5, zt + .15)], M['wlou'], [(0, 0), (l, 0), (l, s2), (0, s2)])
    P, L = line((x0, yr), (x1, yr)); facade(m, P, 0, L, zb - .1, zt, M['wtan'], [dict(t=2.6 + 5. * k, z=zb + .82, w=4.4, h=.95, glass=M['gd'], frame=fr, mull=(6, 1), deep=.10) for k in range(int((L - .4) / 5.))], fr); pbox(m, P, 0, L, zt - .5, zt + .15, 0, .5, M['wtan'])
    P, L = line((x0, y0), (x1, y0)); facade(m, P, 0, L, 5.3, ze, M['fd'], [], fr); pbox(m, P, 0, L, ze - .1, ze + .12, 0, .3, M['cop'])
    for a, b in ((x0 + .1, x0 + 23.), (x0 + 36., x1 - .1)): m.face([(a, -189.2, 5.86), (b, -189.2, 5.86), (b, y0 - .3, 6.25), (a, y0 - .3, 6.25)], M['wsheet'], [(0, 0), (b - a, 0), (b - a, 6), (0, 6)]); m.face([(a, -189.2, 5.3), (b, -189.2, 5.3), (b, -189.2, 5.86), (a, -189.2, 5.86)], M['cop'])
    for y, zz in ((-160., 0), (-151., 1), (-177.5, 2)):
        for x in np.arange(x0 + 6, x1 - 4, 8.5): z = zt + (zn - zt) * (y - yr) / (y1 - yr) if y > yr else ze + (zb - ze) * (y - y0) / (yr - y0); m.cyl(x, y, .16, .16, z - .1, z + .55, M['duct'], 10)
    m.build(coll)
    # ---- 青年园 3、4: white tile, long window bands with a unit under nearly every window
    cr = c.ribbon('wtile', 3.45, 5, 1.55, 1.1, m=1.15, margin=.5, z=.5, glass='gw', frame='fr', two=False, ac=.62); ce = c.punch('wtile', 3.45, 5, 3.6, 1.3, 1.5, z=.5); bl = c.blank('wtile')
    B('Dorm4', D4, 18.8, [cr, bl, cr, c.punch('wtile', 3.45, 5, 7., 1.3, 1.5, z=.5)]); B('Dorm4_East', D4E, 15.3, [c.ribbon('wtile', 3.45, 4, 1.55, 1.1, m=1.15, margin=.5, z=.5, glass='gw', frame='fr', two=False, ac=.5), c.punch('wtile', 3.45, 4, 5., 1.3, 1.5, z=.5), c.ribbon('wtile', 3.45, 4, 1.55, 1.1, m=1.15, margin=.5, z=.5, glass='gw', frame='fr', two=False), bl])
    B('Dorm4_Link', D4L, 16.2, [bl, c.punch('wtile', 3.45, 4, 3.4, 1.7, 1.6, z=.5, ac=.35), bl, c.punch('wtile', 3.45, 4, 3.4, 1.7, 1.6, z=.5, ac=.35)]); B('Dorm3', D3, 18.8, [cr, ce, cr, ce])
    zr = 18.0; tower(rc(-71.5, -60.5, -215.5, -205.2), zr, 4.0); tower(rc(-90.5, -86.5, -216., -205.2), zr, 3.4); tower(rc(-86., -82., -258.6, -252.9), zr, 3.2); tower(rc(-39., -35.5, -257.6, -252.9), zr, 3.2)
    c.solar(roof, -99., -73., -220., -214.8, zr, 2, slope=.75); c.solar(roof, -85.5, -73.5, -213.8, -206., zr, 3); c.solar(roof, -71., -61., -215., -205.7, zr + 4.12, 3); c.solar(roof, -69., -60.5, -220., -216., zr, 2); units(-58.6, -212., zr, 1); units(-54., -214., 14.5, 2, 2.4); roof.box(-59.5, -54., -264., -261., zr, zr + 1.6, M['white'], M['lbm'])
    q = rc(-55.9, -54.6, -209.6, -208.6); [roof.tube((-56.4, y, 14.5), (-56.4, y, 19.4), .04, M['galv'] if 'galv' in M else M['duct'], 6) for y in (-210.6, -209.9)]; [roof.tube((-56.4, -210.6, z), (-56.4, -209.9, z), .02, M['duct'], 4) for z in np.arange(15, 19.3, .35)]
    for x in np.arange(-80., -25., 9.): units(x, -262., zr, 2, 1.3, False)
    # ---- guest houses: pinkish tile, five storeys, solar racks
    w5 = rows('wpink', 5, 3.35, .95, 1.55, 1.5, 3.25, ac=.35); be = c.blank('wpink')
    for n_, q in (('A', G1), ('B', G2), ('C', G3), ('D', G4)): B('GuestHouse_' + n_, q, 17.6, [w5, be if n_ in 'AD' else rows('wpink', 5, 3.35, .95, 1.2, 1.5, 5.), w5, be])
    m = MB('GuestHouse_Stairs'); m.prism(GN, 0, 16.6, M['louv'], M['rd'])
    for q in (GA, GB):
        for i in range(4): P, L = line(q[i], q[(i + 1) % 4]); rows('wpink', 5, 3.35, 2.4, 1.6, 1.3, 5.)(m, P, L, 0, 21.) if i == 2 else facade(m, P, 0, L, 0, 21., M['wpink'], [], fr)
        m.prism(inset(q, -.25), 21., 21.3, M['cop'], M['rd'])
    m.prism(WALLB, 0, 17.0, M['white'], M['cop']); x = -138.2      # open landings between the pink wing and the white wall
    for k in range(1, 5): m.box(x, -136.6, -3., 4.4, 3.35 * k - .1, 3.35 * k + .05, M['cop'], bottom=True); pbox(m, line((x, -3.), (-136.6, -3.))[0], 0, 1.6, 3.35 * k, 3.35 * k + 1.0, -.1, 0, M['white'])
    m.build(coll); zr = 16.8
    c.solar(roof, -235.5, -221., -2.3, 11.5, zr, 5); c.solar(roof, -209., -196., -5.2, 3., zr, 4); c.solar(roof, -156., -139.2, -2.3, 5.2, zr, 3); units(-201., 6.4, zr, 8, 1.8); units(-168., 5., zr, 5, 1.7); units(-190., 7.2, zr, 5, 1.5)
    # ---- international centre and 留学生公寓: white, wide windows with four lights
    w3 = rows('white', 3, 3.75, 1.1, 2.7, 2.1, 3.5, mull=(4, 2)); B('IntlDorm_North', I1, 12.6, [w3, c.blank('white'), w3, c.blank('white')]); B('IntlDorm_Corner', I2, 12.4, [w3, w3, w3, c.blank('white')]); B('IntlDorm_East', I3, 12.8, [w3] * 4)
    c.solar(roof, -133., -111., -9.4, 3.5, 11.8, 5); c.solar(roof, -106., -98., -26., -12., 12.0, 5); tower(rc(-105.5, -99.5, -7.5, 1.5), 11.6, 4.6, 'white'); units(-104., -30., 12., 3, 2.); units(-104., -33., 12., 3, 2.)
    B('IntlCentre', C1, 12.6, [c.parts((1.3, c.blank('wcop')), (None, rows('white', 3, 3.75, 1.3, 2.7, 2.1, 3.7, mull=(4, 2)))), w3, w3, c.blank('white')]); m = MB('IntlCentre_Parts')
    def arched(q, z0, z1, rise, wall, sides, over=1.0):      # volume under a shallow barrel roof, axis north-south
        (a, b), (d, e) = q[0], q[2]
        for i in range(4): P, L = line(q[i], q[(i + 1) % 4]); facade(m, P, 0, L, z0, z1, M[wall], sides(L, i), fr)
        n = 10; X_ = [a - over + (d - a + 2 * over) * k / n for k in range(n + 1)]; Z_ = [z1 - .25 + rise * (1 - (2 * k / n - 1) ** 2) for k in range(n + 1)]
        for k in range(n): m.face([(X_[k], b - over, Z_[k] + .35), (X_[k + 1], b - over, Z_[k + 1] + .35), (X_[k + 1], e + over, Z_[k + 1] + .35), (X_[k], e + over, Z_[k] + .35)], M['wtan']); m.face([(X_[k], e + over, Z_[k]), (X_[k + 1], e + over, Z_[k + 1]), (X_[k + 1], b - over, Z_[k + 1]), (X_[k], b - over, Z_[k])], M['cop']); [m.face([(X_[i_], y, Z_[i_] + dz) for i_, dz in (((k, 0), (k + 1, 0), (k + 1, .35), (k, .35)) if y < b else ((k + 1, 0), (k, 0), (k, .35), (k + 1, .35)))], M['wcop']) for y in (b - over, e + over)]
        for x_, s in ((a - over, 1), (d + over, -1)): p = [(x_, b - over), (x_, e + over)][::s]; m.face([(*p[1], z1 - .25), (*p[0], z1 - .25), (*p[0], z1 + .1), (*p[1], z1 + .1)], M['wcop'])
        for y, f_ in ((b, 1), (e, -1)): pts = [(a + (d - a) * k / n, y, z1 + rise * (1 - (2 * k / n - 1) ** 2) * .92) for k in range(n + 1)]; m.face(([(a, y, z1 - .01), (d, y, z1 - .01)] + pts[::-1])[::f_], M[wall])
    arched(rc(-111.5, -97.5, -50.8, -38.2), 11.8, 15.4, 1.0, 'white', lambda L, i: [dict(t=L / 2, z=13.9, w=L * .72, h=1.7, glass=M['gw'], frame=fr, mull=(max(3, round(L * .72 / .9)), 2), zs=[0, .62, 1], deep=.12)] if i in (0, 3) else [])
    arched(C3, 0, 11.0, .8, 'white', lambda L, i: [dict(t=L / 2, z=8.9, w=L * .74, h=3.2, glass=M['gb'], frame=fr, mull=(4, 4), deep=.12)] if i == 0 else [], .8)
    low = lambda mb, P, L, z0, z1: (facade(mb, P, 0, L, z0, z1, M['white'], [dict(t=2.1 + 3.25 * k, z=z, w=2.7, h=h, glass=M['gb'], frame=fr, mull=(3, 2), zs=[0, .7, 1], deep=.2) for k in range(int((L - .8) / 3.25)) for z, h in ((2.0, 2.7), (5.3, 2.2))], fr), pbox(mb, P, 0, L, z1 - 1.5, z1 - .1, 0, .12, M['wcop'], skip='LR'))
    B('IntlCentre_Low', C2, 8.2, [low, c.blank('white'), low, c.blank('white')], par=.35); units(-143.5, -42., 7.85, 4, 1.7); units(-136., -42., 7.85, 4, 1.7); units(-126.5, -41., 11.8, 3, 1.9, False); units(-120., -41., 11.8, 3, 1.9, False)
    x, y, z = -101., -44.5, 16.7      # satellite dish
    d = np.array([.25, -.72, .65]); d /= np.linalg.norm(d); a = np.cross(d, (0, 0, 1)); a /= np.linalg.norm(a); b = np.cross(a, d); o = np.array([x, y, z + 1.5]); ring = lambda q_, s, n=18: [tuple(o + (a * math.cos(t) + b * math.sin(t)) * q_ + d * s) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]; R0, R1, R2 = ring(.05, 0), ring(.9, .16), ring(1.7, .6)
    for A_, B_ in ((R0, R1), (R1, R2)):
        for i in range(18): j = (i + 1) % 18; m.face([A_[i], A_[j], B_[j], B_[i]], M['white']); m.face([B_[i], B_[j], A_[j], A_[i]], M['white'])
    m.tube((x, y, z - .3), tuple(o), .12, M['white'], 8); m.tube(tuple(o), tuple(o + d * 1.5), .03, M['fr'], 5)
    P, L = line((-116.6, -51.5), (-112.4, -51.5)); pbox(m, P, 0, L, 3.0, 3.4, 0, 2.8, M['wcop']); [pbox(m, P, t - .16, t + .16, 0, 3.0, 2.3, 2.62, M['white']) for t in (.3, L - .3)]; pbox(m, P, .5, L - .5, .15, 2.8, .02, .10, M['gd']); [pbox(m, P, t - .04, t + .04, .15, 2.8, .1, .16, fr) for t in np.linspace(.5, L - .5, 4)]; pbox(m, P, 0, L, 0, .15, 0, 2.9, E.granite, skip='B'); m.build(coll)
    # ---- halls of the guest house: red roof, open portico, two-storey wing, dining hall with roof lights
    B('GuestHall_Red', H1, 8.6, [c.blank('wpink')] * 4, par=.5); m = MB('GuestHall_Parts'); q = inset(H1, .5); c.gable(m, [q[0], q[1], q[2], q[3]], 8.15, 1.0, 'wred', 0., 'wpink')
    (x0, y0), (x1, y1) = H2[0], H2[2]; z = 8.6; m.box(x0, x1, y0, y1, z - .9, z, M['wtan'], M['rd'], bottom=True); m.box(x0 + 3.2, x1 - 3.4, y0 + 1.4, y0 + 4.6, z, z + .25, M['white'], M['sky'])
    P, L = line((x0, y1), (x0, y0)); facade(m, P, 0, L, 0, z - .9, M['wtan'], [], fr); [pbox(m, P, t - .16, t + .16, 0, z - .9, 0, .22, M['wtan'], skip='B') for t in np.arange(.4, L, .8)]; P, L = line((x0 + .5, y0), (x0 + .5, y1)); facade(m, P, 0, L, 0, z - .9, M['wtan'], [], fr)
    for x, y in ((x1 - .6, y0 + .6), (x1 - .6, y0 + 9.)): m.box(x - .45, x + .45, y - .45, y + .45, 0, z - .9, M['wtan'])
    P, L = line((x0 + .5, y0 + 11.), (x1, y0 + 11.)); facade(m, P, 0, L, 0, z - .9, M['wpink'], [dict(t=L / 2, z=3.4, w=9.6, h=5.8, glass=M['gb'], frame=fr, mull=(6, 3), deep=.2)], fr); P, L = line((x1, y0 + 11.), (x1, y1)); facade(m, P, 0, L, 0, z - .9, M['wpink'], [], fr); P, L = line((x1, y1), (x0, y1)); facade(m, P, 0, L, 0, z - .9, M['wpink'], [], fr)
    m.cyl(-203., -36., 2.1, 2.1, 0, 10.2, M['white'], 24, top=M['cop']); m.box(-200.6, -194.2, -40.6, -31.5, 0, 10.6, M['wsheet'], M['white']); m.box(-217., -197., -17., -12.5, 0, 3.2, M['wtan'], M['rd']); m.box(-174.4, -168.5, -19.5, -1.1, 0, 5., M['wpink'], M['rd'])
    def front(mb, P, L, z0, z1):
        n = int((L - 1.6) / 2.05); facade(mb, P, 0, L, z0, z1, M['wpink'], [dict(t=1.6 + 2.05 * k, z=6.5, w=1.5, h=1.3, glass=M['gd'], frame=fr, mull=(2, 1), deep=.14) for k in range(n)] + [dict(t=2.4 + 3.9 * k, z=2.1, w=2.6, h=1.6, glass=M['gd'], frame=fr, mull=(3, 1), deep=.14) for k in range(int((L - 1.2) / 3.9))], fr); pbox(mb, P, 3., L - 4., 4.0, 5.1, 0, .10, M['louv'])
    B('GuestHall_Office', H3, 8.6, [front, c.blank('wpink'), front, c.blank('wpink')], par=.5); wide = lambda mb, P, L, z0, z1: (facade(mb, P, 0, L, z0, z1, M['wpink'], [dict(t=2.6 + 4.1 * k, z=6.4, w=3.1, h=1.7, glass=M['gd'], frame=fd, mull=(3, 1), deep=.2) for k in range(int((L - 1.) / 4.1))] + [dict(t=2.6 + 4.1 * k, z=2.2, w=3.1, h=1.9, glass=M['gd'], frame=fd, mull=(3, 1), deep=.3) for k in range(int((L - 1.) / 4.1))], fr), pbox(mb, P, 0, L, 7.5, 7.9, 0, .10, M['wtan'], skip='LR'))
    B('GuestHall_Dining', H4, 9.0, [wide] * 4, par=.5); m.build(coll); louv(-207.5, -196., -54.5, -42.5, 8.6, 5); louv(-175., -163.5, -41.5, -30.5, 8.5, 4); units(-190.5, -43.5, 8.1, 7, 1.4, False)
    # ---- 协同创新中心: five storeys, L-shaped, lower strip at the south-west end
    w = c.punch('white', 3.5, 5, 3.0, 2.1, 1.7, ac=.12, mull=(2, 1)); B('Innovation', INN, 18.4, [w, w, w, w, w, w]); units(76., 128., 17.6, 3, 1.6); units(88., 129., 17.6, 2, 1.6, False); a, b = np.array(INN[0]), np.array(INN[1]); u = np.array(INN[5]) - a; u /= np.linalg.norm(u); P, L = line(tuple(b + u * 4.), tuple(a + u * 4.)); pbox(roof, P, .3, L - .3, 17.5, 18.9, -.25, 0, M['white'])
    # ---- 东配电房: U plan with two blue roofs
    sm = c.punch('beige', 4., 1, 5.6, 1.6, 1.5, sill=2.4); B('Substation', S1, 6.2, sm, par=.4); B('Substation_W', S2, 5.0, sm, par=.4); m = MB('Substation_Blue')
    for i in range(4): P, L = line(S3[i], S3[(i + 1) % 4]); c.punch('yel', 4., 1, 4.6, 1.8, 1.8, stains=False)(m, P, L, 0, 5.2)
    c.gable(m, [S3[3], S3[0], S3[1], S3[2]], 5.2, 1.7, 'bmet', .4, 'yel'); m.prism(S4, 0, 3.4, M['beige']); c.gable(m, S4, 3.4, 1.2, 'bmet', .4, 'beige'); m.build(coll)
    roof.build(coll); print('campus_ws: west side rebuilt', flush=True)


def clear():
    """plants, cars and people the scatter left inside the new outlines"""
    n = 0; X = [(min(p[0] for p in f), max(p[0] for p in f), min(p[1] for p in f), max(p[1] for p in f), inset(f, -.7)) for f in FOOT]
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.data.users < 2 or o.name.startswith('Grass'): continue
        x, y = o.matrix_world.translation[:2]; k = 2.9 if o.data.name[:2] in ('CG', 'CB', 'CP', 'CC', 'CM') else 0.
        if any(a - k - 1 < x < b + k + 1 and c_ - k - 1 < y < d + k + 1 and (inside((x, y), g) or (k and inside((x, y), inset(f, -k)))) for (a, b, c_, d, g), f in zip(X, FOOT)): bpy.data.objects.remove(o); n += 1
    for o in list(bpy.data.objects):      # crown inside the south wall of dormitory 2
        if o.type == 'MESH' and o.data.name[:2] == 'CB' and math.dist(o.matrix_world.translation[:2], (72., -267.2)) < 1.: bpy.data.objects.remove(o); n += 1
    print('campus_ws: cleared', n, flush=True)


def cameras(E):
    for n, a, b, l, r, ev in (('Campus_WestAir', (-150, -186, 62), (-166, -26, 4), 30, (1500, 1000), 0.), ('Campus_IntlCentre', (-138.5, -84, 6.), (-120, -46, 7.5), 25, (1500, 1000), .2), ('Campus_FitnessAir', (-12, -246, 50), (-76, -176, 6), 32, (1500, 1000), 0.)):
        E.look(n, a, b, l, r); o = bpy.data.objects.get(n)
        if o and ev: o['ev'] = ev
