# Off-campus student dormitories: Runjie (润杰, 1-6, south-west of the south campus) and Yangguang (阳光, 1-3, north of Fuxue road). TRUE metres.
# Runs at the very end of build.py on finished ground, so nothing here can disturb the random streams of the other modules.
# Plans: the official map (screenshots of the user), converted with the north gates and the axis of Yanping road as control points (+-10 m).
# Elevations: 45-degree view of the same map; Runjie also p12_04 / p12_16 / p12_34 / p12_35 and the arched front in BV16G4y1Z7oD 02:45, BV1Ke4y1s7Bp 02:15.
# Inferred: storey heights, court planting, fences, everything the 45-degree view hides.
import bpy, math
import numpy as np
from kit2 import *
from kit import inst, line, add_haze
from campus_b import rc, inside, inset
from campus_n import dz
import campus_e as ce

TH = math.radians(1.5)
def _conv(ax, ay, X0, Y0, ppm, k, bx, by):
    """pixel of the enlarged map -> pixel of the overview (k, b) -> metres east / north of the control point -> scene"""
    def f(p):
        e, n = (bx + k * p[0] - ax) / ppm, -(by + k * p[1] - ay) / ppm
        return (X0 + e * math.cos(TH) + n * math.sin(TH), Y0 - e * math.sin(TH) + n * math.cos(TH))
    return f
RJ = _conv(1579., 71.5, 1.2, -314.5, 2.34, .3774, 130.7, 502.5)      # control point: north gate of the south campus
YG = _conv(1570., 947.5, 0., 184., 2.97, .402, 34.5, 27.5)           # control point: Fuxue road in front of the north gate
def ccw(p):
    a = sum(q[0] * r[1] - r[0] * q[1] for q, r in zip(p, p[1:] + p[:1])); return p if a > 0 else p[::-1]
def R_(*p): return ccw([RJ(q) for q in p])
def Y_(*p): return ccw([YG(q) for q in p])

# building 1: the map cuts its south-west corner obliquely, but only because the tall building 4 covers it there; the satellite image shows a square end at x = -543 and the south wing 6 m further south
R1 = R_((522, 815), (940, 785), (959, 1179), (529, 1206), (523, 1112), (858, 1087), (847, 903), (513, 926))
R2 = R_((527, 350), (908, 320), (933, 688), (522, 722), (520, 666), (362, 676), (367, 572), (540, 558), (545, 616), (828, 595), (817, 437), (517, 462), (513, 397), (529, 395))
R3 = R_((195, 552), (305, 545), (335, 1000), (222, 1008))
# building 4: ten storeys (user), a square with its south-west corner cut off for the front, two stair towers beside the end walls of 3 and 1; satellite image 2026-08-05, drone frames
G4 = math.radians(2.1)
def Q4(p, q): return (-544.7 + p * math.cos(G4) - q * math.sin(G4), -645.0 + p * math.sin(G4) + q * math.cos(G4))
R4T = [[Q4(*v) for v in P_] for P_ in (((-28.5, 0), (-28.5, -4), (-18, -4), (-18, 0)), ((-4, -18), (-4, -28.5), (0, -28.5), (0, -18)))]
R4 = [Q4(*v) for v in ((-28.5, 0), (-28.5, -4), (-24.2, -4), (-24.2, -8.2), (-8.2, -24.2), (-4, -24.2), (-4, -28.5), (0, -28.5), (0, -10), (-10, 0))]
R4C = [Q4(*v) for v in ((-24.2, 0), (-24.2, -8.2), (-8.2, -24.2), (0, -24.2), (0, -10), (-10, 0))]      # roof of the middle part
R5 = R_((178, 288), (452, 265), (459, 365), (290, 378), (295, 445), (189, 453))
R6 = R_((494, 82), (885, 58), (905, 248), (793, 258), (788, 172), (500, 190))
Y3 = [Y_((100, 181), (391, 181), (391, 306), (100, 306)), Y_((392, 163), (734, 163), (734, 269), (392, 269))]
Y2 = [Y_((129, 510), (401, 510), (401, 638), (129, 638)), Y_((402, 440), (752, 440), (752, 549), (402, 549))]
YB = Y_((83, 357), (187, 357), (187, 426), (83, 426))
_arc = [(835 + 88 * math.cos(t), 742 + 88 * math.sin(t)) for t in np.linspace(.0, math.pi / 2, 13)]
Y1 = Y_((820, 183), (940, 181), (940, 742), *_arc, (835, 842), (416, 840), (416, 735), (800, 737), (820, 716))
FOOT = [R1, R2, R3, R4, R5, R6, *Y3, *Y2, YB, Y1]
FH = 3.15

def mats():
    M = dict(ce.mats()); n = {}; t, p = mat_tile, mat_plain
    n['pink'] = t('X_Coral', (.44, .165, .138), (.41, .154, .128), (.37, .140, .116), 3.35, FH, .006, .78, streak=.14, blotch=.22, speck=.05)
    n['white'] = p('X_ArchWhite', (.62, .605, .57), .7, var=.10, scale=.4); n['belt'] = p('X_Belt', (.60, .575, .53), .7, var=.10)
    n['tile'] = t('X_TilePale', (.50, .505, .50), (.47, .475, .47), (.27, .275, .275), 1.2, .9, .012, .5, streak=.08, blotch=.08); n['orange'] = t('X_Orange', (.52, .150, .070), (.49, .140, .064), (.36, .10, .05), 1.2, .9, .006, .6, streak=.08, blotch=.08)
    n['green'] = mat_glass('X_GlassGreen', (.050, .170, .135), (.13, .33, .27), .32, .06, .1, .8); n['black'] = p('X_CanopyDark', (.030, .032, .036), .42, var=.1)
    n['court'] = t('X_Court', (.215, .212, .200), (.198, .195, .185), (.12, .118, .11), 3., 3., .015, .85, streak=0, blotch=.25, speck=.08); n['walk'] = t('X_Walk', (.26, .25, .235), (.235, .228, .215), (.15, .145, .135), .6, .6, .01, .8, streak=0, blotch=.2)
    n['road'] = mat_asphalt('X_Asphalt', (.105, .105, .108)); n['grass'] = mat_ground('X_Lawn', (.052, .088, .018), (.085, .085, .028), .15); n['line'] = p('X_PaintW', (.62, .62, .60), .7, var=.2); n['yel'] = p('X_PaintY', (.62, .42, .05), .7, var=.15)
    n['gold'] = p('X_LetterGold', (.36, .235, .045), .5, .3, var=.1); n['rust'] = p('X_LetterRust', (.25, .055, .035), .6, var=.15); n['yellow'] = p('X_LetterYellow', (.66, .44, .03), .45, var=.05)
    M.update(n); return M

# ------------------------------------------------------------------ walls
def _op(M, t, z0, h, w, nx=2, g='gl_b', zs=(0, .66, 1.), **k): return dict(t=t, z=z0 + h / 2, w=w, h=h, glass=M[g], frame=M['fr_w'], mull=(nx, len(zs) - 1), zs=list(zs), deep=.14, fw=.06, sill=M['cop'], **k)
def bays(mb, P, L, h, M, r, nf=6, awn=False):
    """Runjie: columns of cream bay windows from the first upper floor, one narrow window column (stairs) in every seven, pale belts, plain ground floor"""
    m = max(1, int((L - 1.6) / 3.3)); of = (L - (m - 1) * 3.3) / 2; flat = lambda j: m > 5 and j % 7 == 4; ops = []
    for j in range(m):
        t = of + 3.3 * j
        for k in range(1, nf):
            if flat(j): ops.append(_op(M, t, k * FH + 1.3, 1.0, .95, 2, 'gl_d', (0, 1.)))
            else: ce._bay_window(mb, P, t, k * FH, FH, M, 2.3, .66); r.random() < .75 and ce._ac_unit(mb, P, t + 1.35 if j < m - 1 else t - 1.35, k * FH + .42, M, .02)
        ops.append(_op(M, t, .1 if flat(j) else .95, 2.4 if flat(j) else 1.55, 1.5 if flat(j) else 1.9, 2, 'gl_d' if flat(j) else 'gl_b'))
    facade(mb, P, 0, L, -.3, h, M['pink'], ops, M['fr_w'])
    for k in range(1, nf + 1): pbox(mb, P, 0, L, k * FH - .09, k * FH + .09, 0, .045, M['belt'])
    pbox(mb, P, 0, L, -.3, .55, 0, .05, M['plinth_d'], skip='B')
    if awn:
        a = np.arange(1., L - 5, 13.)
        for s in a: ce._arched_awning(mb, P, s, min(s + 12.2, L - .6), 2.45, 2.3, M)
def plain(mb, P, L, h, M, r, nf=6, w=1.5):
    """gable ends and stair corners: flat windows in one or two columns"""
    m = 0 if L < 3.2 else max(1, int(L / 5.2)); ops = [_op(M, L * (j + .5) / m, k * FH + .95, 1.65, min(w, L - 1.2), 2) for j in range(m) for k in range(nf)]
    facade(mb, P, 0, L, -.3, h, M['pink'], ops, M['fr_w']); [pbox(mb, P, 0, L, k * FH - .09, k * FH + .09, 0, .045, M['belt']) for k in range(1, nf + 1)]; pbox(mb, P, 0, L, -.3, .55, 0, .05, M['plinth_d'], skip='B')
def ribbons(wall, band, shop=False, pier=0.):
    """Yangguang: full-length window strips with coloured spandrels between them"""
    def f(mb, P, L, h, M, r, nf=6):
        if L < 9: ops = [_op(M, L / 2, k * FH + .95, 1.6, min(1.5, L - 1.4), 2) for k in range(nf)] if L > 4 else []; facade(mb, P, 0, L, -.3, h, M[wall], ops, M['fr_w']); return
        a, b = .5 + pier, L - .5 - pier; W = b - a; ops = [_op(M, (a + b) / 2, k * FH + 1.05, 1.85, W, max(2, round(W / 1.15)), 'gl_b', (0, .62, 1.)) for k in range(1, nf)]
        n = max(2, round(W / 5.5))
        for i in range(n): ops.append(_op(M, a + W * (i + .5) / n, .15 if shop else .95, 2.45 if shop else 1.6, W / n - .9, 4, 'gl_c' if shop else 'gl_b', (0, .75, 1.)))
        facade(mb, P, 0, L, -.3, h, M[wall], ops, M['fr_w'])
        for k in range(1, nf): pbox(mb, P, a - .1, b + .1, k * FH + .10, k * FH + .98, 0, .07, M[band])
        if shop: pbox(mb, P, a, b, 2.72, 3.12, 0, .55, M['belt_w'])
        pbox(mb, P, 0, L, -.3, .1, 0, .05, M['plinth_d'], skip='B')
    return f

def roof(mb, poly, h, M, r, n, par=.9):
    q, o = inset(poly, .28), inset(poly, -.07); N = len(poly); z = h - par
    for i in range(N):
        j = (i + 1) % N; mb.face([(*o[i], h), (*o[j], h), (*q[j], h), (*q[i], h)], M['belt']); mb.face([(*o[i], h - .26), (*o[j], h - .26), (*o[j], h), (*o[i], h)], M['belt']); mb.face([(*q[j], z), (*q[i], z), (*q[i], h), (*q[j], h)], M['cop'])
    mb.face([(*p, z) for p in q], M['rf_d']); k = 0; X, Y = [p[0] for p in poly], [p[1] for p in poly]; s = inset(poly, 3.4); used = []
    for _ in range(400):
        if k >= n: break
        x, y = r.uniform(min(X), max(X)), r.uniform(min(Y), max(Y))
        if not inside((x, y), s) or any(math.dist((x, y), u) < 9 for u in used): continue
        used.append((x, y)); k += 1
        if k % 3 == 1: mb.box(x - 2., x + 2., y - 1.6, y + 1.6, z, z + 2.7, M['pink'], M['rf_d']); mb.box(x - 2.15, x + 2.15, y - 1.75, y + 1.75, z + 2.7, z + 2.85, M['belt'], bottom=True); mb.box(x - .45, x + .45, y - 1.63, y - 1.6, z, z + 2.05, M['ac_g'])
        else:
            for i in range(4): mb.box(x - 2.2 + 1.2 * i, x - 1.3 + 1.2 * i, y - .35, y + .35, z + .15, z + 1.25, M['ac_w'], bottom=True)

def block(name, poly, h, style, coll, M, r, stuff=4, z=0., nf=6):
    mb = MB(name); n = len(poly)
    for i in range(n): P, L = line(poly[i], poly[(i + 1) % n]); style(i, L)(mb, P, L, h, M, r, nf=nf)
    roof(mb, poly, h, M, r, stuff); return mb.build(coll, (0, 0, z))

def entrance(mb, P, t, M, w=3.):
    pbox(mb, P, t - w / 2, t + w / 2, 0, 2.75, .02, .10, M['fr_w']); [mb.face([P(a + .06, .08, .11), P(a + w / 2 - .06, .08, .11), P(a + w / 2 - .06, 2.6, .11), P(a + .06, 2.6, .11)], M['door_blue']) for a in (t - w / 2, t)]
    pbox(mb, P, t - w / 2 - .5, t + w / 2 + .5, 2.95, 3.2, 0, 2., M['belt_w']); [pbox(mb, P, t + s * (w / 2 + .3) - .12, t + s * (w / 2 + .3) + .12, 0, 2.95, 1.7, 1.94, M['belt_w']) for s in (-1, 1)]; pbox(mb, P, t - w / 2 - .5, t + w / 2 + .5, -.2, .14, 0, 2.2, M['cop'])
def near_edge(poly, p):
    best = None
    for a, b in zip(poly, poly[1:] + poly[:1]):
        P, L = line(a, b); d = np.subtract(b, a) / L; t = float(np.clip(np.dot(np.subtract(p, a), d), 2.6, max(2.6, L - 2.6))); q = np.linalg.norm(np.add(a, d * t) - p)
        if best is None or q < best[0]: best = (q, P, t)
    return best[1:]

def building4(E, coll, M):
    """Runjie 4. Read off BV1Ke4y1s7Bp 02:10-02:15 and BV16G4y1Z7oD 02:38-02:50: glass strip in a white gabled frame, ribbon windows on both sides, chamfers, two taller stair towers with
    white floor beams running out to a free-standing post. Not visible anywhere, inferred: ground floor, north and east sides."""
    r = np.random.default_rng(20270227); n = 10; h = n * FH + 1.15; ht = h + 2.3; mb = MB('X_Runjie4'); Wm = M['white']
    belts = lambda P, a, b, k0=1: [pbox(mb, P, a, b, k * FH - .06, k * FH + .06, 0, .035, M['belt'], skip='LR') for k in range(k0, n + 1)]
    A, B = R4[3], R4[4]; P, L = line(A, B); c = L / 2; g, w = 3.5, 5.05; ops = []; gt = (n - 1) * FH + 2.45      # gt: top of the glass, level with the top ribbon
    for a, b in ((c - w - 5.3, c - w), (c + w, c + w + 5.3)):
        for k in range(1, n): ops.append(_op(M, (a + b) / 2, k * FH + .80, 1.65, b - a, 8, 'gl_d', (0, .62, 1.)))
        ops.append(_op(M, (a + b) / 2, .15, 2.6, b - a, 5, 'gl_c', (0, .75, 1.)))
    m = 2 * n; ops.append(dict(t=c, z=.1 + (gt - .1) / 2, w=2 * g, h=gt - .1, glass=M['gl_d'], frame=M['fr_d'], mull=(8, m), zs=[i / m for i in range(m + 1)], deep=.12, fw=.05))
    facade(mb, P, 0, L, -.3, h, M['pink'], ops, M['fr_w']); belts(P, 0, c - w); belts(P, c + w, L)
    for k in range(1, n):      # double outdoor units under the left ribbons
        t = c - w - 4.5 + r.uniform(-.15, .15); z = k * FH - .55; pbox(mb, P, t - .5, t + .5, z, z + 1.35, .25, .62, M['ac_w']); pbox(mb, P, t - .55, t + .95, z - .07, z, .02, .72, M['galv'])
        for q in (.36, 1.0): mb.face([P(t + .30 * math.cos(u), z + q + .27 * math.sin(u), .625) for u in np.linspace(0, 2 * math.pi, 13)[:-1]], M['ac_g'])
    d0, d1 = .0, .55; zb = gt + 2.05; zs_ = gt + 3.2; top = lambda t: zs_ + 2.8 * (1 - abs(t - c) / w); ar, rise = 3.1, 1.95
    for s in (-1, 1): a, b = sorted((c + s * g, c + s * w)); pbox(mb, P, a, b, -.3, zb, d0, d1, Wm)
    pbox(mb, P, c - g, c + g, gt, zb, d0, d1, Wm); ts = [c - w, *(c - ar * math.cos(u) for u in np.linspace(0, math.pi, 33)), c + w]; bz = [zb, *(zb + rise * math.sin(u) for u in np.linspace(0, math.pi, 33)), zb]
    for i in range(len(ts) - 1):
        a, b, u, v = ts[i], ts[i + 1], bz[i], bz[i + 1]; q = [(a, u), (b, v), (b, top(b)), (a, top(a))]
        mb.face([P(t, z, d1) for t, z in q], Wm); mb.face([P(t, z, d0) for t, z in q[::-1]], Wm); mb.face([P(a, top(a), d1), P(b, top(b), d1), P(b, top(b), d0), P(a, top(a), d0)], Wm); mb.face([P(b, v, d1), P(a, u, d1), P(a, u, d0), P(b, v, d0)], Wm)
    for s in (-1, 1): t = c + s * w; q = [P(t, zb, d0), P(t, zb, d1), P(t, top(t), d1), P(t, top(t), d0)]; mb.face(q if s > 0 else q[::-1], Wm)
    an = math.atan2(B[1] - A[1], B[0] - A[0]); ce._text(E, '石油大学学生公寓', .92, M['gold'], coll, P(c, gt + .62, d1 + .02), (math.pi / 2, 0, an), 'STXINGKA.TTF', .04)
    for i, ch in enumerate('中国石油大学'):
        dx, dz_ = ((-4.16, .55), (-2.56, 1.77), (-.92, 2.60), (.82, 2.57), (2.59, 1.77), (4.18, .55))[i]; o = ce._text(E, ch, .95, M['rust'], coll, P(c + dx, zb + dz_ - .33, d1 + .03), (math.pi / 2, 0, an), 'STXINGKA.TTF', .05); o.name = 'X_ArchLetter%d' % i
    pbox(mb, P, c - g, c + g, 3.0, 3.3, .1, 2.4, M['belt_w'])
    for i in range(10):
        if i == 3: continue
        a, b = R4[i], R4[(i + 1) % 10]; P, L = line(a, b); tw = i in (0, 1, 5, 6)
        if i == 2: o_ = [_op(M, L * .52, k * FH + .80, 1.75, .6, 1, 'gl_d', (0, .7, 1.)) for k in range(1, n)]      # narrow window in the left chamfer, none in the right one
        elif i in (1, 5): o_ = [_op(M, L * .5, k * FH + 1.15, 1.8, 1.25, 2, 'gl_d', (0, .72, 1.)) for k in range(0, n)]
        elif i in (0, 4, 6): o_ = []
        else: j = max(2, int(L / 4.6)); o_ = [_op(M, L * (q + .5) / j, k * FH + .95, 1.6, 1.5, 2) for q in range(j) for k in range(n)]
        facade(mb, P, 0, L, -.3, ht if tw else h, M['pink'], o_, M['fr_w']); tw or belts(P, 0, L)
        if i in (2, 4): t = L - .16 if i == 2 else .16; mb.tube(P(t, .2, .09), P(t, n * FH, .09), .055, M['belt_w'], 6)
    for k, poly in enumerate(R4T):      # the towers rise 2.3 m above the main roof
        for i in range(4):
            a, b = poly[i], poly[(i + 1) % 4]; P, L = line(a, b); z0 = h - .95
            if L > 5 or i == (2 if k == 0 else 3): facade(mb, P, 0, L, z0, ht, M['pink'], [], M['fr_w'])
        roof(mb, poly, ht, M, r, 0, .5)
    roof(mb, R4C, h, M, r, 0, .9); z = h - .9
    def rbox(p0, p1, q0, q1, za, zb_, mt, mt2):      # box turned with the diagonal: p along the front, q towards the back
        o, u, v = np.array(Q4(-16.2, -16.2)), np.subtract(B, A) / math.dist(A, B), None; v = np.array([-u[1], u[0]]); f = lambda p, q: tuple(o + u * p + v * q); K = [f(p0, q0), f(p1, q0), f(p1, q1), f(p0, q1)]
        for i in range(4): a, b = K[i], K[(i + 1) % 4]; mb.face([(*a, za), (*b, za), (*b, zb_), (*a, zb_)], mt)
        mb.face([(*p, zb_) for p in K], mt2)
    rbox(.6, 8.4, 9.2, 15.2, z, z + 5.6, M['pink'], M['rf_d']); rbox(.45, 8.55, 9.05, 15.35, z + 5.25, z + 5.75, M['belt'], M['rf_d'])      # lift house
    for q in (1.6, 3.4, 5.2, 7.):
        for p in np.arange(-6.5, 6.6, 1.35): rbox(p, p + .95, q, q + .36, z + .12, z + 1.75, M['ac_w'], M['ac_w'])
    # white floor beams: from the free-standing post to both corners of the tower's outer end
    for post, c1, c2 in ((Q4(-33., -4.1), Q4(-28.5, -3.75), Q4(-28.5, -.3)), (Q4(-4.1, -33.), Q4(-3.75, -28.5), Q4(-.3, -28.5))):
        zt = n * FH + .35; x, y = post; mb.box(x - .3, x + .3, y - .3, y + .3, -.3, zt, Wm, Wm)
        for e in (c1, c2):
            v = np.subtract(e, post); Lb = np.linalg.norm(v); P, _ = line(post, e)
            for k in range(1, n + 1): zz = k * FH - .1; pbox(mb, P, .2, Lb, zz - .22, zz + .23, -.17, .17, Wm)
    return mb.build(coll)

# ------------------------------------------------------------------ ground
class Ground:
    def __init__(s, name, M): s.g, s.M = MB(name), M
    def poly(s, p, z, mat): s.g.face([(x, y, dz(x, y) + z) for x, y in p], mat, [tuple(q) for q in p])
    def lane(s, pts, w, z, mat, kerb=False):
        """strip along a polyline with mitred corners, cut every 25 m so that it follows the ground"""
        P = [np.array(pts[0], float)]
        for b in pts[1:]: b = np.array(b, float); a = P[-1]; n = max(1, int(np.linalg.norm(b - a) / 25)); P += [a + (b - a) * i / n for i in range(1, n + 1)]
        N = []
        for i in range(len(P)):
            u = P[i] - P[i - 1] if i else P[1] - P[0]; v = P[i + 1] - P[i] if i < len(P) - 1 else u; u, v = u / np.linalg.norm(u), v / np.linalg.norm(v); m = np.array([-(u + v)[1], (u + v)[0]]); m /= np.linalg.norm(m); N.append(m / max(.5, m @ np.array([-u[1], u[0]])))
        off = w if isinstance(w, tuple) else (-w / 2, w / 2)
        for i in range(len(P) - 1): s.poly([P[i] + N[i] * off[0], P[i + 1] + N[i + 1] * off[0], P[i + 1] + N[i + 1] * off[1], P[i] + N[i] * off[1]], z, mat)
    def bed(s, p):
        p = ccw(p); s.poly(p, .06, s.M['grass']); q = inset(p, -.14)
        for i in range(len(p)): j = (i + 1) % len(p); z = dz(*p[i]); s.g.face([(*q[i], z + .10), (*q[j], z + .10), (*p[j], z + .10), (*p[i], z + .10)], s.M['belt']); s.g.face([(*q[i], z - .1), (*q[j], z - .1), (*q[j], z + .10), (*q[i], z + .10)], s.M['belt'])
def fence(mb, pts, M, z):
    for a, b in zip(pts, pts[1:]):
        P, L = line(a, b, z)
        pbox(mb, P, 0, L, -.3, .5, -.12, .12, M['belt']); [mb.tube(P(0, h, 0), P(L, h, 0), .025, M['fence_dk'], 4) for h in (.75, 1.95)]
        for t in np.arange(0, L, 3.2): pbox(mb, P, t - .14, t + .14, -.3, 2.2, -.16, .16, M['pink'])
        for t in np.arange(.2, L, .16): mb.tube(P(t, .5, 0), P(t, 2.05, 0), .011, M['fence_dk'], 3)

def build(E, protos, look):
    old = set(bpy.data.materials); M = mats(); r = np.random.default_rng(20270104); col = bpy.data.collections.new('12_Dormitories'); veg = bpy.data.collections.new('12_DormitoryPlants'); [E.S.collection.children.link(c) for c in (col, veg)]
    # -------- free the ground: filler blocks and tree rows of the generated city that stand on the plots or on the new roads
    site_r = R_((465, 92), (478, 70), (500, 58), (917, 23), (1012, 1292), (560, 1300), (270, 1300), (183, 1298), (120, 285), (453, 248), (469, 226)); site_y = Y_((44, 98), (66, 68), (1006, 40), (1048, 72), (1060, 500), (1040, 912), (388, 916), (362, 900), (360, 669), (52, 669))
    dong = [RJ((55, -900)), RJ((62, 0)), RJ((124, 900)), RJ((150, 1295))]; ring = [RJ(p) for p in ((-1500, 1455), (150, 1340), (1012, 1285), (4300, 1075))]; lane_e = [RJ((912, -40)), RJ((962, 700)), RJ((1008, 1275))]
    link = [RJ((912, -40)), RJ((925, -90)), RJ((1290, -170)), RJ((1420, -235)), RJ((1960, -240))]      # lane from the plot to Yanping road
    g1, g2 = [YG((20, -300)), YG((22, 200)), YG((58, 1000)), YG((85, 2050))], [YG((1082, -300)), YG((1078, 300)), YG((1058, 1000)), YG((1085, 2050))]
    segs = [(p, w) for p, w in ((dong, 19), (ring, 23), (lane_e, 6), (link, 6), (g1, 8), (g2, 8))]
    def hit(o):
        bb = o.bound_box; W = o.matrix_world; c = [W @ __import__('mathutils').Vector(v) for v in bb]; x0, x1, y0, y1 = min(v[0] for v in c), max(v[0] for v in c), min(v[1] for v in c), max(v[1] for v in c)
        if x1 - x0 > 130 or y1 - y0 > 130: return False
        nx, ny = max(2, int((x1 - x0) / 5) + 1), max(2, int((y1 - y0) / 5) + 1); Q = [(x, y) for x in np.linspace(x0, x1, nx) for y in np.linspace(y0, y1, ny)]
        if any(inside(q, s) for q in Q for s in (site_r, site_y)): return True
        for p, w in segs:
            for a, b in zip(p, p[1:]):
                a, b = np.array(a), np.array(b); d = b - a
                if any(np.linalg.norm(a + d * np.clip((np.array(q) - a) @ d / (d @ d), 0, 1) - q) < w / 2 + 3 for q in Q): return True
        return False
    bpy.context.view_layer.update(); n = 0
    for cn in ('04_Context', '05_Vegetation'):
        for o in list(bpy.data.collections[cn].objects):
            if o.type == 'MESH' and (o.data.name.startswith(('Filler', 'CityRow'))) and hit(o): bpy.data.objects.remove(o); n += 1
    # -------- roads and yards
    G = Ground('X_DormGround', M)
    for p in (site_r, site_y): G.poly(p, -.030, M['court'])
    for p in (ring,): G.lane(p, 32, -.050, M['walk']); G.lane(p, 23, -.040, M['road']); [G.lane(p, (o - .08, o + .08), -.030, M['yel' if abs(o) < 1 else 'line']) for o in (-10.9, -.3, .3, 10.9, -7.3, -3.7, 3.7, 7.3)]
    G.lane(dong, 26, -.047, M['walk']); G.lane(dong, 18, -.037, M['road']); [G.lane(dong, (o - .08, o + .08), -.027, M['yel' if abs(o) < 1 else 'line']) for o in (-8.5, -.25, .25, 8.5, -4.3, 4.3)]
    for p, w in ((lane_e, 5.5), (link, 5.5), (g1, 7), (g2, 7)): G.lane(p, w + 3, -.046, M['walk']); G.lane(p, w, -.024, M['road'])
    for p in (((130, 508), (330, 492), (790, 465), (800, 566), (590, 584), (584, 486)), ((335, 495), (352, 710), (440, 755), (452, 775), (965, 738)), ((350, 712), (364, 942), (460, 937), (527, 990), (835, 965), (828, 880)), ((452, 775), (462, 937)), ((484, 486), (478, 302), (508, 266), (765, 247), (763, 180)), ((508, 266), (503, 200), (815, 177)), ((310, 490), (302, 385), (478, 374))): G.lane([RJ(q) for q in p], 3.6, -.018, M['road'])
    for p in (((200, 364), (345, 366), (1062, 367)), ((343, 366), (343, 479), (103, 479), (103, 655)), ((143, 665), (760, 664), (785, 657), (801, 635), (802, 367)), ((395, 872), (1055, 869)), ((903, 790), (907, 869))): G.lane([YG(q) for q in p], 3.6, -.018, M['road'])
    trk = [RJ(q) for q in ((341, 500), (357, 708), (369, 944), (458, 940))]; G.lane(trk, (-3.4, -1.9), -.010, M['health_r']); [G.lane(trk, (o - .05, o + .05), -.004, M['line']) for o in (-3.4, -1.9)]      # red running track (p12_34, p12_35), position inferred
    beds_r = [((525, 212), (748, 197), (748, 224), (523, 238)), ((318, 394), (458, 386), (461, 434), (320, 443)), ((626, 494), (772, 484), (776, 545), (630, 557)), ((370, 684), (490, 676), (493, 732), (432, 737), (384, 710)), ((362, 734), (436, 772), (441, 788), (449, 928), (371, 932)), ((516, 936), (820, 912), (822, 927), (516, 950)), ((258, 1034), (485, 1225), (445, 1294), (272, 1298), (232, 1278), (203, 1210), (194, 1094))]
    beds_y = [((400, 274), (566, 274), (566, 326), (260, 326), (260, 312), (400, 312)), ((605, 274), (734, 274), (734, 325), (605, 325)), ((407, 555), (561, 555), (561, 637), (407, 637)), ((597, 555), (753, 555), (753, 637), (597, 637)), ((418, 693), (537, 693), (537, 730), (418, 730)), ((576, 692), (753, 692), (753, 731), (576, 731))]
    beds = [[RJ(q) for q in b] for b in beds_r] + [[YG(q) for q in b] for b in beds_y]; [G.bed(b) for b in beds]
    A, B = np.array(RJ((312, 1098))), np.array(RJ((398, 1178))); d = (B - A) / np.linalg.norm(B - A); nn = np.array([-d[1], d[0]])
    if nn @ (np.array(RJ((420, 1120))) - A) < 0: nn = -nn
    q = [A - d * 1, B + d * 1, B + d * 1 + nn * 6.4, A - d * 1 + nn * 6.4]; G.poly(ccw([tuple(v) for v in q]), .115, M['walk'])      # visitor bays in front of the arch
    for i in range(6): p = A + (B - A) * i / 5; G.poly(ccw([tuple(v) for v in (p - d * .06 + nn * .7, p + d * .06 + nn * .7, p + d * .06 + nn * 5.7, p - d * .06 + nn * 5.7)]), .122, M['line'])
    G.g.build(col)
    # -------- buildings
    H = 6 * FH + .9; far = lambda poly, i, p: near_edge(poly, p)      # style by wall length: ends are flat, long walls carry the bays
    st = lambda i, L: (lambda *a, **k: bays(*a, **k)) if L > 13.5 and L > 19.5 or L > 24 else plain
    aw = {('X_Runjie1', k) for k in range(9)}
    def style(name, poly):
        ed = [(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]; Ls = [math.dist(a, b) for a, b in ed]; east = max(range(len(ed)), key=lambda i: (ed[i][0][0] + ed[i][1][0]) / 2 - 1e3 * (Ls[i] < 25)); north = max(range(len(ed)), key=lambda i: (ed[i][0][1] + ed[i][1][1]) / 2 - 1e3 * (Ls[i] < 25))
        def f(i, L):
            if L < 20.5: return plain
            a = name == 'X_Runjie1' and i in (east, north) or name == 'X_Runjie2' and i == north; return lambda *z, **k: bays(*z, awn=a, **k)
        return f
    for nm, poly in (('X_Runjie1', R1), ('X_Runjie2', R2), ('X_Runjie3', R3), ('X_Runjie5', R5), ('X_Runjie6', R6)): block(nm, poly, H, style(nm, poly), col, M, r, 7 if len(poly) > 6 else 4)
    building4(E, col, M)
    mb = MB('X_DormSmall')
    for poly, pts in ((R6, ((635, 180), (806, 182))), (R5, ((345, 372), (292, 400))), (R2, ((818, 480), (822, 540), (738, 704), (505, 668))), (R3, ((312, 650), (330, 910))), (R1, ((848, 890),))):
        for p in pts: P, t = near_edge(poly, RJ(p)); entrance(mb, P, t, M)
    # gate house on Donghuan road: pink piers with a flat roof (map symbol only, form inferred)
    x, y = RJ((158, 494)); [mb.box(x + a - .45, x + a + .45, y + b - .45, y + b + .45, -.2, 4.6, M['pink']) for a in (-2.5, 2.5) for b in (-4.6, 4.6)]; mb.box(x - 3.6, x + 3.6, y - 5.6, y + 5.6, 4.6, 5.3, M['belt'], bottom=True); mb.box(x - 1.6, x + 1.6, y + 5.8, y + 8.8, -.2, 3., M['pink'], M['rf_d']); mb.box(x - 1.65, x - 1.6, y + 6.2, y + 8.4, 1., 2.3, M['gl_b'])
    zy = dz(*YG((500, 500)))
    fence(mb, [RJ(q) for q in ((128, 448), (120, 287), (453, 250), (469, 226), (467, 92), (500, 60), (890, 26))], M, 0.)
    fence(mb, [YG(q) for q in ((352, 672), (54, 666), (46, 98), (68, 70), (1004, 42))], M, zy)      # none along the two street fronts (45-degree view)
    pk, wt = ribbons('pink', 'pink'), ribbons('tile', 'orange', True, 1.2)
    for nm, polys, doors in (('X_Yangguang3', Y3, ((247, 303), (590, 266))), ('X_Yangguang2', Y2, ((250, 636), (578, 547)))):
        for k, (poly, p) in enumerate(zip(polys, doors)): block('%s_%d' % (nm, k + 1), poly, H, lambda i, L: pk, col, M, r, 4, zy); P, t = near_edge(poly, YG(p)); entrance(mb, (lambda t_, z_, d_, P=P: (*P(t_, z_, d_)[:2], z_ + zy)), t, M)
    b = MB('X_YangguangBoiler')
    for i in range(4): P, L = line(YB[i], YB[(i + 1) % 4]); facade(b, P, 0, L, -.3, 4.6, M['tile'], [_op(M, L * (j + .5) / 3, 1.2, 1.8, L / 3 - 1.4, 3) for j in range(3)], M['fr_w'])
    roof(b, YB, 4.6, M, r, 0, .5); cx, cy = np.mean(YB, 0); b.cyl(cx + 3, cy, .5, .42, 4., 14., M['galv'], 16); b.build(col, (0, 0, zy))
    b = MB('X_Yangguang1'); N = len(Y1); cen = np.array(YG((835, 742))); Rr = 88 * .402 / 2.97
    curve = [i for i in range(N) if all(abs(np.linalg.norm(np.array(Y1[k % N]) - cen) - Rr) < .05 for k in (i, i + 1))]
    for i in range(N):
        P, L = line(Y1[i], Y1[(i + 1) % N])
        if i in curve:      # green glass drum with a dark canopy over the entrance
            b.face([P(0, h_, 0) for h_ in ()] or [P(0, 3.5, 0), P(L, 3.5, 0), P(L, H - 1., 0), P(0, H - 1., 0)], M['green']); b.face([P(0, -.3, 0), P(L, -.3, 0), P(L, 3.5, 0), P(0, 3.5, 0)], M['gl_c']); b.face([P(0, H - 1., 0), P(L, H - 1., 0), P(L, H, 0), P(0, H, 0)], M['belt_w'])
            for z in np.arange(3.5, H - .9, 1.72): pbox(b, P, 0, L, z - .03, z + .03, 0, .04, M['fr_d'], skip='LR')
            b.tube(P(0, 0, .02), P(0, H - 1., .02), .035, M['fr_d'], 5); k = 1 + 2.2 / Rr; q = [cen + (np.array(v) - cen) * k for v in (Y1[i], Y1[(i + 1) % N])]
            for z, fl in ((3.35, 1), (3.95, 0)): f = [(*Y1[i], z), (*q[0], z), (*q[1], z), (*Y1[(i + 1) % N], z)]; b.face(f[::-1] if fl else f, M['black'])
            b.face([(*q[0], 3.35), (*q[1], 3.35), (*q[1], 3.95), (*q[0], 3.95)], M['black'])
        else: wt(b, P, L, H, M, r)
    roof(b, Y1, H, M, r, 7); b.build(col, (0, 0, zy))
    j = next(i for i in range(N) if (curve[0] - 1) % N == i or (curve[-1] + 1) % N == i); 
    # vertical name on the pale pier beside the drum, on the east side; a second, smaller column on the map is not legible and is left out
    a0, a1 = np.array(YG((940, 742))), np.array(YG((923, 742))); mid = a0 + (a1 - a0) * .5; dr = (a0 - a1) / np.linalg.norm(a0 - a1); nq = np.array([dr[1], -dr[0]])
    for i, ch in enumerate('中国石油大学'): p = mid + nq * .10; ce._text(E, ch, 1.35, M['yellow'], col, (*p, zy + 14.6 - 1.75 * i), (math.pi / 2, 0, math.atan2(dr[1], dr[0])), 'STXINGKA.TTF', .05)
    # pergola in the long garden (p12_16), position inferred
    u, v = np.array(RJ((400, 800))), np.array(RJ((408, 900))); P, L = line(tuple(u), tuple(v)); [pbox(mb, P, t - .13, t + .13, 0, 2.6, e - .13, e + .13, M['cop']) for t in np.arange(.2, L, 2.8) for e in (-1.2, 1.2)]; [pbox(mb, P, 0, L, 2.6, 2.8, e - .1, e + .1, M['cop']) for e in (-1.2, 1.2)]; [pbox(mb, P, t - .05, t + .05, 2.8, 2.94, -1.7, 1.7, M['cop']) for t in np.arange(.1, L, .7)]
    mb.build(col)
    # -------- planting
    F = FOOT; bad = lambda x, y, m: any(inside((x, y), inset(f, -m)) for f in F)
    kinds = protos; tree = lambda k, x, y, s: inst(kinds[k][int(r.integers(len(kinds[k])))], veg, x, y, dz(x, y), 1, rz=r.uniform(0, 6.283), sc=(s, s, s * r.uniform(.94, 1.06)))
    def row(a, b, step, ks, s):
        a, b = np.array(a), np.array(b); m = int(np.linalg.norm(b - a) / step)
        for i in range(m + 1): p = a + (b - a) * i / max(1, m) + r.normal(0, .2, 2); bad(*p, 2.6) or tree(ks[i % len(ks)], *p, s * r.uniform(.9, 1.08))
    for a, b in (((975, 60), (1035, 1240)), ): row(RJ(a), RJ(b), 8., ('GK',), .8)
    for x0, x1 in ((560, 940),): row(RJ((x0, 1262)), RJ((x1, 1236)), 8., ('GK',), .85)
    row(RJ((148, 560)), RJ((170, 1000)), 8., ('GK', 'BR'), .7); row(YG((985, 150)), YG((985, 760)), 7.5, ('GK',), .8); row(YG((430, 893)), YG((850, 893)), 7.5, ('GK',), .75)
    for x, y in ((960, 830), (930, 872), (985, 800)): tree('MP' if x != 960 else 'BR', *YG((x, y + 10)), .5)
    for b in beds:
        X, Y = [p[0] for p in b], [p[1] for p in b]; ar = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(b, b[1:] + b[:1]))) / 2; got = []
        for _ in range(200):
            if len(got) >= min(9, ar / 45): break
            x, y = r.uniform(min(X), max(X)), r.uniform(min(Y), max(Y)); s = .62
            if inside((x, y), b) and not bad(x, y, 3.) and all(math.dist((x, y), q) > 5 for q in got) and not (abs((np.array([x, y]) - A - d * 7) @ nn - 3) < 7 and abs((np.array([x, y]) - (A + B) / 2) @ d) < 12): got.append((x, y)); tree(('BR', 'GG', 'MP', 'GK')[int(r.integers(4))], x, y, s)
        for _ in range(int(min(30, ar / 14))):
            x, y = r.uniform(min(X), max(X)), r.uniform(min(Y), max(Y)); s = r.uniform(.7, 1.05)
            if inside((x, y), inset(ccw(b), .7)) and not bad(x, y, 1.2): inst(E.BU[int(r.integers(len(E.BU)))], veg, x, y, dz(x, y) + .04, 1, rz=r.uniform(0, 6.28), sc=(s, s, s))
    for o in veg.objects: o.display_type = 'BOUNDS'
    # -------- cameras (eye level is true height above the local ground)
    c = lambda p: tuple(p)
    a = np.array(RJ((330, 1150))); look('Campus_Runjie', (*RJ((190, 1300)), 1.7), (*RJ((392, 1088)), 15.5), 21, (1500, 1000)); look('Campus_RunjieAir', (*RJ((-150, 1640)), 95.), (*RJ((520, 700)), 0.), 34, (1600, 1000)); look('Campus_RunjieCourt', (*RJ((345, 960)), 1.7), (*RJ((700, 800)), 8.), 24, (1500, 1000))
    look('Campus_Yangguang', (*YG((1125, 1010)), zy + 1.9), (*YG((880, 760)), zy + 9.), 26, (1500, 1000)); look('Campus_YangguangAir', (*YG((1420, 1320)), 85.), (*YG((560, 480)), 0.), 34, (1600, 1000))
    bpy.data.objects['Campus_RunjieCourt']['ev'] = .95; bpy.data.objects['Campus_Runjie']['ev'] = -.1
    new = [m for m in bpy.data.materials if m not in old]; add_haze((.55, .66, .80), 8000., .62, only=new); print('dormitories: %d city objects removed, %d new materials' % (n, len(new)))
