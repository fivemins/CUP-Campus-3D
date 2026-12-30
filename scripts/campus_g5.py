# Gates after the photos supplied by the user in December 2026: north gate and Kangshan Road gate of the north campus, south gate of the east campus.
# North gate: distances from the six stone balls (satellite image) and the camera solved from them; east-campus south gate: camera solved from the window grid
# of the teaching building behind it.  Banners, flower letters and the health-check tent in the photos are temporary and left out.
import bpy, math
import numpy as np
from mathutils import Matrix
from kit2 import *
from campus_b import rc, inset, inside
import campus_z1 as z1

NG = dict(wall=(-4.8, 3.8, 156.6, 157.7), lions=((-16.6, 164.8), (15.2, 165.4)))      # north gate, true metres
EGO = (-150.5, -134.0)      # opening of the Kangshan Road gate (y); the fence of campus_s ends on both sides of it
GX, GY = 474.89, -654.91      # name wall of the east-campus south gate
TX, TY = 472.4, -535.7        # centre of the teaching building's front: origin of the measured offsets
_X = {}

def mats(M):
    M = z1._mats(M)
    if 'g5' in _X: return M, _X
    X = _X; X['g5'] = 1
    X['blk'] = mat_tile('G5_BlackGranite', (.020, .022, .027), (.016, .018, .022), (.004, .004, .005), 1.45, .60, .006, .16, streak=.05, speck=.20)
    X['stone'] = mat_tile('G5_StoneGrey', (.43, .43, .42), (.39, .39, .385), (.15, .15, .15), 1.2, .72, .012, .55, streak=.12, blotch=.10, speck=.10)
    X['stoneL'] = mat_tile('G5_StoneLight', (.52, .525, .52), (.48, .485, .485), (.12, .12, .12), 1.0, .66, .016, .5, streak=.12, blotch=.10, speck=.10)
    X['ball'] = mat_plain('G5_BallGranite', (.40, .40, .39), .42, var=.10, scale=3.)
    X['steelB'] = mat_plain('G5_GateBlueGrey', (.17, .20, .235), .35, .55, var=.05)
    X['booth'] = mat_plain('G5_BoothBlueGrey', (.20, .245, .29), .40, .25, var=.06)
    X['white'] = mat_plain('G5_White', (.70, .71, .71), .35, .1, var=.04)
    X['teal'] = mat_plain('G5_ArmBlue', (.03, .30, .42), .35, var=.05)
    X['redcap'] = mat_plain('G5_RedCap', (.55, .035, .025), .4, var=.05)
    X['dark'] = mat_plain('G5_Dark', (.035, .037, .042), .45, .3, var=.05)
    X['glass'] = mat_glass('G5_Glass', (.012, .020, .026), (.10, .14, .16), .25, .03, .06)
    X['marble'] = mat_plain('G5_WhiteMarble', (.70, .70, .68), .42, var=.10, scale=2.5)
    X['paint'] = mat_plain('G5_RoadPaint', (.60, .60, .57), .65, var=.18, scale=1.5)
    X['yel'] = mat_plain('G5_RoadYellow', (.62, .36, .05), .7, var=.2)
    return M, X

# ---------------------------------------------------------------- small parts
def ball(m, x, y, r, mt, h=None):
    """stone ball on a moulded round foot"""
    m.cyl(x, y, r * 1.0, r * 1.0, 0, r * .16, mt, 28); m.cyl(x, y, r * .92, r * .80, r * .16, r * .34, mt, 28); m.ball(x, y, r * 1.18, r, mt, 60)

def hooped_gate(m, a, b, X, h=1.72, head=None):
    """folding gate of round-headed double hoops with crossed bars; the drive unit stands at a"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); u = (b - a) / L; n = np.array([-u[1], u[0]]); T = lambda s, w, z: (a[0] + u[0] * s + n[0] * w, a[1] + u[1] * s + n[1] * w, z); st = X['steelB']
    m.box(-.05, .40, -.26, .26, .10, h - .28, X['white'], X=T, bottom=True); m.box(-.06, .41, -.27, .27, h - .28, h, X['dark'], X=T); m.box(-.03, .38, -.24, .24, .03, .10, X['dark'], X=T)
    k = max(2, int((L - .5) / .27)); s_ = np.linspace(.55, L, k)
    for s in s_:
        for w in (-.22, .22):
            pts = [T(s - .085, w, .06), T(s - .085, w, h - .10)] + [T(s - .085 * math.cos(t), w, h - .10 + .085 * math.sin(t)) for t in np.linspace(0, math.pi, 7)[1:]] + [T(s + .085, w, .06)]
            for p, q in zip(pts, pts[1:]): m.tube(p, q, .024, st, 6)
        m.tube(T(s, -.22, .35), T(s, .22, .35), .014, st, 4); m.tube(T(s, -.22, h - .3), T(s, .22, h - .3), .014, st, 4)
    for s, s2 in zip(s_, s_[1:]):
        for w in (-.22, .22):
            for z in (.18, .72, 1.18): m.tube(T(s, w, z), T(s2, w, z + .34), .012, st, 4); m.tube(T(s2, w, z), T(s, w, z + .34), .012, st, 4)
    for s in s_[::4]: [m.cyl(*T(s, w, 0)[:2], .05, .05, 0, .06, X['dark'], 8) for w in (-.22, .22)]

def arm(m, a, b, X, z=.98):
    """barrier: cabinet at a, blue and white boom towards b"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); u = (b - a) / L; n = np.array([-u[1], u[0]]); T = lambda s, w, z_: (a[0] + u[0] * s + n[0] * w, a[1] + u[1] * s + n[1] * w, z_)
    m.box(-.20, .16, -.17, .17, 0, 1.06, X['white'], X=T); m.box(-.21, .17, -.18, .18, 1.06, 1.11, X['dark'], X=T); k = int(L / .5)
    for i in range(k): m.box(.18 + (L - .18) * i / k, .18 + (L - .18) * (i + 1) / k, .19, .24, z - .05, z + .05, X['teal'] if i % 2 else X['white'], X=T, bottom=True)

def booth(m, x, y, X, w=2.3, d=2.1, h=2.95, wall='booth', front=1):
    """guard booth: panel below, glass above, stepped cornice"""
    q = lambda e, z0, z1, mt, **k: m.box(x - w / 2 - e, x + w / 2 + e, y - d / 2 - e, y + d / 2 + e, z0, z1, mt, **k)
    q(0, 0, .95, X[wall]); q(-.06, .95, 2.32, X['glass']); q(0, 2.30, 2.48, X[wall], bottom=True)
    for e, z0, z1 in ((.06, 2.48, 2.60), (.12, 2.62, 2.74), (.18, 2.76, h)): q(e, z0, z1, X[wall], bottom=True)
    for sx in (-1, 1):
        for sy in (-1, 1): m.box(x + sx * (w / 2 - .05) - .05, x + sx * (w / 2 - .05) + .05, y + sy * (d / 2 - .05) - .05, y + sy * (d / 2 - .05) + .05, .95, 2.32, X[wall])
    for sy in (-1, 1): m.box(x - .03, x + .03, *sorted((y + sy * (d / 2 - .07), y + sy * d / 2)), .95, 2.32, X[wall])

def lion(name, x, y, male, M, coll, k=1., south=False, mt=None):
    """the carved lion of campus_z1, moved, enlarged and turned"""
    old = set(bpy.data.objects); D = dict(M); D['z1_lion'] = mt or M['z1_lion']; z1._build_lion(name, 0., 0., male, D, coll)
    for o in set(bpy.data.objects) - old: o.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.pi if south else 0, 4, 'Z') @ Matrix.Scale(k, 4) @ o.matrix_world

# ---------------------------------------------------------------- 1. north gate
def north_gate(c, E):
    M, X = mats(c.M); coll = c.coll
    for i, sg in enumerate((-1, 1)):      # 0 west, 1 east; wing roofs rising outwards as in p07_03
        x0, x1 = ((-27.0, -17.2), (15.6, 25.4))[i]; y0, y1 = 150.6, 157.4; m = MB('NorthGateHouse%d' % i); q = rc(x0, x1, y0, y1); w = c.punch('z1_gpanel', 3.2, 1, 2.6, 1.7, 1.75, sill=.92, glass='gb', frame='fd', deep=.18)
        for k in range(4): w(m, *line(q[k], q[(k + 1) % 4]), 0, 3.8)
        m.box(x0 - .05, x1 + .05, y0 - .05, y1 + .05, 0, .42, M['plinth'])
        for z_ in (1.35, 2.55): m.box(x0 - .02, x1 + .02, y1, y1 + .04, z_, z_ + .08, M['z1_gdark']); m.box(x0 - .02, x1 + .02, y0 - .04, y0, z_, z_ + .08, M['z1_gdark'])
        ns = 20; f = lambda u: 4.15 + 3.6 * ((1. - u if i == 0 else u) ** 2.2); Xp = lambda t: (x0 - .8) + (x1 - x0 + 1.6) * t
        for k in range(ns):
            u, v = k / ns, (k + 1) / ns; za, zb = f(u), f(v); a, b = Xp(u), Xp(v); ya, yb = y0 - 1.1, y1 + 1.1
            m.face([(a, ya, za + .34), (b, ya, zb + .34), (b, yb, zb + .34), (a, yb, za + .34)], M['z1_gwing'], [(u * 11, 0), (v * 11, 0), (v * 11, 9), (u * 11, 9)]); m.face([(a, yb, za), (b, yb, zb), (b, ya, zb), (a, ya, za)], M['z1_gsoff'])
            m.face([(a, ya, za), (b, ya, zb), (b, ya, zb + .34), (a, ya, za + .34)], M['z1_gsteel']); m.face([(b, yb, zb), (a, yb, za), (a, yb, za + .34), (b, yb, zb + .34)], M['z1_gsteel'])
            for yy in (y0, y1):
                xa, xb = max(x0, a), min(x1, b)
                if xb > xa: p = [(xa, yy, 3.75), (xb, yy, 3.75), (xb, yy, zb), (xa, yy, za)]; m.face(p if yy == y0 else p[::-1], M['z1_gwing'])
        for u in np.linspace(.05, .95, 9): m.tube((Xp(u), y0 - 1.11, f(u) + .35), (Xp(u), y1 + 1.11, f(u) + .35), .025, M['z1_gsteel'], 5)
        xo = x0 if i == 0 else x1; m.box(xo - .30, xo + .30, y0 - .8, y1 + .8, 0, 7.7, M['z1_gpanel'], M['z1_gsteel'])
        # raised steel canopy over the pedestrian and cycle lane: thin roof, open lattice, two beams on twin columns
        a, b = sorted((sg * 11.6 - .5, sg * 17.6 - .5)); ya, yb, zc = 150.8, 159.4, 4.75; m.box(a, b, ya, yb, zc, zc + .30, M['z1_gwing'], M['z1_gwing'], bottom=True); m.box(a - .06, b + .06, ya - .06, yb + .06, zc + .06, zc + .22, M['z1_gsteel'], bottom=True)
        xs = np.linspace(a + .3, b - .3, 6); ys = np.linspace(ya + .4, yb - .4, 6)
        for yy in ys:
            m.tube((a + .3, yy, zc - .62), (b - .3, yy, zc - .62), .040, M['z1_fence_cap'], 6)
            for p, r in zip(xs, xs[1:]): mid = (p + r) / 2; m.tube((p, yy, zc), (mid, yy, zc - .62), .030, M['z1_fence_cap'], 6); m.tube((r, yy, zc), (mid, yy, zc - .62), .030, M['z1_fence_cap'], 6)
        for p in xs[1::2]: m.tube((p, ya + .4, zc - .62), (p, yb - .4, zc - .62), .034, M['z1_fence_cap'], 6)
        xc = sg * 16.0 - .5
        for y in (152.6, 157.6):
            m.box(*sorted((xc - sg * 3.3, xc + sg * 1.3)), y - .14, y + .14, zc - 1.02, zc - .66, M['z1_fence_cap'], bottom=True)
            for d in (-.32, .32): m.cyl(xc + d, y, .17, .16, 0, zc - 1.0, M['z1_fence_cap'], 18); m.cyl(xc + d, y, .24, .24, 0, .14, M['z1_fence_cap'], 14)
        px = xc - sg * 3.6; m.tube((px, 157.6, zc - .85), (px, 157.6, zc - 1.25), .025, M['z1_gsteel'], 6); m.ball(px, 157.6, zc - 1.36, .12, X['white'], 14)
        m.build(coll); c.foot.append(q)
    m = MB('NorthGate'); x0, x1, y0, y1 = NG['wall']; H = 2.42
    # upright name wall of black granite, the ends drawn in slightly towards the top
    m.box(x0 - .25, x1 + .25, y0 - .25, y1 + .55, 0, .20, E.granite); b0 = [(x0, y0, .2), (x1, y0, .2), (x1, y1, .2), (x0, y1, .2)]; t0 = [(x0 + .10, y0 + .04, H), (x1 - .10, y0 + .04, H), (x1 - .10, y1 - .06, H), (x0 + .10, y1 - .06, H)]
    for j in range(4): k = (j + 1) % 4; L = math.dist(b0[j], b0[k]); m.face([b0[j], b0[k], t0[k], t0[j]], X['blk'], [(0, 0), (L, 0), (L - .1, H - .2), (.1, H - .2)])
    m.face(t0, X['blk'])
    # stone blocks beside the lanes
    for sg, a, b in ((1, 12.4, 14.7), (-1, -15.1, -12.8)): m.box(a, b, 154.4, 155.7, 0, 2.76, X['stone'], X['stone'])
    hooped_gate(m, (7.2, 157.2), (3.95, 157.2), X); hooped_gate(m, (-8.2, 157.2), (-4.95, 157.2), X)
    booth(m, 7.5, 152.4, X); booth(m, -8.5, 152.4, X)
    arm(m, (12.2, 155.2), (7.4, 155.2), X); arm(m, (-12.6, 155.2), (-8.4, 155.2), X)
    z1._speed_bump(m, (5.0, 162.0), (10.9, 162.0), M); z1._speed_bump(m, (-11.9, 162.0), (-6.0, 162.0), M)
    # white traffic rails with red caps, dark feet: two lines on either side, from the gate to the road
    for x in (7.2, 11.2, -8.9, -12.3): z1._guardrail(m, (x, 158.3), (x, 167.4), M, post_step=2.25, picket_step=.15); [m.cyl(x, y, .07, .05, 1.08, 1.15, X['redcap'], 12) for y in np.linspace(158.3, 167.4, 5)]
    for a, b in ((8.0, 12.2), (-12.6, -9.2)): z1._guardrail(m, (a, 153.6), (b, 153.6), M, post_step=2.1, picket_step=.15)
    for x in (4.2, 2.2, .2, -1.8, -3.75, -5.7): ball(m, x, 169.1, .335, X['ball'])
    q = [(-19, 169.9), (19, 169.9), (19, 173.6), (-19, 173.6)]; m.face([(*v, -.043) for v in q], E.asphalt, q)      # dropped kerb: the road surface runs up to the stone balls (user photo)
    for x in np.arange(-13.2, 13.0, 1.15): m.face([(x, 170.4, -.036), (x + .52, 170.4, -.036), (x + .52, 174.6, -.036), (x, 174.6, -.036)], X['paint'])
    # notice boards by the east lodge (p07_03)
    for bx, bw, bh, z0_ in ((19.6, 2.35, 1.12, 1.48), (17.2, 1.15, .90, 1.32)):
        for ox in (-bw * .36, bw * .36): m.cyl(bx + ox, 160.6, .036, .036, 0, z0_ + bh * .5, M['z1_gsteel'], 8)
        m.box(bx - bw / 2, bx + bw / 2, 160.54, 160.66, z0_, z0_ + bh, M['z1_notice_b'], bottom=True); m.box(bx - bw * .32, bx + bw * .32, 160.662, 160.675, z0_ + bh - .22, z0_ + bh - .14, M['z1_rail_w'])
        for r_ in range(4): zr = z0_ + bh - .36 - r_ * .15; zr > z0_ + .12 and m.box(bx - bw * .40, bx + bw * (.28 + .08 * (r_ % 2)), 160.662, 160.672, zr, zr + .035, M['z1_rail_w'])
    # low white edging beside the lions
    for (lx, ly), sg in zip(NG['lions'], (-1, 1)):
        a, b = sorted((lx + sg * 1.2, lx + sg * 4.2)); yy = ly + 1.05
        for t in np.linspace(a, b, 14): m.box(t - .035, t + .035, yy - .02, yy + .02, 0, .44, M['z1_rail_w']); m.cyl(t, yy, .035, .035, .44, .48, M['z1_rail_w'], 8)
        m.box(a, b, yy - .015, yy + .015, .16, .21, M['z1_rail_w']); bx = lx + sg * 1.45; m.cyl(bx, yy + .35, .125, .125, 0, .62, M['z1_fence_cap'], 16); [m.cyl(bx, yy + .35, .128, .128, z, z + .06, M['z1_rail_r'], 16, cap=False) for z in (.26, .42)]
    m.build(coll)
    o = z1._text(E, '中国石油大学', 1.02, E.gold, coll, ((x0 + x1) / 2, y1 - .015, 1.12), (math.pi / 2, 0, math.pi), ext=.05, bevel=.008, font='STXINGKA.TTF', space=1.22, name='NorthGateNameText')
    for i, (x, y) in enumerate(NG['lions']): lion('NorthGateLion%d' % i, x, y, i == 0, M, coll)

# ---------------------------------------------------------------- 2. Kangshan Road gate
def east_gate(c, E):
    """Seen from the road (user photo): tall stone stele and wall on the north side, long low lodge on the south side, small booth in the middle."""
    M, X = mats(c.M); coll = c.coll; ya, yb = EGO; m = MB('EastGate')
    m.box(242.9, 244.9, yb - .2, yb + 1.7, 0, 6.2, X['stoneL'], X['stoneL']); m.box(243.6, 244.5, yb + 1.7, yb + 8.4, 0, 3.6, X['stoneL'], X['stoneL'])
    m.box(243.45, 244.65, yb + 1.7, yb + 8.4, 3.6, 3.72, M['z1_fence_cap'], bottom=True)
    # lodge: windowless stone front with an office end towards the gate, flat projecting roof
    q = rc(238.2, 244.3, ya - 13.0, ya - .6); w = c.punch('z1_gpanel', 3.0, 1, 1.5, 1.4, 1.55, sill=.95, glass='gd', frame='fd', deep=.18); sides = [line(q[k], q[(k + 1) % 4]) for k in range(4)]
    facade(m, *sides[1][:1], 0, sides[1][1], 0, 3.1, X['stoneL'], [dict(t=sides[1][1] - 1.7, z=1.72, w=1.8, h=1.4, glass=X['glass'], frame=X['dark'], mull=(2, 1), deep=.2)], X['dark'])
    for k in (0, 2, 3): w(m, *sides[k], 0, 3.1)
    m.prism(inset(q, -.25), 3.1, 3.42, X['stoneL'], M['z1_gsoff'], bottom=True); m.box(240.6, 245.4, ya - 3.8, ya + .8, 3.02, 3.22, X['stoneL'], bottom=True)      # canopy over the office door
    m.box(244.32, 244.40, ya - 5.0, ya - 4.45, .75, 2.65, X['dark'])      # vertical name board: characters not legible in the photo, left blank
    booth(m, 241.2, (ya + yb) / 2 - .6, X, 1.7, 2.6, 2.75, 'steelB')
    ym = (ya + yb) / 2 - .6
    ys, yn = ya + 1.9, yb - 3.35      # edges between the car lanes and the two pedestrian strips
    arm(m, (243.0, ym + 1.8), (243.0, yn - .15), X); arm(m, (243.0, ym - 1.8), (243.0, ys + .15), X)
    for y in (ys, ym - 1.05, ym + 1.05, yn): z1._guardrail(m, (244.7, y), (249.4, y), M, post_step=1.55, picket_step=.15)      # guide rails run with the traffic, never across a lane (user)
    hooped_gate(m, (244.2, yn + .15), (244.2, yn + 1.3), X, 1.5)      # folded back: people walk through on both sides
    for y in (ya - .4, ya + .9, yb - 1.2, yb + .2): ball(m, 247.2, y, .22, X['ball'])
    # lane markings: stop lines, centre line; zebra along the road (satellite image)
    pt = lambda x0, x1, y0, y1, z=-.012: m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], X['paint'])
    pt(232.5, 242.0, ym - .08, ym + .08)
    m.build(coll); c.foot.append(q); c.foot.append(rc(242.9, 244.9, yb - .2, yb + 8.4))
    for i, ch in enumerate('中国石油大学'):
        o = z1._text(E, ch, .74, E.gold, coll, (244.93, yb + .75, 4.95 - i * .78), (math.pi / 2, 0, math.pi / 2), ext=.03, bevel=.005, font='STXINGKA.TTF', name='EastGateText%d' % i)

def east_ground(E, cS, cV, asphalt, grass, extra=()):
    """approach moved to the opening seen on the satellite images; the former one becomes lawn"""
    ya, yb = EGO; m = MB('EastGateGround'); f = lambda x0, x1, y0, y1, z, mt: m.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mt, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    f(231.5, 250.5, ya, yb, -.026, asphalt); f(238.6, 249.4, -176.2, ya - .05, -.027, grass); m.build(cS); n = 0
    for col in (cV, *extra):
        for o in list(col.objects):
            if o.type == 'MESH' and o.data.users > 1 and 231.5 < o.location.x < 252 and ya - 14.5 < o.location.y < yb + 10.5 and (o.location.y < yb + 1.5 or o.location.x > 240.5): bpy.data.objects.remove(o); n += 1
    for o in list(cS.objects):
        if o.type == 'MESH' and o.data.name.startswith(('Lamp', 'Bin', 'Bicycle', 'Auto', 'Banner')) and 237.5 < o.location.x < 249 and ya - 14 < o.location.y < yb + 9: bpy.data.objects.remove(o); n += 1
    print('Kangshan gate: %d objects cleared' % n)

# ---------------------------------------------------------------- 3. south gate of the east campus
def east_south_gate(E, M0, cS, cV):
    M, X = mats(M0); R = lambda x, y: (TX + x, TY + y); m = MB('E_SouthGate5'); st = X['stoneL']
    B = lambda x0, x1, y0, y1, z0, z1_, mt, top=None, **k: m.box(TX + x0, TX + x1, TY + y0, TY + y1, z0, z1_, mt, top, **k)
    # stone piers, long wall on the east, lodge on the west
    B(-15.75, -13.2, -121.4, -119.6, 0, 3.45, st, st); B(15.0, 17.75, -119.8, -118.1, 0, 3.45, st, st); B(20.0, 35.0, -120.1, -118.9, 0, 4.45, st, st)
    x0, x1, y0, y1 = -31.2, -19.6, -127.9, -118.6; q = [R(*p) for p in rc(x0, x1, y0, y1)]; zc = 3.35
    ops = {0: [(2.4, 1.0), (7.35, 3.6), (10.75, .9)], 1: [(3.6, 2.6)], 2: [(3., 1.8), (8., 1.8)], 3: [(4.6, 1.8)]}
    for k in range(4):
        P, L = line(q[k], q[(k + 1) % 4]); facade(m, P, 0, L, 0, zc, st, [dict(t=t, z=1.95 if not (k == 1) else 1.45, w=w, h=1.75 if k != 1 else 2.7, glass=X['glass'], frame=X['dark'], mull=(max(1, round(w / .9)), 1), deep=.35, reveal=X['dark'] if w == 1. else None) for t, w in ops[k]] if k else [dict(t=t, z=2.05, w=w, h=2.0, glass=X['glass'], frame=X['dark'], mull=(max(1, round(w / .9)), 1), deep=.30) for t, w in ops[k]], X['dark'])
    m.prism(inset(q, -.55), zc, zc + .22, X['dark'], bottom=True); m.prism(inset(q, -.35), zc + .22, zc + 1.55, st, M['z1_gsoff'], bottom=True)
    for x in np.arange(x0 + .5, x1, 1.05): B(x, x + .22, y0 - .30, y0 - .10, zc + 1.55, zc + 1.70, X['white'])      # floodlights on the parapet
    B(-28.1, -27.2, y0 - .40, y0 - .06, .1, .75, X['white'])
    # booths, folding gates, barriers, rails
    for sg in (-1, 1):
        booth(m, TX + sg * 9.5, TY - 111.0, X, 2.2, 2.2, 3.05, 'white'); hooped_gate(m, R(sg * 9.9, -117.2), R(sg * 7.0, -117.2), X, 1.6)
        a, b = (-13.1, -10.2) if sg < 0 else (10.2, 14.9); z1._guardrail(m, R(a, -115.0), R(b, -115.0), M, post_step=1.6, picket_step=.17); arm(m, R(sg * 14.0, -113.6), R(sg * 10.4, -113.6), X)
        for yb_ in (-143.2, -138.6, -134.2, -129.4, -124.6): ball(m, *R(sg * 8.3 - .1, yb_), .30, X['ball'])
        for x, y in ((13.9, -143.3), (14.2, -138.4), (14.5, -133.9), (14.9, -128.6), (15.2, -123.7), (19.1, -133.), (19.5, -136.2), (19.6, -139.4), (22.8, -140.4), (25.6, -138.), (26., -140.8), (29.5, -143.2), (33.5, -143.2)): ball(m, *R(sg * x, y), .30, X['ball'])
    for x in (-4.6, -1.5, 1.6, 4.8): ball(m, *R(x, -143.2), .30, X['ball'])
    z1._speed_bump(m, R(10.6, -121.6), R(14.6, -121.6), M); z1._speed_bump(m, R(-12.8, -121.6), R(-9.0, -121.6), M)
    # mesh side gate between the pier and the long wall
    for x in (17.85, 18.9, 19.95): m.tube((*R(x, -119.), 0), (*R(x, -119.), 2.35), .04, X['white'], 8)
    for z in (.12, 1.2, 2.3): m.tube((*R(17.85, -119.), z), (*R(19.95, -119.), z), .025, X['white'], 6)
    for x in np.arange(17.95, 19.95, .12): m.tube((*R(x, -119.), .12), (*R(x, -119.), 2.3), .007, X['white'], 4)
    for x in (22.6, 26.4, 33.4): B(x, x + .55, -121.6, -121.1, .06, .55, X['dark'], bottom=True)      # floodlights in front of the wall
    # flower beds at the ends of the name wall
    fl = bpy.data.meshes.get('FlowerUnit'); hu = bpy.data.meshes.get('HedgeUnit'); G = np.random.default_rng(5051)
    for sg in (-1, 1):
        cx, cy = R(sg * 6.9 + .2, -121.3); m.cyl(cx, cy, 1.35, 1.30, 0, .22, X['white'], 32, E.granite)
        for k in range(16):
            r, t = 1.05 * math.sqrt(G.random()), G.random() * 6.283; me = fl if (k % 3) and fl else hu
            if me: inst(me, cV, cx + r * math.cos(t), cy + r * math.sin(t), .18, 1, rz=G.random() * 6.28, sc=(.62, .62, .55 + .75 * (1 - r)))
    # yellow box junction in front of the gate
    zz = -.006
    def stripe(a, b, w, mt):
        a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]) * w / 2; m.face([(*(p), zz) for p in (a - n, b - n, b + n, a + n)], mt)
    X0, X1 = TX - 17., TX + 18.; Y0, Y1 = -697.4, -692.2
    for a, b in (((X0, Y0), (X1, Y0)), ((X0, Y1), (X1, Y1)), ((X0, Y0), (X0, Y1)), ((X1, Y0), (X1, Y1))): stripe(a, b, .14, X['yel'])
    H = Y1 - Y0
    for x in np.arange(X0 - H * 1.9, X1, 2.9):
        for s in (0, 1):
            t0, t1 = max(0., (X0 - x) / (H * 1.9)), min(1., (X1 - x) / (H * 1.9))
            if t1 - t0 > .03: f = lambda t: (x + H * 1.9 * t, Y0 + H * t if s == 0 else Y1 - H * t); stripe(f(t0), f(t1), .11, X['yel'])
    m.build(cS)
    for i, x in enumerate((-19.0, 20.9)): lion('E_SouthGateLion%d' % i, *R(x, -134.2 if i == 0 else -135.), i == 0, M, cS, 1.42, True, X['marble'])
    # low inner hedge rows of the avenue (drone photo and satellite image: two rows on either side)
    if hu:
        for sg in (-1, 1):
            for ya, yb in ((-595.5, -609.5), (-613.5, -626.5), (-630.5, -643.)):
                for y in np.arange(yb + .6, ya, 1.2): inst(hu, cV, 475.0 + sg * 9.6, y, 0, 1, rz=0, sc=(1.7, 1.12, .45))

def clear_east(cols):
    """plants, lamps and small things of the earlier stages standing in the new lodge, walls, stones or on the lawn of the monument"""
    BX = [rc(TX - 33, TX - 12.5, TY - 130, TY - 116.5), rc(TX + 14, TX + 36.5, TY - 122, TY - 117), rc(TX - 23, TX - 6, TY - 145, TY - 121), rc(TX + 7, TX + 28, TY - 145, TY - 121), rc(455, 484.5, -578.5, -566.5), rc(470, 476, -591, -585), rc(464, 485, -709, -705), rc(465, 469, -681, -678)]; n = 0      # last two: street trees that the user photo shows are not there
    for col in cols:
        for o in list(col.objects):
            if o.type == 'MESH' and o.data.users > 1 and not o.name.startswith(('E_', 'Monument', 'Crew')):
                p = o.matrix_world.translation
                if any(inside((p.x, p.y), q) for q in BX): bpy.data.objects.remove(o); n += 1
    print('east-campus south gate: %d instances cleared' % n)

def cameras(E):
    look = E.look
    look('Campus_NorthGateFront', (-.17, 177.6, 1.72), (-.57, 157.6, 4.1), 25.3, (1500, 1000))      # solved from the user photo
    look('Campus_EastGate', (277.0, -130.0, 1.8), (243.0, -144.0, 4.6), 38, (1500, 1000))
    look('Campus_EastSouthGate', (TX + 2.96, TY - 180.2, 2.3), (TX + .56, TY - 140.2, 6.3), 32, (1500, 1000))      # solved from the user photo
