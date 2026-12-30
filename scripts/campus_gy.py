"""Entrance between gymnasium and natatorium: curved concrete canopy with tiled columns and an open grid of deep white concrete ribs (no glass: user, film 02:06), platform with curved steps,
the two low wings beside it, outside stairs of the drum, bamboo island. After film BV1V5hk6QEc5 02:01-02:34 and drone orbit BV16G4y1Z7oD 00:15-00:18, satellite images 2024-2026.
True metres; drum centre and radius as in campus_b.gymnasium."""
import bpy, math
import numpy as np
import kit2
from kit2 import *
from kit import line
from campus_b import rc, inset, inside, eg

GX, GY, R = -96., -105., 24.
WA, WB = (-63.5, -112.), (-55., -104.)                 # end wall of the north wing (towards the canopy)
WING_N = eg(WA, WB, 17.); WING_S = rc(-58., -45.6, -145., -126.)
HN, HS = 5.1, 5.4
Z0 = .45                                                # platform
OUT = [(-55.15, -104.2), (-52.6, -106.2), (-50.2, -108.6), (-48.3, -111.3), (-47.1, -114.4), (-46.7, -118.), (-46.7, -126.)]      # centre line of the outer beam
INN = [(-60.6, -109.3), (-58.4, -111.7), (-56.7, -114.4), (-55.6, -117.2), (-55.3, -120.5), (-55.3, -126.)]
STEP = [(-63.2, -112.3), (-61.6, -115.3), (-60.0, -118.2), (-58.9, -121.6), (-58.3, -126.)]      # platform edge towards the yard
BAMBOO = [(-77., -140.6), (-63.6, -140.6), (-63.4, -131.5), (-66.2, -127.6), (-69.8, -127.8), (-74.4, -133.6)]
YARD = [rc(-98., -58., -144.9, -110.), rc(-112., -98., -144.9, -128.), [(-78., -112.), (-62., -112.), (-68., -100.), (-78., -98.)]]
PG = dict(ctr=(-40., -66.), r=(15.3, 18.1), th=(-97., -11.))      # wrong place of the red pergola until 2026-12-28; only still used to keep the shared random numbers, campus_gd builds the real one
from campus_gd import ROCK      # inside the ring of the red pergola
J1, J2, JE = -10., 62., 114.      # azimuth from south, + to the east: wall joints either side of the double window band, end at the entrance blade
ORI = 1
REC, ZS = 2.2, 5.4                # ground floor set back behind columns, soffit height
_X = {}

def drum(m, A, H, M, dirt):
    """wall of the drum: panels with one band window, two bands between the joints J1 and J2; set back ground floor on the south-east"""
    X = mats(M); a = lambda deg: R * math.radians(deg); T = math.pi * R; B = lambda t, z, d: A(t, z, d - REC); e0 = -52.
    rib = lambda t0, t1, z, h: dict(t=(a(t0) + a(t1)) / 2, z=z, w=a(t1) - a(t0), h=h, glass=M['gt'], frame=M['fd'], mull=(max(1, round((a(t1) - a(t0)) / 1.15)), 1), deep=.28, fw=.06)
    facade(m, A, -T, a(e0), 0, H, M['gym'], [rib(-172, -66, 7.8, 1.1)], M['gym'], seg=1.0, dirt=dirt); facade(m, A, a(JE), T, 0, H, M['gym'], [], M['gym'], seg=1.0, dirt=dirt)
    facade(m, A, a(e0), a(JE), ZS, H, M['gym'], [rib(-51, J1 - 1.5, 7.8, 1.1), rib(J1 + 1.5, 24, 7.8, 1.1), rib(26, J2 - 1.5, 7.8, 1.1), rib(J1 + 1.5, 40, 11., 1.0), rib(43, J2 - 1.5, 11., 1.0), rib(J2 + 1.5, JE - 1, 7.8, 1.1)], M['gym'], seg=1.0)
    facade(m, B, a(e0), a(JE), 0, ZS, X['conc'], [dict(t=a(d), z=1.9, w=3.0, h=1.5, glass=X['gl'], frame=M['fd'], mull=(3, 1), deep=.15) for d in (12, 24, 36, 48, 84, 96)] + [dict(t=a(d), z=1.75, w=3.9, h=3.1, glass=X['gl'], frame=M['fd'], mull=(4, 2), deep=.15) for d in (-46, -36, -26, -16)], M['fd'], seg=1.0)
    pbox(m, A, a(e0), a(JE), ZS - .05, ZS + .02, -REC, 0, X['conc'], seg=1.); [pbox(m, A, t0, t1, 0, ZS, -REC, 0, X['conc']) for t0, t1 in ((a(e0) - .3, a(e0) + .02), (a(JE) - .02, a(JE) + .3))]
    for d in (J1, J2): pbox(m, A, a(d) - .07, a(d) + .07, ZS, H, .0, .10, M['fd'])
    for t0 in np.arange(a(-50), a(-13), .62): pbox(m, A, t0, t0 + .31, 4.0, 4.06, -REC, .55, X['white'])      # striped awning over the glazed south-west part
    pbox(m, A, a(-50), a(-13), 3.93, 3.99, -REC, .50, X['steel'], seg=1.)
    # straight pier where the two roof halves meet, opposite the entrance blade
    q = math.radians(-59.); V = np.array([math.sin(q), -math.cos(q)]); U = np.array([math.cos(q), math.sin(q)]); C = np.array([GX, GY]); m.prism([tuple(C + V * d + U * t) for d, t in ((R - 2.5, -3.4), (R + 2.2, -3.4), (R + 2.2, 3.4), (R - 2.5, 3.4))][::ORI], 0, H + .3, M['gym'], M['gym'])
    P = lambda t, z, d: (*(C + V * (R + 2.2 + d) + U * t), z); pbox(m, P, -1.9, 3.38, 7.25, 8.35, .0, .03, X['gl'])
    for d in np.arange(3., 110., 12.5):
        x, y = A(a(d), 0, -.85)[:2]; n = 40
        if abs(d - 65.5) < 2: continue
        for i in range(n): t, u = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; p, q = (.42 if i % 2 else .47), (.47 if i % 2 else .42); m.face([(x + p * math.cos(t), y + p * math.sin(t), 0), (x + q * math.cos(u), y + q * math.sin(u), 0), (x + q * math.cos(u), y + q * math.sin(u), ZS), (x + p * math.cos(t), y + p * math.sin(t), ZS)], X['flute'])

def _curve(p, n):
    """Catmull-Rom through p, n points at equal arc length"""
    p = [np.array(q, float) for q in p]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; o = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for t in np.linspace(0, 1, 16, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    o.append(p[-2]); o = np.array(o); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; u = np.linspace(0, s[-1], n); return np.stack([np.interp(u, s, o[:, 0]), np.interp(u, s, o[:, 1])], 1), u
def _nor(Q): T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; return np.stack([T[:, 1], -T[:, 0]], 1)      # to the right of the running direction
def mats(M):
    if _X: return _X
    _X.update(conc=mat_tile('GyConcrete', (.40, .365, .315), (.38, .345, .298), (.10, .085, .07), 3.2, 40., .014, .8, streak=.20, blotch=.18, relief=.3), beam=mat_tile('GyBeam', (.385, .355, .31), (.365, .335, .292), (.12, .10, .085), 4.4, 40., .014, .8, streak=.16, blotch=.16),
        tile=mat_tile('GyColumnTile', (.62, .63, .62), (.58, .59, .585), (.07, .075, .08), .105, .235, .008, .30, streak=.05), plat=mat_tile('GyPlatform', (.30, .30, .29), (.275, .275, .265), (.13, .13, .125), 2.4, 2.4, .012, .85, streak=0, blotch=.22), steel=mat_plain('GyRoofBeam', (.60, .615, .62), .7, var=.10, scale=1.2),
        blue=mat_plain('GyKiosk', (.02, .05, .30), .45), gl=mat_glass('GyGlass', (.02, .035, .04), (.12, .16, .17), .3, .04), board=mat_plain('GyBoard', (.50, .56, .54), .35, var=.25, scale=2.5), frame=mat_plain('GyBoardFrame', (.33, .27, .16), .45, .4), white=mat_plain('GyWhite', (.62, .62, .60), .6), carpet=mat_plain('GyCarpet', (.30, .03, .045), .95), roofd=mat_plain('GyRoofFelt', (.075, .077, .08), .9, var=.30, scale=.2, bump=.3), flute=mat_plain('GyFluted', (.36, .37, .345), .8, var=.12), leaf=mat_leaf('GyBamboo', (.016, .050, .010), (.060, .125, .022), .35), cane=mat_plain('GyCane', (.12, .16, .05), .6))
    return _X
def _ribbon(mb, Q, half, z0, z1, mat, cap=True):
    """beam of rectangular section along Q"""
    N = _nor(Q); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; A, B = Q + N * half, Q - N * half
    for i in range(len(Q) - 1):
        j = i + 1
        for X, s in ((A, 1), (B, -1)): f = [(*X[i], z0), (*X[j], z0), (*X[j], z1), (*X[i], z1)]; t = [(u[i], z0), (u[j], z0), (u[j], z1), (u[i], z1)]; mb.face(f[::s], mat, t[::s])
        mb.face([(*A[i], z1), (*A[j], z1), (*B[j], z1), (*B[i], z1)], mat, [(u[i], 0), (u[j], 0), (u[j], 1), (u[i], 1)]); mb.face([(*A[j], z0), (*A[i], z0), (*B[i], z0), (*B[j], z0)], mat, [(u[j], 0), (u[i], 0), (u[i], 1), (u[j], 1)])
    for k, s in ((0, 1), (-1, -1)): f = [(*A[k], z0), (*A[k], z1), (*B[k], z1), (*B[k], z0)]; mb.face(f[::s], mat)
def _bar(mb, p, q, w, z0, z1, mat):
    p, q = np.array(p, float), np.array(q, float); _ribbon(mb, np.array([p, q]), w / 2, z0, z1, mat)
def _column(mb, x, y, r, z0, z1, mat, n=28):
    for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; mb.face([(x + r * math.cos(a), y + r * math.sin(a), z0), (x + r * math.cos(b), y + r * math.sin(b), z0), (x + r * math.cos(b), y + r * math.sin(b), z1), (x + r * math.cos(a), y + r * math.sin(a), z1)], mat, [(r * a, z0), (r * b, z0), (r * b, z1), (r * a, z1)])
    mb.face([(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z1) for i in range(n)], mat)
def _flight(mb, X, w, n, rise, run, zt, mat, tread):
    """straight flight between solid parapets. X(u, v, z): u down the flight, v across; starts at height zt, u = 0"""
    L = n * run
    for k in range(n): mb.box(k * run, (k + 1) * run, .16, w - .16, max(0., zt - rise * (k + 1) - .30), zt - rise * (k + 1), tread, X=X)
    for v0, v1 in ((0., .16), (w - .16, w)):
        q = [(0., zt - .75), (0., zt + .95), (L, .95), (L + .35, .80), (L + .35, 0.), (L - 1.0, 0.)]
        mb.face([X(u, v0, z) for u, z in q][::-1], mat, q[::-1]); mb.face([X(u, v1, z) for u, z in q], mat, q)
        for (a, b), (c, d) in zip(q, q[1:] + q[:1]): mb.face([X(a, v0, b), X(a, v1, b), X(c, v1, d), X(c, v0, d)], mat)
    mb.face([X(0, w, zt - .75), X(0, 0, zt - .75), X(L - 1., 0, 0.), X(L - 1., w, 0.)], mat)

def buildings(c, E):
    M, coll = c.M, c.coll; X = mats(M); st = kit2.RG.bit_generator.state
    for o in list(coll.objects):
        if o.name.startswith('GymAnnex'): bpy.data.objects.remove(o)
    ro = bpy.data.objects.get('FitnessRoof')      # dark bitumen felt on the hall (drone film 00:15, satellite)
    if ro:
        for i, m in enumerate(ro.data.materials):
            if m == M.get('rd'): ro.data.materials[i] = X['roofd']; k = i
        for f in ro.data.polygons:
            if ro.data.materials[f.material_index] == M['lbm'] and f.normal.y > .3: f.material_index = k      # north slope is felt as well
    win = lambda t, z, w, h, n: dict(t=t, z=z, w=w, h=h, glass=X['gl'], frame=M['fd'], mull=(n, 1), deep=.18)
    # ---- wings
    mb = MB('GymWings')
    for q, h, ops in ((WING_N, HN, {2: [], 1: [win(3.4 + 3.2 * k, 3.2, 2.6, 1.1, 3) for k in range(4)], 3: [win(8.5, 3.3, 2.8, .8, 3)]}), (WING_S, HS, {3: [win(8.4, 2.3, 4.6, 1.0, 4), win(2.6, 2.3, 2.6, 1.0, 3)], 1: [win(2.5 + 3.6 * k, 2.9, 2.6, 1.2, 3) for k in range(4)]})):
        for i in range(4):
            P, L = line(q[i], q[(i + 1) % 4]); facade(mb, P, 0, L, 0, h, X['conc'], ops.get(i, []), M['fd'])
            for z in (1.75, 3.5): pbox(mb, P, 0, L, z - .012, z + .012, 0, .004, M['fd'], skip='LRTB')      # panel joints
        zr = h - .5; iq = inset(q, .30); mb.face([(*p, zr) for p in iq], X['roofd'])
        for i in range(4): j = (i + 1) % 4; mb.face([(*q[i], h), (*q[j], h), (*iq[j], h), (*iq[i], h)], X['conc']); mb.face([(*iq[j], zr), (*iq[i], zr), (*iq[i], h), (*iq[j], h)], X['conc'])
    d = np.array(WB) - WA; d /= np.linalg.norm(d); n = np.array([-d[1], d[0]])      # three long skylights on the north wing, ribs on the south one
    for s in (3.2, 5.9, 8.6): a = np.array(WA) + d * s + n * .8; Y = lambda u, v, z, a=a: (*(a + n * u + d * v), z); mb.box(0., 15.2, -.95, .95, HN - .5, HN + .02, X['white'], X['gl'], X=lambda u, v, z, Y=Y: Y(u, -v, z))
    for y in (-131.2, -136.6): mb.box(-57.6, -46., y - .15, y + .15, HS - .5, HS - .25, X['conc'])
    # west side of the south wing: door, steps with rails, box hung above
    F, L = line(WING_S[3], WING_S[0]); pbox(mb, F, 2.2, 5.4, 3.0, 4.7, 0, 1.5, X['conc'])
    t = 3.4
    pbox(mb, F, t - 1.3, t + 1.3, 0, .60, 0, 1.4, X['plat'], skip='B'); [pbox(mb, F, t + 1.3 + .32 * k, t + 1.62 + .32 * k, 0, .45 - .15 * k, 0, 1.4, X['plat'], skip='B') for k in range(3)]; pbox(mb, F, t - .55, t + .55, .60, 2.70, .0, .04, X['white']); pbox(mb, F, t - .62, t + .62, 2.70, 2.78, 0, .06, M['fd'])
    handrail(mb, [F(t - 1.25, .60, 1.34), F(t + 1.25, .60, 1.34), F(t + 2.25, 0, 1.34)], M['fr'], .95, .022, 1)
    # glazed porch with red steps in the corner of north wing and drum
    F, L = line(WING_N[3], WING_N[0]); a, b = L - 6.2, L - 3.4
    pbox(mb, F, a, b, 2.75, 2.87, 0, 2.1, M['fr']); pbox(mb, F, a + .05, b - .05, .02, 2.75, 1.98, 2.0, X['gl']); pbox(mb, F, a, a + .03, .02, 2.75, 0, 2.0, X['gl']); pbox(mb, F, b - .03, b, .02, 2.75, 0, 2.0, X['gl'])
    for u in (a, (a + b) / 2, b): pbox(mb, F, u - .035, u + .035, 0, 2.8, 1.95, 2.05, M['fr'])
    pbox(mb, F, a, b, 2.0, 2.06, 1.96, 2.05, M['fr']); [pbox(mb, F, a + .3, b - .3, 0, .45 - .15 * k, 0, 1.0 + .3 * k, X['carpet'], skip='B') for k in range(3)]
    [pbox(mb, F, L - 2.4 + .8 * k, L - 1.8 + .8 * k, 1.75, 2.35, 0, .04, X['white'] if k == 0 else M['fd']) for k in (0, 1)]      # two plaques, lettering not legible
    mb.build(coll)
    # ---- canopy
    mb = MB('GymCanopy'); O, uo = _curve(OUT, 41); I, ui = _curve(INN, 41); zb = 3.35
    _ribbon(mb, O, .17, zb, 4.85, X['beam']); _ribbon(mb, I, .15, zb, 4.85, X['beam'])
    for k in (13, 27): N = _nor(O)[k]; x, y = O[k] - N * .12; _column(mb, x, y, .50, Z0, zb + .02, X['tile']); x, y = O[k] - N * .02; _column(mb, x, y, .41, zb - .02, 4.92, X['tile'])
    N = _nor(I)[23]; _column(mb, *I[23], .42, Z0, zb + .02, X['tile'])
    # open grid between the beams: three long ribs, cross ribs and zigzag diagonals, about 0.85 m deep, sky in between
    def at(u, f): u = u * 40; k = min(int(u), 39); g = u - k; return (O[k] * (1 - g) + O[k + 1] * g) * (1 - f) + (I[k] * (1 - g) + I[k + 1] * g) * f
    z0, z1 = 3.92, 4.76; nb = 6
    for f in (.25, .5, .75): _ribbon(mb, np.array([at(u, f) for u in np.linspace(0, 1, 41)]), .09, z0 + .004, z1 - .004, X['steel'])
    for i in range(1, nb): _bar(mb, at(i / nb, .01), at(i / nb, .99), .18, z0, z1, X['steel'])
    for i in range(nb): p, q = (.01, .99) if i % 2 else (.99, .01); _bar(mb, at(i / nb, p), at((i + 1) / nb, q), .18, z0 + .008, z1 - .008, X['steel'])
    # platform: polygon between outer edge, wings and yard edge; three steps on both curved sides
    S, _ = _curve(STEP, 31); NO, NS = _nor(O), _nor(S)
    sgo = 1 if NO[20] @ np.array([1., .3]) > 0 else -1; sgi = 1 if NS[15] @ np.array([-1., -.2]) > 0 else -1; eo = O + NO * sgo * .22; ei = S
    for k in range(3):
        z = Z0 - .15 * k; a, b = eo + NO * sgo * .33 * k, ei + NS * sgi * .36 * k; poly = [tuple(p) for p in a] + [tuple(p) for p in b[::-1]]; ar = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1])); poly = poly if ar > 0 else poly[::-1]
        mb.prism(poly, -.05, z, X['plat'], X['plat']) if k == 0 else [mb.face([(*p, 0), (*q, 0), (*q, z), (*p, z)], X['plat']) for p, q in zip(poly, poly[1:] + poly[:1])]
        if k:
            for T_, T0, s in ((a, eo + NO * sgo * .33 * (k - 1), 1), (b, ei + NS * sgi * .36 * (k - 1), 1)):
                for p, q, r, t in zip(T0, T0[1:], T_[1:], T_): f = [p, q, r, t]; ar = sum(m[0] * w[1] - w[0] * m[1] for m, w in zip(f, f[1:] + f[:1])); mb.face([(*v, z) for v in (f if ar > 0 else f[::-1])], X['plat'])
    # boards, kiosk
    F, L = line(WING_S[2], WING_S[3])      # north wall of the south wing, seen from the canopy: board on the left, name on the right
    def board(F, a, b, n):
        pbox(mb, F, a, b, 1.55, 2.95, .02, .16, X['frame']); [pbox(mb, F, a + .10 + (b - a - .2) * k / n + .04, a + .10 + (b - a - .2) * (k + 1) / n - .04, 1.68, 2.82, .16, .17, X['board']) for k in range(n)]; pbox(mb, F, a - .3, b + .3, 3.12, 3.2, .02, .42, M['fd'])
    board(F, 3.2, 7.6, 3); G, l = line(WA, WB); board(G, 3.2, 6.9, 2)
    k0 = 8.6; pbox(mb, G, k0, k0 + 1.5, Z0, 2.75, .15, 1.15, X['blue']); pbox(mb, G, k0 + .12, k0 + 1.38, Z0 + .55, 2.35, 1.15, 1.17, X['gl']); pbox(mb, G, k0 + .73, k0 + .77, Z0 + .5, 2.4, 1.16, 1.19, X['blue']); pbox(mb, G, k0 - .15, k0 + 1.65, 2.55, 2.98, .15, 1.75, X['blue'])
    mb.build(coll)
    o = E.text('游泳馆', 1.2, M['sred'], coll, .03); o.data.align_x = 'CENTER'; o.location = F(10.1, 2.25, .045); o.rotation_euler = (math.pi / 2, 0, math.atan2(WING_S[3][1] - WING_S[2][1], WING_S[3][0] - WING_S[2][0]))
    # ---- outside stairs of the drum, doors on their landings
    mb = MB('GymStairs'); az = lambda deg, r: (GX + r * math.sin(math.radians(deg)), GY - r * math.cos(math.radians(deg))); zt = 2.88
    # east stair: landing against the drum, flight running south
    xa, xb, y1, y0 = -76.8, -68.7, -112.6, -115.6; mb.box(xa, xb, y0, y1, zt - .7, zt, X['conc'], X['plat'], bottom=True); mb.box(xb - .16, xb, y0, y1, zt, zt + .95, X['conc']); mb.box(-73.4, xb, y1 - .16, y1, zt, zt + .95, X['conc']); mb.box(-72.6, xb - 2.5, y0, y0 + .16, zt, zt + .95, X['conc'])
    _column(mb, -70.2, -113.9, .42, 0, zt - .7, X['white']); _flight(mb, lambda u, v, z: (xb - v, y0 - u, z), 2.5, 18, .16, .40, zt, X['conc'], X['plat'])
    # south stair, flight running east
    xs, xe, ya, yb = -99.6, -95.2, -132.4, -126.4; mb.box(xs, xe, ya, yb, zt - .7, zt, X['conc'], X['plat'], bottom=True); mb.box(xs, xe, ya, ya + .16, zt, zt + .95, X['conc']); mb.box(xs, xs + .16, ya, -128.8, zt, zt + .95, X['conc']); mb.box(xe - .16, xe, ya + 2.5, -128.8, zt, zt + .95, X['conc'])
    _column(mb, -97.4, -131.3, .42, 0, zt - .7, X['white']); _flight(mb, lambda u, v, z: (xe + u, ya + v, z), 2.5, 18, .16, .40, zt, X['conc'], X['plat'])
    for x0, y0, dx, dy, k in ((-73.2, -118.4, 0., -1.35, 4), (-93.6, -130.6, 1.35, .28, 4)):      # rows of condensers between stairs and drum
        for i in range(k): x, y = x0 + dx * i, y0 + dy * i; mb.box(x - .5, x + .5, y - .5, y + .5, .12, 1.45, X['white'], M['fd']); mb.cyl(x, y, .36, .36, 1.45, 1.50, M['fd'], 16)
    for a, w in ((66.5, 2.4), (356.5, 2.6)):
        g = math.degrees(w / 2 / R); F, L = line(az(a - g, R - REC + .03), az(a + g, R - REC + .03)); pbox(mb, F, 0, L, zt, zt + 2.3, 0, .05, X['gl']); [pbox(mb, F, L * k / 4 - .035, L * k / 4 + .035, zt, zt + 2.3, .05, .09, M['fd']) for k in range(5)]; [pbox(mb, F, 0, L, z - .035, z + .035, .05, .09, M['fd']) for z in (zt + 1.9, zt + 2.3)]
    mb.build(coll); kit2.RG.bit_generator.state = st

def site(E, cS, cV):
    X = _X; r = np.random.default_rng(20261227); mb = MB('GymYard'); n = 0
    for i, q in enumerate(YARD): mb.face([(*p, -.004 - .001 * i) for p in q], E.asphalt)
    mb.face([(*p, -.005) for p in ((-55.6, -102.9), (-46.2, -102.9), (-45.6, -110.), (-45.6, -126.), (-47., -126.))], E.asphalt)
    k = len(BAMBOO)
    ib = inset(BAMBOO, .16)
    for i in range(k): j = (i + 1) % k; a, b, c, d = BAMBOO[i], BAMBOO[j], ib[j], ib[i]; mb.face([(*a, .13), (*b, .13), (*c, .13), (*d, .13)], X['plat']); mb.face([(*a, -.05), (*b, -.05), (*b, .13), (*a, .13)], X['plat'])
    mb.face([(*p, .09) for p in ib], E.soil)
    for p in ((-66.8, -118.5), (-79.5, -134.8)): mb.box(p[0] - .35, p[0] + .35, p[1] - .22, p[1] + .22, -.002, .004, X['roofd'])
    mb.build(cS)
    b = MB('GymBamboo'); xs = [p[0] for p in BAMBOO]; ys = [p[1] for p in BAMBOO]; q = inset(BAMBOO, .5); m = 0
    while m < 620:
        x, y = r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys))
        if not inside((x, y), q): continue
        m += 1; h = r.uniform(3.6, 5.6); lx, ly = r.normal(0, .35, 2); f = lambda t: (x + lx * t * t, y + ly * t * t, .05 + h * t); b.tube(f(0), f(.5), .018, X['cane'], 3); b.tube(f(.5), f(.97), .012, X['cane'], 3)
        for _ in range(95):
            t = r.uniform(.10, 1.) ** .8; p = np.array(f(t)); a = r.uniform(0, 6.283); e = r.uniform(.05, .55) * (1.15 - .6 * t); p = p + (e * math.cos(a), e * math.sin(a), r.normal(0, .08)); g = a + r.normal(0, .7); u = np.array([math.cos(g), math.sin(g), r.uniform(-.9, -.1)]) * r.uniform(.16, .28); v = np.array([-math.sin(g), math.cos(g), r.uniform(-.3, .3)]) * .020
            b.face([tuple(p - v * .4), tuple(p + u * .45 - v), tuple(p + u), tuple(p + u * .45 + v)], X['leaf'])
    b.build(cV)
    c0 = np.array(PG['ctr']); bx = [rc(-99., -46., -141.5, -112.), rc(-64., -45.8, -126., -103.), WING_N, WING_S, rc(-112., -98., -141.5, -129.5)]
    for col in (cS, cV):
        for o in list(col.objects):
            if o.type != 'MESH' or o.name.startswith(('GymYard', 'GymBamboo')): continue
            p = np.array(o.location[:2])
            if o.name.startswith('GymRock'): c = sum((v.co for v in o.data.vertices), o.location * 0) / len(o.data.vertices) + o.location; o.location.x += ROCK[0] - c.x; o.location.y += ROCK[1] - c.y; continue      # stands inside the curve of the red pergola (p13_01)
            if o.data.name.startswith('CBroad') and math.dist(p, (-118.4, -118.5)) < 5.: bpy.data.objects.remove(o); n += 1; continue      # crown inside the south-west pier
            if o.data.users < 2 or not (-114 < p[0] < -18 and -142 < p[1] < -45): continue
            if any(inside(p, f) for f in bx): bpy.data.objects.remove(o); n += 1
    print('campus_gy: %d instances cleared' % n)

def cameras(E):
    look = E.look; C = bpy.data.objects
    for nm, a, b, l, ev in (('Campus_GymCanopy', (-43.2, -105.2, 1.65), (-52.8, -118., 2.75), 24, .15),      # film 02:01
                            ('Campus_GymStair', (-57.6, -118.6, 2.05), (-74., -117.2, 4.6), 24, .25),       # film 02:17
                            ('Campus_GymYardAir', (-40., -150., 34.), (-65., -117., 2.), 30, .05)): look(nm, a, b, l, (1500, 1000)); C[nm]['ev'] = ev
