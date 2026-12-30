# Huicai student apartments: six bars in the user photo of December 2026 -- six storeys, dark grey render on floors 1-2 and 5-6, brick-red panels on floors 3-4,
# thin white string courses, paired white windows with a condenser below each, three slim top-hung windows near the corners of the end walls, and an open stair
# framed by tall dark fins in the middle of every bar (its frames cross the roof on the satellite images).  The back walls are assumed to match.
import bpy, math
import numpy as np
from kit2 import *
from campus_b import rc, inset
G = np.random.default_rng(6106); _X = {}

def mats():
    if _X: return _X
    X = _X
    X['grey'] = mat_tile('HC_GreyRender', (.125, .130, .130), (.115, .120, .120), (.075, .078, .078), 5.2, 3.03, .010, .80, streak=.14, blotch=.14, speck=.05)
    X['red'] = mat_tile('HC_BrickRed', (.33, .098, .058), (.29, .086, .052), (.19, .080, .058), .24, .075, .010, .78, .5, streak=.10, blotch=.14)
    X['fin'] = mat_plain('HC_FinGrey', (.085, .090, .092), .7, var=.12); X['rec'] = mat_plain('HC_Recess', (.045, .048, .050), .8, var=.10)
    X['line'] = mat_plain('HC_StringCourse', (.60, .59, .56), .6, var=.08); X['sign'] = mat_plain('HC_SignBlue', (.02, .15, .40), .4, var=.05)
    X['shed'] = mat_glass('HC_ShedSheet', (.10, .12, .13), (.24, .28, .30), .30, .12, .10); return X

def bar(name, x0, x1, y0, y1, h, M, coll, ac, stub=False, shed=False):
    X = mats(); mb = MB(name); nf = 6; fh = h / nf; poly = rc(x0, x1, y0, y1); MW = 10.4; Z = ((0, 2, 'grey'), (2, 4, 'red'), (4, 6, 'grey'))
    win = lambda t, f, w=1.72, hh=1.68, mu=(3, 2), **k: dict(t=t, z=f * fh + 1.72, w=w, h=hh, glass=M['gl_b'], frame=M['fr_w'], mull=mu, zs=[0, .70, 1], deep=.13, sill=X['line'], **k)
    for idx in range(4):
        P, L = line(poly[idx], poly[(idx + 1) % 4])
        if idx in (0, 2):
            ma, mb_ = L / 2 - MW / 2, L / 2 + MW / 2; n = max(3, round(ma / 6.3)); pit = (ma - .9) / n; cs = [.7 + pit * (i + .5) for i in range(n)] + [mb_ + .2 + pit * (i + .5) for i in range(n)]
            for f0, f1, mt in Z:
                for a, b in ((0, ma), (mb_, L)): facade(mb, P, a, b, f0 * fh, f1 * fh, X[mt], [win(t + s, f) for f in range(f0, f1) for t in cs if a < t < b for s in (-1.08, 1.08)], M['fr_w'])
            # open stair: recessed dark wall with landings behind five tall fins
            pbox(mb, P, ma, mb_, 0, h, -2.2, -2.0, X['rec']); [mb.face([P(t, 0, 0), P(t, 0, -2.), P(t, h, -2.), P(t, h, 0)][::s], X['rec']) for t, s in ((ma, 1), (mb_, -1))]
            for f in range(1, nf + 1): pbox(mb, P, ma, mb_, f * fh - .16, f * fh, -2.0, -.05, X['fin']); f < nf and [pbox(mb, P, ma, mb_, f * fh + z, f * fh + z + .05, -.14, -.09, M['galv']) for z in (.35, .70, 1.05)]
            for f in range(nf): [pbox(mb, P, t - .8, t + .8, f * fh + .95, f * fh + 2.35, -2.0, -1.94, M['gl_d']) for t in (ma + 2.6, L / 2, mb_ - 2.6)]
            for i in range(5): t = ma + .2 + (MW - .4) * i / 4; pbox(mb, P, t - .19, t + .19, 0 if i in (0, 4) else 2.95, h + 1.35, -.35, .95, X['fin'])
            pbox(mb, P, ma, mb_, 2.75, 2.98, -.3, 1.15, X['fin'])
            for z in (1, 2, 3, 4): [pbox(mb, P, a, b, z * fh - .045, z * fh + .045, 0, .045, X['line'], skip='B') for a, b in ((-.03, ma), (mb_, L + .03))]
            [pbox(mb, P, a, b, 5 * fh - .10, 5 * fh + .08, 0, .10, X['fin'], skip='B') for a, b in ((-.05, ma), (mb_, L + .05))]
            for t in cs:
                for s in (-1.08, 1.08):
                    for f in range(nf):
                        if G.random() < .88: ac(mb, P, t + s + .28, f * fh + .24, M, d=.04)
        else:
            tr = [2.6, L - 2.6]; one = lambda t, f: [win(t + s, f, .60, 1.55, (1, 2)) for s in (-1.05, 0, 1.05)]
            for f0, f1, mt in Z: facade(mb, P, 0, L, f0 * fh, f1 * fh, X[mt], [o for f in range(f0, f1) for t in tr for o in one(t, f)], M['fr_w'])
            for z in (1, 2, 3, 4): pbox(mb, P, -.03, L + .03, z * fh - .045, z * fh + .045, 0, .045, X['line'], skip='B')
            pbox(mb, P, -.05, L + .05, 5 * fh - .10, 5 * fh + .08, 0, .10, X['fin'], skip='B')
            for t in tr: [ac(mb, P, t + .75, f * fh + .22, M, d=.04) for f in range(nf)]
            # end-wall door with a plain blue board (lettering not legible)
            t = L / 2; pbox(mb, P, t - 1.7, t + 1.7, 0, 2.75, 0, 1.3, X['grey']); pbox(mb, P, t - .75, t + .75, .05, 2.2, 1.3, 1.36, M['ac_w']); pbox(mb, P, t - 1.65, t + 1.65, 2.75, 3.50, .95, 1.10, X['sign'], ); pbox(mb, P, t - 1.75, t + 1.75, 2.72, 2.80, 0, 1.5, X['line'])
        pbox(mb, P, 0, L, -.1, .40, 0, .05, M['plinth_d'], skip='B')
    par = .75; zr = h - par; q = inset(poly, .28); mb.face([(*p, zr) for p in q], M['rf_d'])
    for i in range(4): j = (i + 1) % 4; mb.face([(*poly[i], h), (*poly[j], h), (*q[j], h), (*q[i], h)], X['line']); mb.face([(*q[j], zr), (*q[i], zr), (*q[i], h), (*q[j], h)], X['grey'])
    xm = (x0 + x1) / 2      # frames of the stair crossing the roof
    for i in range(5): x = xm - MW / 2 + .2 + (MW - .4) * i / 4; mb.box(x - .19, x + .19, y0 - .95, y1 + .95, h + .75, h + 1.35, X['fin'], bottom=True)
    for y in np.linspace(y0 + 2.5, y1 - 2.5, 4): mb.box(xm - MW / 2, xm + MW / 2, y - .13, y + .13, h + .80, h + 1.10, X['fin'], bottom=True)
    for x in np.arange(x0 + 5, x1 - 4, 7.4):
        for y in (y0 + (y1 - y0) * .32, y0 + (y1 - y0) * .68): abs(x - xm) > MW / 2 + 1 and mb.box(x - .4, x + .4, y - .4, y + .4, zr, zr + 1.0, X['line'])
    if stub:      # stair block on the north side near the east end (satellite image; windows assumed)
        a, b = x1 - 15.5, x1 - 8.; p2 = rc(a, b, y1 - .1, y1 + 10.8)
        for k in (1, 2, 3): P, L = line(p2[k], p2[(k + 1) % 4]); facade(mb, P, 0, L, 0, h + .6, X['grey'], [win(L / 2, f, 1.5, 1.5) for f in range(nf)], M['fr_w'])
        mb.face([(*p, h + .6) for p in p2], M['rf_d'])
    if shed:      # arched cycle shed in front of the west end
        a, b, ya, yb = x0 + 5.5, x0 + 15.5, y0 - 5.0, y0 - 2.9; ar = [(ya + (yb - ya) * i / 12, 2.0 + .62 * math.sin(math.pi * i / 12)) for i in range(13)]
        for (u, z), (v, w) in zip(ar, ar[1:]): mb.face([(a, u, z), (b, u, z), (b, v, w), (a, v, w)], X['shed']); mb.face([(a, v, w - .03), (b, v, w - .03), (b, u, z - .03), (a, u, z - .03)], X['shed'])
        for x in np.linspace(a, b, 6):
            for y in (ya, yb): mb.tube((x, y, 0), (x, y, 2.0), .035, M['galv'], 8)
            [mb.tube((x, u, z - .04), (x, v, w - .04), .022, M['galv'], 6) for (u, z), (v, w) in zip(ar, ar[1:])]
        for y in (ya, yb): mb.tube((a, y, 2.0), (b, y, 2.0), .03, M['galv'], 8)
    mb.build(coll)
