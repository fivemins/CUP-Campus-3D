# Geology Building (地质楼): one building, three staggered blocks. TRUE metres, scene frame, lean=False.
# Plan: satellite roof outline; heights and storeys: joint camera solve of BV16G4y1Z7oD_0130/_0140/_0146 and BV1Ke4y1s7Bp_0062
# (window rows land on a 3.86 m storey, core 11 storeys, wings 10). The building is point symmetric about CEN: the east wing sits
# north of the core centre, the west wing south of it. The west wing and the west face of the core are therefore turned copies of
# the east side (their south faces were checked against BV1Ke4y1s7Bp_0062; the north face of the west wing is partly hidden: inferred).
import math
import numpy as np
from kit2 import *
from kit import line, arc
from campus_b import rc, inset

FL = 3.86                                      # storey height
CEN = (8.7, -399.9)                            # centre of symmetry
CX0, CX1, CY0, CY1 = -3.6, 21.0, -420.8, -379.0      # core
SX0, SX1, SLOT = 4.95, 12.45, 3.8              # glazed slot in the north and south face
WX1, WY0, WY1 = 53.4, -400.3, -383.7           # east wing
BAYS, BD = ((29.2, 36.6), (45.7, 53.4)), 2.1   # projecting window bays, both long sides
QX0, QX1, QY0, QY1 = 46.4, 56.5, -395.2, -389.5      # end bay with paired windows, carried above the roof
HC, HW, HB, HQ, HP = 43.7, 40.1, 35.96, 43.0, 47.5   # core, wing, bay, end bay, penthouse
FACADE_TEXT = '油气资源与探测国家重点实验室'      # as seen on the wall in both videos; the lab has since been renamed (indoor sign), no picture shows new wall letters


def turn(p): return (2 * CEN[0] - p[0], 2 * CEN[1] - p[1])
def _w(poly): return [turn(p) for p in poly]


CORE = rc(CX0, CX1, CY0, CY1)
EAST = rc(CX1, WX1, WY0 - BD, WY1 + BD)
EBOX = rc(WX1, QX1, QY0, QY1)
STAIR = rc(CX1, CX1 + 1.6, -411.1, -407.6)
LINK = rc(-21.3, CX0, -399.5, -386.5)          # two-storey link between the core and the lecture hall
ANNEX = [(-21.0, -387.5), (-22.6, -368.6), (-28.6, -368.6), (-24.8, -387.5)]      # two-storey foyer, entrance on its east side
SHED = rc(23.8, 88.2, -417.4, -402.3)          # white-roofed single-storey shed along the south side


def _circle(a, b, c):
    A = np.array([[b[0] - a[0], b[1] - a[1]], [c[0] - a[0], c[1] - a[1]]]) * 2
    q = [b[0] ** 2 + b[1] ** 2 - a[0] ** 2 - a[1] ** 2, c[0] ** 2 + c[1] ** 2 - a[0] ** 2 - a[1] ** 2]
    x, y = np.linalg.solve(A, q); return float(x), float(y), math.dist((x, y), a)


HA, HM, HD = (-28.6, -368.6), (-40.4, -375.2), (-45.4, -383.2)      # lecture hall: curved wall from HA (north) to HD (west)
HCX, HCY, HR = _circle(HA, HM, HD)
_ang = lambda p: math.atan2(p[0] - HCX, -(p[1] - HCY)) % (2 * math.pi)       # same zero and direction as kit.arc
A0, A1 = _ang(HA), _ang(HD)                    # north .. west, increasing
_on = lambda a, r=HR: (HCX + r * math.sin(a), HCY - r * math.cos(a))
CHORD = [HA, (-24.6, -386.6), (-29.8, -391.4), (-43.3, -388.2), HD]
HALL = [_on(a) for a in np.linspace(A0, A1, 14)] + CHORD[3:0:-1]
RING0, RING1 = HR + 2.4, HR + 3.6              # free-standing curved beam on piers in front of the curved wall

FOOT = [CORE, EAST, _w(EAST), EBOX, _w(EBOX), STAIR, _w(STAIR), LINK, ANNEX, HALL, SHED]
ENTRY = rc(3.6, 13.8, -379.0, -374.6)          # glass porch, canopy and steps


def mats(M):
    if 'geotile' in M: return M
    t, p = mat_tile, mat_plain
    M['geotile'] = t('GeoWallTile', (.475, .452, .420), (.450, .428, .397), (.345, .328, .302), .30, .10, .006, .42, .5, streak=.05, blotch=.05)
    M['geobit'] = t('GeoBitumen', (.036, .037, .040), (.033, .034, .037), (.020, .020, .022), 1.0, 9.0, .02, .92, streak=0, blotch=.25)
    next(n for n in M['geobit'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = .12      # felt, no sheen against the sun
    M['geowin'] = mat_glass('GeoWinGlass', (.020, .028, .032), (.22, .23, .22), .30, .035)
    M['geocurt'] = mat_glass('GeoSlotGlass', (.010, .016, .018), (.045, .06, .065), .25, .02, .1)
    M['geowhite'] = p('GeoWhiteFrame', (.66, .67, .67), .38, .2, var=.05)
    M['geoblue'] = p('GeoHallRoof', (.44, .55, .62), .34, .35, var=.06)
    M['geovent'] = p('GeoVentGreen', (.025, .23, .15), .42, .2, var=.12)
    M['geoshed'] = p('GeoShedRoof', (.50, .52, .54), .42, .35, var=.08)
    M['geogold'] = p('GeoLetterGold', (.42, .31, .15), .40, .55, var=.05)
    M['geoawn'] = p('GeoAwning', (.12, .30, .46), .5, var=.05)
    return M


def _roof(m, poly, h, par, M, bit=True):
    q = inset(poly, .28); o = inset(poly, -.05); zr = h - par; n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        m.face([(*o[i], h), (*o[j], h), (*q[j], h), (*q[i], h)], M['cop'])
        m.face([(*o[i], h - .12), (*o[j], h - .12), (*o[j], h), (*o[i], h)], M['cop'])
        m.face([(*q[j], zr), (*q[i], zr), (*q[i], h), (*q[j], h)], M['geobit'])
    m.face([(*p, zr) for p in q], M['geobit'] if bit else M['rg'])
    return zr


def _win(M, t, z, w, h, n=2, deep=.2, **k):
    return dict(t=t, z=z, w=w, h=h, glass=M['geowin'], frame=M['geowhite'], mull=(n, 2), zs=[0, .70, 1], deep=deep, sill=M['cop'], **k)


def _wing(name, T, M, E, coll):
    """east wing; T places it (identity) or turns it into the west wing"""
    m = MB(name); L4 = lambda a, b: line(T(a), T(b)); rows = [2.1 + FL * k for k in range(9)]; wall = M['geotile']
    for south in (0, 1):
        y = WY0 if south else WY1; s = -1 if south else 1
        X = (lambda t: CX1 + t) if south else (lambda t: WX1 - t); tx = (lambda x: x - CX1) if south else (lambda x: WX1 - x)
        P, L = L4((CX1, y), (WX1, y)) if south else L4((WX1, y), (CX1, y)); ops = []
        gaps = ((CX1, BAYS[0][0]), (BAYS[0][1], BAYS[1][0]))
        for a, b in gaps:
            w = (b - a - .9) / 2; c = (a + b) / 2
            for z in rows: ops += [_win(M, tx(c + e * (w / 2 + .15)), z, w, 2.0, 4, .28) for e in (-1, 1)]
            ops += [_win(M, tx(c + e * 1.35), 36.85, .62, 1.9, 1) for e in (-1.5, -.5, .5, 1.5)]
        for a, b in BAYS: ops += [_win(M, tx((a + b) / 2 + e * 1.0), 36.95, 1.75, 1.5) for e in (-1, 1)]
        facade(m, P, 0, L, 0, HW, wall, ops, wall, dirt=E.stM)
        for a, b in gaps:      # continuous sills and lintels between the bays, slim pier in the middle
            t0, t1 = sorted((tx(a), tx(b))); t0, t1 = t0 + .02, t1 - .02
            for z in rows: pbox(m, P, t0, t1, z - 1.42, z - 1.04, 0, .42, wall); pbox(m, P, t0, t1, z + 1.04, z + 1.20, 0, .30, wall)
            tm = (t0 + t1) / 2; pbox(m, P, tm - .15, tm + .15, 0, 34.4, 0, .16, wall)
        for t in np.linspace(3.2, L - 3.2, 5): pbox(m, P, t - .22, t + .22, HW - .55, HW + .16, 0, .16, M['cop'])      # rainwater heads
        for a, b in BAYS:
            yf = y + s * BD; e = [(a, y), (a, yf), (b, yf), (b, y)] if south else [(b, y), (b, yf), (a, yf), (a, y)]
            for i in range(3):
                Q, l = L4(e[i], e[i + 1]); o = [_win(M, l / 2 + q * 1.02, z, 1.75, 1.85) for z in rows for q in (-1, 1)] if i == 1 else []
                facade(m, Q, 0, l, 0, HB, wall, o, wall, dirt=E.stM)
            Q, l = L4(e[1], e[2])
            m.face([Q(0, HB - .35, 0), Q(l, HB - .35, 0), Q(l, HB - .35, -BD), Q(0, HB - .35, -BD)], M['geobit'])
            for t in (0., l - .32):      # raking side cheeks above the bay
                for q in (t, t + .32): f = [Q(q, HB, 0), Q(q, HB, -BD), Q(q, HB + 1.15, -BD), Q(q, HB + .12, 0)]; m.face(f if q == t else f[::-1], wall)
                m.face([Q(t, HB + .12, 0), Q(t + .32, HB + .12, 0), Q(t + .32, HB + 1.15, -BD), Q(t, HB + 1.15, -BD)], M['cop']); m.face([Q(t, HB, 0), Q(t + .32, HB, 0), Q(t + .32, HB + .12, 0), Q(t, HB + .12, 0)], wall)
            m.face([Q(l, HB, -.2), Q(0, HB, -.2), Q(0, HB - .35, -.2), Q(l, HB - .35, -.2)], M['geobit']); m.face([Q(0, HB, 0), Q(l, HB, 0), Q(l, HB, -.2), Q(0, HB, -.2)], M['cop'])
            for z in (.30, .55): m.tube(Q(.3, HB + z, -.12), Q(l - .3, HB + z, -.12), .022, M['fd'], 5)
            for t in np.linspace(.4, l - .4, 6): m.tube(Q(t, HB, -.12), Q(t, HB + .55, -.12), .018, M['fd'], 5)
    # end wall with the taller window bay
    for a, b in (((WX1, WY0), (WX1, QY0)), ((WX1, QY1), (WX1, WY1))): P, L = L4(a, b); facade(m, P, 0, L, 0, HW, wall, [], wall)
    e = [(QX0, QY0), (QX1, QY0), (QX1, QY1), (QX0, QY1)]
    for i in range(4):
        P, L = L4(e[i], e[(i + 1) % 4]); z0 = 0 if i < 3 else HW - 1.2
        o = [w for k in range(11) for w in (_win(M, 1.62, 2.1 + FL * k, 2.2, 1.9, 3), _win(M, 4.20, 2.1 + FL * k, 1.65, 1.9))] if i == 1 else []
        facade(m, P, 0, L, z0, HQ, wall, o, wall, dirt=E.stM)
        if i == 1:
            for k in range(1, 11): pbox(m, P, 0, L, FL * k + .02, FL * k + .12, 0, .06, wall)
    zr = _roof(m, [T(p) for p in rc(CX1, WX1, WY0, WY1)], HW, 1.2, M); _roof(m, [T(p) for p in rc(QX0, QX1, QY0, QY1)], HQ, .35, M)
    # rooftop: turbine vents, soil pipes
    vents = ((22.6, -390.6), (22.6, -394.6), (44.6, -398.2), (46.0, -399.2)) if T((0, 0)) == (0, 0) else ((28., -396.), (30., -396.), (28., -390.), (30., -390.), (37., -396.5), (39., -396.5), (37.5, -391.), (39.5, -391.), (47., -398.6), (49., -398.6))
    for x, y in vents:
        x, y = T((x, y)); m.box(x - .42, x + .42, y - .42, y + .42, zr, zr + .55, M['geovent']); m.cyl(x, y, .30, .30, zr + .55, zr + .85, M['geovent'], 10); m.cyl(x, y, .62, .16, zr + .85, zr + 1.15, M['geovent'], 12); m.cyl(x, y, .40, .06, zr + 1.15, zr + 1.45, M['geovent'], 12)
    for x, y in ((28., -392.), (34., -391.5), (40., -392.5)): x, y = T((x, y)); m.cyl(x, y, .07, .07, zr, zr + .55, M['geowhite'], 8); m.cyl(x, y, .13, .13, zr + .5, zr + .6, M['geowhite'], 8)
    m.build(coll)


def _core(M, E, coll, lettering):
    m = MB('GeologyCore'); wall = M['geotile']
    for south in (0, 1):
        T = turn if south else (lambda p: p); L4 = lambda a, b: line(T(a), T(b))
        # solid shafts either side of the slot
        for a, b in ((CX1, SX1), (SX0, CX0)):
            P, L = L4((a, CY1), (b, CY1)); c = L / 2 - .1; ops = [_win(M, c + e * 1.47, 41.0, .75, 1.9, 1) for e in (-1.5, -.5, .5, 1.5)]
            ops += [dict(_win(M, c + e * 1.42, 3.05 + FL * k, 2.45, 2.65, 3), zs=[0, .32, 1]) for k in range(3) for e in (-1, 1)]
            facade(m, P, 0, L, 0, HC, wall, ops, wall, dirt=E.stM); pbox(m, P, .15, L - .15, 39.72, 39.86, 0, .10, M['cop']); pbox(m, P, .15, L - .15, 12.35, 12.55, 0, .06, M['cop'])
            pbox(m, P, 0, L, -.1, .85, 0, .06, M['plinth'], skip='B')
        for a, b in (((SX1, CY1), (SX1, CY1 - SLOT)), ((SX0, CY1 - SLOT), (SX0, CY1))): P, L = L4(a, b); facade(m, P, 0, L, 0, HC, wall, [], wall)
        P, L = L4((SX1, CY1 - SLOT), (SX0, CY1 - SLOT))      # t: 0 east .. 7.5 west
        m.face([P(0, 0, 0), P(L, 0, 0), P(L, HC, 0), P(0, HC, 0)], M['geocurt'])
        for k in range(1, 12):
            z0, z1 = FL * k, min(FL * (k + 1), HC)
            for i in range(6): m.face([P(L * i / 6 + .04, z0 + .55, .03), P(L * (i + 1) / 6 - .04, z0 + .55, .03), P(L * (i + 1) / 6 - .04, z1 - .06, .03), P(L * i / 6 + .04, z1 - .06, .03)], M['geocurt'])
            pbox(m, P, 0, L, z0 - .32, z0 + .36, 0, .75, wall)
        for i in range(7): t = min(max(L * i / 6, .04), L - .04); pbox(m, P, t - .035, t + .035, 0, HC - .1, 0, .10, M['geowhite'])
        for z in (HC - 1.5, *(FL * k + 2.6 for k in range(3, 11))): pbox(m, P, 0, L, z - .03, z + .03, 0, .09, M['geowhite'])
        F, L = L4((SX1, CY1), (SX0, CY1)); south or pbox(m, F, 0, L, HC - .75, HC, -.55, -.1, wall)
        # bowed balcony of the third storey inside the slot
        cx, cy = (SX0 + SX1) / 2, CY1 - SLOT; rx, ry = (SX1 - SX0) / 2 - .02, SLOT + .35; U = lambda a, z, f=1.: (*T((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a))), z); N = 16; aa = np.linspace(0, math.pi, N + 1)
        for a, b in zip(aa, aa[1:]):
            for z0, z1, f, mt in ((9.7, 10.75, 1., wall), (10.75, 11.95, .97, M['geowin']), (11.95, 13.3, 1., wall)): m.face([U(a, z0, f), U(b, z0, f), U(b, z1, f), U(a, z1, f)], mt)
            for z, f0, f1, mt in ((10.75, .97, 1., M['cop']), (13.3, .94, 1., M['cop'])): m.face([U(a, z, f0), U(a, z, f1), U(b, z, f1), U(b, z, f0)], mt)
            m.face([U(b, 13.3, .94), U(a, 13.3, .94), U(a, 12.75, .94), U(b, 12.75, .94)], M['geobit'])
        m.face([U(a, 12.75, .94) for a in aa], M['geobit']); m.face([U(a, 9.7) for a in aa[::-1]], wall)
        for a in aa[::2]: m.tube(U(a, 10.75, .985), U(a, 11.95, .985), .035, M['geowhite'], 5)
        # flank: single windows, glazed stair shaft, paired windows (north part), wall above the wing roof
        P, L = L4((CX1, WY0), (CX1, CY1)) if south else L4((CX1, CY0), (CX1, WY0))
        if not south: _flank(m, P, L, M, E)
    P, L = line(turn((CX1, CY0)), turn((CX1, WY0))); _flank(m, P, L, M, E)
    for T in ((lambda p: p), turn):
        P, L = line(T((CX1, WY0)), T((CX1, CY1))); o = [_win(M, 2.6, 41.4, 2.0, 1.2), dict(t=8.4, z=40.05, w=.95, h=2.2, glass=M['fd'], frame=M['geowhite'], mull=(1, 1), deep=.12)]; facade(m, P, 0, L, 0, HC, wall, o, wall)
        q = [P(1.3, 42.35, .02), P(3.9, 42.35, .02), P(3.9, 42.05, .85), P(1.3, 42.05, .85)]; m.face(q, M['geoawn']); m.face(q[::-1], M['geoawn'])
    out = [(CX0, CY0), (17.4 - SX1, CY0), (17.4 - SX1, CY0 + SLOT), (17.4 - SX0, CY0 + SLOT), (17.4 - SX0, CY0), (CX1, CY0), (CX1, CY1), (SX1, CY1), (SX1, CY1 - SLOT), (SX0, CY1 - SLOT), (SX0, CY1), (CX0, CY1)]
    zr = _roof(m, out, HC, .6, M)
    # penthouse with a round window to the north and south
    px0, px1, py0, py1 = 1.95, 15.45, -408.9, -391.0; e = rc(px0, px1, py0, py1)
    for i in range(4):
        P, L = line(e[i], e[(i + 1) % 4]); facade(m, P, 0, L, zr, HP, wall, [dict(t=9.3, z=zr + 1.25, w=1.0, h=2.2, glass=M['fd'], frame=M['geowhite'], mull=(1, 1), deep=.1)] if i == 1 else [], wall)
        if i in (0, 2):
            R = lambda r, d: [P(L / 2 + r * math.cos(a), 45.35 + r * math.sin(a), d) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
            m.face(R(1.02, .02), M['fd']); m.face(R(.88, .035), M['geowin'])
            for q in (-.28, .28): pbox(m, P, L / 2 + q - .04, L / 2 + q + .04, 44.5, 46.2, .03, .08, M['geowhite']); pbox(m, P, L / 2 - .85, L / 2 + .85, 45.35 + q - .04, 45.35 + q + .04, .03, .08, M['geowhite'])
    _roof(m, e, HP, .3, M)
    for x, y in ((3.6, -393.), (13.8, -393.)): m.box(x - .42, x + .42, y - .42, y + .42, HP - .3, HP + .3, M['geovent']); m.cyl(x, y, .62, .14, HP + .5, HP + .9, M['geovent'], 12); m.cyl(x, y, .28, .28, HP + .3, HP + .5, M['geovent'], 10)
    # white duct running up from the wing roofs over the parapet (BV1Ke4y1s7Bp_0062)
    for T in ((lambda p: p), turn): a = [(*T(p), z) for p, z in (((21.9, -399.2), 38.9), ((21.9, -399.2), 44.3), ((19.6, -399.2), 44.3), ((19.6, -399.2), zr))]; [m.tube(p, q, .32, M['geowhite'], 10) for p, q in zip(a, a[1:])]
    # entrance: sign above the canopy, glass porch, canopy on white steel ribs, steps
    P, L = line((SX1, CY1), (SX0, CY1)); tm = L / 2
    pbox(m, P, 0, L, 5.0, 5.55, -SLOT, -.6, wall); lettering(E, P, tm, 6.15, -.35, '地质楼', 1.45, M['mottored'], coll, 'simhei.ttf', 1.25, .12)
    pbox(m, P, -1.2, L + 1.2, 4.72, 4.80, 0, 3.3, M['gw'])
    for t in np.linspace(-1.2, L + 1.2, 7): pbox(m, P, t - .05, t + .05, 4.54, 4.72, 0, 3.3, M['geowhite'])
    for d in (.06, 1.65, 3.24): pbox(m, P, -1.2, L + 1.2, 4.56, 4.72, d - .06, d + .06, M['geowhite'])
    Q, l = line((SX1 + .1, CY1 + 1.9), (SX0 - .1, CY1 + 1.9)); m.face([Q(0, .45, 0), Q(l, .45, 0), Q(l, 4.54, 0), Q(0, 4.54, 0)], M['gd'])
    for t in (0, 1.5, 3.05, l / 2, l - 3.05, l - 1.5, l): pbox(m, Q, t - .05, t + .05, .45, 4.54, -.04, .08, M['geowhite'])
    for z in (.50, 2.95, 4.48): pbox(m, Q, 0, l, z - .05, z + .05, -.04, .08, M['geowhite'])
    for x in (SX0 - .1, SX1 + .1): m.box(x - .03, x + .03, CY1, CY1 + 1.9, .45, 4.54, M['gd'])
    m.box(SX0 - 1.0, SX1 + 1.0, CY1, CY1 + 3.0, -.05, .45, E.granite)
    for k in range(2): m.box(SX0 - 1.0, SX1 + 1.0, CY1 + 3.0 + .34 * k, CY1 + 3.34 + .34 * k, -.05, .30 - .15 * k, E.granite)
    # emblem and vertical inscription on the western shaft
    P, L = line((SX0, CY1), (CX0, CY1)); t = L / 2 - .5
    for r, d, mt in ((1.15, .06, 'geogold'), (.95, .09, 'geowhite')): m.face([P(t + r * math.cos(a), 37.75 + r * math.sin(a), d) for a in np.linspace(0, 2 * math.pi, 32, endpoint=False)], M[mt])
    for z in (37.25, 37.65, 38.05): pbox(m, P, t - .72, t + .72, z - .07, z + .07, .09, .12, M['geogold'])      # simplified emblem
    lettering(E, P, t, 35.4, .03, FACADE_TEXT, 1.12, M['geogold'], coll, 'STXINGKA.TTF', 1.0, .06, vert=True, gap=1.17)
    m.build(coll)


def _flank(m, P, L, M, E):
    """part of the core's long side that is free of the wing; t runs from the free corner towards the wing"""
    wall = M['geotile']; ops = [_win(M, 5.9, 2.1 + FL * k, 1.0, 1.5) for k in range(2, 11)] + [_win(M, t, 2.1 + FL * k, .85, 1.5, 1) for k in range(2, 11) for t in (16.6, 17.75)]
    facade(m, P, 0, L, 0, HC, wall, ops, wall, dirt=E.stM)
    a, b, d = 9.7, 13.2, 1.6      # stair shaft
    for q in ((a, a + .35), (b - .35, b)): pbox(m, P, *q, 0, 43.4, 0, d, wall)
    pbox(m, P, a, b, 42.9, 43.4, 0, d, wall); m.face([P(a + .35, 0, d - .3), P(b - .35, 0, d - .3), P(b - .35, 42.9, d - .3), P(a + .35, 42.9, d - .3)], wall)
    for k in range(11):
        z = 2.4 + FL * k; q = d - .28; m.face([P(a + .5, z - 1.25, q), P(b - .5, z - 1.25, q), P(b - .5, z + 1.05, q), P(a + .5, z + 1.05, q)], M['geowin'])
        for t in (a + .5, (a + b) / 2, b - .5): pbox(m, P, t - .035, t + .035, z - 1.25, z + 1.05, q, q + .05, M['geowhite'])
        for zz in (z - 1.25, z + .35, z + 1.05): pbox(m, P, a + .5, b - .5, zz - .035, zz + .035, q, q + .05, M['geowhite'])


def _hall(M, E, coll):
    """fan-shaped lecture hall west of the core: two-storey foyer and link, curved wall, pale blue metal roof, free-standing curved beam"""
    m = MB('GeologyHall'); wall = M['geodrum']; h2 = 9.2
    # link to the core
    for i, (a, b) in enumerate(zip(LINK, LINK[1:] + LINK[:1])):
        if i == 1: continue
        P, L = line(a, b); facade(m, P, 0, L, 0, h2, wall, [_win(M, t, z, 1.9, 1.9) for z in (2.4, 6.6) for t in np.arange(2.2, L - 1.5, 3.6)] if i == 2 else [], wall, dirt=E.stM)
    zr = _roof(m, LINK, h2, .7, M)
    for x in np.arange(-19.5, -6, 1.9):
        for y in (-389.5, -392.5, -395.5): m.box(x, x + 1.1, y, y + .5, zr + .1, zr + 1.0, M['ac'], bottom=True)
    # foyer
    for i in range(4):
        P, L = line(ANNEX[i], ANNEX[(i + 1) % 4])
        if i == 0:
            ops = [_win(M, t, 6.75, 1.5, 1.7) for t in (2.2, 4.9, 7.6, 10.3)] + [dict(t=10.2, z=2.0, w=5.0, h=3.0, glass=M['gd'], frame=M['geowhite'], mull=(5, 2), zs=[0, .72, 1], deep=.45), _win(M, 4.2, 2.4, 2.2, 2.2, 3)]
            facade(m, P, 0, L, 0, h2, wall, ops, wall, dirt=E.stM); pbox(m, P, 3.0, 13.6, 4.35, 4.75, 0, 1.7, wall); pbox(m, P, 13.0, 13.6, 0, 4.35, 1.1, 1.7, wall)
            for k in range(3): pbox(m, P, 7.2, 13.0, 0, .15 * (3 - k), 0, 1.6 + .34 * k, E.granite, skip='B')
        else: facade(m, P, 0, L, 0, h2, wall, [_win(M, L / 2 + e * 1.3, 6.75, 1.2, 1.6) for e in (-1, 1)] if i == 1 else [], wall, dirt=E.stM)
    _roof(m, ANNEX, h2, .5, M)
    # curved wall (p07_02): tall glazing below, punched windows above, two string courses
    A = arc(HCX, HCY, HR); T0, T1 = A0 * HR, A1 * HR; n = 7; ops = []
    for i in range(n):
        t = T0 + (T1 - T0) * (i + .5) / n; ops += [_win(M, t, 6.75, 2.1, 1.9), dict(t=t, z=2.35, w=3.0, h=3.3, glass=M['gd'], frame=M['geowhite'], mull=(3, 2), zs=[0, .70, 1], deep=.35)]
    facade(m, A, T0, T1, 0, 10.4, wall, ops, wall, seg=1.0, dirt=E.stM)
    for z0, z1, d in ((4.45, 4.80, .14), (8.55, 8.80, .10), (10.1, 10.4, .18)): band(m, A, T0, T1, z0, z1, 0, d, wall, seg=1.0)
    for i in range(n + 1): t = min(max(T0 + (T1 - T0) * i / n, T0 + .4), T1 - .4); pbox(m, A, t - .38, t + .38, 0, 8.55, 0, .16, wall)
    # straight walls under the high edge of the roof
    zc = [11.7, 13.9, 13.9, 13.0, 11.2]; Zs = list(zip(CHORD, zc))
    for (p, zp), (q, zq) in zip(Zs, Zs[1:]): p, q = (np.array(p), np.array(q)); L = math.dist(p, q); m.face([(*q, 0), (*p, 0), (*p, zp - .25), (*q, zq - .25)][::-1], wall, [(L, 0), (0, 0), (0, zp), (L, zq)][::-1])
    # roof: ruled strips from the curved eave up to the straight edge
    N = 24; S = [0] + list(np.cumsum([math.dist(a, b) for a, b in zip(CHORD, CHORD[1:])])); S = [s / S[-1] for s in S]
    def hi(s): return tuple(np.interp(s, S, [c[k] for c in CHORD]) for k in (0, 1)) + (float(np.interp(s, S, zc)),)
    def lo(s): return (*_on(A0 + (A1 - A0) * s, HR + .25), 10.75 + (.95 * max(0, 1 - s * 6)) + .45 * max(0, s * 6 - 5))
    ss = sorted(set(list(np.linspace(0, 1, N + 1)) + S))
    def G(s, r): a, b = np.array(lo(s)), np.array(hi(s)); v = a + (b - a) * r; v[2] += .55 * math.sin(math.pi * r) * math.sin(math.pi * s); return tuple(v)
    for s, t in zip(ss, ss[1:]): p, q, a, b = _on(A0 + (A1 - A0) * s), _on(A0 + (A1 - A0) * t), lo(s), lo(t); m.face([(*q, 10.35), (*p, 10.35), (*p, a[2] + .02), (*q, b[2] + .02)], wall)
    for s in (0., 1.): a = G(s, 0.); b = G(s, 1.); c = _on(A0 + (A1 - A0) * s); m.face([(*c, 0), (*b[:2], 0), (*b[:2], b[2]), (*c, a[2])], wall)
    rr = np.linspace(0, 1, 6)
    for s, t in zip(ss, ss[1:]):
        for r, q in zip(rr, rr[1:]): m.face([G(s, r), G(s, q), G(t, q), G(t, r)], M['geoblue'])
        for r in (0., 1.): a, b = G(s, r), G(t, r); m.face([(*a[:2], a[2] - .35), (*b[:2], b[2] - .35), b, a], M['geoblue'])
    # curved beam on square piers, tied back to the wall by two porches
    B = arc(HCX, HCY, HR); t0, t1 = T0, T1 + .10 * HR; pbox(m, B, t0, t1, 4.45, 5.05, RING0 - HR, RING1 - HR, wall, seg=1.0); pbox(m, B, t0 - .02, t1 + .02, 5.05, 5.15, RING0 - HR - .06, RING1 - HR + .06, M['cop'], seg=1.0)
    for i, t in enumerate(np.linspace(t0 + .5, t1 - .5, 7)):
        pbox(m, B, t - .42, t + .42, -.05, 4.45, RING0 - HR + .15, RING1 - HR - .15, wall)
        if i in (2, 5): pbox(m, B, t - 2.1, t + 2.1, 4.45, 5.05, 0, RING0 - HR + .02, wall); pbox(m, B, t - 2.1, t + 2.1, 5.05, 5.13, 0, RING0 - HR + .02, M['cop'])
    m.build(coll)


def _shed(M, E, coll):
    m = MB('GeologyShed'); x0, x1, y0, y1 = SHED[0][0], SHED[1][0], SHED[0][1], SHED[2][1]; ha, hb = 5.6, 7.6; wall = M['geotile']
    P, L = line((x0, y0), (x1, y0)); facade(m, P, 0, L, 0, ha, wall, [_win(M, t, 3.0, 2.6, 1.8, 3) for t in np.arange(3.2, L - 2, 4.4)], wall, dirt=E.stM)
    P, L = line((x1, y0), (x1, y1)); facade(m, P, 0, L, 0, ha, wall, [_win(M, t, 3.0, 2.4, 1.6, 3) for t in (4., 11.)], wall)
    P, L = line((x1, y1), (x0, y1)); facade(m, P, 0, L, 0, hb, wall, [_win(M, t, 3.0, 2.6, 1.7, 3) for t in np.arange(3., x1 - WX1 - 5, 4.4)], wall)
    P, L = line((x0, y1), (x0, y0)); facade(m, P, 0, L, 0, ha, wall, [], wall)
    for x, f in ((x0, 1), (x1, -1)): q = [(x, y1, ha), (x, y0, ha), (x, y1, hb)]; m.face(q if f > 0 else q[::-1], wall)
    a, b, c, d = x0 - .3, x1 + .3, y0 - .5, y1; z = lambda y: ha + .06 + (hb - ha) * (y - y0) / (y1 - y0)
    m.face([(a, c, z(c)), (b, c, z(c)), (b, d, z(d)), (a, d, z(d))], M['geoshed']); m.face([(a, c, z(c) - .25), (b, c, z(c) - .25), (b, c, z(c)), (a, c, z(c))], M['geoshed'])
    for x in np.arange(a + .4, b, .8): m.tube((x, c, z(c) + .02), (x, d, z(d) + .02), .03, M['geoshed'], 4)
    # white stair cabin where the shed meets the core (BV1Ke4y1s7Bp_0062)
    m.box(23.9, 27.0, -405.4, -402.5, 7.0, 10.2, M['geowhite'], M['geobit']); m.build(coll)


def geology(M, E, coll, lettering):
    mats(M); _core(M, E, coll, lettering); _wing('GeologyEast', lambda p: p, M, E, coll); _wing('GeologyWest', turn, M, E, coll); _hall(M, E, coll); _shed(M, E, coll)
