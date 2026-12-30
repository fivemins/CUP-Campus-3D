# Buildings of the north campus around the library. TRUE metres, scene frame (library centre = origin, +Y = campus axis).
# Plans: roof outlines traced from satellite imagery, moved north by LEAN*height because the imagery is off-nadir.
# Storeys, façade types and names: official campus map (map.cup.edu.cn) and the photos in assets/refs/cup_official.
# Heights marked "~" in README are storeys x typical storey height, not surveyed.
import bpy, math
import numpy as np
from kit2 import *
RB = np.random.default_rng(404); LEAN = .28

# ---------------------------------------------------------------- plan helpers
def rc(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def eg(a, b, w):
    """rectangle on edge a->b, extending w to the left of it"""
    (ax, ay), (bx, by) = a, b; L = math.hypot(bx - ax, by - ay); n = (-(by - ay) / L * w, (bx - ax) / L * w); return [a, b, (bx + n[0], by + n[1]), (ax + n[0], ay + n[1])]
def rr(cx, cy, L, W, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in ((-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2))]
def inset(poly, d):
    n = len(poly); out = []
    for i in range(n):
        p, q, r = (np.array(poly[k % n], float) for k in (i - 1, i, i + 1)); u, v = (q - p) / np.linalg.norm(q - p), (r - q) / np.linalg.norm(r - q); nu, nv = np.array([-u[1], u[0]]), np.array([-v[1], v[0]]); c = 1 + nu @ nv; out.append(tuple(q + (nu + nv) * d / max(.3, c)))
    return out
def inside(p, poly):
    c = False; n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0: c = not c
    return c

class Campus:
    def __init__(s, E, coll):
        s.E, s.coll, s.M, s.foot = E, coll, {}, []; M = s.M; t = mat_tile; p = mat_plain
        M['white'] = t('CampWhite', (.43, .43, .415), (.405, .405, .39), (.20, .20, .19), 1.0, 1.0, .012, .45, streak=.09, blotch=.10)
        M['wtile'] = t('CampWallTile', (.44, .435, .42), (.40, .395, .38), (.25, .245, .235), .50, .25, .010, .35, .5, streak=.10, blotch=.12)
        M['bgrey'] = t('CampBlueGrey', (.150, .215, .250), (.130, .190, .225), (.045, .06, .07), .95, .95, .014, .30, streak=.07, blotch=.08)
        M['grey'] = t('CampGrey', (.30, .30, .295), (.275, .275, .27), (.13, .13, .13), 1.2, .6, .012, .5, streak=.09, blotch=.10)
        M['cream'] = t('CampCream', (.47, .425, .335), (.45, .405, .32), (.30, .27, .215), 3.4, 3.3, .010, .7, streak=.13, blotch=.14)
        M['ftile'] = t('FitnessTile', (.50, .485, .455), (.475, .46, .43), (.20, .19, .175), .22, .46, .010, .45, streak=.06, blotch=.08)
        M['gym'] = t('GymPanel', (.52, .465, .395), (.495, .445, .38), (.18, .155, .13), 2.6, 2.4, .016, .75, streak=.12, blotch=.16, relief=.3)
        M['olive'] = t('CampOlive', (.235, .205, .130), (.215, .190, .120), (.12, .105, .07), .6, .3, .010, .7, .5, streak=.10)
        M['twh'] = t('TowerWhite', (.455, .452, .445), (.43, .428, .42), (.19, .19, .185), 1.2, .97, .010, .38, streak=.04, blotch=.05); M['tbe'] = t('TowerBeige', (.318, .296, .264), (.292, .272, .243), (.12, .11, .095), 1.2, .97, .010, .40, streak=.05, blotch=.08)
        M['spand'] = p('Spandrel', (.215, .185, .150), .5, var=.06); M['louv'] = p('LouvreDark', (.045, .046, .050), .5, .3, var=.05); M['orange'] = p('Cornice', (.46, .15, .055), .7, var=.10)
        M['beige'] = t('LowBeige', (.44, .36, .235), (.42, .345, .225), (.30, .245, .16), 4., 3., .008, .8, streak=.10, blotch=.12); M['yel'] = p('ShedYellow', (.50, .37, .16), .6, var=.08)
        M['rg'] = p('RoofGravel', (.135, .131, .122), .95, var=.30, scale=.22, bump=.4, bscale=30); M['rd'] = p('RoofFelt', (.074, .075, .079), .9, var=.35, scale=.18, bump=.3); M['cop'] = p('Coping', (.47, .465, .45), .6, var=.10); M['plinth'] = t('Plinth', (.17, .165, .16), (.15, .145, .14), (.06, .06, .06), .9, .45, .008, .5, streak=.05)
        M['fr'] = p('WinFrameWhite', (.55, .56, .56), .4, var=.04); M['fd'] = p('WinFrameDark', (.055, .065, .075), .4, .4, var=.05); M['ac'] = p('ACWhite', (.52, .52, .50), .5, var=.10); M['acg'] = p('ACGrille', (.10, .10, .10), .6); M['duct'] = p('DuctWhite', (.50, .50, .49), .35, .25, var=.10, scale=2.)
        M['bmet'] = t('RoofBlueMetal', (.030, .115, .40), (.034, .125, .42), (.012, .05, .20), .45, 60., .02, .35, streak=.04); M['lbm'] = t('RoofPaleBlueMetal', (.22, .36, .46), (.24, .38, .48), (.12, .20, .27), .45, 60., .02, .35, streak=.08); M['dkm'] = t('RoofDarkRib', (.075, .078, .078), (.085, .088, .088), (.02, .02, .02), .32, 60., .04, .6, streak=.06); M['redr'] = p('RoofRed', (.34, .115, .075), .8, var=.18, scale=.4)
        M['solar'] = t('SolarCell', (.012, .018, .045), (.015, .022, .055), (.16, .17, .19), 1.0, 1.65, .03, .12, streak=0, speck=0); M['gb'] = mat_glass('GlassBlueSky', (.010, .032, .075), (.035, .085, .15), .25, .02, .15); M['gw'] = mat_glass('GlassOffice', (.012, .020, .030), (.27, .275, .27), .24, .03); M['gd'] = mat_glass('GlassDark', (.006, .010, .012), (.03, .04, .045), .2, .02, .1); M['gt'] = mat_glass('GlassTeal', (.012, .042, .050), (.10, .17, .18), .25, .03, .05); M['sky'] = mat_glass('SkylightGlass', (.10, .16, .19), (.30, .38, .40), .5, .05, .1)
        # aged matt paint: with a glossier coat the flat roof facets mirror the low sun as hard white slits
        M['gbl'] = t('GymBlue', (.050, .255, .50), (.055, .265, .51), (.030, .16, .34), 3.4, 60., .012, .74, streak=.10); M['grib'] = mat_plain('GymRib', (.025, .13, .30), .85, var=.05)
        M['sred'] = p('SignCrimson', (.42, .010, .018), .5, var=.05); M['wood'] = p('CampBenchWood', (.45, .15, .05), .55, var=.2, scale=3)

    # ------------------------------------------------------------ wall styles: f(mb, P, L, z0, z1)
    def punch(s, wall, fl=3.8, n=4, pitch=3.4, w=2., h=1.9, sill=.9, z=0., glass='gw', frame='fr', mull=(2, 1), zs=None, margin=.8, ac=0., deep=.16, sp=0., spm='spand', plinth=.6, skip=None, stains=True, sills=True, lite=False):
        M = s.M
        def f(mb, P, L, z0, z1):
            m = int((L - 2 * margin - w) / pitch + 1e-6) + 1; of = (L - (m - 1) * pitch) / 2; ops = []
            for k in range(n):
                for j in range(max(0, m)):
                    if skip and skip(j, k, m): continue
                    c = z0 + z + k * fl + sill; o = dict(t=of + j * pitch, z=c + (h - sp) / 2, w=w, h=h + sp, glass=M[glass], frame=M[frame], mull=mull, deep=deep, fw=.07, lite=lite)
                    if zs: o['zs'] = zs
                    if sp: q = sp / (h + sp); o.update(mull=(mull[0], mull[1] + 1), zs=[0, q] + ([q + (1 - q) * i / mull[1] for i in range(1, mull[1])]) + [1], alt=(lambda pp, r, c=c: M[spm] if r < c - .01 else None))
                    elif sills: o['sill'] = M['cop']
                    if o['z'] + o['h'] / 2 < z1 - .2: ops.append(o)
                    if RB.random() < ac: s.acunit(mb, P, o['t'] + w / 2 + .1 - (.0 if RB.random() < .5 else w), c - .75)
            facade(mb, P, 0, L, z0, z1, M[wall], ops, M['fr'] if frame == 'fr' else M[wall], dirt=s.E.stM if stains else None)
            if plinth: pbox(mb, P, 0, L, z0 - .3, z0 + plinth, 0, .05, M['plinth'], skip='B')
        return f
    def ribbon(s, wall, fl=3.8, n=4, h=1.9, sill=.95, z=0., m=1.25, margin=.5, glass='gw', frame='fr', deep=.18, fins=None, plinth=.6, ac=0., spand=None, two=True):
        M = s.M
        def f(mb, P, L, z0, z1):
            ops = []; W = L - 2 * margin; nx = max(1, round(W / m))
            if W < 1.: return s.blank(wall)(mb, P, L, z0, z1)
            for k in range(n):
                c = z0 + z + k * fl + sill
                if c + h < z1 - .15: ops.append(dict(t=L / 2, z=c + h / 2, w=W, h=h, glass=M[glass], frame=M[frame], mull=(nx, 2 if two else 1), zs=[0, .68, 1] if two else None, deep=deep, fw=.06, sill=M['cop']))
                for _ in range(RB.poisson(ac * W / 6)): s.acunit(mb, P, RB.uniform(margin, L - margin - .9), c - .72)
            facade(mb, P, 0, L, z0, z1, M[wall], ops, M[wall], dirt=s.E.stM)
            if fins:
                fm, sp, d, w = fins[:4]; k = max(1, round(W / sp))
                for i in range(k + 1): t = margin + W * i / k; pbox(mb, P, t - w / 2, t + w / 2, z0 + (fins[4] if len(fins) > 4 else 0), z1 + .3, 0, d, M[fm], skip='B')
            if plinth: pbox(mb, P, 0, L, z0 - .3, z0 + plinth, 0, .05, M['plinth'], skip='B')
        return f
    def curt(s, wall, fl=3.9, m=1.35, margin=.4, lo=.25, hi=.8, glass='gb', frame='fd', sp=.9, spm='gd', fins=None, deep=.12):
        M = s.M
        def f(mb, P, L, z0, z1):
            W, H = L - 2 * margin, z1 - z0 - lo - hi
            if W < 1. or H < 1.: return s.blank(wall)(mb, P, L, z0, z1)
            zz = [0.]; k = 0
            while zz[-1] < H - .6:
                for v in ((k + 1) * fl - sp, (k + 1) * fl): (v < H - .3) and zz.append(v)
                k += 1
                if k * fl > H: break
            zz = [q / H for q in zz] + [1.]; nx = max(1, round(W / m)); bnd = [((i + 1) * fl - sp) for i in range(20)]
            o = dict(t=L / 2, z=z0 + lo + H / 2, w=W, h=H, glass=M[glass], frame=M[frame], mull=(nx, len(zz) - 1), zs=zz, deep=deep, fw=.07, fd=.09, alt=lambda p, r: M[spm] if any(abs(r - z0 - lo - b) < .02 for b in bnd) else None); facade(mb, P, 0, L, z0, z1, M[wall], [o], M[wall])
            if fins:
                fm, sp_, d, w = fins; k = max(1, round(W / sp_))
                for i in range(k + 1): t = margin + W * i / k; pbox(mb, P, t - w / 2, t + w / 2, z0 + lo, z1, -deep, d, M[fm], skip='B')
        return f
    def louvre(s, rows=2, border=1.3, sp=.85, wall='twh', d=.0, lo=None, win=4, fin=None):
        """white stone frame with vertical fins and slit windows between them (podium of the main tower)"""
        M = s.M; fm = M[fin or 'louv']
        def f(mb, P, L, z0, z1):
            b0 = border if lo is None else lo; H = (z1 - z0 - border - b0 - .9 * (rows - 1)) / rows; ops = []
            for k in range(rows): z = z0 + b0 + k * (H + .9); nx = max(1, round((L - 2 * border) / sp)); ops.append(dict(t=L / 2, z=z + H / 2, w=L - 2 * border, h=H, glass=M['gd'] if fin else M['louv'], frame=M['louv'], mull=(nx, 1), deep=.55, lite=True, alt=lambda p, r: M['gw'] if int(p / sp + .5) % win == 1 else None))
            facade(mb, P, 0, L, z0, z1, M[wall], ops, M[wall])
            for o in ops:
                nx = o['mull'][0]; a = o['t'] - o['w'] / 2
                for i in range(1, nx): x = a + o['w'] * i / nx; pbox(mb, P, x - .08, x + .08, o['z'] - o['h'] / 2, o['z'] + o['h'] / 2, -.50, .05, fm)
        return f
    def blank(s, wall): return lambda mb, P, L, z0, z1: facade(mb, P, 0, L, z0, z1, s.M[wall], [], s.M[wall])
    def parts(s, *seg):
        """split a wall along its length: (length or None, style[, outward offset])"""
        def f(mb, P, L, z0, z1):
            fr = sum(q[0] for q in seg if q[0]); nn = sum(1 for q in seg if q[0] is None); t = 0.
            for q in seg:
                l = q[0] if q[0] else (L - fr) / nn; d = q[2] if len(q) > 2 else 0.; q[1](mb, lambda a, z, e, t=t, d=d: P(a + t, z, e + d), l, z0, z1)
                if d: pbox(mb, P, t, t + l, z0, z1, 0, d, s.M['white'], skip='F')
                t += l
        return f
    def stack(s, *seg):
        def f(mb, P, L, z0, z1):
            z = z0
            for i, (h, st) in enumerate(seg): e = z1 if i == len(seg) - 1 else z + h; st(mb, P, L, z, e); z = e
        return f

    # ------------------------------------------------------------ parts
    def acunit(s, mb, P, t, z): pbox(mb, P, t, t + .82, z, z + .58, .06, .38, s.M['ac']); c = [P(t + .30 + .22 * math.cos(a), z + .29 + .22 * math.sin(a), .385) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]; mb.face(c, s.M['acg']); pbox(mb, P, t + .05, t + .09, z - .10, z, .0, .38, s.M['acg']); pbox(mb, P, t + .73, t + .77, z - .10, z, .0, .38, s.M['acg'])
    def bld(s, name, poly, h, sty, z0=0., par=.9, top='rg', lean=True, stuff=6, rods=False, cop='cop', reg=True):
        if lean: poly = [(x, y + LEAN * (h + z0)) for x, y in poly]
        mb = MB(name); n = len(poly); M = s.M
        for i in range(n): P, L = line(poly[i], poly[(i + 1) % n]); (sty[i % len(sty)] if isinstance(sty, (list, tuple)) else sty)(mb, P, L, z0, z0 + h)
        q = inset(poly, .28); o = inset(poly, -.06); zr = z0 + h - par
        for i in range(n):
            j = (i + 1) % n; mb.face([(*o[i], z0 + h), (*o[j], z0 + h), (*q[j], z0 + h), (*q[i], z0 + h)], M[cop]); mb.face([(*o[i], z0 + h - .12), (*o[j], z0 + h - .12), (*o[j], z0 + h), (*o[i], z0 + h)], M[cop]); mb.face([(*q[j], zr), (*q[i], zr), (*q[i], z0 + h), (*q[j], z0 + h)], M['cop'])
        mb.face([(*p, zr) for p in q], M[top]); mb.face([(*p, z0) for p in poly[::-1]], M['grey']) if z0 > .5 else None
        if stuff: s.roofstuff(mb, inset(poly, 1.6), zr, stuff)
        if rods:
            for i in range(n):
                P, L = line(poly[i], poly[(i + 1) % n])
                for t in np.arange(1, L, 4.): mb.tube(P(t, z0 + h, -.14), P(t, z0 + h + .5, -.14), .012, M['fr'], 4)
        ob = mb.build(s.coll); reg and s.foot.append(poly); return ob, poly
    def roofstuff(s, mb, poly, z, n):
        X, Y = [p[0] for p in poly], [p[1] for p in poly]; M = s.M; P0, L0 = line(poly[0], poly[1]); an = math.atan2(poly[1][1] - poly[0][1], poly[1][0] - poly[0][0]); c, sn = math.cos(an), math.sin(an)
        for i in range(n):
            for _ in range(20):
                x, y = RB.uniform(min(X), max(X)), RB.uniform(min(Y), max(Y))
                if inside((x, y), poly): break
            else: continue
            T = lambda a, b, e, x=x, y=y: (x + a * c - b * sn, y + a * sn + b * c, z + e); u = RB.random()
            if u < .30: a, b, hh = RB.uniform(2.4, 4.2), RB.uniform(2.2, 3.2), RB.uniform(2.2, 2.9); mb.box(-a / 2, a / 2, -b / 2, b / 2, 0, hh, M['white'], M['rg'], X=T); mb.box(-.45, .45, -b / 2 - .03, -b / 2, 0, 2., M['acg'], X=T)
            elif u < .75:
                k = int(RB.integers(2, 6))
                for j in range(k):
                    ox = (j - (k - 1) / 2) * 1.25
                    p0, p1 = T(ox - .5, 0, 0)[:2], T(ox + .5, 0, 0)[:2]
                    if not (inside(p0, poly) and inside(p1, poly)): continue
                    mb.box(ox - .47, ox + .47, -.38, .38, .15, 1.15, M['ac'], X=T, bottom=True); mb.face([T(ox + .33 * math.cos(a), -.39, .65 + .33 * math.sin(a)) for a in np.linspace(0, 6.283, 14, endpoint=False)], M['acg'])
            elif u < .9: mb.box(-.4, .4, -3, 3, .3, .9, M['duct'], X=T, bottom=True); mb.box(-.75, .75, 2.4, 3.8, .1, 1.5, M['duct'], X=T); mb.cyl(*T(0, -3, 0)[:2], .35, .35, z, z + 1.8, M['duct'], 12)
            else: mb.tube(T(0, 0, 0), T(0, 0, 5.5), .04, M['fr'], 6); mb.tube(T(-.6, 0, 4.6), T(.6, 0, 4.6), .02, M['fr'], 4); mb.tube(T(-.4, 0, 5.1), T(.4, 0, 5.1), .02, M['fr'], 4)
    def solar(s, mb, x0, x1, y0, y1, z, rows, rot=None, slope=.42):
        for i in range(rows): y = y0 + (y1 - y0) * i / rows; d = (y1 - y0) / rows * .72; q = [(x0, y, z + .35), (x1, y, z + .35), (x1, y + d, z + .35 + d * slope), (x0, y + d, z + .35 + d * slope)]; mb.face(q, s.M['solar'], [(0, 0), (x1 - x0, 0), (x1 - x0, d), (0, d)]); mb.face([q[1], q[0], (x0, y, z), (x1, y, z)][::-1], s.M['fr']); mb.face([q[3], q[2], (x1, y + d, z), (x0, y + d, z)][::-1], s.M['fr'])
    def ducts(s, mb, P, ts, z0, z1, r=.32, back=2.6):
        for t in ts: pbox(mb, P, t - r, t + r, z0, z1 + .9, .05, .05 + 2 * r, s.M['duct']); pbox(mb, P, t - r, t + r, z1 + .3, z1 + .9, -back, .05, s.M['duct']); pbox(mb, P, t - .55, t + .55, z1 + .05, z1 + 1.35, -back - 1.4, -back, s.M['duct']); pbox(mb, P, t - r - .06, t + r + .06, z0 + (z1 - z0) * .45, z0 + (z1 - z0) * .45 + .12, .02, .10 + 2 * r, s.M['fr'])
    def sign(s, ch, size, P, t, z, d=.12, mat='sred', vert=False, ext=.07, gap=1.12):
        a, b = np.array(P(0, 0, 0)), np.array(P(1, 0, 0)); an = math.atan2(*(b - a)[:2][::-1])
        for i, c in enumerate(ch if vert else [ch]): o = s.E.text(c, size, s.M[mat], s.coll, ext); o.location = P(t, z - i * size * gap, d); o.rotation_euler = (math.pi / 2, 0, an)
    def gable(s, mb, poly, z, rise, mat, over=.5, wall=None, zb=None):
        """pitched roof over a rectangle, ridge along edge 0"""
        p = [np.array(q, float) for q in inset(poly, -over)]; a, b = (p[0] + p[3]) / 2, (p[1] + p[2]) / 2; w = np.linalg.norm(p[3] - p[0]) / 2; sl = math.hypot(w, rise); L = np.linalg.norm(p[1] - p[0]); A, B = (*a, z + rise), (*b, z + rise); q = [(*v, z) for v in p]
        mb.face([q[0], q[1], B, A], M_(s, mat), [(0, 0), (L, 0), (L, sl), (0, sl)]); mb.face([q[2], q[3], A, B], M_(s, mat), [(0, 0), (L, 0), (L, sl), (0, sl)]); w_ = M_(s, wall or mat); mb.face([q[1], q[2], B], w_); mb.face([q[3], q[0], A], w_); mb.tube(A, B, .10, M_(s, mat), 6); mb.face(q[::-1], M_(s, 'cop'))
    def pyramid(s, mb, cx, cy, w, z, rise, deg, mat='sky', n=6):
        q = rr(cx, cy, w, w, deg); A = (cx, cy, z + rise)
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]; mb.face([(*a, z), (*b, z), A], s.M[mat]); mb.tube((*a, z), A, .07, s.M['fr'], 5)
            for k in range(1, n): t = k / n; c = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z); e = 1 - abs(2 * t - 1); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z); mb.tube(c, tuple(c[j] + (A[j] - m[j]) * e for j in range(3)), .035, s.M['fr'], 4); g = [tuple(np.array((*v, z)) + (np.array(A) - (*v, z)) * t) for v in (a, b)]; mb.tube(*g, .03, s.M['fr'], 4)
    def canopy(s, mb, P, t0, t1, z, d, th=.35, mat='cop', posts=2, pm='white', pr=.25):
        pbox(mb, P, t0, t1, z, z + th, 0, d, s.M[mat])
        for i in range(posts): t = t0 + .5 + (t1 - t0 - 1.) * i / max(1, posts - 1); c = P(t, 0, d - .5); mb.cyl(c[0], c[1], pr, pr, 0, z, s.M[pm], 16)
    def steps(s, mb, P, t0, t1, n, rise=.15, run=.32, d0=0., landing=1.6, mat=None):
        for k in range(n): pbox(mb, P, t0 - .0, t1 + .0, 0, rise * (n - k), d0, d0 + landing + run * k, mat or s.E.granite, skip='B')

def M_(s, k): return s.M[k] if isinstance(k, str) else k

# ================================================================ the buildings
def build_all(E, coll):
    c = Campus(E, coll); M, B, L_ = c.M, c.bld, c.punch
    # ---- north-west: science college, canteen, dormitories, guest house -----------------------------------------
    white4 = c.punch('white', 3.75, 4, 3.3, 2.0, 1.85, ac=.35)
    import campus_sa, kit2; n0 = {o.name for o in coll.objects}      # block A: the first version below only keeps the random stream and the planting
    B('ScienceA_West', rc(-103, -87, 82, 127), 15.6, white4, rods=True); B('ScienceA_North', rc(-95, -62, 113, 134), 15.3, white4); B('ScienceA_Link', rc(-62.5, -58, 113, 122), 11.8, c.curt('white', glass='gt'), stuff=0)
    ob, q = B('ScienceA_NorthEast', rc(-59, -43, 108.5, 134), 18.6, c.punch('bgrey', 3.7, 4, 3.1, 1.9, 1.7, z=.2, frame='fd'), top='dkm', stuff=2)
    bays = c.punch('bgrey', 3.55, 4, 2.55, 1.75, 1.45, frame='fd', mull=(2, 1), sills=False, sill=1.0)
    ob, q = B('ScienceA_East', rc(-57, -42.5, 80, 109), 14.6, [bays, bays, bays, c.punch('white', 3.55, 4, 3.2, 1.9, 1.6, ac=.4)], stuff=7)
    m = MB('ScienceA_Ducts'); P, L = line(q[1], q[2]); c.ducts(m, P, np.arange(3.9, L - 1.5, 2.55 * 1), 11.0, 14.6); c.ducts(m, P, (2.2,), 4.6, 14.6, .28); P, L = line(q[3], q[0]); c.ducts(m, P, np.arange(3, L, 3.6), 6., 14.6)
    a = rc(-53.2, -50.2, 101.5, 104.5); a = [(x + 9.2, y - 20.0 + LEAN * 14.6) for x, y in a]; [facade(m, *(lambda PL: (PL[0], 0, PL[1]))(line(a[i], a[(i + 1) % 4])), 0, 17.2, M['white'], [], M['white']) for i in range(4)]; m.face([(*p, 17.2) for p in a], M['cop'])      # white service shaft seen behind the "Soul" sculpture
    m.build(coll)
    rib = c.ribbon('wtile', 3.7, 3, 1.5, 1.05, m=1.1, margin=2.4, glass='gw', frame='fd', ac=.5, two=False)
    ob, q = B('ScienceA_South', rc(-72, -53, 61, 80), 12.6, [c.parts((None, rib), (5.5, c.curt('wtile', glass='gb'))), c.parts((5.5, c.curt('wtile', glass='gb')), (None, rib)), rib, rib], stuff=4, rods=True)
    m = MB('ScienceA_Entrance'); P, L = line(q[1], q[2]); c.canopy(m, P, 1., 7.5, 3.3, 2.6); m.build(coll);
    [bpy.data.objects.remove(o) for o in list(coll.objects) if o.name not in n0]; st_ = RB.bit_generator.state, kit2.RG.bit_generator.state; campus_sa.build(c, E); RB.bit_generator.state, kit2.RG.bit_generator.state = st_
    sq = [(-96, 16), (-76, 16), (-70, 22), (-70, 61), (-96, 61)]; rb = c.ribbon('white', 3.9, 3, 2.0, .95, m=1.2, margin=1.2, glass='gw')
    ob, q = B('ScienceB', sq, 12.8, [rb, c.curt('white', glass='gb', margin=.7), rb, rb, rb], stuff=3); import campus_sb, kit2; bpy.data.objects.remove(ob); st_ = RB.bit_generator.state, kit2.RG.bit_generator.state; campus_sb.build(c, E, c.ribbon('white', 4.9, 3, 2.3, 1.2, m=1.4, margin=1.2, glass='gw')); RB.bit_generator.state, kit2.RG.bit_generator.state = st_      # the first call only keeps the random stream
    m = MB('ScienceB_Skylight'); a = [(x, y + LEAN * 12.8) for x, y in rc(-93, -79, 28, 44)]; m.prism(a, 14.9, 16.6, M['white']); c.gable(m, [a[1], a[2], a[3], a[0]], 16.6, 2.8, 'sky', .1, 'sky'); m.build(coll)
    n0 = {o.name for o in coll.objects}; import campus_xz
    B('Canteen_Xuezi', rc(-118, -103, 50, 92), 7.6, c.punch('beige', 3.6, 2, 4.2, 3.0, 2.0, sill=.8), stuff=8); B('Canteen_XueziS', rc(-111, -104, 38, 50.5), 5.2, c.punch('beige', 4., 1, 3.6, 2.4, 2.0), stuff=2); [bpy.data.objects.remove(o) for o in list(coll.objects) if o.name not in n0]; st_ = RB.bit_generator.state, kit2.RG.bit_generator.state; campus_xz.build(c, E); RB.bit_generator.state, kit2.RG.bit_generator.state = st_      # the first version only keeps the random stream
    for nm, (x0, x1, y0, y1) in (('DormGuanN', (-192, -123, 75, 86)), ('DormGuanS', (-192, -119, 34, 47))):      # olive walls, slate gable roof, glazed balcony stacks on the south side
        h = 17.0; w = c.punch('olive', 3.1, 5, 3.6, 1.7, 1.5, z=.7, ac=.45); ob, q = B(nm, rc(x0, x1, y0, y1), h, [w, c.punch('olive', 3.1, 5, 4., 1.2, 1.4, z=.7), w, c.punch('olive', 3.1, 5, 4., 1.2, 1.4, z=.7)], par=.05, stuff=0); m = MB(nm + '_Bays'); c.gable(m, q, h, 3.4, 'dkm', .7, 'olive')
        for e in (0, 2):
            P, L = line(q[e], q[e + 1])
            for t in np.arange(5.4, L - 3, 10.8 if e else 7.2):
                P2 = lambda u, z, d, t=t: P(u + t, z, d); pbox(m, P2, -1.8, 1.8, .9, 16.9, 0, 1.25, M['fr'], skip='F')
                facade(m, lambda u, z, d, t=t: P(u + t - 1.8, z, d + 1.25), 0, 3.6, .9, 16.9, M['fr'], [dict(t=1.8, z=.9 + 3.1 * k + 1.95, w=3.3, h=1.75, glass=M['gb'], frame=M['fr'], mull=(4, 1), deep=.08, fw=.06) for k in range(5)], M['fr'])
        m.build(coll)
    B('ClinicW', rc(-181, -161, 118, 132), 5.2, c.punch('white', 3.6, 1, 3.4, 1.8, 1.6), stuff=3); B('ClinicM', rc(-160, -145, 115, 138), 8.6, c.punch('white', 3.5, 2, 3.4, 1.8, 1.6)); B('ClinicE', rc(-145, -130, 130, 137), 4.4, c.punch('white', 3.6, 1, 3.4, 1.8, 1.6), stuff=1)
    for nm, r, h in (('ShopNW1', (-240, -198, 108, 140), 9.), ('ShopNW2', (-240, -200, 88, 105), 8.), ('ShopNW3', (-240, -223, 40, 85), 8.4), ('ShopNW4', (-215, -200, 44, 85), 7.4)): B(nm, rc(*r), h, c.punch('beige', 3.6, 2, 3.8, 2.4, 1.8, ac=.3), stuff=9)
    m = MB('ShopSheds'); [c.gable(m, [(x, y + 2.4) for x, y in rc(*r)], z, 1.3, 'bmet', .1) for r, z in (((-238, -222, 112, 122), 9.), ((-218, -202, 124, 136), 9.), ((-236, -204, 90, 98), 8.)) for _ in (0,)]; m.build(coll)
    gh = c.punch('grey', 3.3, 6, 3.3, 1.7, 1.55, z=.3, ac=.25)
    for nm, r, h in (('GuestHouseW', (-238, -214, -6, 11), 21.2), ('GuestHouseM', (-214, -176, -9, 3), 20.8), ('GuestHouseE', (-135, -109.5, -12, 1), 17.6)):
        ob, q = B(nm, rc(*r), h, gh if h > 19 else c.punch('grey', 3.3, 5, 3.3, 1.7, 1.55, z=.3, ac=.25)); m = MB(nm + 'Cornice')
        for i in range(4): P, L = line(q[i], q[(i + 1) % 4]); pbox(m, P, -.45, L + .45, h - .95, h - .25, 0, .45, M['orange'])
        m.build(coll)
    B('GuestHallW', rc(-236, -210, -53, -30), 8.2, c.punch('grey', 3.6, 2, 3.8, 2.2, 1.7), top='redr', stuff=1); B('GuestHallM', rc(-208, -196, -62, -33), 9.4, c.curt('grey', glass='gt'), top='sky', stuff=0); B('GuestHallE', rc(-196, -156, -50, -32), 10.6, c.punch('grey', 3.4, 3, 3.6, 2.1, 1.7, ac=.2), stuff=9)
    ob, q = B('IntlCentre', rc(-150, -102.5, -54, -36), 14.6, c.punch('wtile', 3.5, 4, 3.4, 2.1, 1.7), top='redr', stuff=5); m = MB('IntlCentreCorner')
    for i in range(4): P, L = line(q[i], q[(i + 1) % 4]); pbox(m, P, -.5, L + .5, 13.5, 14.4, 0, .5, M['orange']); pbox(m, P, 0, L, 3.7, 4.1, 0, .3, M['orange'])
    cx, cy_ = q[1][0] - 1.5, q[1][1] + 1.2; A = arc(cx, cy_, 4.8); T = 2 * math.pi * 4.8; facade(m, A, -T / 2, T / 2, 0, 13.0, M['wtile'], [dict(t=0, z=2.2 + 3.5 * k, w=T * .72, h=1.8, glass=M['gb'], frame=M['fd'], mull=(18, 1), deep=.15, lite=True) for k in range(4)], M['wtile'], seg=.8); m.cyl(cx, cy_, 5.1, 5.1, 13., 13.5, M['orange'], 40, top=M['rg']); m.build(coll)
    B('IntlDorm', rc(-109, -97, -48, 0), 18.4, c.punch('wtile', 3.3, 5, 3.1, 1.6, 1.5, z=.8, ac=.5), stuff=6, rods=True)

    # ---- north-east: innovation / safety / chemical engineering ---------------------------------------------------
    w5 = c.punch('white', 3.5, 5, 3.0, 2.1, 1.7, ac=.12, mull=(2, 1)); B('Innovation', eg((57, 98), (91, 130.5), 17.5), 18.4, w5, rods=True); B('InnovationHead', eg((88.5, 117.5), (97.5, 126), 8.), 18.8, c.curt('white', glass='gt'), stuff=1); B('InnovationLow', eg((50, 91.5), (57.2, 98), 14), 11.4, c.curt('white', glass='gt'), stuff=2)
    ob, q = B('SafetyTech', eg((69, 54), (84, 69), 46), 17.8, [c.punch('white', 3.9, 4, 3.3, 2.0, 1.9, z=.4), c.punch('white', 3.9, 4, 3.3, 2.0, 1.9, z=.4)], stuff=9, rods=True); m = MB('SafetyEntrance'); P, L = line(q[3], q[0]); c.canopy(m, P, L / 2 - 5, L / 2 + 5, 4.2, 4.5, .5, 'white', 4); c.steps(m, P, L / 2 - 6, L / 2 + 6, 4, landing=4.8); m.build(coll)
    B('SafetyWing', eg((84.3, 69), (93, 78), 15.5), 13.4, c.punch('white', 3.9, 3, 3.3, 2., 1.9, z=.3), stuff=6); B('SafetyLab', eg((93, 80), (109, 95), 17), 8.2, c.punch('grey', 6., 1, 4.4, 3.2, 3.4, sill=1.6), stuff=2)
    [bpy.data.objects.remove(o) for o in list(coll.objects) if o.name.startswith(('Safety', 'InnovationLow'))]; import campus_t2, kit2; st_ = RB.bit_generator.state, kit2.RG.bit_generator.state; campus_t2.build(c, E); RB.bit_generator.state, kit2.RG.bit_generator.state = st_      # the first version only keeps the random stream
    ob, q = B('ChemD', rr(107, 136, 25, 25, 45), 9.6, c.ribbon('white', 4., 2, 2.2, 1.0, m=1.25, margin=.7, glass='gb', plinth=0), z0=4.0, par=.7, stuff=0, reg=True); m = MB('ChemD_Base'); [m.cyl(*p, .42, .42, 0, 4., M['white'], 20) for p in inset(q, 1.) + [tuple((np.array(q[i]) + q[(i + 1) % 4]) / 2 * .96 + np.mean(q, 0) * .04) for i in range(4)]]
    iq = inset(q, 3.); [c.curt('fd', 4., 1.6, .1, .1, .3, glass='gd')(m, *line(iq[i], iq[(i + 1) % 4]), 0, 4.) for i in range(4)]; ctr = np.mean(q, 0); c.pyramid(m, *ctr, 15, 12.9, 4.2, 45); m.build(coll)
    [bpy.data.objects.remove(o) for o in list(coll.objects) if o.name.startswith('ChemD')]; import campus_cd, kit2; st_ = RB.bit_generator.state, kit2.RG.bit_generator.state; campus_cd.build(c, E); RB.bit_generator.state, kit2.RG.bit_generator.state = st_      # the first version only keeps the random stream
    ch = c.ribbon('white', 4., 4, 2.0, 1.1, m=1.3, margin=.8, glass='gw', frame='fd'); ob, q = B('ChemC', eg((112, 38), (142, 70), 21.5), 17.2, ch, stuff=5); m = MB('ChemC_Roof'); ctr = np.mean(q, 0); a = rr(*ctr, 27, 11, 46.8); m.prism(a, 16.2, 17.8, M['white']); c.gable(m, a, 17.8, 4.0, 'sky', .1, 'sky')
    for e in (0, 2): P, L = line(q[e], q[e + 1]); c.ducts(m, P, np.arange(3, L - 2, 3.1), 13.6, 17.2, .3, 3.2)
    m.build(coll)
    [bpy.data.objects.remove(o) for o in list(coll.objects) if o.name.startswith('ChemC')]; import campus_cc, kit2; st_ = RB.bit_generator.state, kit2.RG.bit_generator.state; campus_cc.build(c, E); RB.bit_generator.state, kit2.RG.bit_generator.state = st_      # the first version only keeps the random stream
    ob, q = B('StaffCentre', eg((133, 15), (153, 34), 26.5), 7.4, c.curt('fd', 7., 1.5, .2, .4, .2, glass='gb', sp=0.), par=.1, stuff=0); o = inset(q, -2.0); m = MB('StaffCentreRoof'); m.prism(o, 7.4, 8.6, M['cop'], M['rg'], bottom=True); P, L = line(q[0], q[1])
    for i in range(4):
        P, L = line(o[i], o[(i + 1) % 4])
        for t in np.linspace(1., L - 1, 6): x, y, _ = P(t, 0, -.8); m.cyl(x, y, .28, .28, 0, 7.4, M['white'], 16)
    m.cyl(*(np.array(q[1]) + (3.8, 2.2)), 4.6, 4.6, 0, 4.2, M['gb'], 28, top=M['sky']); m.build(coll)
    fin = c.ribbon('white', 3.55, 7, 2.5, .6, m=1.2, margin=.6, glass='gd', frame='fd', fins=('cop', 2.5, .85, .42, 3.6)); fin6 = c.ribbon('white', 3.55, 6, 2.5, .6, m=1.2, margin=.6, glass='gd', frame='fd', fins=('cop', 2.5, .85, .42, 3.6)); low = c.ribbon('white', 3.6, 4, 2.0, .9, m=1.3, margin=.6, glass='gw', frame='fd')
    import campus_ca; wq, eq = eg((144, 79), (160, 95), 14), eg((188, 74), (198, 83.5), 26); nf = lambda n: c.ribbon('white', 3.55, n, 2.5, .6, m=1.2, margin=.6, glass='gb', frame='fd')      # no blades on the faces turned to the entrance
    _, pw = B('ChemA_West', wq, 25.6, [nf(7) if i == campus_ca.face_to(wq, (.7, .7)) else fin for i in range(4)], stuff=5); _, pe = B('ChemA_East', eq, 22.2, [nf(6) if i == campus_ca.face_to(eq, (-.7, .7)) else fin6 for i in range(4)], stuff=5)
    for nm, r in (('ChemA_WLow', eg((135, 86.5), (150.5, 102), 9.5)), ('ChemA_ELow', eg((200, 84), (206.5, 90.5), 27))):
        ob, q = B(nm, r, 14.8, low, stuff=2); m = MB(nm + 'Ducts'); P, L = line(q[2], q[3]) if 'W' in nm[-4:] else line(q[1], q[2]); c.ducts(m, P, np.arange(1.6, L - 1, 2.4), 8., 14.8, .3); m.build(coll)
    campus_ca.build(c, E, pw, pe)      # hall and north entrance
    c.foot.append([(140, 96), (192, 96), (185, 124), (147, 124)])
    pet = c.ribbon('white', 3.9, 4, 2.0, 1.1, m=1.25, margin=.6, glass='gb', frame='fd')
    for nm, cx, cy_ in (('ChemB', 204, 70), ('Recovery', 204, 37)): ob, q = B(nm, rr(cx, cy_, 23, 23, 45), 17., pet, stuff=2); m = MB(nm + 'Skylight'); c.pyramid(m, *(np.mean(q, 0) + (-1.5, 0)), 11, 16.2, 3.8, 45); m.build(coll)
    yy = 53.5 + LEAN * 17; m = MB('RecoveryDrum'); A = arc(204, yy, 7.8); T = math.pi * 7.8; facade(m, A, -T, T, 0, 17.4, M['white'], [dict(t=sg * T / 2, z=8.6, w=T * .985, h=15.8, glass=M['gb'], frame=M['fr'], mull=(18, 9), deep=.08) for sg in (-1, 1)], M['white'], seg=.7); m.cyl(204, yy, 8., 8., 17.4, 18., M['cop'], 48, top=M['rg']); m.build(coll); P, L = line((190, 25), (204, 25)); c.foot.append(rc(196, 212, 50, 68))
    [bpy.data.objects.remove(o) for o in list(coll.objects) if o.name.startswith(('ChemB', 'Recovery'))]; import campus_cb, kit2; st_ = RB.bit_generator.state, kit2.RG.bit_generator.state; campus_cb.build(c, E); RB.bit_generator.state, kit2.RG.bit_generator.state = st_      # the first versions only keep the random stream

    # ---- east: substation, petroleum engineering --------------------------------------------------------------------
    B('Substation', rc(95, 141, -13, -4), 6.2, c.punch('beige', 4., 1, 5.6, 1.6, 1.5, sill=2.4), stuff=1); ob, q = B('SubstationS', rc(128, 142, -25, -13), 5.2, c.punch('yel', 4., 1, 4.6, 1.8, 1.8), par=.05, stuff=0); m = MB('SubstationRoofs'); c.gable(m, q, 5.2, 1.8, 'yel', .5, 'yel'); a = [(x, y + 1) for x, y in rc(104, 118, -26, -18)]; m.prism(a, 0, 3.4, M['beige']); c.gable(m, a, 3.4, 1.2, 'bmet', .4, 'beige'); m.build(coll)
    pw = c.punch('white', 3.7, 5, 3.0, 1.9, 1.7, z=.4, glass='gb', frame='fr')
    ob, q = B('PetroEastN', rc(210, 228, -49, -9), 19.6, pw, stuff=0); m = MB('PetroEastShed'); a = [q[1], q[2], q[3], q[0]]; m.prism(inset(q, 2.), 18.7, 21.4, M['white']); c.gable(m, inset(a, 2.), 21.4, 2.6, 'lbm', .4, 'white'); m.build(coll); P, L = line(q[1], q[2]); c.sign('石油工程学院', 2.2, P, L * .55, 16.6)
    B('PetroEastM', rc(210.6, 227.4, -53, -49), 18.2, c.curt('grey', glass='gd'), stuff=0); B('PetroEastS', rc(210, 228, -91, -53), 19.6, pw, stuff=8, rods=True); B('PetroEastAnnex', rc(206, 227, -117, -93), 14.4, c.punch('white', 3.9, 3, 3.6, 2.4, 1.9, z=.6, glass='gb'), stuff=5)
    ob, q = B('PetroWest', rr(142.5, -80, 70, 17, -51.5), 11.6, c.ribbon('grey', 3.7, 3, 1.8, 1., m=1.25, margin=1.), par=.05, stuff=0); m = MB('PetroWestRoof'); c.gable(m, q, 11.6, 2.0, 'lbm', .5, 'grey'); m.build(coll); B('PetroWestS', rc(171, 203, -119, -97), 12.4, c.punch('grey', 3.8, 3, 3.4, 2.3, 1.9), stuff=8)
    _rb_st = RB.bit_generator.state
    B('PetroCorner4F', rr(124.5, -47.0, 22.0, 15.0, -26.0), 15.2, c.ribbon('grey', 3.7, 4, 1.9, 1.0, m=1.25, margin=.8, glass='gb', frame='fr'), lean=False, stuff=3)
    RB.bit_generator.state = _rb_st
    [bpy.data.objects.remove(o) for o in list(coll.objects) if o.name.startswith(('PetroWest', 'PetroCorner4F', 'PetroEast', 'Sign_石油工程学院'))]; import campus_ew, campus_pe, kit2; st_ = RB.bit_generator.state, kit2.RG.bit_generator.state; campus_ew.build(c, E); campus_pe.build(c, E); RB.bit_generator.state, kit2.RG.bit_generator.state = st_      # the first versions only keep the random stream

    # ---- canteens and student centre --------------------------------------------------------------------------------
    cg = c.ribbon('grey', 3.9, 3, 2.3, .9, m=1.4, margin=1.0, glass='gd', frame='fd', fins=('grey', 5.6, .35, .5)); cp = c.punch('grey', 3.9, 3, 4.2, 2.8, 2.1, glass='gd', frame='fd')
    B('Canteen2_NW', eg((56, -117), (90, -81.5), 12), 12.6, cg, stuff=9); B('Canteen2_NE', eg((109, -114), (118.5, -104.5), 43.5), 12.2, [cp, cg, cp, cg], stuff=10); ob, q = B('Canteen2_W', rc(44, 55, -143, -109), 10.4, [cp, cp, cp, c.punch('grey', 3.4, 3, 3.8, 2.3, 1.7, ac=.3)], stuff=6)
    [bpy.data.objects.remove(bpy.data.objects[n_]) for n_ in ('Canteen2_NW', 'Canteen2_NE', 'Canteen2_W')]      # first version: only its outlines (planting) and its share of the random stream are still needed
    import campus_t as ct; ct.old_foot(c); ct.centre(c, E); import campus_c; campus_c.buildings(c, E)      # student centre; canteens no. 1 and 2, Heyuan
    # ---- Qingnianyuan dormitories (nos. 1-4) ------------------------------------------------------------------------
    ex = c.stack((4.2, c.punch('white', 4.2, 1, 4.6, 3.4, 2.4, sill=.8, glass='gd', frame='fd')), (0, c.ribbon('white', 3.55, 4, 2.3, .6, m=1.15, margin=.5, glass='gb', frame='fr', plinth=0, fins=('white', 4.6, .9, .35))))
    def deck(name, q, e, zs, d=1.15, bay=4.6):      # steel balcony frames in front of the dormitory windows
        m = MB(name); P, L = line(q[e], q[e + 1]); k = max(1, round((L - 1) / bay))
        for z in zs: pbox(m, P, .5, L - .5, z - .12, z + .08, 0, d, M['fr']); [m.tube(P(.5, z + v, d - .06), P(L - .5, z + v, d - .06), .022, M['fr'], 5) for v in (.55, 1.05)]
        for i in range(k + 1): t = .5 + (L - 1) * i / k; m.tube(P(t, 0, d - .06), P(t, zs[-1] + 2.6, d - .06), .07, M['fr'], 6)
        m.build(coll)
    c.foot.append([(x, y + LEAN * 18.8) for x, y in rc(48, 105, -223, -207)]); ct.dorm1(c, E, ex, deck)
    c.foot.append([(x, y + LEAN * 15.4) for x, y in rc(97.5, 107, -254, -222.5)]); ct.link1(c, E); B('Dorm2_Corner', rc(92.5, 106, -269, -255), 14.6, c.punch('white', 3.6, 3, 3.4, 2.0, 1.8, z=2.), top='cop', stuff=0)
    ob, q = B('Dorm2', rc(21, 92, -269, -256), 18.8, [ex, c.punch('white', 3.55, 4, 3.4, 1.4, 1.7, z=4.2), c.punch('white', 3.55, 5, 3.6, 2.0, 1.7, z=.6, ac=.4), c.parts((None, c.blank('white')), (4.4, c.curt('white', 3.6, 1.1, .5, 4.6, 1.2, glass='gb', frame='fr', sp=0)), (None, c.blank('white')))], stuff=8); deck('Dorm2_Deck', q, 0, [4.2 + 3.55 * k for k in range(4)]); m = MB('Dorm2_Top'); a = [(x, y_ + 5.3) for x, y_ in rc(34, 47, -267, -258)]; m.prism(a, 17.9, 22.6, M['white'], M['rg']); c.solar(m, 34.5, 46.5, a[0][1] + .5, a[2][1] - .5, 22.6, 3); c.solar(m, 62, 86, -267 + 5.3, -258 + 5.3, 17.9, 4); m.build(coll)
    cr = c.ribbon('cream', 3.45, 5, 1.55, 1.1, m=1.15, margin=1.1, z=.5, glass='gw', frame='fr', two=False, ac=.6); ce = c.punch('cream', 3.45, 5, 3.4, 1.5, 1.6, z=.5)
    ob, q4 = B('Dorm4', rc(-102, -49, -226, -210), 18.8, [cr, ce, cr, ce], stuff=9, rods=True); B('Dorm4_Link', rc(-107, -92, -269, -226.5), 16.2, [ce, c.punch('cream', 3.45, 4, 3.4, 1.7, 1.6, z=.5, ac=.3), ce, c.punch('cream', 3.45, 4, 3.4, 1.7, 1.6, z=.5, ac=.3)], stuff=8); ob, q3 = B('Dorm3', rc(-92, -23, -270, -257), 18.8, [cr, ce, cr, ce], stuff=9, rods=True)
    m = MB('DormStairs')
    for q, t in ((q4, 26), (q3, 20), (q3, 49)): P, L = line(q[0], q[1]); pbox(m, P, t, t + 5.2, 0, 19.6, 0, 1.4, M['cream'], skip='F'); facade(m, lambda u, z, d, t=t, P=P: P(u + t, z, d + 1.4), 0, 5.2, 0, 19.6, M['cream'], [dict(t=2.6, z=2.7 + 3.45 * k + 1.7, w=2.2, h=1.5, glass=M['gw'], frame=M['fr'], mull=(2, 1), deep=.12) for k in range(4)] + [dict(t=2.6, z=1.3, w=2.4, h=2.5, glass=M['gd'], frame=M['fd'], mull=(4, 1), deep=.35)], M['cream']); pbox(m, lambda u, z, d, t=t, P=P: P(u + t, z, d + 1.4), 1., 4.2, 2.7, 2.9, 0, 1.6, M['cop'])
    m.build(coll)

    # ---- fitness hall + natatorium (photo p01_14) and gymnasium (p01_16, p10_02, p13_04) ------------------------------
    ob, q = B('FitnessHall', rc(-107, -47, -174, -145), 9.4, [c.blank('ftile'), c.punch('ftile', 6., 1, 5.2, 3.8, 2.6, sill=1.2, glass='gt', frame='fr')], par=.05, stuff=0); zt = 9.4; m = MB('FitnessRoof'); a = inset(q, -1.1); b = inset(q, 2.2)
    for i in range(4): j = (i + 1) % 4; m.face([(*a[i], zt - .5), (*a[j], zt - .5), (*b[j], zt + 2.7), (*b[i], zt + 2.7)], M['yel'] if i == 0 else M['lbm']); m.face([(*a[j], zt - .5), (*a[i], zt - .5), (*q[i], zt - .5), (*q[j], zt - .5)], M['cop'])
    P, L = line(q[3], q[0]); n = 11
    for i, (p0, p1, r0, r1) in enumerate(((a[3], a[0], b[3], b[0]), (a[1], a[2], b[1], b[2]))):      # sloping blue clerestory at both ends
        p0, p1, r0, r1 = (np.array(v) for v in (p0, p1, r0, r1)); l = lambda u, v: (*((p0 + (p1 - p0) * u) * (1 - v) + (r0 + (r1 - r0) * u) * v), zt - .5 + 3.2 * v + .06)
        for k in range(n): u0, u1 = (k + .12) / n, (k + .88) / n; m.face([l(u0, .22), l(u1, .22), l(u1, .82), l(u0, .82)], M['gb'])
    m.face([(*p, zt + 2.7) for p in b], M['rd']); c.gable(m, [b[0], b[1], b[2], b[3]], zt + 2.72, 1.0, 'rd', 0., 'rd'); m.build(coll)
    fw_ = c.punch('ftile', 4.6, 1, 4.3, 3.1, 2.5, sill=.75, glass='gt', frame='fr', mull=(2, 2), zs=[0, .72, 1], skip=lambda j, k, m_: j in (5,)); ob, q = B('FitnessLow', rc(-107, -47, -191, -174.2), 5.8, [fw_, c.punch('ftile', 4.6, 1, 4.3, 3.1, 2.5, sill=.75, glass='gt')], par=.5, stuff=7); m = MB('FitnessEntrance'); P, L = line(q[0], q[1]); t = 25.2
    pbox(m, P, t - 3.8, t + 3.8, 4.5, 5.2, 0, 2.6, M['cop']); pbox(m, P, t - 3.2, t + 3.2, .1, 3.6, .02, .10, M['gd']); [pbox(m, P, t + v - .2, t + v + .2, 0, 4.5, 2.1, 2.5, M['ftile']) for v in (-3.4, 3.4)]; [pbox(m, P, t + v - .03, t + v + .03, .1, 3.6, .1, .14, M['fr']) for v in np.linspace(-3.2, 3.2, 6)]; c.steps(m, P, t - 4, t + 4, 2, landing=2.8); c.sign('健身馆', 1.5, P, t, 5.25, 2.3); m.tube(P(0, 1.3, .12), P(L, 1.3, .12), .05, M['beige'], 6); m.build(coll)
    gymnasium(c, E); towers(c, E); gates(c, E); south_side(c, E)
    import campus_ws, kit2, random; st_ = RB.bit_generator.state, kit2.RG.bit_generator.state, random.getstate(); campus_ws.build(c, E); RB.bit_generator.state, kit2.RG.bit_generator.state = st_[:2]; random.setstate(st_[2]); return c      # replaces the first versions above, which only keep the random stream

def gymnasium(c, E):
    M, coll = c.M, c.coll; gx, gy, R = -96., -105., 24.; H = 14.6; m = MB('Gymnasium'); A = arc(gx, gy, R); T = math.pi * R
    # two half drums of slightly different radius; the funnel roof is split SW-NE (satellite, official map); the halves slide past each other along the split, the south-east one is taller (p01_16); both are blue today (p13_04)
    az = lambda deg: R * math.radians(deg)      # azimuth counted from south, + to the east
    rib = lambda t0, t1, z, h, g='gt': dict(t=(az(t0) + az(t1)) / 2, z=z, w=az(t1) - az(t0), h=h, glass=M[g], frame=M['fd'], mull=(max(1, round((az(t1) - az(t0)) / 1.15)), 1), deep=.28, fw=.06)
    import campus_gy, kit2; facade(MB('_'), A, -T, T, 0, H, M['gym'], [rib(-172, -50, 5.0, 1.5), rib(-172, -50, 9.6, 1.5), rib(-40, 60, 5.6, 1.5), rib(-24, 60, 9.9, 1.4)], M['gym'], seg=1.0, dirt=E.stC); st_ = RB.bit_generator.state, kit2.RG.bit_generator.state; campus_gy.drum(m, A, H, M, E.stC); RB.bit_generator.state, kit2.RG.bit_generator.state = st_      # the first wall only keeps the random stream
    m.cyl(gx, gy, R + .15, R + .15, H, H + .35, M['rd'], 96, top=M['rd'])
    for t in [t for t in np.radians(np.arange(0, 360, 30)) if not -52 < (math.degrees(t) + 270) % 360 - 180 < 114]: m.tube((gx + (R + .10) * math.cos(t), gy + (R + .10) * math.sin(t), 0), (gx + (R + .10) * math.cos(t), gy + (R + .10) * math.sin(t), H), .07, M['fr'], 6)
    # lower, wider ambulatory on the west and south with outside stairs (map)
    nr, na = 26, 40
    for half, (mat, ht, rm, dd, rb) in enumerate((('gbl', 18.0, 2.1, .01, 20.7), ('gbl', 21.0, 2.1, .01, 20.7))):
        a0 = math.radians(45 + 180 * half); ox, oy = dd * math.cos(a0 + math.pi / 2) + 2.1 * math.cos(a0), dd * math.sin(a0 + math.pi / 2) + 2.1 * math.sin(a0); rr_ = [(rm + (rb - rm) * (1 - u) ** 2.7, H + .3 + ht * u ** .96) for u in np.linspace(0, 1, nr)]; pt = lambda i, j: (gx + ox + rr_[i][0] * math.cos(a0 + math.pi * j / na), gy + oy + rr_[i][0] * math.sin(a0 + math.pi * j / na), rr_[i][1])
        for i in range(nr - 1):
            for j in range(na): u = math.pi * j / na * 16; m.face([pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)], M[mat], [(u, i), (u + math.pi / na * 16, i), (u + math.pi / na * 16, i + 1), (u, i + 1)])
            m.face([pt(i, na), pt(i, 0), pt(i + 1, 0), pt(i + 1, na)], M['gbl'])
            for j in range(0, na + 1, 4): m.tube(pt(i, j), pt(i + 1, j), .055, M['grib'], 4)
        m.face([pt(nr - 1, j) for j in range(na + 1)], M[mat]); x, y, z = pt(nr - 1, na // 2); m.tube((x, y, z), (x, y, z + 2.4), .03, M['fr'], 5)
    # entrance on the north-east side (photo p13_04): tall blade with the name, recessed doors, column, overhang with the Olympic rings
    t0 = az(138); P = lambda t, z, d: (lambda b: b)((*(np.array([gx + (R + d) * math.sin(t0 / R), gy - (R + d) * math.cos(t0 / R)]) + t * np.array([math.cos(t0 / R), math.sin(t0 / R)])), z))
    pbox(m, P, -9.8, -4.4, 0, 18.4, -2.5, 3.2, M['gym']); pbox(m, P, -4.4, 1.6, 9.2, H - .2, -2.5, 3.0, M['gym']); pbox(m, P, -4.4, 1.6, 5.9, 9.2, -2.5, 1.0, M['gym']); pbox(m, P, -3.6, .6, 7.5, 8.6, 1., 1.06, M['louv']); pbox(m, P, -4.2, 1.2, 4.3, 5.6, 1.0, 1.06, M['gd']); pbox(m, P, -4.4, 2.2, 3.2, 4.3, 1.0, 4.4, M['sred']); m.cyl(*P(1.9, 0, 2.6)[:2], .85, .85, 0, 9.2, E.conc, 24); pbox(m, P, -4.0, 1.2, .5, 3.2, .9, 1.02, M['gd'])
    for v in np.linspace(-4., 1.2, 5): pbox(m, P, v - .05, v + .05, .5, 3.2, 1., 1.10, M['fd'])
    for k in range(4): pbox(m, P, -5.0, 2.8, 0, .60 - .15 * k, 0, 4.2 + .34 * k, E.granite, skip='B')
    pbox(m, P, -3.0, .6, .60, .62, .9, 4.3, M['sred']); pbox(m, P, -17.5, -9.8, 0, 6.0, -1.5, 5.2, M['gym']); pbox(m, P, -16.4, -11., 2.6, 4.3, 5.2, 5.24, M['gd']); [pbox(m, P, v - .04, v + .04, 2.6, 4.3, 5.2, 5.28, M['fd']) for v in np.linspace(-16.4, -11, 5)]; c.acunit(m, lambda a, b, d: P(a, b, d + 5.2), -14.8, 1.4)
    c.sign('体育馆', 2.7, P, -7.1, 15.0, 3.3, vert=True, gap=1.05)
    for i, (dx, dz, col) in enumerate(((0, 0, (.02, .16, .42)), (2.5, 0, (.03, .03, .03)), (5., 0, (.42, .03, .03)), (1.25, -1.05, (.55, .34, .02)), (3.75, -1.05, (.03, .22, .07)))):
        rm = mat_plain('Ring%d' % i, col, .4); s0 = az(155) + dx; ring = [A(s0 + 1.05 * math.cos(t), H - 2.1 + dz + 1.05 * math.sin(t), .16) for t in np.linspace(0, 2 * math.pi, 40)]
        for a, b in zip(ring, ring[1:]): m.tube(a, b, .10, rm, 6)
    m.build(coll); c.foot.append([(gx + R * math.cos(t), gy + R * math.sin(t)) for t in np.linspace(0, 6.283, 24, endpoint=False)])
    # annex east of the drum: glazed hall, curved burgundy pergola (campus_z1.py), south block
    c.bld('GymAnnex', eg((-63.5, -114.5), (-53.5, -106), 17), 6.4, c.curt('gym', 5.4, 1.4, .3, .4, .6, glass='gt', frame='fd', sp=0), top='sky', stuff=0); c.bld('GymAnnexS', rc(-58, -46.4, -145.5, -128), 7.4, c.punch('gym', 3.4, 2, 3.4, 2.2, 1.6), stuff=5)
    _rb_gp = RB.bit_generator.state
    import campus_z1; campus_z1.gym_pergola(c, E, campus_gy.PG['ctr'], campus_gy.PG['th'], campus_gy.PG['r'], (16, 98)); campus_gy.buildings(c, E)
    RB.bit_generator.state = _rb_gp

def towers(c, E):
    """Main Building A / B (15 storeys, ~62 m) and podium C. North face of A measured on photo p07_01, south and west faces from p01_08."""
    M, coll = c.M, c.coll; FL = 3.9
    for nm, x0, x1, y0, y1 in (('A', 164., 224., -191., -167.), ('B', 117., 177., -262., -240.)):
        m = MB('MainTower' + nm); zb = 60.5; zc = 11.9; rows = 12; win = lambda t, w, r0, r1, sp='spand', n=2, wl='gb', h=2.35, g=None: [dict(t=t, z=zc + FL * r - .43, w=w, h=h + .85, glass=M['gw' if g is None else g], frame=M['fd'], mull=(n, 3), zs=[0, .85 / (h + .85), .85 / (h + .85) + (1 - .85 / (h + .85)) * .72, 1], deep=.24, fw=.07, alt=lambda p, z_, c_=zc + FL * r: M[sp] if z_ < c_ - 1.25 else None) for r in range(r0, r1)]
        body = [(x0 + 1.4, y0), (x1, y0), (x1, y1 - 1.6), (x0 + 1.4, y1 - 1.6)]
        # north face, t runs from the east end to the west end
        P, L = line((x1, y1 - 1.6), (x0 + 1.4, y1 - 1.6)); ops = win(37.6, 1., 0, 11) + win(40.8, 2.3, -2, 11, 'cop') + win(48.1, 2.2, 10, 11, 'cop') + win(52.7, 1.0, 10, 11, 'cop') + win(55.2, 1.0, 10, 11, 'cop') + [dict(t=t, z=57.3, w=w, h=3.3, glass=M['gd'], frame=M['louv'], mull=(max(2, int(w / .8)), 1), deep=.5) for t, w in ((40.5, 7.2), (48.2, 4.8), (54.6, 4.8))]
        facade(m, P, 36.8, L, 0, zb, M['tbe'], ops, M['tbe']); facade(m, P, 0, 36.8, 57.6, zb, M['tbe'], [], M['tbe']); [pbox(m, P, t, t + .16, 55.7, 58.9, -.45, .08, M['spand']) for t0, w in ((36.9, 7.2), (45.8, 4.8), (52.2, 4.8)) for t in np.arange(t0 + .3, t0 + w, .8)]
        cols = [(4.1, 3.6, 3), (9.1, 2.4, 2)] + [(13.3 + 4.24 * i, 2.4, 2) for i in range(6)]; ops = []      # white front slab with the framed void at its upper corner
        for i, (t, w, n) in enumerate(cols): ops += win(t, w, 0 if i < 2 else -1, 9 if i < 2 and nm == 'A' else 12, n=n)          # tower B has no framed void: drone frame BV16G4y1Z7oD_0018
        if nm == 'A': ops.append(dict(t=6.6, z=50.6, w=8.0, h=10.2, hole=True, deep=3.0, reveal=M['twh'], glass=M['gb']))
        F = lambda t, z, d: P(t, z, d + 1.6); facade(m, F, 0, 36.9, 0, 57.7, M['twh'], ops, M['twh']); pbox(m, P, 0, 36.9, 0, 57.7, 0, 1.6, M['twh'], skip='F')
        if nm == 'A': pbox(m, F, 2.6, 7.9, 45.5, 55.7, -3.0, -2.95, M['gb']); [pbox(m, F, 2.6 + v, 2.68 + v, 45.5, 55.7, -2.95, -2.85, M['fd']) for v in np.arange(0, 5.4, 1.05)]; [pbox(m, F, 2.6, 7.9, z, z + .08, -2.95, -2.85, M['fd']) for z in np.arange(46.9, 55, 1.45)]; [pbox(m, F, t, t + .55, 45.5, 55.7, -1.2, -.05, M['twh']) for t in (8.0, 8.9, 9.8)]
        W = lambda t, z, d: P(t + 43.4, z, d + 2.6); facade(m, W, 0, 16.2, 0, 49.8, M['twh'], win(4.9, 2.4, -2, 9) + win(9.2, 2.4, -2, 9) + win(13.9, 1.1, -2, 9, n=1), M['twh']); m.box(x0 - .8, x1 - 43.4, y1 - 9.6, y1 + .5, 0, 49.8, M['twh']); [m.box(a, a + .02, y1 + .5, y1 + 1.0, 0, 49.8, M['twh']) for a in (x0 - .8, x1 - 43.42)]; m.box(x0 - .8, x1 - 43.4, y1 + .5, y1 + 1.0, 49.78, 49.8, M['twh'], M['cop'])      # white slab wrapping the north-west corner
        # south, west, east faces: beige, regular grid, louvred crown
        crown = lambda n0, L: [dict(t=L / 2, z=57.6, w=L - 3.0, h=3.4, glass=M['gd'], frame=M['louv'], mull=(max(2, int((L - 3) / 3)), 1), deep=.6)]
        for (a, b, k) in ((body[0], body[1], 's'), (body[1], body[2], 'e'), (body[3], body[0], 'w')):
            Q, L2 = line(a, b); n = int((L2 - 3) / 3.7); of = (L2 - (n - 1) * 3.7) / 2; ops = crown(0, L2)
            for i in range(n):
                t = of + 3.7 * i
                if k == 's' and 5.5 < t < 12.: continue
                ops += win(t, 2.2 if k == 's' else 1.1, -2, 11, n=2 if k == 's' else 1)
            facade(m, Q, 0, L2, 0, zb, M['tbe'], ops, M['tbe'])
            for t in np.arange(1.9, L2 - 1.6, .9): pbox(m, Q, t, t + .16, 55.9, 59.3, -.5, .06, M['spand'])
        Q, L2 = line(body[0], body[1])
        if nm == 'B': pbox(m, Q, 6., 7., 0, 50., 0, 1.6, M['twh']); pbox(m, Q, 10.4, 11.4, 0, 50., 0, 1.6, M['twh']); pbox(m, Q, 6., 11.4, 49., 50.4, 0, 1.6, M['twh']); c.curt('twh', FL, 1.1, .05, .1, .1, glass='gb')(m, lambda t, z, d: Q(t + 7., z, d + .5), 3.4, 0, 49.)
        else: ops = win(4., 1.1, -2, 11, n=1); z0, z1 = 34., 48.; [pbox(m, Q, a, b, u, v, 0, 1.5, M['twh']) for a, b, u, v in ((44., 45.2, z0, z1), (53.6, 54.8, z0, z1), (44., 54.8, z0, z0 + 1.2), (44., 54.8, z1 - 1.2, z1))]; pbox(m, Q, 6., 11.4, 0, 50., 0, .5, M['twh']); c.curt('twh', FL, 1.1, .6, .1, .6, glass='gb')(m, lambda t, z, d: Q(t + 6., z, d + .52), 5.4, 0, 50.)
        Q, L2 = line(body[1], body[2]); c.curt('fd', FL, 1.2, .05, .1, .1, glass='gb')(m, lambda t, z, d: Q(t + L2 - 7.5, z, d + .9), 6.0, 0, 62.4); pbox(m, Q, L2 - 7.5, L2 - 1.5, 0, 62.4, -4., .9, M['gb'], skip='F')
        # roof: parapet, penthouse, glazed plant screen with the red sign
        q = inset(body, .5); m.face([(*p, zb - 1.2) for p in q], M['rg']); [m.face([(*q[(i + 1) % 4], zb - 1.2), (*q[i], zb - 1.2), (*q[i], zb), (*q[(i + 1) % 4], zb)], M['tbe']) for i in range(4)]; [m.face([(*body[i], zb), (*body[(i + 1) % 4], zb), (*q[(i + 1) % 4], zb), (*q[i], zb)], M['cop']) for i in range(4)]
        m.box(x1 - 45.5, x1 - 35.4, y0 + 3., y1 - 2.2, zb - 1.2, 64.8, M['tbe'], M['rg']); m.box(x1 - 27., x1 - 1.6, y0 + 3., y1 - 3.4, zb - 1.2, zb + 1.8, M['gb'], M['rg']); m.box(x1 - 57., x1 - 46.5, y0 + 5, y1 - 6, zb - 1.2, zb + 1.6, M['louv'], M['rg'])
        for t in np.arange(1.6, 27, 2.1): m.tube(P(t, 57.7, .8), P(t, 60.6, .8), .05, M['fr'], 5); m.tube(P(t, 60.4, .8), P(t, 59., -.6), .04, M['fr'], 4)
        for z in (58.4, 60.4): m.tube(P(1.4, z, .8), P(27, z, .8), .06, M['fr'], 5)
        if nm == 'A':
            a, b = np.array(P(0, 0, 0)), np.array(P(1, 0, 0)); an = math.atan2(*(b - a)[:2][::-1])
            for i, ch in enumerate('中国石油大学'): o = E.text(ch, 4.3, M['sred'], coll, .12); o.location = P(4.4 + 4.15 * i, 57.7, 1.15); o.rotation_euler = (math.pi / 2, 0, an)
            # red '主楼A座' sign on the north entrance canopy front fascia (Photo 2)
            o = E.text('主楼A座', 1.12, M['sred'], coll, .055); o.data.bevel_depth = .008; o.data.space_character = 1.06
            f_hei = r'C:\Windows\Fonts\simhei.ttf'
            if __import__('os').path.exists(f_hei): o.data.font = bpy.data.fonts.load(f_hei, check_existing=True)
            o.location = F(15.2, 7.36, 8.68); o.rotation_euler = (math.pi / 2, 0, an)
            # entrance hall under a big white canopy; 3 vertical stone piers west of lobby, glazed vestibule & warm interior soffit (Photo 2 + p07_01)
            pbox(m, F, 10.4, 37., 6.6, 9.2, 0, 8.6, M['twh']); pbox(m, F, 35.8, 37., 0, 6.6, 0, 8.6, M['twh'])
            [pbox(m, F, t, t + .44, 0, 6.6, 4.2, 8.3, M['twh']) for t in (32.0, 33.3, 34.6)]
            pbox(m, F, 10.4, 35.8, 6.54, 6.60, 0, 8.5, M['fd'], skip='T')      # dark soffit underside
            for t_ in np.arange(13.0, 31.0, 3.6): [pbox(m, F, t_ - .14, t_ + .14, 6.52, 6.545, d_ - .14, d_ + .14, E.IM['on'], skip='T') for d_ in (3.0, 6.2)]
            # recessed glazed lobby wall with warm lit ceiling behind upper panes and silver-aluminium entrance vestibule
            c.curt('fd', 3.1, 1.5, .1, .1, .1, glass='gd')(m, lambda t, z, d: F(t + 11.8, z, d + 1.2), 24., .45, 6.6)
            pbox(m, F, 12.2, 31.6, 3.65, 6.45, 1.18, 1.23, E.CLEAR['WindowGlass'], skip='TBLR')
            pbox(m, F, 12.2, 31.6, 6.15, 6.45, -2.6, 1.15, E.IM['ceil'], skip='T'); pbox(m, F, 12.2, 31.6, .45, 6.45, -2.65, -2.55, E.IM['wall'][0])
            for t_ in np.arange(14.0, 30.5, 3.2): pbox(m, F, t_ - .75, t_ + .75, 6.08, 6.14, -1.6, .4, E.IM['on'], skip='T')
            for t_ in np.arange(13.2, 31.5, 1.52): pbox(m, F, t_ - .035, t_ + .035, 3.65, 6.50, 1.16, 1.28, M['fd'])
            pbox(m, F, 12.0, 31.8, 3.55, 3.72, 1.15, 1.32, M['fd']); pbox(m, F, 12.0, 31.8, 5.05, 5.15, 1.16, 1.28, M['fd'])
            # silver-champagne aluminium entrance vestibule portal & 3 glazed swing door pairs
            pbox(m, F, 19.6, 28.0, 3.28, 3.62, 1.2, 2.25, E.silver); [pbox(m, F, t0, t1, .45, 3.62, 1.2, 2.25, E.silver) for t0, t1 in ((19.6, 20.0), (27.6, 28.0))]
            doors(m, F, 20.0, 27.6, .45, 3.28, 2.12, 3, M['fd'], E.CLEAR['WindowGlass'], E.silver)
            for k in range(3): pbox(m, F, 11.8, 35.8, 0, .45 - .15 * k, 0, 9. + .35 * k, E.granite, skip='B')
            X = lambda t, z, d: F(t - 10.2, z, d); q = [X(0, 0, 10.2), X(22.1, 0, 10.2), X(22.1, 0, -5.), X(0, 0, -5.)]; q = [(p[0], p[1]) for p in q]; st = c.louvre(2, 1.35, sp=.68, fin='tbe')      # box: 22 m long, 2.8 .. 14.4 m, medium-grey stone fins over dark glass
            for i in range(4): st(m, *line(q[i], q[(i + 1) % 4]), 2.8, 14.4)
            m.face([(*p, 14.0) for p in q], M['rg']); m.face([(*p, 2.8) for p in q[::-1]], M['cop']); iq = inset(q, 2.6); [c.curt('fd', 2.8, 1.5, .1, .1, .1, glass='gd')(m, *line(iq[i], iq[(i + 1) % 4]), 0, 2.8) for i in range(4)]; c.foot.append(q)
        m.build(coll); c.foot.append([(x0 - 1, y0 - 2), (x1 + 1, y0 - 2), (x1 + 1, y1 + 2), (x0 - 1, y1 + 2)])
    c.foot += [[(x, y + LEAN * h) for x, y in rc(*q)] for h, q in ((12.2, (198, 230, -249.5, -211)), (12.6, (179, 230, -271, -249.8)), (11.2, (224.5, 231, -210.5, -186)))]; import campus_t; campus_t.podiums(c, E); campus_t.statue(c, E)

def gates(c, E):
    _rb_gt = RB.bit_generator.state
    import campus_z1
    campus_z1.north_gate(c, E)
    campus_z1.south_east_gates(c, E)
    RB.bit_generator.state = _rb_gt

def south_side(c, E):
    """neighbours across the south road: teaching buildings 3/4 & geology (campus_t3.py),
    Zhongyou A/B, blue-roofed labs, bike shed & upgraded SE1-SE6 (campus_z2.py),
    and East Campus (campus_e.py)."""
    M, B = c.M, c.bld; mag = mat_glass('GlassMagenta', (.05, .008, .045), (.30, .10, .26), .45, .04); M['mag'] = mag
    import campus_t3; campus_t3.old_foot(c); campus_t3.buildings(c, E)
    _rb_z = RB.bit_generator.state
    import campus_z2; campus_z2.buildings(c, E)
    import campus_e; campus_e.buildings(c, E)
    campus_e.campus_e2.buildings(c, E)
    RB.bit_generator.state = _rb_z
