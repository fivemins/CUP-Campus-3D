# 化工楼 A 座北入口 North entrance of chemistry building A: concave fascia with two sharp tips, glass lobby, glazed porch, curved curtain wall behind. TRUE metres, ground z = 0.
# Plan of the fascia: Esri satellite image (moved north by LEAN x height). Heights: video BV1vf4y1q7s8 00:38-00:40, camera solved from the tips and the arc
# (eye (180.4, 136.2, 1.6), looking 218 deg, 38 mm, residual < 15 px): soffit 6.4, top 9.3. Steps, platform and point-fixed glass: same video 00:50.
# 推测: 弧形幕墙的总高（画面没有拍到顶）、门厅内部、南侧背面。
import bpy, math, numpy as np
from kit2 import *
from kit import line
C, R, HALF = (166., 136.), 18.7, math.asin(10.6 / 18.7)      # concave arc: centre lies in front of the building
ZF, Z0, Z1, HT = .75, 6.4, 9.3, 21.4
DR, RD = (166., 93.9), 16.3                                    # convex curtain wall behind
WEND, EEND = (147., 111.3), (186.2, 111.2)


def concave(r, half, off=0.):
    """front of a concave arc seen from the north: t runs from the east end to the west, d towards the viewer"""
    return (lambda t, z, d: (C[0] + (r - d) * math.sin(half + off - t / r), C[1] - (r - d) * math.cos(half + off - t / r), z)), 2 * half * r

def face_to(q, n):
    """edge of polygon q whose outward normal is closest to n"""
    e = [(np.array(q[(i + 1) % len(q)], float) - q[i]) for i in range(len(q))]; return max(range(len(q)), key=lambda i: (e[i][1] * n[0] - e[i][0] * n[1]) / np.linalg.norm(e[i]))

def _cut(p, d, q, e):
    """intersection of the lines p + s d and q + u e"""
    s = np.linalg.solve(np.array([[d[0], -e[0]], [d[1], -e[1]]]), np.array(q, float) - p)[0]; return np.array(p, float) + s * np.array(d)

def outline(o):
    """fascia line moved outwards by o (negative = inwards): arc from east to west, then the west return, closed inside the towers"""
    r = R - o; S = []
    for sg, end in ((1, EEND), (-1, WEND)):
        t = np.array([C[0] + sg * R * math.sin(HALF), C[1] - R * math.cos(HALF)]); u = (np.array(end) - t) / np.linalg.norm(np.array(end) - t); n = np.array([u[1], -u[0]]); n = n if n[1] > 0 else -n
        a, b = t + n * o, np.array(end) + n * o; w = a - C; k = w @ u; s = -k - math.sqrt(k * k - (w @ w - r * r)); s2 = -k + math.sqrt(k * k - (w @ w - r * r)); s = min((s, s2), key=abs); S.append((a + u * s, b))
    ang = [math.atan2(p[0] - C[0], C[1] - p[1]) for p, _ in S]; A = [(C[0] + r * math.sin(a), C[1] - r * math.cos(a)) for a in np.linspace(ang[0], ang[1], 41)]
    return A, [tuple(p) for _, p in S]

def closed(o): A, (e, w) = outline(o); return A + [w, (150., 107.5), (161., 102.), (171., 102.), (181., 106.5), e]


def build(c, E, west, east):
    M, coll = c.M, c.coll; G = E.CLEAR['WindowGlass']; pan = mat_plain('CA_Panel', (.50, .485, .465), .5, var=.05, scale=.5); jo = mat_plain('CA_Joint', (.17, .165, .16), .8); sof = mat_plain('CA_Soffit', (.13, .13, .13), .6); red = mat_plain('CA_Red', (.55, .012, .030), .35)
    grey = mat_plain('CA_CanopyGrey', (.23, .23, .235), .45, .3, var=.05); cream = mat_plain('CA_LobbyWall', (.42, .40, .37), .7, var=.06); m = MB('ChemA_Entrance'); fd = M['fd']; st = E.silver
    # ---- fascia: three rows of panels under a narrow top course
    A, (e, w) = outline(0.); P, L = concave(R, HALF); rows = [Z0 + .02, Z0 + .95, Z0 + 1.88, Z1 - .16]
    def panels(P, L, n, seg):
        facade(m, P, 0, L, Z0, Z1, pan, [], pan, seg=seg); tt = np.linspace(0, L, max(1, round(L / seg)) + 1) if seg else [0, L]
        for t in np.linspace(0, L, n + 1)[1:-1]: m.face([P(t - .012, Z0, .005), P(t + .012, Z0, .005), P(t + .012, Z1, .005), P(t - .012, Z1, .005)], jo)
        for z in rows:
            for a, b in zip(tt, tt[1:]): m.face([P(a, z - .012, .012), P(b, z - .012, .012), P(b, z + .012, .012), P(a, z + .012, .012)], jo)
    panels(P, L, 18, .55); PW, LW = line(A[-1], w); PE, LE = line(e, A[0]); panels(PW, LW, 10, 0); panels(PE, LE, 10, 0)
    I, (ie, iw) = outline(-.30); ring, inn = [e] + A + [w], [ie] + I + [iw]
    for i in range(len(ring) - 1): a, b, a_, b_ = ring[i], ring[i + 1], inn[i], inn[i + 1]; m.face([(*a, Z1), (*b, Z1), (*b_, Z1), (*a_, Z1)], M['cop']); m.face([(*b_, Z1 - .5), (*a_, Z1 - .5), (*a_, Z1), (*b_, Z1)], pan)
    m.face([(*p, Z1 - .5) for p in closed(-.05)], M['rg']); m.face([(*p, Z0) for p in closed(0.)[::-1]], sof)
    # ---- lobby: point-fixed glass 1 m behind the fascia, white tubes behind the joints, stone columns at the tips
    g, (ge, gw) = outline(-1.); rg = R + 1.; hg = math.atan2(g[0][0] - C[0], C[1] - g[0][1]); Pg, Lg = concave(rg, hg); zz = [ZF, ZF + 1.9, ZF + 3.8, Z0]
    def glass(P, L, n, k=1):
        tt = np.linspace(0, L, n + 1)
        for a, b in zip(tt, tt[1:]):
            for u, v in zip(zz, zz[1:]):
                s = [a + (b - a) * i / k for i in range(k + 1)]; [m.face([P(p, u, 0), P(q, u, 0), P(q, v, 0), P(p, v, 0)], G) for p, q in zip(s, s[1:])]
            for v in zz[1:-1]: m.tube(P(a, v, 0), P(b, v, 0), .016, fd, 5)
            for v in (ZF + .03, Z0 - .03): m.tube(P(a, v, 0), P(b, v, 0), .035, st, 5)
        for t in tt:
            m.tube(P(t, ZF, 0), P(t, Z0, 0), .016, fd, 5); q = P(t, 0, -.42); m.cyl(q[0], q[1], .10, .10, ZF, Z0, M['white'], 14)
            for v in zz[1:-1]:
                for dt in (-.10, .10):
                    for dv in (-.10, .10): m.tube(P(t + dt, v + dv, -.02), P(t + dt, v + dv, .03), .028, st, 8)
                m.tube(P(t, v, -.02), P(t, v, -.42), .022, st, 6)
    glass(Pg, Lg, 16, 2); Qw, lw = line(g[-1], gw); Qe, le = line(ge, g[0]); glass(Qw, lw, 8); glass(Qe, le, 8)
    for q, f in ((Qw, 1.1), (Qe, le - 1.1)): x, y, _ = q(f, 0, -1.15); m.cyl(x, y, .42, .42, ZF, Z0, pan, 28)
    for t in np.linspace(3.5, Lg - 3.5, 4): x, y, _ = Pg(t, 0, -2.6); m.cyl(x, y, .36, .36, ZF, Z0, pan, 24)
    cei = closed(-1.05); m.face([(*p, Z0 - .02) for p in cei[::-1]], E.IM['ceil']); m.face([(*p, ZF + .002) for p in cei], E.floor if hasattr(E, 'floor') else E.granite)
    PD = arc(DR[0], DR[1], RD); mid = math.pi * RD; ha = 11.0; facade(m, PD, mid - ha, mid + ha, ZF, Z0, cream, [dict(t=mid + s * 5.2, z=ZF + 1.2, w=1.8, h=2.4, glass=M['gd'], frame=fd, mull=(2, 1), deep=.2) for s in (-1, 1)], cream, seg=.8)
    for t in np.linspace(2, Lg - 2, 7):
        for d in (-1.6, -3.8): x, y, _ = Pg(t, 0, d); m.box(x - .30, x + .30, y - .30, y + .30, Z0 - .07, Z0 - .04, E.IM['on'], bottom=True)
    # ---- porch: concentric with the fascia, thin grey roof, silver frame, sliding door in the middle bay
    hp = math.radians(15.3); rp = rg - 2.9; of = -1.1 / rp; Pp, Lp = concave(rp, hp, of); zc = 4.45; zd = ZF + 2.55
    hc = math.radians(17.4); Pc, Lc = concave(rp - .75, hc, of); at = lambda r, a: (C[0] + r * math.sin(a + of), C[1] - r * math.cos(a + of)); an = np.linspace(hc, -hc, 17)
    can = [at(rp - .75, a) for a in an] + [at(rg - .02, a) for a in an[::-1]]; m.prism(can, zc, zc + .46, grey, grey, bottom=True)
    for i in range(16): a, b = [Lc * (i + k) / 16 for k in (0, 1)]; pbox(m, Pc, a, b, zc + .34, zc + .50, -.02, .07, grey)
    bay = [0, 1.0, 2.0, 2.0 + (Lp - 4.) / 2, Lp - 2.0, Lp - 1.0, Lp]; dz = (2, 4)
    for i, t in enumerate(bay):
        if i != 3: pbox(m, Pp, t - .075, t + .075, ZF, zc, -.08, .08, st)
    for i in (0, 1, 4, 5):
        a, b = bay[i], bay[i + 1]
        for u, v in ((ZF, zd), (zd, zc)): m.face([Pp(a, u, 0), Pp(b, u, 0), Pp(b, v, 0), Pp(a, v, 0)], G)
        for z in (ZF + .05, zd): pbox(m, Pp, a, b, z - .05, z + .05, -.05, .05, st)
        m.face([Pp(a + .08, ZF + .95, .004), Pp(b - .08, ZF + .95, .004), Pp(b - .08, ZF + 1.10, .004), Pp(a + .08, ZF + 1.10, .004)], M['white'])
    a, b = bay[2], bay[4]; pbox(m, Pp, a, b, zd - .02, zd + .20, -.12, .12, st)
    for u, v in ((a, (a + b) / 2), ((a + b) / 2, b)): m.face([Pp(u, zd + .2, 0), Pp(v, zd + .2, 0), Pp(v, zc, 0), Pp(u, zc, 0)], G)
    pbox(m, Pp, (a + b) / 2 - .03, (a + b) / 2 + .03, zd + .2, zc, -.04, .04, st); doors(m, Pp, a + .08, b - .08, ZF, zd - .02, -.02, 1, st, G, st)
    for sg in (1, -1):
        p, q = (at(rg, hp), at(rp, hp)) if sg > 0 else (at(rp, -hp), at(rg, -hp)); Q, l = line(p, q)
        for k in range(2):
            u, v = l * k / 2, l * (k + 1) / 2; [m.face([Q(u, x, 0), Q(v, x, 0), Q(v, y, 0), Q(u, y, 0)], G) for x, y in ((ZF, zd), (zd, zc))]; pbox(m, Q, v - .05, v + .05, ZF, zc, -.05, .05, st); pbox(m, Q, u, v, zd - .05, zd + .05, -.05, .05, st); pbox(m, Q, u, v, ZF, ZF + .1, -.05, .05, st)
    # ---- platform and five steps along the front, sloping cheeks at both ends
    F, (fe, fw) = outline(.9); xe, xw = F[0][0], F[-1][0]; yf = 121.75; b = [(xw, F[-1][1]), fw, (150., 107.5), (181., 106.5), fe, (xe, F[0][1])]
    for k in range(5): y = yf + .31 * k; m.prism([(xe, y), (xw, y)] + b, -.06, ZF - .15 * k, E.granite, E.granite)
    for x in (xe, xw): m.face([(x - .17, yf, ZF + .12), (x + .17, yf, ZF + .12), (x + .17, yf + 1.45, .14), (x - .17, yf + 1.45, .14)], E.granite); [m.face(f if s > 0 else f[::-1], E.granite) for s in (1, -1) for f in ([(x + .17 * s, yf + 1.45, -.06), (x + .17 * s, yf - 1., -.06), (x + .17 * s, yf - 1., ZF + .12), (x + .17 * s, yf, ZF + .12), (x + .17 * s, yf + 1.45, .14)],)]; m.box(x - .17, x + .17, yf - 1., yf, ZF - .1, ZF + .12, E.granite); m.box(x - .17, x + .17, yf + 1.44, yf + 1.46, -.06, .14, E.granite)
    # ---- curved curtain wall behind, between the towers
    ww, ee = face_to(west, (.7, .7)), face_to(east, (-.7, .7)); lim = []
    for q, i, sg in ((west, ww, 1), (east, ee, -1)):
        p0, p1 = np.array(q[i], float), np.array(q[(i + 1) % 4], float); d = (p1 - p0) / np.linalg.norm(p1 - p0); n = np.array([d[1], -d[0]]); p = p0 - n * .15; z = p - DR; k = z @ d; s = math.sqrt(k * k - z @ z + RD * RD); h = max((p + d * (-k + s), p + d * (-k - s)), key=lambda v: v[1]); lim.append((h, _cut(p, d, (0, 101.64), (1, 0))))
    s_ = lambda p: (math.atan2(p[0] - DR[0], DR[1] - p[1]) % (2 * math.pi)) * RD; te, tw = s_(lim[1][0]), s_(lim[0][0]); ops = []; zb, zt = Z1 - .45, HT - 1.0
    for a, b in ((te + .35, mid - 8.8), (mid - 8.3, mid - 4.7), (mid - 4.2, mid + 4.2), (mid + 4.7, mid + 8.3), (mid + 8.8, tw - .35)):
        if b - a > .7: ops.append(dict(t=(a + b) / 2, z=(zb + zt) / 2, w=b - a, h=zt - zb, glass=M['gb'], frame=fd, mull=(max(1, round((b - a) / 1.2)), 8), deep=.14, fw=.06))
    facade(m, PD, te, tw, Z1 - .5, HT, pan, ops, pan, seg=.6)
    for t in (mid - 4.45, mid + 4.45, mid - 8.55, mid + 8.55): te < t < tw and pbox(m, PD, t - .22, t + .22, Z1 - .5, HT, 0, .32, pan)
    hr = (zt - zb) / 8
    for t, k in ((mid - 3.0, 1), (mid + .6, 1), (mid - .6, 4), (mid - 6.0, 3), (mid + 6.0, 2), (mid + 3.0, 5)):      # awning windows standing open
        z = zb + hr * k; m.face([PD(t - .54, z + .08, .42), PD(t + .54, z + .08, .42), PD(t + .54, z + hr - .06, -.06), PD(t - .54, z + hr - .06, -.06)], M['gb']); f = [PD(t - .54, z + .08, .42), PD(t + .54, z + .08, .42), PD(t + .54, z + hr - .06, -.06), PD(t - .54, z + hr - .06, -.06)]; [m.tube(p, q, .03, fd, 5) for p, q in zip(f, f[1:] + f[:1])]
    body = [PD(t, 0, 0)[:2] for t in np.linspace(te, tw, 30)] + [tuple(lim[0][1]), tuple(lim[1][1])]; m.face([(*p, HT - .5) for p in body], M['rg']); u = [PD(t, 0, -.3)[:2] for t in np.linspace(te, tw, 30)]
    for i in range(29): a, b, a_, b_ = body[i], body[i + 1], u[i], u[i + 1]; m.face([(*a, HT), (*b, HT), (*b_, HT), (*a_, HT)], M['cop']); m.face([(*b_, HT - .5), (*a_, HT - .5), (*a_, HT), (*b_, HT)], pan)
    Q, l = line(body[-2], body[-1]); facade(m, Q, 0, l, 13.3, HT, M['white'], [dict(t=l / 2, z=z, w=l - 2.4, h=2., glass=M['gb'], frame=fd, mull=(8, 2), deep=.15) for z in (15.6, 19.2)], M['white']); pbox(m, Q, 0, l, HT - .5, HT + .02, -.3, 0, M['white'])
    # ---- lower half-round wing on the garden side, unchanged
    y0 = 101.64; B = arc(166, y0, 13.); T = math.pi * 13 / 2
    facade(m, B, -T, T, 0, 13.4, M['white'], [dict(t=0, z=2.4 + 4.2 * k, w=2 * T - 2.4, h=2.6, glass=M['gb'], frame=fd, mull=(26, 2), deep=.15) for k in range(3)], M['white'], seg=.8); m.prism([(166 + 13.3 * math.cos(a), y0 + 13.3 * math.sin(a)) for a in np.linspace(-math.pi, 0, 31)], 13.4, 14., M['cop'], M['rg'])
    m.build(coll)
    # ---- red letters follow the arc
    zh, en = bpy.data.fonts.load(r'C:\Windows\Fonts\simhei.ttf', check_existing=True), bpy.data.fonts.load(r'C:\Windows\Fonts\arialbd.ttf', check_existing=True)
    def put(txt, size, font, t, z):
        o = E.text(txt, size, red, coll, .04); o.data.bevel_depth = .006; o.data.font = font; a, b = P(t - .1, 0, 0), P(t + .1, 0, 0); o.location = P(t, z, .06); o.rotation_euler = (math.pi / 2, 0, math.atan2(b[1] - a[1], b[0] - a[0])); return o
    for i, ch in enumerate('化学工程与环境学院'): put(ch, 1.0, zh, L / 2 + .4 + (i - 4) * 1.19, Z0 + 1.62)
    W = [put(w, .50, en, L / 2, Z0 + .86) for w in 'College of Chemical Engineering and Environment'.split()]; bpy.context.view_layer.update(); d = [o.dimensions.x for o in W]; gap = .17; k = 10.3 / (sum(d) + gap * 5); t = L / 2 + .4 - 5.15
    for o, x in zip(W, d): x *= k; q = t + x / 2; o.data.size *= k; a, b = P(q - .1, 0, 0), P(q + .1, 0, 0); o.location = P(q, Z0 + .86, .06); o.rotation_euler = (math.pi / 2, 0, math.atan2(b[1] - a[1], b[0] - a[0])); t += x + gap * k


def cameras(E):
    E.look('Campus_ChemEntry', (180.4, 136.2, 1.6), (180.4 - .6157 * 10, 136.2 - .788 * 10, 1.6 + 2.47), 38, (1920, 1080)); E.look('Campus_ChemFront', (168.5, 134.4, 1.7), (165.9, 117., 5.6), 20, (1500, 1000))
    bpy.data.objects['Campus_ChemEntry']['ev'] = .6; bpy.data.objects['Campus_ChemFront']['ev'] = .5
