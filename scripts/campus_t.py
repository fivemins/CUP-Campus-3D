# Between Main Building A and B, and the way from the student centre to canteen no. 1. TRUE metres, scene frame.
# Evidence: photo p07_01 (camera solved, ground features projected to the plan), drone clip BV16G4y1Z7oD at 18.55 s, 77.0 s and
# 79.5 s (cameras solved against the satellite outlines), satellite mosaic, official campus map, and the 2020 photo of the
# Wang Jinxi statue (chinadaily.com.cn, 17 Nov 2020), whose background is the west front of block C.
import bpy, math
import numpy as np
from kit2 import *
from kit import inst, line
from campus_b import rc, inset, inside
RT = np.random.default_rng(1207)

# roads of campus_s.ROADS that are drawn differently here: name -> list of centre lines (empty = not drawn)
GEO = dict(student=[], canteen=[[(38, -152), (98, -152)], [(163, -146), (234, -146)]], dormE=[[(112.4, -277), (112.4, -219.6)]], southExitSE=[[(201.7, -267), (201.7, -280.9)]])
SKIP_OPEN = ('towerS',)

# ---------------------------------------------------------------- plan (base outlines)
CEN = dict(x0=41.8, x1=98.3, yS=-189.4, yN=-159.2, h=18.8)
# first outline of canteen no. 1, kept for the planting pass below; the building itself is in campus_c.py
CAN = [(x, y + 5.2) for x, y in ((112, -165), (129.2, -176.2), (146.2, -159.0), (147, -133), (137, -122), (116, -122), (106, -133), (106, -158))]
WING = [(98.35, -165.7), (116.8, -186.7), (120.2, -183.7), (98.35, -158.8)]
GLZ = [(98.35, -189.9), (106.2, -189.9), (112., -186.), (115.9, -185.75), (98.35, -165.75)]
POD_A = [(157., -205.8), (224.4, -205.8), (224.4, -191.05), (165.35, -191.05), (165.35, -180.8), (157., -180.8)]
NW_B = rc(117.4, 134.7, -238.9, -215.)
KERB = [(163.8, -154.8), (162.2, -156.5), (155., -164.1), (147.6, -171.9), (140.2, -179.5), (134.9, -185.0), (132.5, -188.3), (132.2, -191.2), (133.5, -194.9), (136.4, -200.0), (140.5, -204.4), (145.5, -207.7), (151., -209.8), (157., -210.7), (174., -210.9), (190.3, -210.9)]
FOOT = [rc(41.8, 98.4, -191.3, -159.2), CAN, WING, GLZ, rc(49, 105.6, -219.2, -205.2), rc(97.3, 105.6, -205.3, -203.5), rc(97.5, 107, -254.8, -218.2), POD_A, rc(157, 191, -208.4, -205.7), NW_B, rc(133.6, 177.1, -240, -235.6), rc(177.2, 198.1, -243.5, -233.6), rc(190.4, 230, -243.5, -205.8)]; import campus_tb; FOOT += campus_tb.FOOT
STATUE = (174.5, -217.4)      # middle of the court: west edge 158.6 to block C 190.5, kerb -210.8 / wall of A -208.3 to the flat block -225 (campus_tb.LOW)

def mats(c):
    M = c.M
    if 'fin' in M: return M
    M['fin'] = mat_plain('FinAlu', (.330, .338, .345), .42, .55, var=.08); M['slab'] = mat_tile('SlabPale', (.44, .435, .42), (.415, .41, .395), (.20, .20, .19), 1.8, 1.2, .010, .5, streak=.06, blotch=.07)
    M['ptile'] = mat_tile('PanelPale', (.455, .462, .465), (.43, .437, .44), (.21, .215, .22), 1.2, .60, .008, .36, 0, streak=.05, blotch=.06); M['pvd'] = mat_tile('PavingDark', (.150, .150, .152), (.130, .130, .133), (.075, .075, .075), .6, .6, .006, .7, 0, streak=0, blotch=.25, speck=.10)
    M['gfr'] = mat_glass('GlassFrosted', (.105, .175, .175), (.20, .30, .295), .5, .22, 0., .5); M['tubec'] = mat_tile('CollectorTubes', (.020, .021, .024), (.030, .031, .034), (.085, .085, .085), .14, 60., .20, .25, streak=.05); M['rfd'] = mat_plain('RoofFeltDark', (.062, .066, .072), .92, var=.35, scale=.18, bump=.3); M['court'] = mat_asphalt('AsphaltCourt', (.185, .185, .186)); M['yelw'] = mat_plain('PaintYellowWorn', (.44, .335, .13), .8, var=.35, scale=6.); M['ringc'] = mat_plain('ManholeRing', (.20, .198, .19), .85, var=.2, scale=4.)
    M['brk'] = mat_tile('PinkBrick', (.375, .245, .205), (.345, .215, .180), (.23, .17, .15), .22, .11, .008, .8, .5, streak=0, blotch=.18, speck=.10); M['conc2'] = mat_plain('ConcretePale', (.40, .395, .375), .75, var=.12, scale=1.5, bump=.1, bscale=30)
    M['awb'] = mat_plain('AwningBlue', (.018, .115, .52), .45, var=.08); M['trunkw'] = mat_plain('TrunkWrap', (.018, .070, .055), .8, var=.10); M['stake'] = mat_plain('StakeWood', (.17, .115, .075), .85, var=.2, scale=6)
    M['stoneR'] = mat_tile('PedestalRed', (.245, .088, .056), (.215, .074, .047), (.08, .028, .018), 1.4, 9., .003, .55, .5, streak=.03, blotch=.12)
    M['stoneRD'] = mat_plain('PedestalGap', (.045, .018, .012), .85, var=.08)
    M['granB'] = mat_plain('GraniteBlack', (.020, .022, .025), .16, .06, var=.05, scale=3., coat=.75)
    M['turfS'] = mat_plain('StatueTurf', (.028, .125, .024), .94, var=.14, scale=5., bump=.35, bscale=90)
    M['bronzeD'] = mat_plain('StatueSubPlinth', (.088, .058, .038), .52, .35, var=.15, scale=4.)
    M['silv'] = mat_plain('SignSilver', (.66, .68, .70), .26, .85, var=.06)
    # weathered olive-umber cast bronze (Photos 3-5): dark crevices, rubbed ochre ridges
    from kit2 import _nt, _n, _noise, _mul, _map, setp
    bm_, nt_, bs_ = _nt('StatueBronze')
    if nt_ is not None:
        N_, L_ = nt_.nodes, nt_.links; g_ = _n(N_, 'NewGeometry'); r_ = _n(N_, 'ValToRGB'); e_ = r_.color_ramp.elements
        e_[0].position = .44; e_[0].color = (.048, .038, .028, 1); e_[1].position = .56; e_[1].color = (.230, .175, .115, 1); q_ = e_.new(.50); q_.color = (.135, .102, .066, 1)
        L_.new(g_.outputs['Pointiness'], r_.inputs[0]); nz_ = _noise(N_, L_, g_.outputs['Position'], 4.0, 8, .62)
        L_.new(_mul(N_, L_, r_.outputs[0], _map(N_, L_, nz_, .3, .7, .74, 1.18)), bs_.inputs['Base Color'])
        L_.new(_map(N_, L_, nz_, .3, .7, .46, .64), bs_.inputs['Roughness']); setp(bs_, metal=.36)
    M['bronzeW'] = bm_; M['doorw'] = mat_plain('DoorBrown', (.12, .075, .045), .5, var=.1)
    M['gclr'] = mat_pane('GlassAtrium', (.60, .66, .68), base=.04, gain=.62, wob=.002, dust=.01)
    M['stairC'] = mat_plain('AtriumStairConcrete', (.64, .64, .62), .72, var=.08, scale=2.)
    M['atriumD'] = mat_plain('AtriumBackDark', (.09, .10, .11), .82, var=.08, scale=2.)
    M['atriumL'] = mat_emit('AtriumLightSoft', (.96, .94, .88), .55)
    M['barkD'] = mat_plain('BarkDark', (.075, .062, .048), .95, var=.45, scale=8., bump=.9, bscale=35)
    M['stave'] = mat_tile('PlanterStaves', (.34, .345, .35), (.305, .31, .315), (.095, .098, .10), .19, 4.0, .009, .58, streak=.06, blotch=.10)
    M['bolG'] = mat_plain('BollardStone', (.38, .385, .38), .66, var=.14, scale=8., bump=.14, bscale=50)
    M['wingp'] = mat_tile('WingPanel', (.44, .445, .448), (.415, .42, .425), (.13, .135, .14), 1.45, 1.45, .016, .42, streak=.05, blotch=.06)
    M['lampD'] = mat_plain('CourtLampDark', (.022, .024, .026), .38, .35, var=.05)
    M['nb_post'] = mat_plain('NoticePoster', (.55, .48, .38), .5, var=.35, scale=4.)
    return M

# ---------------------------------------------------------------- wall styles
def finwall(c, rows, pitch=.56, w=.12, d=.10, back=-.50, band=.0, mat='fin', wall='slab', margin=.5, glass='gw', light=.10):
    """dark glazing behind free-standing aluminium blades, one tier per storey, pale slab edges between the tiers"""
    M = mats(c)
    def f(mb, P, L, z0, z1):
        ops = []; W = L - 2 * margin; nx = max(1, round(W / (pitch * 3)))
        for a, b in rows: ops.append(dict(t=L / 2, z=(a + b) / 2, w=W, h=b - a, glass=M[glass], frame=M['fd'], mull=(nx, 2), zs=[0, .72, 1], deep=-back, lite=True))
        facade(mb, P, 0, L, z0, z1, M[wall], ops, M[wall])
        for a, b in rows:
            n = max(1, int(W / pitch)); of = margin + (W - (n - 1) * pitch) / 2
            for i in range(n):
                if RT.random() > light: pbox(mb, P, of + i * pitch - w / 2, of + i * pitch + w / 2, a, b, back + .14, d, M[mat], skip='TB')
            if band: pbox(mb, P, 0, L, a - band, a, 0, d + .10, M[wall]); pbox(mb, P, 0, L, b, b + band * .5, 0, d + .10, M[wall])
    return f

# ================================================================ buildings
def old_foot(c):
    """outlines used by the planting pass: kept as before so that the trees of the rest of the campus stay where they are"""
    ln = lambda P, h: [(x, y + .28 * h) for x, y in P]
    c.foot += [ln([(112, -165), (131, -177), (147, -160), (147, -133), (137, -122), (116, -122), (106, -133), (106, -158)], 14.8), ln(rc(42, 98, -195, -160), 15.8), ln([(98.2, -195), (110, -195), (120, -189), (98.2, -164)], 13.2)]

def centre(c, E):
    """student centre: open corner loggia under a glazed box, sign slab, seven fin slabs, wedge roofs, diagonal wing with a glazed terrace body"""
    M, coll, B = mats(c), c.coll, c.bld; x0, x1, yS, yN, h = (CEN[k] for k in ('x0', 'x1', 'yS', 'yN', 'h')); zg = 8.0; zt = 22.6
    win = lambda n, z=0., w=1.9: c.punch('ptile', 3.6, n, 4.05, w, 1.55, sill=1.0, z=z, frame='fd', glass='gd', plinth=0)
    g = [(46.6, -181.6), (57.5, -181.6), (57.5, yS), (x1, yS), (x1, yN), (x0, yN), (x0, -171.4), (46.6, -171.4)]
    door = c.curt('fd', 4., 1.25, .1, .05, .6, glass='gd', frame='doorw', sp=0.)
    B('StudentCentre_Ground', g, zg, [door, c.curt('fd', 4., 1.25, .1, .05, .6, glass='gd', frame='doorw', sp=0.), c.blank('ptile'), c.blank('ptile'), win(2), win(2), c.blank('ptile'), door], lean=False, par=.01, stuff=0, reg=False)
    # upper body: glazed box in the south-west corner, blank panels on the west, windows on the north
    m = MB('StudentCentre'); up = rc(x0, x1, yS, yN); P, L = line(up[0], up[1]); bay = lambda t, w, gl: dict(t=t, z=(zg + .30 + h - .50) / 2, w=w, h=h - .50 - zg - .30, glass=M[gl], frame=M['fr'], mull=(8, 5), zs=[0, .055, .43, .53, .90, 1.], deep=.10, fw=.055, fd=.06, alt=lambda p, z: M['gt'] if z < zg + .7 or 12.8 < z < 13.4 or z > 17.2 else None)
    ops = [bay(4.10, 7.3, 'gw'), bay(11.72, 7.3, 'gb')]
    for i in range(8): t = 64.25 + 3.96 * i - x0 if i < 7 else 92.05 - x0; ops += [dict(t=t, z=9.9 + 4.3 * k, w=1.05, h=3.5, glass=M['gd'], frame=M['fd'], mull=(1, 3), deep=.25) for k in range(2)]
    facade(m, P, 0, L, zg, h, M['ptile'], ops, M['ptile']);
    for i in range(8): t = 64.25 + 3.96 * i - x0 if i < 7 else 92.05 - x0; pbox(m, P, t - .52, t + .52, .5, 7.2, -.01, .02, M['gd']); [pbox(m, P, t - .52, t + .52, z, z + .10, .0, .05, M['fd']) for z in (.45, 2.6, 4.9, 7.2)]
    for i in (1, 2, 3): Q, L2 = line(up[i], up[(i + 1) % 4]); (c.blank('ptile') if i == 3 else c.punch('ptile', 3.6, 3, 4.05, 1.9, 1.55, sill=.6, frame='fd', glass='gd', plinth=0))(m, Q, L2, zg, h)
    q, o = inset(up, .30), inset(up, -.07); zr = h - .45
    for i in range(4): j = (i + 1) % 4; m.face([(*o[i], h), (*o[j], h), (*q[j], h), (*q[i], h)], M['cop']); m.face([(*o[i], h - .16), (*o[j], h - .16), (*o[j], h), (*o[i], h)], M['cop']); m.face([(*q[j], zr), (*q[i], zr), (*q[i], h), (*q[j], h)], M['cop'])
    m.face([(*p, zr) for p in q], M['rfd']); m.face([(*p, zg) for p in up[::-1]], M['white'])      # flat roof and loggia soffit
    m.box(66., 98.2, -171.3, yN + .35, zr, 21.5, M['ptile'], M['rfd']); m.box(65.9, 98.28, -171.4, yN + .3, 21.4, 21.62, M['cop'], M['rfd'])      # raised hall roof
    # loggia: round columns, raised floor with two steps, dark door mats
    for x, y in ((42.42, -188.8), (49.75, -188.8), (42.42, -183.9), (42.42, -178.6), (42.42, -173.4)): m.cyl(x, y, .52, .52, .30, zg, M['white'], 28)
    for k, e in enumerate((0., .34)): m.box(x0 - .55 - e, 57.4, yS - .75 - e, -171.5, 0, .30 - .15 * k, E.granite, E.paveg)
    for x in (50.4, 55.4): m.box(x - 1.5, x + 1.5, -185.6, -182.9, .30, .32, M['louv'])
    # sign slab and fin slabs: panelled boxes 1.8 m in front of the wall, roofs falling to the hall roof
    def fin(a, b, seams):
        yF, yB = yS - 1.8, -172.2; Q, Lf = line((a, yF), (b, yF)); facade(m, Q, 0, Lf, 0, zt, M['ptile'], [], M['ptile']); zb = 21.55; R = lambda x, y: zt + (zb - zt) * (y - yF) / (yB - yF)
        for x, s in ((a, 1), (b, -1)): m.face([(x, yB, 0), (x, yF, 0), (x, yF, zt), (x, yB, zb)][::s], M['ptile'], [(yB, 0), (yF, 0), (yF, zt), (yB, zb)][::s])
        m.face([(a - .06, yF - .06, zt), (b + .06, yF - .06, zt), (b + .06, yB, zb), (a - .06, yB, zb)], M['dkm']); m.face([(b, yB, h - .5), (a, yB, h - .5), (a, yB, zb), (b, yB, zb)], M['ptile']); pbox(m, Q, -.06, Lf + .06, zt - .20, zt, 0, .06, M['fd'], skip='B')
        for s in seams: pbox(m, Q, s - .03, s + .03, 2.4, zt - 1.8, -.01, .012, M['fd'], skip='B')
        return Q
    Qs = fin(57.5, 63.6, (1.75, 4.35)); [fin(64.9 + 3.96 * i, 67.6 + 3.96 * i, ()) for i in range(7)]; fin(92.7, x1 + .03, (1.4, 2.8, 4.2)); c.sign('学生活动中心', 1.72, Qs, 3.05, 19.8, .10, vert=True, ext=.09, gap=1.10)
    # condensers on the east roof + modular chiller rows behind the cantilevered glazed wing (Photo 1)
    for r in range(4):
        for k in range(7): x, y = 89.4 + 1.2 * k, -170.4 + 2.7 * r; m.box(x, x + .95, y, y + .9, 21.95, 23.1, M['ac'], bottom=True); m.face([(x + .475 + .36 * math.cos(t), y + .45 + .36 * math.sin(t), 23.106) for t in np.linspace(0, 6.283, 12, endpoint=False)], M['acg'])
        [m.box(89.2, 97.8, v, v + .12, 21.6, 21.95, M['fr'], bottom=True) for v in (-170.3 + 2.7 * r, -169.75 + 2.7 * r)]
    for row_y in (-183.2, -178.4):
        for k in range(6):
            x = 76.5 + 3.1 * k; m.box(x, x + 2.2, row_y, row_y + 1.35, zr + .25, zr + 1.85, M['ac'], M['fr'], bottom=True)
            for dx in (.55, 1.65): m.face([(x + dx + .40 * math.cos(t), row_y + .675 + .40 * math.sin(t), zr + 1.858) for t in np.linspace(0, 6.283, 12, endpoint=False)], M['acg'])
            m.box(x - .05, x + 2.25, row_y + .15, row_y + .30, zr, zr + .25, M['fd']); m.box(x - .05, x + 2.25, row_y + 1.05, row_y + 1.20, zr, zr + .25, M['fd'])
    for x, y, hh in ((95.8, -184.5, 4.2), (91.2, -185.2, 3.6)): m.cyl(x, y, .26, .26, zr, zr + hh, M['duct'], 14); m.cyl(x, y, .32, .32, zr + hh - .15, zr + hh, M['fd'], 14)
    m.cyl(56.4, -186.2, .16, .16, zr, zr + 3.4, M['duct'], 12); m.build(coll)
    # cantilevered 2-storey faceted glass wing (z = 8.4..17.6) over recessed 2-storey glazed lobby + single cylindrical column (Photo 1)
    gl_up = c.curt('ptile', 4.3, 1.15, .15, .25, .45, glass='gt', frame='fr', sp=.65, spm='gfr')
    B('StudentCentre_Glazed', GLZ, 9.2, [gl_up, gl_up, gl_up, c.blank('ptile'), c.blank('ptile')], z0=8.4, lean=False, par=.45, top='rfd', stuff=0, reg=False)
    glz_in = [(98.35, -186.2), (104.2, -186.2), (109.2, -182.8), (112.4, -182.0), (98.35, -166.0)]
    gl_lo = c.curt('fd', 4.1, 1.35, .1, .05, .15, glass='gd', frame='fd', sp=.35)
    B('StudentCentre_GlazedBase', glz_in, 8.4, [gl_lo, gl_lo, gl_lo, c.blank('ptile'), c.blank('ptile')], lean=False, par=.01, stuff=0, reg=False)
    mg = MB('StudentCentre_Cantilever')
    mg.face([(*p, 8.4) for p in GLZ[::-1]], M['slab'])      # cantilever soffit underside
    cx_, cy_ = 111.0, -186.4; mg.cyl(cx_, cy_, .54, .54, .10, 8.4, M['slab'], 28)      # iconic single cylindrical column under faceted corner
    for z_ in (1.6, 3.2, 4.8, 6.4): mg.cyl(cx_, cy_, .548, .548, z_ - .015, z_ + .015, M['fd'], 28, cap=False)
    apron_g = [(98.35, -191.2), (106.6, -191.2), (112.6, -187.6), (117.0, -187.0), (115.9, -185.75), (98.35, -165.75)]
    mg.prism(apron_g, -.02, .10, E.granite, E.paveg); mg.build(coll)
    # diagonal stairwell wing with crisp large square panel seams (Photo 1)
    end = c.parts((.55, c.blank('wingp')), (2.3, c.curt('wingp', 3.6, 2.2, .05, .2, .7, glass='gb', frame='fr', sp=1.0)), (None, c.blank('wingp')))
    B('StudentCentre_Wing', WING, 21.8, [c.punch('wingp', 3.6, 1, 9.0, 2.3, 2.0, sill=0., z=18.3, frame='fd', glass='gd', plinth=0), end, c.punch('wingp', 3.9, 5, 3.3, 1.2, 1.7, z=.4, frame='fd', glass='gd'), c.blank('wingp')], lean=False, par=.5, top='rfd', stuff=0, reg=False)

def glazed(c, fl=3.06, z=.45, h=2.62, m=.92):
    """enclosed balconies: frosted parapet panes under white-framed sliding windows, one band per storey (north-east corner of dormitory 1 on p07_01)"""
    M = mats(c)
    def f(mb, P, L, z0, z1):
        ops = []; k = 0
        while z + fl * k + h < z1 - z0 - .1: b = z0 + z + fl * k; ops.append(dict(t=L / 2, z=b + h / 2, w=L - .10, h=h, glass=M['gw'], frame=M['fr'], mull=(max(1, round(L / m)), 3), zs=[0, .37, .80, 1], deep=.08, fw=.06, alt=lambda p, r, b=b: M['gfr'] if r < b + .4 else None)); k += 1
        facade(mb, P, 0, L, z0, z1, M['ptile'], ops, M['ptile'])
    return f

def dorm1(c, E, ex, deck):
    """Qingnianyuan no. 1, six storeys of 3.06 m: glazed balconies, stair strips with white grids, blue eave awning, shed skylights; two-storey-lower west wing"""
    M, coll, B = mats(c), c.coll, c.bld; H = 19.9; z = 19.5; gz = glazed(c); nw = c.punch('ptile', 3.06, 6, 3.4, 1.7, 1.6, sill=.95, z=.2, frame='fr', glass='gw')
    bayw = lambda k: c.parts((None, c.blank('ptile')), (2.6, c.curt('ptile', 3.06, .85, .12, .2 if k else 4.6, .6, glass='gb', frame='fr', sp=.35), .9), (4.2, c.blank('ptile')))
    ewin = lambda mb, P, L, z0, z1: facade(mb, P, 0, L, z0, z1, M['ptile'], [dict(t=7.4, z=2.05, w=1.9, h=1.1, glass=M['gd'], frame=M['fd'], mull=(2, 1), deep=.2)], M['ptile'])
    ob, q = B('Dorm1', rc(55.5, 105.5, -218.3, -205.3), H, [gz, ewin, nw, bayw(0)], lean=False, stuff=0, par=.4, top='rfd', reg=False)
    ob, w = B('Dorm1_West', rc(49., 55.5, -219., -206.6), 13.3, [gz, c.blank('ptile'), c.punch('ptile', 3.06, 4, 3., 1.4, 1.6, z=.2, frame='fr'), bayw(1)], lean=False, stuff=0, top='rfd', reg=False); m = MB('Dorm1_Top')
    P, L = line(q[1], q[2]); X = lambda t, z_, d: P(t + 5.5, z_, d + .45); facade(m, X, 0, 3.4, 3.0, H, M['ptile'], [dict(t=1.7, z=11.05, w=3.1, h=13.5, glass=M['gw'], frame=M['fr'], mull=(4, 20), deep=.08, fw=.08)], M['ptile']); pbox(m, P, 5.5, 8.9, 3.0, H, 0, .45, M['ptile'], skip='F')      # stair strip on the east wall
    m.box(105.15, 105.5, -205.3, -204.4, 0, H, M['ptile'], M['cop'])
    for a, b in (((105.15, -205.3), (105.15, -203.8)), ((105.15, -203.8), (97.55, -203.8)), ((97.55, -203.8), (97.55, -205.3))): Q, l = line(a, b); gz(m, Q, l, 0, 18.75)
    m.box(97.4, 105.3, -205.3, -203.65, 18.75, 18.95, M['cop'], bottom=True)
    P, L = line(q[0], q[1]); t0 = 4.; [pbox(m, P, v - .22, v + .22, 0, 18.4, 0, .30, M['ptile'], skip='B') for v in np.linspace(.4, L - .4, 7)]
    m.face([P(t0, 17.75, 1.5), P(L - 2, 17.75, 1.5), P(L - 2, 18.65, .02), P(t0, 18.65, .02)], M['awb']); m.face([P(t0, 17.68, 1.5), P(t0, 18.56, .02), P(L - 2, 18.56, .02), P(L - 2, 17.68, 1.5)], M['awb']); pbox(m, P, t0, L - 2, 17.55, 17.76, 1.47, 1.52, M['awb']); [m.tube(P(t, 17.65, 1.45), P(t, 17.0, .05), .025, M['fr'], 5) for t in np.arange(t0 + .3, L - 2, 2.4)]
    P, L = line(w[0], w[1]); m.face([P(1.0, 12.0, 1.4), P(L, 12.0, 1.4), P(L, 12.6, .05), P(1.0, 12.6, .05)], M['lbm'])
    for a, b, y0, y1 in ((61., 64.9, -212.4, -206.), (91.9, 97.0, -212., -205.7)):      # shed skylights, dark slope to the west
        zl, zh = z + 1.45, z + 3.35; m.face([(a, y0, zl), (b, y0, zh), (b, y1, zh), (a, y1, zl)], M['tubec'], [(0, 0), (0, b - a), (y1 - y0, b - a), (y1 - y0, 0)]); m.face([(a, y1, z), (a, y0, z), (a, y0, zl), (a, y1, zl)], M['ptile'], [(0, 0), (6, 0), (6, 1.4), (0, 1.4)]); m.face([(b, y0, z), (b, y1, z), (b, y1, zh), (b, y0, zh)], M['ptile'], [(0, 0), (6, 0), (6, 3.3), (0, 3.3)]); m.face([(a, y0, z), (b, y0, z), (b, y0, zh), (a, y0, zl)], M['ptile'], [(0, 0), (b - a, 0), (b - a, 3.3), (0, 1.4)]); m.face([(b, y1, z), (a, y1, z), (a, y1, zl), (b, y1, zh)], M['ptile'], [(0, 0), (b - a, 0), (b - a, 1.4), (0, 3.3)])
    m.box(69.9, 80.2, -214.3, -207.3, z, 22.9, M['ptile'], M['rfd']); m.box(69.8, 80.3, -214.4, -207.2, 22.8, 23., M['cop'], M['rfd'])
    for x, y in ((58.4, -214), (59.8, -212.6), (76.5, -210.5), (84, -213.6), (88.4, -214.4)): zz = 23. if 69 < x < 81 else z; m.box(x - .35, x + .35, y - .35, y + .35, zz, zz + .3, M['cop']); m.cyl(x, y, .42, .02, zz + .3, zz + .65, M['cop'], 8)
    m.build(coll)

def link1(c, E):
    """three-storey link south of dormitory 1: paired windows only on the top floor, blue fascia, collector racks along the roof (p07_01)"""
    M, coll = mats(c), c.coll; H = 13.4
    def east(mb, P, L, z0, z1):
        n = int((L - 2) / 5.2); of = (L - (n - 1) * 5.2) / 2; ops = [dict(t=of + 5.2 * i + s * 1.12, z=10.6, w=1.85, h=1.6, glass=M['gw'], frame=M['fr'], mull=(3, 1), deep=.15, sill=M['cop']) for i in range(n) for s in (-1, 1)]; facade(mb, P, 0, L, z0, z1, M['ptile'], ops, M['ptile'], dirt=c.E.stM); [c.acunit(mb, P, of + 5.2 * i + s, 9.0) for i in range(n) for s in (.1, 1.2)]; pbox(mb, P, .4, L - .4, 6.1, 6.9, 0, .30, M['awb'])
    w = c.punch('ptile', 3.6, 3, 3.6, 1.8, 1.7, z=.8, frame='fr'); c.bld('Dorm1_Link', rc(97.5, 107, -254.8, -223.5), H, [c.blank('ptile'), east, c.blank('ptile'), w], lean=False, stuff=0, par=.5, top='rfd', reg=False); c.bld('Dorm1_LinkN', rc(98.6, 105.2, -223.5, -218.3), 13.0, c.punch('ptile', 3.6, 3, 3.6, 1.2, 1.3, z=.8, frame='fd'), lean=False, stuff=0, par=.4, top='rfd', reg=False)
    m = MB('Dorm1_LinkSolar')
    for k in range(8):
        y0 = -253.6 + 3.72 * k; y1 = y0 + 3.55; a, b = (104.4, 14.0), (101.6, 16.5); m.face([(a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1])], M['tubec'], [(y0, 0), (y1, 0), (y1, 3.7), (y0, 3.7)]); m.face([(a[0], y1, a[1] - .06), (a[0], y0, a[1] - .06), (b[0], y0, b[1] - .06), (b[0], y1, b[1] - .06)], M['fd'])
        for y in (y0, y1): m.tube((a[0], y, a[1]), (b[0], y, b[1]), .05, M['fr'], 5); m.tube((b[0], y, 12.9), (b[0], y, b[1]), .045, M['fr'], 5); m.tube((a[0], y, 12.9), (a[0], y, a[1]), .045, M['fr'], 5)
        for p in (a, b): m.tube((p[0], y0, p[1]), (p[0], y1, p[1]), .06, M['fr'], 6)
    m.build(coll)

def podiums(c, E):
    """low blocks around the courtyard: south podium of A, north podium and louvred west block of B, 4-storey block C with visible diagonal atrium staircases"""
    M, coll, B = mats(c), c.coll, c.bld; lv = c.louvre(2, 1.4); lo, up = (.9, 4.3), (5.3, 8.7); fw = finwall(c, [lo, up], .60, .14, .08, mat='fin', wall='twh', margin=.7, light=.0, glass='gd')
    west = c.parts((11.6, fw), (1.3, c.blank('twh'), .35), (2.2, finwall(c, [(.2, 9.2)], .7, .1, -.2, mat='fin', wall='twh', margin=.2, light=.0, glass='gd')), (1.3, c.blank('twh'), .35), (None, fw))
    B('PodiumA', POD_A, 10.2, [finwall(c, [(5.9, 8.6)], .60, .13, .05, mat='fin', wall='twh', margin=.8, light=.0), c.blank('twh'), c.blank('twh'), c.blank('twh'), fw, west], lean=False, top='cop', stuff=0, reg=False)
    # ground floor of A's podium in front of the wall: thick grey blades between plinth and white parapet band
    m = MB('PodiumA_Front'); P, L = line((157., -208.3), (191., -208.3)); f = finwall(c, [(.45, 3.9)], .92, .34, .02, -.6, mat='fin', wall='slab', margin=.6, light=0., glass='gd'); f(m, P, L, 0, 5.3); pbox(m, P, -.1, L + .1, 3.95, 5.35, 0, .28, M['slab']); m.face([(157, -208.3, 5.0), (191, -208.3, 5.0), (191, -205.7, 5.0), (157, -205.7, 5.0)], M['rg']); Q, l2 = line((157., -205.7), (157., -208.3)); facade(m, Q, 0, l2, 0, 5.3, M['slab'], [], M['slab'])
    pbox(m, P, 7.2, 11.4, .1, 3.7, .02, .10, M['gd']); [pbox(m, P, 7.2 + 1.05 * i - .04, 7.2 + 1.05 * i + .04, .1, 3.7, .08, .16, M['fr']) for i in range(5)]; c.steps(m, P, 6.6, 12., 2, landing=.9); m.build(coll)
    # block C (Photos 3-5): 4 storeys (17.6 m), flush vertical grey fins directly above 1F stone fascia, transparent atrium glass & exposed diagonal concrete staircases!
    H_C = 17.6; B('PodiumC_East', rc(196.2, 230, -243.5, -205.8), H_C, [lv, lv, lv, c.blank('slab')], lean=False, stuff=6, top='cop', reg=False)
    m = MB('PodiumC_Loggia'); y0, y1 = -243.5, -205.8; xf = 190.5; P, L = line((xf, y1), (xf, y0))      # t: north (-205.8) -> south (-243.5), d outward = west (-x)
    # raised pale granite sidewalk apron & 1F soffit + recessed 1F dark-framed glass storefront with horizontal frosted safety band
    m.box(xf - 2.0, 192.5, y0, y1, -.02, .14, E.granite, E.paveg)
    pbox(m, P, 0, L, 4.40, 5.45, -5.7, .02, M['slab'])      # thick 1F/2F granite fascia beam
    for t_ in np.arange(1.2, L, 1.2): pbox(m, P, t_ - .008, t_ + .008, 4.40, 5.45, .02, .026, M['fd'], skip='TB')
    pbox(m, P, 0, L, 4.34, 4.40, -1.92, .0, M['fd'], skip='T')      # dark overhang soffit
    for t_ in (0.8, 6.2, 13.0, 20.4, 27.8, 35.2): pbox(m, P, t_ - .44, t_ + .44, .14, 4.40, -.88, .0, M['slab'])      # square grey granite columns
    # 1F glass storefront at d = -1.90 (x = 192.4), transparent tinted glass + frosted horizontal stripe
    m.face([P(.2, .14, -1.90), P(L - .2, .14, -1.90), P(L - .2, 4.40, -1.90), P(.2, 4.40, -1.90)], M['gclr'])
    pbox(m, P, .2, L - .2, 1.15, 1.33, -1.89, -1.86, M['gfr'], skip='TBLR')      # frosted safety band across 1F panes (Photo 3)
    for t_ in np.arange(.2, L, 1.32): pbox(m, P, t_ - .035, t_ + .035, .14, 4.40, -1.95, -1.84, M['fd'])
    for z_ in (.14, 1.22, 2.55, 3.65, 4.34): pbox(m, P, .2, L - .2, z_, z_ + .06, -1.95, -1.84, M['fd'])
    # upper 3 storeys (2F: 5.45..9.45, 3F: 9.95..13.55, 4F: 14.00..17.10) + flush pale slab bands + uniform vertical grey fins + transparent glazing
    for za, zb in ((9.45, 9.95), (13.55, 14.00), (17.10, H_C)): pbox(m, P, 0, L, za, zb, -5.7, .03, M['slab'])
    pbox(m, P, .2, L - .2, 17.15, 17.20, -5.5, -.25, M['rg'], skip='B')
    for t_ in (0.0, L): s_ = -1 if t_ < 1 else 1; pbox(m, P, t_ - (.0 if s_ < 0 else .45), t_ + (.45 if s_ < 0 else .0), 4.40, H_C, -5.7, .02, M['slab'])      # north/south end cheeks
    for za, zb in ((5.45, 9.45), (9.95, 13.55), (14.00, 17.10)):
        m.face([P(.4, za, -.75), P(L - .4, za, -.75), P(L - .4, zb, -.75), P(.4, zb, -.75)], M['gclr'])      # transparent atrium glass
        for t_ in np.arange(.4, L - .3, 1.86): pbox(m, P, t_ - .035, t_ + .035, za, zb, -.79, -.70, M['fd'])
        for z_ in (za + .02, za + (zb - za) * .68, zb - .05): pbox(m, P, .4, L - .4, z_, z_ + .05, -.79, -.70, M['fd'])
        n_fin = int((L - .8) / .62); of_ = (L - (n_fin - 1) * .62) / 2
        for i in range(n_fin):
            tf = of_ + i * .62; pbox(m, P, tf - .065, tf + .065, za, zb, -.38, .0, M['fin'], skip='TB')      # uniform vertical grey louver fins
    # interior atrium floors, subtle recessed linear lights, dark 2F backdrop for stair contrast, 3F/4F light-framed office windows
    for zf in (0.14, 5.45, 9.95, 14.00): pbox(m, P, .4, L - .4, zf - .28 if zf > 1 else .0, zf, -5.65, -2.9 if zf == 5.45 else -.80, M['conc2'])
    pbox(m, P, .4, L - .4, 5.45, 9.45, -5.65, -5.50, M['atriumD'])      # dark matte 2F interior backdrop so bright concrete stair pops cleanly (Photos 3-5)
    for zc_ in (4.28, 9.36, 13.46, 17.02):
        for t_ in np.arange(2.5, L - 2.0, 4.8): pbox(m, P, t_ - .65, t_ + .65, zc_, zc_ + .04, -3.6, -3.38, M['atriumL'], skip='T')
    for t_ in (8.2, 15.6, 23.0, 30.4): pbox(m, P, t_ - .32, t_ + .32, .14, 17.10, -5.2, -4.5, M['slab'])
    for za, zb in ((10.1, 13.4), (14.1, 17.0)):      # light-framed interior office windows on 3F & 4F (Photos 4 & 5)
        for t_ in np.arange(2.2, L - 2.0, 3.6):
            pbox(m, P, t_ - 1.05, t_ + 1.05, za + .55, zb - .25, -4.65, -4.55, M['gw'])
            for x_ in (t_ - 1.05, t_, t_ + 1.05): pbox(m, P, x_ - .04, x_ + .04, za + .55, zb - .25, -4.55, -4.48, M['fr'])
            for z_ in (za + .55, za + 1.95, zb - .25): pbox(m, P, t_ - 1.05, t_ + 1.05, z_ - .04, z_ + .04, -4.55, -4.48, M['fr'])
    # iconic exposed diagonal concrete indoor staircases directly behind the 1F & 2F glass/fins (Photos 3, 4, 5)
    def diag_flight(t0, z0, t1, z1, d_near, d_far, steps_n=14, rail_near=True):
        dt = (t1 - t0) / steps_n; dz = (z1 - z0) / steps_n; waist = .32
        for k in range(steps_n):
            ta, tb = t0 + dt * k, t0 + dt * (k + 1); za_, zb_ = z0 + dz * k, z0 + dz * (k + 1)
            pbox(m, P, ta, tb + .02, za_ - waist, zb_, d_far, d_near, M['stairC'])      # bright light-grey sawtooth concrete step + waist block
            pbox(m, P, ta, tb + .02, zb_, zb_ + .028, d_far, d_near + .01, M['fd'], skip='B')      # dark tread nosing
            if rail_near and k % 2 == 0:
                tm = (ta + tb) / 2; m.tube(P(tm, zb_, d_near - .03), P(tm, zb_ + 1.06, d_near - .03), .018, M['fd'], 6)
        if rail_near:
            for rh in (1.06, .80, .54, .28): m.tube(P(t0, z0 + rh, d_near - .03), P(t1, z1 + rh, d_near - .03), .026 if rh > .9 else .013, M['fd'], 6)
    diag_flight(10.5, .14, 18.5, 4.65, -2.15, -3.85, 18, True)      # 1F->2F diagonal stair visible behind 1F glass (Photo 4)
    # 2F->3F exposed diagonal staircase right behind 2F glass (d=-0.82) spanning t=9.0..23.8 aligned behind centered statue (Photos 3-5)
    diag_flight(9.0, 5.45, 15.2, 7.75, -.82, -2.55, 14, True)
    pbox(m, P, 15.2, 17.6, 7.42, 7.75, -2.75, -.82, M['stairC'])      # bright concrete 2F mid-landing
    for rh in (1.06, .80, .54, .28): m.tube(P(15.2, 7.75 + rh, -.85), P(17.6, 7.75 + rh, -.85), .026 if rh > .9 else .013, M['fd'], 6)
    for tm in (15.2, 16.4, 17.6): m.tube(P(tm, 7.75, -.85), P(tm, 8.81, -.85), .018, M['fd'], 6)
    diag_flight(17.6, 7.75, 23.8, 9.95, -.82, -2.55, 14, True)      # 2F->3F upper diagonal flight
    diag_flight(25.5, 9.95, 31.5, 12.20, -.85, -2.55, 14, True)      # 3F continuation flight visible on south half
    zs = lambda z: 5.45 + (z - 5.45) * (15.25 - 5.45) / (17.10 - 5.45) if 5.45 < z <= 17.101 else z      # three equal fin rows below the 2.4 m stone parapet (BV1eu4y1B77N 00:20)
    m.v = [(x, y, zs(z)) for x, y, z in m.v]
    m.build(coll)
    B('PodiumC_South', rc(179, 230, -267.5, -243.5), 12.6, lv, lean=False, stuff=8, reg=False); B('PodiumC_Link', rc(224.5, 231, -210.5, -186), 11.2, c.louvre(2, 1.1), stuff=0, reg=False)
    # north podium of tower B, entrance canopy, flat block and north-west end of C: campus_tb.py. The three calls below only keep the shared random streams in step with the first version.
    import campus_tb, campus_b, kit2; dm = MB('_'); q_ = rc(177.3, 198, -243.4, -233.6)
    finwall(c, [(.6, 4.4), (5.4, 8.6)], .56, .13, .08, mat='fin', wall='twh', margin=.6, light=.0, glass='gd')(dm, *line(q_[2], q_[3]), 0, 7.2); c.roofstuff(dm, inset(q_, 1.6), 7.1, 2); finwall(c, [(7.3, 9.0)], .56, .13, .05, back=-.25, mat='fin', wall='twh', margin=.6, light=.0, glass='gd')(dm, *line(q_[2], q_[3]), 7.2, 9.8); finwall(c, [(.5, 4.6), (6.3, 8.3)], .62, .14, .06, mat='fin', wall='twh', margin=.6, light=.0, glass='gd')(dm, *line((177., -235.6), (133.6, -235.6)), 0, 9.2)
    keep = [r.bit_generator.state for r in (RT, campus_b.RB, kit2.RG)]; campus_tb.build(c, E, finwall, M)
    for r, k in zip((RT, campus_b.RB, kit2.RG), keep): r.bit_generator.state = k
    # north-west block of B: pale frame, vertical grey blades above a stone plinth, sunken roof court (Photo 6 background)
    H, zf = 7.5, 5.9; m = MB('MainTowerB_West'); q = NW_B; bl = finwall(c, [(.95, zf)], .60, .14, -.06, -.55, mat='fin', wall='slab', margin=.55, light=.0, glass='gd'); hole = lambda mb, P, L, z0, z1: facade(mb, P, 0, L, z0, z1, M['slab'], [dict(t=L / 2, z=2.6, w=L - .1, h=5.0, glass=M['gd'], frame=M['fd'], mull=(1, 2), zs=[0, .55, 1], deep=1.7)], M['slab'])
    st = [c.blank('slab'), c.parts((None, bl), (.6, c.blank('slab')), (3.0, hole), (1.9, c.blank('slab')), (2.1, hole), (1.0, c.blank('slab'))), c.parts((1.1, c.blank('slab')), (None, bl)), c.parts((9.2, bl), (None, bl))]
    for i in range(4): P, L = line(q[i], q[(i + 1) % 4]); st[i](m, P, L, 0, H); i and pbox(m, P, 0, L, -.2, .85, 0, .14, M['slab'], skip='B')
    x0, x1, y0, y1, ym = 117.4, 134.7, -238.9, -215., -224.2; w = .62; m.face([(*p, H) for p in rc(x0, x1, y0, ym)], M['rd']); [m.box(*r, H - .02, H + .06, M['cop']) for r in ((x0, x0 + w, ym, y1), (x1 - w, x1, ym, y1), (x0, x1, y1 - w, y1), (x0, x1, ym - w, ym))]
    i4 = rc(x0 + w, x1 - w, ym, y1 - w)
    for i in range(4): a, b = i4[i], i4[(i + 1) % 4]; m.face([(*b, 4.2), (*a, 4.2), (*a, H), (*b, H)], M['slab'], [(0, 4.2), (6, 4.2), (6, H), (0, H)])
    m.face([(*p, 4.2) for p in i4], M['rg']); m.box(x0 + w, x1 - w, -219.9, -219.5, H - .5, H, M['slab'], M['cop'], bottom=True); [m.box(x, x + 1.4, -222.6, -221.4, 4.2, 5.5, M['ac']) for x in (128, 130.2)]; m.box(119.5, 124.5, -218.6, -216.6, 4.2, 4.7, M['conc2'], E.soil); m.build(coll)

def statue(c, E):
    """Iron Man Wang Jinxi bronze sculpture (2.7 m) on 21-slat terracotta pyramid pedestal, black granite plinth & green turf pad (Photos 3-5)"""
    M, coll = mats(c), c.coll; X0, Y0 = STATUE; import bmesh; s = 1.48; hp = 1.90
    bm = bmesh.new(); from mathutils import Matrix, Euler
    def ell(p, r, rot=None): bmesh.ops.create_icosphere(bm, subdivisions=3 if max(r) > .045 else 2, radius=1, matrix=Matrix.Translation(p) @ (Euler(rot).to_matrix().to_4x4() if rot else Matrix()) @ Matrix.Diagonal((*r, 1)))
    def loft(rings):      # closed skin over rings of equal length
        R = [[bm.verts.new(p) for p in r] for r in rings]; n = len(R[0]); [bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])) for a, b in zip(R, R[1:]) for k in range(n)]; bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    lerp = lambda z, tab: tuple(np.interp(z, [q[0] for q in tab], [q[k] for q in tab]) for k in range(1, len(tab[0])))
    def tube(pts, n=30, fold=.012, k=5, ph=0.):      # limb: (centre, radius) stations, wrinkles across the axis
        C = np.array([p for p, _ in pts], float); rr = [r for _, r in pts]; s_ = np.linspace(0, len(pts) - 1, 34); P = np.stack([np.interp(s_, range(len(pts)), C[:, a]) for a in range(3)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; r_ = np.interp(s_, range(len(pts)), rr); out = []
        for p, d, r, u in zip(P, T, r_, s_):
            a = np.cross(d, (0, 1, .01)); a /= np.linalg.norm(a); b = np.cross(d, a); out.append([tuple(p + (a * math.cos(q) + b * math.sin(q)) * (r + fold * (math.sin(6.3 * u + 2.1 * math.sin(q + ph) + ph) * math.sin(2.7 * u + 1.3 * q + 2 * ph) + .5 * math.sin(3 * q + 2.2 * u + ph)))) for q in np.linspace(0, 2 * math.pi, n, endpoint=False)])
        loft(out)
    # padded trousers and boots
    for sx in (-1, 1): tube([((sx * .112, .015, .90), .130), ((sx * .122, .010, .66), .118), ((sx * .130, .005, .47), .108), ((sx * .138, .020, .26), .104), ((sx * .142, .030, .11), .098)], fold=.010, ph=sx); ell((sx * .150, -.050, .060), (.070, .158, .064)); ell((sx * .148, .035, .085), (.074, .090, .082)); m0 = Matrix.Translation((sx * .150, -.030, .016)) @ Matrix.Diagonal((.155, .33, .034, 1)); bmesh.ops.create_cube(bm, size=1, matrix=m0)
    # quilted work jacket: smooth sculptural folds, buttoned placket, turned collar (no boxy protruding patch pockets)
    tab = [(.775, .232, .158, .010), (.80, .238, .163, .010), (.92, .226, .160, .008), (1.05, .218, .158, .004), (1.20, .228, .162, .0), (1.33, .236, .158, .0), (1.42, .222, .138, .004), (1.475, .165, .108, .006), (1.51, .092, .084, .0), (1.555, .072, .074, -.004)]; rings = []
    for z in np.linspace(.775, 1.555, 76):
        rx, ry, cy = lerp(z, tab); w = max(0., min(1., (1.44 - z) / .2)); rings.append([((rx + w * (.007 * math.sin(9 * a + 7 * z) + .006 * math.sin(5 * a - 16 * z))) * math.sin(a), cy - (ry + w * (.007 * math.sin(9 * a + 7 * z) + .005 * math.sin(4 * a + 21 * z))) * math.cos(a), z) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)])
    loft(rings); front = lambda x, z: lerp(z, tab)[2] - lerp(z, tab)[1] * math.sqrt(max(0., 1 - (x / lerp(z, tab)[0]) ** 2))
    for z in np.arange(.80, 1.47, .012): ell((.012, front(.012, z) - .001, z), (.020, .009, .012))
    [ell((.004, front(0, z) - .011, z), (.011, .007, .011)) for z in (.88, 1.01, 1.14, 1.27, 1.39)]
    for sx in (-1, 1): [ell((sx * (.030 + .075 * u), front(.05, 1.47) + .004 + .018 * u, 1.500 - .040 * u - .012 * u * u), (.022, .014, .026)) for u in np.linspace(0, 1, 9)]
    # head & softer worker's liberation cap (解放帽) with slender curved brim
    nv = len(bm.verts)
    ell((0, -.004, 1.585), (.062, .066, .070)); ell((0, -.012, 1.690), (.083, .098, .102)); ell((0, -.046, 1.640), (.066, .060, .056)); ell((0, -.078, 1.607), (.036, .030, .024)); ell((0, -.084, 1.697), (.064, .022, .014))
    for p, r, q in (((0, -.112, 1.672), (.0125, .018, .026), (.25, 0, 0)), ((0, -.120, 1.655), (.017, .014, .011), None), ((0, -.100, 1.628), (.026, .012, .0065), None), ((0, -.099, 1.617), (.022, .012, .007), None)): ell(p, r, q)
    for sx in (-1, 1): ell((sx * .036, -.086, 1.654), (.026, .021, .024)); ell((sx * .032, -.098, 1.686), (.019, .009, .009)); ell((sx * .033, -.102, 1.703), (.022, .009, .006), (0, sx * .12, 0)); ell((sx * .085, .0, 1.668), (.013, .024, .034)); ell((sx * .021, -.098, 1.640), (.008, .008, .014), (0, sx * .5, 0))
    hat = [(1.712, .092, .106), (1.730, .096, .110), (1.752, .095, .109), (1.772, .086, .100), (1.788, .072, .085), (1.800, .046, .056), (1.806, .020, .026)]
    loft([[(rx * math.sin(a), -.006 - ry * math.cos(a), z + (.005 * math.cos(a) if z < 1.76 else 0)) for a in np.linspace(0, 6.283, 40, endpoint=False)] for z, rx, ry in hat])
    ell((0, -.116, 1.714), (.068, .042, .007), (.16, 0, 0))
    for v in list(bm.verts)[nv:]: v.co = (v.co.x * 1.15, v.co.y * 1.13, 1.565 + (v.co.z - 1.60) * 1.13)
    # right arm gripping chunky industrial pipe wrench (管钳) horizontally across right thigh/hem (Photos 4-5)
    tube([((-.215, .0, 1.425), .088), ((-.268, .010, 1.27), .082), ((-.300, .015, 1.12), .076), ((-.292, -.030, .97), .070), ((-.262, -.075, .865), .062)], fold=.013, ph=.6)
    ell((-.250, -.100, .805), (.042, .048, .052), (.3, 0, 0)); [ell((-.262 + .020 * k, -.144, .788 + .006 * k), (.012, .022, .026)) for k in range(4)]; ell((-.220, -.126, .822), (.015, .030, .016))
    # pipe wrench: heavy flat tapered handle + thick jaw housing + hooked C-jaw head + adjustment nut
    w_ang = .30; W_M = lambda p, sc, rx=0., ry=0., rz=0.: bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(p) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Diagonal((*sc, 1)))
    for u in np.linspace(0, 1, 26):
        p_ = np.array((-.475, -.162, .722)) * (1 - u) + np.array((-.065, -.174, .855)) * u
        W_M(tuple(p_), (.028, .022, .032 + .014 * u), 0., -w_ang, 0.)      # heavy flat handle
    W_M((-.040, -.178, .868), (.092, .032, .062), 0., -w_ang, 0.)      # wrench head housing
    W_M((-.005, -.180, .912), (.056, .030, .044), 0., -w_ang - .2, 0.)      # upper hook shank
    W_M((.045, -.180, .902), (.068, .030, .032), 0., -w_ang + .45, 0.)      # hooked C-jaw top nose
    W_M((.032, -.178, .848), (.052, .028, .026), 0., -w_ang, 0.)      # lower heel jaw
    ell((-.055, -.178, .852), (.022, .024, .024))      # knurled adjusting nut
    # left arm bent with hand on waist/hip
    tube([((.215, .0, 1.425), .088), ((.285, .020, 1.27), .082), ((.335, .020, 1.12), .076), ((.290, -.080, 1.075), .068), ((.215, -.160, 1.075), .058)], fold=.012, ph=2.)
    ell((.165, -.188, 1.075), (.044, .028, .036), (0, 0, .35)); [ell((.128 - .004 * k, -.203 + .003 * k, 1.094 - .017 * k), (.032, .013, .0105), (0, .25, .30)) for k in range(4)]; ell((.160, -.200, 1.110), (.030, .013, .012), (0, -.5, .2))
    # sheepskin coat draped over shoulders, flaring down to mid-thigh with rugged fleece edges
    ct = [(.42, .425, .295, .072), (.60, .418, .282, .068), (.85, .410, .266, .060), (1.08, .412, .254, .052), (1.25, .392, .228, .046), (1.38, .340, .192, .040), (1.455, .254, .152, .036), (1.500, .168, .120, .030), (1.535, .120, .098, .022)]; edge = [(.42, -114., 70.), (.85, -108., 60.), (1.08, -104., 54.), (1.25, -100., 44.), (1.38, -92., 38.), (1.455, -82., 40.), (1.535, -70., 52.)]; rings = []
    for z in np.linspace(.42, 1.535, 84):
        rx, ry, cy = lerp(z, ct); a0, a1 = (math.radians(v) for v in lerp(z, edge)); w = min(1., max(0., (1.42 - z) / .55)); A = np.linspace(a0, -2 * math.pi + a1, 92); f = lambda a: 1 + w * (.044 * math.sin(11 * a + 1.5 * z) + .024 * math.sin(17 * a - 3 * z)); pt = lambda a, th: ((rx - th) * f(a) * math.sin(a), cy - (ry - th) * f(a) * math.cos(a), z + .018 * math.sin(5 * a) * (z < .5)); rings.append([pt(a, 0) for a in A] + [pt(a, .042) for a in A[::-1]])
    loft(rings); g_ = np.random.default_rng(5)
    for z in np.arange(.44, 1.53, .020):      # fleece along the open edges, wide lapel on his left
        rx, ry, cy = lerp(z, ct); a0, a1 = (math.radians(v) for v in lerp(z, edge))
        for a_, n in ((a1, 5), (a0, 2)):
            for k in range(n): a = a_ + (.060 if n > 2 else -.05) * k; r = g_.uniform(.014, .024); ell(((rx + .004) * math.sin(a) + g_.normal(0, .004), cy - (ry + .004) * math.cos(a) - .004 + g_.normal(0, .004), z + g_.normal(0, .005)), (r, r, r * 1.15))
    for a in np.linspace(-1.35, -2 * math.pi + .95, 64): r = g_.uniform(.016, .026); ell((.150 * math.sin(a), .030 - .125 * math.cos(a), 1.520 + .012 * math.cos(a)), (r, r, r * 1.2))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('StatueRaw'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('StatueWangJinxi', me); coll.objects.link(o); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .0062; k = o.modifiers.new('s', 'SMOOTH'); k.factor = .5; k.iterations = 2
    tx = bpy.data.textures.new('StatueClay', 'CLOUDS'); tx.noise_scale = .045; d = o.modifiers.new('d', 'DISPLACE'); d.texture = tx; d.strength = .006; d.mid_level = .5
    dg = bpy.context.evaluated_depsgraph_get(); mf = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = mf; mf.name = 'StatueWangJinxi'; bpy.data.meshes.remove(me); mf.materials.clear(); mf.materials.append(M['bronzeW']); mf.polygons.foreach_set('use_smooth', [True] * len(mf.polygons)); o.scale = (s, s, s); o.location = (X0, Y0, hp - .01); o.rotation_euler = (0, 0, -math.pi / 2)
    # pedestal: green artificial turf pad + black polished granite plinth + 21 uniform terracotta slats + bronze sub-plinth (Photos 3-5)
    m = MB('StatuePedestal')
    m.box(X0 - 2.80, X0 + 2.40, Y0 - 2.70, Y0 + 2.70, -.016, .016, M['turfS'], M['turfS'])      # rectangular green artificial turf mat
    m.box(X0 - 1.55, X0 + 1.55, Y0 - 1.65, Y0 + 1.65, .010, .160, M['granB'], M['granB'])      # black polished granite plinth base
    n_slat = 21; z_bot = .160; pitch = .075; z_top = z_bot + n_slat * pitch      # 0.160 .. 1.735 m
    ax0, ax1, ay0, ay1 = 1.32, .76, 1.42, .82
    for i in range(n_slat):
        u = i / (n_slat - 1); ax = ax0 + (ax1 - ax0) * u; ay = ay0 + (ay1 - ay0) * u; zs = z_bot + i * pitch
        m.box(X0 - ax, X0 + ax, Y0 - ay, Y0 + ay, zs, zs + .056, M['stoneR'], M['stoneR'])      # uniform terracotta slat
        if i < n_slat - 1: m.box(X0 - ax + .055, X0 + ax - .055, Y0 - ay + .055, Y0 + ay - .055, zs + .056, zs + pitch, M['stoneRD'])      # shadow gap
    m.box(X0 - .62, X0 + .62, Y0 - .66, Y0 + .66, z_top, hp, M['bronzeD'], M['bronzeD'])      # dark bronze sub-plinth under boots
    # slope of west face: ax(z) = ax0 - k_sl * (z - z_bot)
    k_sl = (ax0 - ax1) / (z_top - z_bot); ang_sl = math.atan(k_sl)
    x_face = lambda z: X0 - (ax0 - k_sl * (z - z_bot))
    # delicate lower-right calligraphic silver signature accent (subtle abstract relief per AGENTS.md §7) & small QR plaque (Photo 4)
    z_sig = .89; xs_ = x_face(z_sig) - .011
    for dy, w_, dz_ in ((-.19, .042, .003), (-.26, .036, -.004), (-.33, .045, .002), (-.41, .034, -.003), (-.48, .040, .002), (-.54, .028, -.002)):
        m.tube((xs_, Y0 + dy - w_ / 2, z_sig + dz_), (xs_, Y0 + dy + w_ / 2, z_sig - dz_), .0055, M['silv'], 5)
    z_qr = .56; xq_ = x_face(z_qr) - .014; m.box(xq_ - .006, xq_ + .006, Y0 - .68, Y0 - .58, z_qr - .05, z_qr + .05, M['fr'])
    m.build(coll)
    # single horizontal line '铁人王进喜' in brushed silver calligraphy (Photo 3)
    f = bpy.data.fonts.load(r'C:\Windows\Fonts\STXINGKA.TTF', check_existing=True) if __import__('os').path.exists(r'C:\Windows\Fonts\STXINGKA.TTF') else None
    t = E.text('铁人王进喜', .265, M['silv'], coll, .010); t.data.bevel_depth = .0025; t.data.space_character = 1.04
    if f: t.data.font = f
    z_txt = 1.12; t.location = (x_face(z_txt) - .022, Y0, z_txt); t.rotation_euler = (math.pi / 2 - ang_sl, 0, -math.pi / 2)

# ================================================================ ground, planting, furniture
def ground(E, cS, M):
    asp = E.asphalt; ker = bpy.data.materials['Kerb']; pw = bpy.data.materials['PavingPale']; yel, wh = M['yelw'], E.paint; blk = mat_plain('BumpBlack', (.03, .03, .03), .8); lawnm = bpy.data.materials['LawnGreen']; m = MB('TowerCourt')
    ccw = lambda P: P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1]; flat = lambda P, z, mat: m.face([(*p, z) for p in ccw(list(map(tuple, P)))], mat, [tuple(p) for p in ccw(list(map(tuple, P)))])
    def raised(P, z, mat, k=.15, zk=.08, skip=()):
        """raised patch with a kerb around it; skip = edges that touch a wall"""
        P = ccw([tuple(map(float, p)) for p in P]); q = inset(P, k); flat(q, z, mat); n = len(P)
        for i in range(n):
            j = (i + 1) % n; mt = ker; u = math.dist(P[i], P[j]); m.face([(*P[i], zk), (*P[j], zk), (*q[j], zk), (*q[i], zk)], mt, [(0, 0), (u, 0), (u, k), (0, k)]); m.face([(*P[i], -.08), (*P[j], -.08), (*P[j], zk), (*P[i], zk)], mt, [(0, 0), (u, 0), (u, .16), (0, .16)])
            if zk > z: m.face([(*q[j], z), (*q[i], z), (*q[i], zk), (*q[j], zk)], mt)
    # carriageway: canteen lane, junction, courtyard; dark paving in front of the student centre
    flat([(57.2, -205.4), (105.5, -205.4), (105.5, -219.7), (117.4, -219.7), (117.4, -215), (134.8, -215), (134.8, -236), (198, -236), (198, -205.7), (157, -205.7), (157, -180.7), (163.2, -180.7), (163.2, -166), (166.5, -158.3), (163.9, -154.7), (169.4, -149.1), (156.8, -149.1), (146.3, -153.4), (129.2, -170.8), (112, -160), (106, -152.9), (104, -148.9), (97.8, -148.9), (97.8, -155.1), (98.4, -158.8), (120.3, -183.7), (116.8, -186.8), (112, -186), (106.2, -189.9), (57.2, -189.4)], -.022, asp)
    flat([(41.1, -221.5), (49.1, -221.5), (49.1, -205.4), (57.2, -205.4), (57.2, -189.4), (41.2, -189.4), (41.2, -170.5), (41.1, -170.5)], -.018, M['pvd'])
    flat([(158.6, -236), (190.3, -236), (190.3, -210.8), (158.6, -210.8)], -.019, M['court']); m.box(158.35, 158.6, -229, -210.9, -.05, -.014, M['conc2'])
    K = [np.array(p, float) for p in KERB]; I = []
    for i, p in enumerate(K): a, b = K[max(0, i - 1)], K[min(len(K) - 1, i + 1)]; d = (b - a) / np.linalg.norm(b - a); I.append(p + np.array([-d[1], d[0]]) * 2.7)
    # sidewalk of pink brick following the kerb
    for i in range(len(K) - 1):
        a, b, c_, d = K[i], K[i + 1], I[i + 1], I[i]; n = lambda p, q, k: p + (q - p) / np.linalg.norm(q - p) * k; a1, b1 = n(a, d, .16), n(b, c_, .16); L = np.linalg.norm(b - a)
        m.face([(*a1, .07), (*b1, .07), (*c_, .07), (*d, .07)], M['brk'], [tuple(a1), tuple(b1), tuple(c_), tuple(d)]); m.face([(*a, .085), (*b, .085), (*b1, .085), (*a1, .085)], ker, [(0, 0), (L, 0), (L, .16), (0, .16)]); m.face([(*a, -.08), (*b, -.08), (*b, .085), (*a, .085)], ker, [(0, 0), (L, 0), (L, .16), (0, .16)])
        if i < 13: e1, e2 = n(d, a, -.10), n(c_, b, -.10); m.face([(*d, .085), (*c_, .085), (*e2, .085), (*e1, .085)], ker); m.face([(*d, .06), (*c_, .06), (*c_, .085), (*d, .085)], ker)
    # the walk ends at the plaza of tower A: paving up to the lawn, short ramp down from the brick
    flat([(163.95, -154.85), (164.0, -158.3), (172., -158.3), (172., -154.85)], -.019, pw); o_ = (K[0] - K[1]) / np.linalg.norm(K[0] - K[1]) * .45; k0, i0, k1, i1 = K[0], I[0], K[0] + o_, I[0] + o_; m.face([(*k0, .085), (*i0, .085), (*i1, -.018), (*k1, -.018)], M['brk'], [tuple(k0), tuple(i0), tuple(i1), tuple(k1)]); m.face([(*k0, .085), (*k1, -.018), (*k0, -.08)], ker); m.face([(*i0, .085), (*i0, -.08), (*i1, -.018)], ker)
    lawnA = [tuple(I[i]) for i in range(1, 13)] + [(156.9, -208.2), (156.9, -180.7), (163.1, -180.7), (163.1, -165.9), (176.5, -165.9), (176.5, -158.3)]; flat(lawnA, .045, lawnm); p = lawnA[0]; m.box(p[0] - .4, 176.6, -158.4, -158.2, -.05, .10, pw)
    isl = [(116.4, -214.9), (116.0, -207.2), (117.2, -204.2), (119.2, -202.0), (122.2, -201.0), (125.6, -202.0), (128.2, -204.8), (130.2, -209.), (131.2, -214.9)]; raised(isl, .05, lawnm)
    pt1 = [(138.9, -161.4), (142.0, -165.1), (144.5, -164.9), (146.4, -163.4), (151.9, -157.7), (153.8, -154.9), (153.2, -151.4), (146.4, -153.6)]; raised(pt1, .06, M['brk'])
    pt2 = [(129.4, -171.1), (131.8, -168.7), (135.6, -171.4), (136.3, -173.9), (135.2, -175.9), (133.0, -177.0), (130.2, -176.8), (127.8, -174.6), (125.6, -171.6), (126.6, -169.0)]; raised(pt2, .06, M['brk'])
    # laneS removed to clear Canteen 1's SW 1-storey white-roofed annex (Photo 1)
    laneN = [(99.6, -160.4), (100.8, -159.3), (119.9, -181.1), (118.7, -182.2)]; raised(laneN, .05, lawnm)
    # circular red-brick tree planter curb at SW foot of Canteen 1 steps (Photo 1)
    tcx, tcy = 135.0, -174.9; Tc = np.linspace(0, 2 * math.pi, 29)
    for a, b in zip(Tc, Tc[1:]): g = lambda r, t, z: (tcx + r * math.cos(t), tcy + r * math.sin(t), z); m.face([g(1.42, a, .06), g(1.42, b, .06), g(1.42, b, .15), g(1.42, a, .15)], ker); m.face([g(1.42, a, .15), g(1.42, b, .15), g(1.26, b, .15), g(1.26, a, .15)], ker)
    m.face([(tcx + 1.26 * math.cos(t), tcy + 1.26 * math.sin(t), .12) for t in Tc[:-1]], E.soil)
    # covered dark-framed campus notice board (宣传栏) shifted ~3 m NE along Canteen Road (clear of Campus_Canteen1 right edge, own mesh so no leaf GAP)
    nb = MB('NoticeBoard'); Pn, Ln = line((145.6, -160.4), (148.8, -157.2))
    for t_ in (.15, Ln - .15): pbox(nb, Pn, t_ - .06, t_ + .06, .06, 2.30, -.08, .08, M['lampD'])
    pbox(nb, Pn, .12, Ln - .12, .78, 2.18, -.10, .10, M['lampD'])
    pbox(nb, Pn, .22, Ln - .22, .86, 2.10, .10, .112, M['nb_post'], skip='TBLR'); pbox(nb, Pn, .22, Ln - .22, .86, 2.10, -.112, -.10, M['nb_post'], skip='TBLR')
    pbox(nb, Pn, -.20, Ln + .20, 2.26, 2.40, -.36, .38, M['lampD']); nb.build(cS)
    # student street: hedge strip along the fins, walk and planting strip along the dormitory
    raised([(64.2, -194.4), (105.8, -194.4), (105.8, -191.4), (64.2, -191.4)], .05, lawnm); raised([(58.6, -205.25), (105.6, -205.25), (105.6, -201.6), (58.6, -201.6)], .05, M['brk']); flat([(60, -205.2), (97.2, -205.2), (97.2, -203.7), (60, -203.7)], .055, lawnm); m.box(60, 97.2, -203.7, -203.58, .05, .10, ker)
    # courtyard: pale approach beside the louvred block (paving and steps at B's entrance: campus_tb.site)
    flat([(134.9, -229.), (134.9, -212.), (139.2, -212.4), (147., -219.8), (147., -229.)], -.016, pw)
    # road paint: dashed centre line, two white lane arrows (Photo 1), humps
    C1, C2 = np.array([160.4, -153.6]), np.array([134.2, -180.5]); L = np.linalg.norm(C2 - C1); d = (C2 - C1) / L; nn = np.array([-d[1], d[0]])
    def strip(o, a, b, w, z, mat, e=d): f = np.array([-e[1], e[0]]) * w / 2; q = [o + e * a - f, o + e * b - f, o + e * b + f, o + e * a + f]; m.face([(*p, z) for p in ccw([tuple(p) for p in q])], mat)
    for a in np.arange(3.2, L - 1.5, 2.55): strip(C1, a, a + 1.2, .13, -.012, yel)
    for ao in ((159.4, -157.2), (148.2, -168.6)):
        o = np.array(ao); strip(o, 0, 1.7, .16, -.011, wh, -d); t = o - d * 1.7; m.face([(*p, -.011) for p in ccw([tuple(t - nn * .38), tuple(t + nn * .38), tuple(t - d * 1.0)])], wh)
    for e in np.arange(41.8 + 18, 106, 3.0): m.face([(e, -197.52, -.012), (e + 1.4, -197.52, -.012), (e + 1.4, -197.40, -.012), (e, -197.40, -.012)], yel)
    for a, b in (((138.9, -179.9), (133.6, -174.6)), ((161.6, -157.0), (156.4, -151.6))):
        a, b = np.array(a), np.array(b); l = np.linalg.norm(b - a); e = (b - a) / l; f = np.array([-e[1], e[0]]); k = int(l / .5)
        for i in range(k):
            p, q = a + e * l * i / k, a + e * l * (i + 1) / k; mt = yel if i % 2 else blk; r = [(-.18, -.02), (-.09, .035), (.09, .035), (.18, -.02)]
            for (u, z), (v, w) in zip(r, r[1:]): m.face([(*(p + f * u), z), (*(p + f * v), w), (*(q + f * v), w), (*(q + f * u), z)][::-1], mt)
    # manholes set in pale concrete rings
    mh = bpy.data.materials['Manhole']
    for x, y in ((156.9, -159.7), (150.9, -162.2), (141.7, -169.9), (149.0, -161.6), (129.1, -184.5), (127.4, -180.8), (115.6, -196.8), (123.8, -191.), (146.5, -213.5), (160.5, -217.), (181, -219.), (80, -199.2), (96, -196.), (52, -199.8), (44.6, -210.)):
        ring = np.linspace(0, 6.283, 22, endpoint=False); m.face([(x + .47 * math.cos(t), y + .47 * math.sin(t), -.0135) for t in ring], M['ringc']); m.face([(x + .36 * math.cos(t), y + .36 * math.sin(t), -.0115) for t in ring], mh)
    # circular vertical-slat stone tree planter at junction (Photos 1 & 6): r1=1.70, r0=1.32, h=0.68 with overhanging beveled coping cap
    cx, cy = 128.2, -196.8; r1, r0, hd, hh = 1.70, 1.32, .58, .68; T = np.linspace(0, 2 * math.pi, 57)
    for k_, (a, b) in enumerate(zip(T, T[1:])):
        g = lambda r, t, z: (cx + r * math.cos(t), cy + r * math.sin(t), z); u0, u1 = k_ * .19, (k_ + 1) * .19
        m.face([g(r1, a, -.04), g(r1, b, -.04), g(r1, b, hd), g(r1, a, hd)], M['stave'], [(u0, 0), (u1, 0), (u1, hd), (u0, hd)])      # vertical granite staves
        m.face([g(r1 + .05, a, hd), g(r1 + .05, b, hd), g(r1 + .04, b, hh), g(r1 + .04, a, hh)], M['slab'], [(u0, 0), (u1, 0), (u1, .10), (u0, .10)])      # beveled coping rim
        m.face([g(r1 + .04, a, hh), g(r1 + .04, b, hh), g(r0 - .02, b, hh), g(r0 - .02, a, hh)], M['slab'], [(u0, 0), (u1, 0), (u1, .42), (u0, .42)])      # coping top
        m.face([g(r1, a, hd), g(r1 + .05, a, hd), g(r1 + .05, b, hd), g(r1, b, hd)], M['slab'])      # coping overhang soffit
        m.face([g(r0 - .02, b, hd - .04), g(r0 - .02, a, hd - .04), g(r0 - .02, a, hh), g(r0 - .02, b, hh)], M['slab'])
    m.face([(cx + r0 * math.cos(t), cy + r0 * math.sin(t), hd - .04) for t in T[:-1]], E.soil)
    # smooth curved paved stone footpath with slim dark kerb inside triangular lawnA (Photo 1)
    ctrl_lp = [(156.2, -206.4), (150.6, -205.2), (145.4, -202.0), (141.2, -197.2), (138.8, -191.4), (139.2, -186.2)]
    import campus_s as _cs_lp
    LP, _ = _cs_lp.resample(_cs_lp.fillet(ctrl_lp, 5.5, 9), 1.1)
    lawn_path = [tuple(p) for p in LP]; LPN = []
    for i, p in enumerate(LP): a, b = LP[max(0, i - 1)], LP[min(len(LP) - 1, i + 1)]; v = (b - a) / np.linalg.norm(b - a); LPN.append(np.array([-v[1], v[0]]))
    for i in range(len(LP) - 1):
        a, b, na, nb = LP[i], LP[i + 1], LPN[i], LPN[i + 1]; hw_ = .68
        m.face([(*(a - na * hw_), .058), (*(b - nb * hw_), .058), (*(b + nb * hw_), .058), (*(a + na * hw_), .058)], pw, [tuple(a - na * hw_), tuple(b - nb * hw_), tuple(b + nb * hw_), tuple(a + na * hw_)])
        for sg in (-1, 1):
            p0, p1, q0, q1 = a + na * sg * hw_, b + nb * sg * hw_, a + na * sg * (hw_ + .075), b + nb * sg * (hw_ + .075)
            m.face([(*v, .070) for v in (ccw([tuple(p0), tuple(p1), tuple(q1), tuple(q0)]))], M['lampD'])
    # round granite sphere bollards (r=0.235 on low collar base, total h=0.55) around planter, Student Centre GLZ apron & west forecourt (Photos 1 & 6)
    def bollard(x, y, z0=0.):
        m.cyl(x, y, .19, .18, z0 - .02, z0 + .09, M['bolG'], 16); m.cyl(x, y, .14, .14, z0 + .09, z0 + .14, M['bolG'], 14); m.ball(x, y, z0 + .32, .235, M['bolG'], 18)
    for x, y in ((125.0, -198.2), (126.4, -200.4), (130.6, -199.6), (132.4, -197.0), (124.2, -195.0), (131.6, -193.6)): bollard(x, y, -.01)
    for x, y in ((99.2, -191.0), (101.6, -191.0), (104.0, -191.0), (106.4, -191.0), (108.6, -189.7), (110.8, -188.5), (113.2, -187.3), (115.8, -186.9)): bollard(x, y, .08)
    for i in range(9): x, y = 39.9 + 2.15 * i + 2.2, -193.7 - .19 * i; bollard(x, y, -.01)
    # no-entry sign at the junction
    m.cyl(129.6, -203.4, .03, .03, 0, 2.5, M['fr'], 8); X = lambda a, b, c: (129.6 + a * .707 - b * .707, -203.4 + a * .707 + b * .707, 2.25 + c); m.face([X(.30 * math.cos(t), .04, .30 * math.sin(t)) for t in np.linspace(0, 6.283, 24, endpoint=False)][::-1], E.red); m.face([X(.30 * math.cos(t), .036, .30 * math.sin(t)) for t in np.linspace(0, 6.283, 24, endpoint=False)], M['fr']); m.box(-.20, .20, .042, .046, -.05, .05, M['fr'], X=X)
    # Main Building A north plaza white pedestrian guardrail & small blue circular traffic sign (Photo 2)
    gy = -151.3
    for z_ in (.14, .82): m.box(169.5, 224.0, gy - .025, gy + .025, z_, z_ + .04, M['fr'], bottom=True)
    for x_ in np.arange(169.5, 224.1, 2.4): m.box(x_ - .035, x_ + .035, gy - .035, gy + .035, -.02, .88, M['fr'])
    for x_ in np.arange(169.7, 224.0, .18): m.tube((x_, gy, .14), (x_, gy, .84), .009, M['fr'], 4)
    sx_, sy_ = 169.8, -153.6; m.cyl(sx_, sy_, .028, .028, -.02, 2.25, M['fr'], 8)
    m.face([(sx_ + .24 * math.cos(t), sy_ + .035, 2.02 + .24 * math.sin(t)) for t in np.linspace(0, 6.283, 22, endpoint=False)][::-1], M['awb'])
    m.face([(sx_ + .24 * math.cos(t), sy_ + .030, 2.02 + .24 * math.sin(t)) for t in np.linspace(0, 6.283, 22, endpoint=False)], M['fr'])
    m.box(sx_ - .025, sx_ + .025, sy_ + .036, sy_ + .044, 1.88, 2.12, M['fr']); m.face([(sx_ + .08, sy_ + .044, 2.08), (sx_ - .08, sy_ + .044, 2.08), (sx_, sy_ + .044, 2.19)], M['fr'])
    m.build(cS); return lawnA, isl, [tuple(p) for p in K], [tuple(p) for p in I], lawn_path

def furnish(E, cS, cV, M, P, lawnA, isl, K, I, lawn_path, cars):
    """clear what the general pass left in this area, then plants, lamps, cars and bikes as seen on the photos"""
    zone = [(33.6, -222.5), (49.2, -222.5), (49.2, -219.2), (109.6, -219.2), (109.6, -222.), (116.9, -240.), (178, -240.), (199, -245.), (199, -205.), (176.8, -205.), (176.8, -157.8), (169.6, -154.), (169.6, -148.7), (97.5, -148.7), (97.5, -159), (41.2, -159), (41.2, -222.5)]; near = [inset(f, -3.4) for f in FOOT]; n = 0
    for o in list(cV.objects) + list(cS.objects):
        if o.type != 'MESH' or o.data.users < 2: continue
        x, y = o.location[:2]
        if y < -290 or not (30 < x < 235 and -275 < y < -110): continue
        if inside((x, y), zone) or any(inside((x, y), f) for f in (near if o.data.name[0] == 'C' else FOOT)):
            if o.data.name.startswith('LampGold'): o.location = (170.8, -153.4, 0) if x < 171 else o.location; continue
            bpy.data.objects.remove(o); n += 1
    for o in cV.objects:      # the plane tree in front of the photo's lower right corner is a young one
        if o.data.name.startswith('CPlane') and math.dist(o.location[:2], (170.7, -130.3)) < 1.5: o.scale = [v * .52 for v in o.scale]
    print('tower court: %d general instances replaced' % n)
    GK, GG, BR, PL, CO, MP, NK = (P[k] for k in ('GK', 'GG', 'BR', 'PL', 'CO', 'MP', 'NK')); u = RT.uniform; tree = lambda me, x, y, s, z=.0: inst(me, cV, x, y, z, 1, rz=u(0, 6.28), sc=(s, s, s * u(.95, 1.06))); bush = lambda x, y, s, z=.04: inst(E.BU[int(RT.integers(len(E.BU)))], cV, x, y, z, 1, rz=u(0, 6.28), sc=(s, s, s)); shrub = lambda x, y, s, z=.0: inst(E.SH[int(RT.integers(len(E.SH)))], cV, x, y, z, 1, rz=u(0, 6.28), sc=(s, s, s))
    import campus_s; hedge = lambda *a, **k: campus_s.hedge(E, cV, *a, **k); m = MB('TowerCourt_Stakes')
    def staked(x, y, s, me):      # young tree with a wrapped stem and three props
        tree(me, x, y, s); m.cyl(x, y, .13 * s + .03, .12 * s + .03, 0, 1.25, M['trunkw'], 12); a0 = u(0, 2)
        for k in range(3): a = a0 + 2.094 * k; m.tube((x + 1.35 * math.cos(a), y + 1.35 * math.sin(a), 0), (x + .10 * math.cos(a), y + .10 * math.sin(a), 2.05), .032, M['stake'], 6)
        for k in range(3): a, b = a0 + 2.094 * k, a0 + 2.094 * (k + 1); m.tube((x + .2 * math.cos(a), y + .2 * math.sin(a), 1.9), (x + .2 * math.cos(b), y + .2 * math.sin(b), 1.9), .028, M['stake'], 5)
    # lawn west of A: staked ginkgos, central evergreen pine, clipped round shrubs, low boxwood borders along curved path (Photo 1)
    for i, (x, y, s) in enumerate(((172.0, -161.6, .62), (160.8, -162.9, .72), (152.0, -171.8, .82), (141.8, -182.6, .78), (143.2, -190.4, .60), (154.2, -180.4, .55))): staked(x, y, s, GK[i % len(GK)])
    tree(CO[2], 157.6, -173.6, .52); tree(CO[1], 148.6, -193.6, .56); tree(BR[0], 151.6, -199.6, .80); tree(GG[2], 153.2, -188.2, .74); tree(MP[0], 147.8, -198.2, .95); tree(MP[1], 160.8, -176.2, .9)
    for x, y, s in ((154.8, -168.7, .95), (163.6, -160.2, 1.0), (145.4, -178.2, 1.05), (139.3, -184.9, .95), (136.4, -191.2, .95), (137.8, -196.2, 1.05), (145.0, -205.2, .95), (154.2, -204.2, 1.1), (155.4, -194., 1.2), (155.2, -184.4, 1.05), (168., -160.4, .9)): bush(x, y, s)
    for y in np.arange(-204.2, -182, 1.5): shrub(156.0 + u(-.2, .2), y, u(.55, .8))
    # low trimmed boxwood hedges bordering the smooth curved path in lawnA (preserve campus_s.RS state!)
    rs_st = campus_s.RS.bit_generator.state
    for a, b in zip(lawn_path[::2], lawn_path[2::2]):
        a_, b_ = np.array(a, float), np.array(b, float); v = (b_ - a_) / np.linalg.norm(b_ - a_); n_ = np.array([-v[1], v[0]])
        for sg in (-1, 1): p0, p1 = a_ + n_ * sg * 1.02, b_ + n_ * sg * 1.02; hedge(p0[0], p0[1], p1[0], p1[1], .38, .35, z=.045)
    campus_s.RS.bit_generator.state = rs_st
    # island in front of the louvred block and the circular stone planter tree (Photos 1 & 6)
    tree(CO[2], 121.4, -212.3, .42); tree(BR[3], 128.2, -196.8, .92, .48)
    [bush(x, y, s) for x, y, s in ((129.4, -212.6, 1.25), (118., -212.8, 1.3), (118.3, -205.4, 1.0), (123.8, -203.6, .95), (127.2, -206.6, .9))]; [shrub(x, -214.2, .62) for x in np.arange(117.6, 130.6, 1.15)]
    # canteen lane, ginkgo in circular planter beside steps (laneS shrubs removed to clear Canteen 1 SW annex)
    tree(GK[1], 135.0, -174.9, 1.0, .12); [shrub(100.4 + .757 * t, -160.3 - .866 * t, u(.5, .7)) for t in np.arange(.8, 24., 1.15)]; tree(GK[0], 149.2, -152.8, .62); tree(NK[0], 153.6, -150.0, .55)
    # student street
    for x in np.arange(66.5, 105, 7.6): tree((GG[0], GK[1], BR[2])[int(x) % 3], x, -192.7, .56)
    hedge(64.8, -193.8, 105.2, -193.8, .8, .62); [shrub(x, -192.2, u(.5, .7)) for x in np.arange(65.5, 105, 1.6)]
    for x in np.arange(63., 95, 8.4): tree((GK[0], GK[2], MP[1])[int(x) % 3], x, -204.0, (.36, .42, .50)[int(x) % 3])
    hedge(60.4, -203.95, 96.8, -203.95, .7, .5); [bush(x, -204.8, u(.6, .9), .03) for x in np.arange(61.4, 96.2, 2.3)]
    tree(BR[3], 63.6, -194.6, .5); bush(65.2, -195.0, 1.2, -.02); tree(MP[1], 39.6, -178.8, 1.1); bush(39.4, -183.6, 1.4, -.05)
    m.build(cS)
    # grass blades (skip curved stone path in lawnA)
    LP_arr = np.array(lawn_path, float)
    on_lpath = lambda x, y: campus_s.dist(np.array([x, y]), LP_arr) < 1.05
    lawns = (lawnA, isl)
    for poly in lawns:
        X, Y = [p[0] for p in poly], [p[1] for p in poly]; q = inset(poly if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) > 0 else poly[::-1], .02)
        for x in np.arange(min(X) + .5, max(X), 1.):
            for y in np.arange(min(Y) + .5, max(Y), 1.):
                if all(inside((x + a, y + b), q) for a in (-.34, .34) for b in (-.34, .34)) and not (poly is lawnA and on_lpath(x, y)): inst(E.GP[int(RT.integers(len(E.GP)))], cV, x, y, .045, 1, rz=int(RT.integers(4)) * math.pi / 2, sc=(.5, .5, u(.55, .85)))
    LT, LS = E.LT, E.LS
    for x in np.arange(40, 198, 2.):
        for y in np.arange(-236, -150, 2.):
            p = (x, y)
            if RT.random() < (.42 if inside(p, lawnA) or inside(p, isl) else .10) and not any(inside(p, inset(f, -.9)) for f in FOOT) and inside(p, zone) and math.dist(p, (147.2, -158.8)) > 2.8 and math.dist(p, (135.8, -172.0)) > 2.6 and not (168. < x < 174. and -223.1 < y < -216.9): inst((LT if inside(p, lawnA) and RT.random() < .4 else LS)[0 if RT.random() < .5 else -1], cV, x, y, .05 if inside(p, lawnA) or inside(p, isl) else -.014, 1, rz=u(0, 6.28), sc=(1, 1, 1))
    # lamps & blue campus banners (道旗) along Canteen Road (Photo 1)
    me = bpy.data.meshes; ST, GL = me['LampStreet'], me['LampGarden']; put = lambda d, x, y, r, z=0.: inst(d, cS, x, y, z, 1, rz=r, sc=(1, 1, 1))
    for x, y, r in ((160.9, -159.2, 2.36), (131.5 + 1.0, -190.6, math.pi), (150.3, -170.6, 2.36), (108.6, -199.6, 1.57), (97.6, -202.2, 1.57), (78.6, -202.2, 1.57), (107.6, -166.6, .72), (145.6, -206.9, -1.9)): put(ST, x, y, r, .05)
    for x, y in ((152.2, -183.8), (131.4 - 1.2, -210.4), (147.8, -196.4), (57.2 + 1.2, -200.8)): put(GL, x, y, 0, .04)
    for o in list(cV.objects):      # no leaves under the turf mat of the statue
        if o.type == 'MESH' and abs(o.location.x - STATUE[0]) < 3.6 and abs(o.location.y - STATUE[1]) < 3.6: bpy.data.objects.remove(o)
    # dark charcoal square-top courtyard lamps (Photos 3, 5, 6), stainless arched hoop bike racks (Photos 3-5) & Canteen Road blue banners (Photo 1)
    m = MB('LampCourt')
    for x, y in ((187.6, -222.5), (187.6, -231.8), (187.6, -211.5), (171.6, -223.9)):
        m.box(x - .09, x + .09, y - .09, y + .09, -.02, .25, M['lampD'])
        m.cyl(x, y, .062, .044, .25, 3.00, M['lampD'], 14)
        m.cyl(x, y, .105, .135, 3.00, 3.46, bpy.data.materials['LampGlobe'], 16, cap=False)
        for a_ in (.785, 2.356, 3.927, 5.498): m.tube((x + .12 * math.cos(a_), y + .12 * math.sin(a_), 2.98), (x + .15 * math.cos(a_), y + .15 * math.sin(a_), 3.48), .012, M['lampD'], 5)
        m.box(x - .27, x + .27, y - .27, y + .27, 3.46, 3.53, M['lampD'], bottom=True); m.box(x - .20, x + .20, y - .20, y + .20, 3.53, 3.58, M['lampD'])
    # paired blue vertical campus banners on Canteen Road street lamps (Photo 1)
    for x, y, r in ((160.9, -159.2, 2.36), (150.3, -170.6, 2.36), (132.5, -190.6, math.pi)):
        bx_, by_ = math.cos(r + math.pi / 2), math.sin(r + math.pi / 2)
        for sg in (-1, 1):
            for z_ in (3.25, 4.50): m.tube((x, y, z_), (x + sg * bx_ * .62, y + sg * by_ * .62, z_), .014, M['fr'], 5)
            p0, p1 = (x + sg * bx_ * .12, y + sg * by_ * .12), (x + sg * bx_ * .60, y + sg * by_ * .60)
            m.face([(*p0, 3.27), (*p1, 3.27), (*p1, 4.48), (*p0, 4.48)], M['awb']); m.face([(*p1, 3.27), (*p0, 3.27), (*p0, 4.48), (*p1, 4.48)], M['awb'])
    # silver/steel inverted-U arched hoop bike racks along Building C's raised sidewalk curb (Photos 3-5)
    rx_, rz_ = 189.0, .14
    for y0_, y1_ in ((-217.5, -206.5), (-233.4, -221.5)):
        m.box(rx_ - .04, rx_ + .04, y0_, y1_, rz_, rz_ + .03, M['silv'])
        for yc_ in np.arange(y0_ + .18, y1_ - .14, .32):
            pts = [(rx_, yc_ - .12, rz_ + .02)] + [(rx_, yc_ - .12 * math.cos(t), rz_ + .44 + .12 * math.sin(t)) for t in np.linspace(0, math.pi, 9)] + [(rx_, yc_ + .12, rz_ + .02)]
            for pa, pb in zip(pts, pts[1:]): m.tube(pa, pb, .015, M['silv'], 6)
    m.build(cS)
    # cars: positions projected from p07_01 (removed (109.0,-192.6) sitting off the road edge at junction; Canteen 1 cars shifted NE to clear notice board)
    c_ = lambda k, x, y, a: inst(cars[k], cS, x, y, -.004, 1, rz=a, sc=(1, 1, 1))
    for k, x, y, a in ((5, 136.7, -209.9, 2.55), (6, 133.2, -205.7, 2.5), (0, 137.4, -203.4, 2.2), (5, 108.5, -215.0, 1.57), (0, 108.4, -208.7, 1.57), (7, 108.4, -202.8, -1.57), (2, 101.6, -196.6 + .2, 3.14), (3, 151.4, -155.6, .82), (5, 154.8, -152.2, .82), (4, 180.2, -209.9 - 2.4, 0.), (6, 141., -226.6, 1.57), (1, 144.2, -226.4, -1.57), (1, 74., -200.1, 3.14), (4, 93.4, -200.1, 0.)): c_(k, x, y, a)
    # delivery van in the lane beside the steps
    m = MB('Truck'); a = -.72; T = lambda x, y, z: (124.2 + x * math.cos(a) - y * math.sin(a), -177.4 + x * math.sin(a) + y * math.cos(a), z - .02); w, bm_ = M['ac'], bpy.data.materials; dk, gls, lg = bm_['CarBlack'], bm_['CarGlass2'], M['fr']; m.box(-2.2, 2.2, -1.0, 1.0, .85, 2.85, w, X=T, bottom=True)
    for x in (-2.2, 2.14): [m.box(x, x + .06, y, y + .06, .85, 2.88, lg, X=T) for y in (-1.02, .96)]      # cargo box: posts, rails, side ribs, rear doors
    for z in (.85, 2.80): [m.box(-2.2, 2.2, y, y + .05, z, z + .07, lg, X=T, bottom=True) for y in (-1.03, .98)]
    for x in np.arange(-1.7, 2.1, .52): [m.box(x, x + .05, y, y + .02, .92, 2.8, w, X=T) for y in (-1.02, 1.0)]
    m.box(-2.23, -2.2, -.02, .02, .95, 2.75, dk, X=T); [m.box(-2.26, -2.2, y, y + .03, 1.0, 2.7, lg, X=T) for y in (-.30, .27)]; [m.box(-2.25, -2.2, y, y + .22, .70, .82, bm_['TailLamp'], X=T, bottom=True) for y in (-.95, .73)]
    side = [(2.38, .52), (3.92, .52), (3.98, .95), (3.90, 1.32), (3.58, 2.02), (3.36, 2.10), (2.38, 2.12)]; wn = [(2.72, 1.32), (3.74, 1.32), (3.46, 1.94), (2.72, 1.96)]; cab = .92      # forward-control cab
    for s_ in (-1, 1): [m.face([T(x, s_ * y, z) for x, z in (q if s_ < 0 else q[::-1])], mt) for q, y, mt in ((side, cab, w), (wn, cab + .004, gls))]; m.box(2.62, 2.64, *sorted((s_ * cab, s_ * (cab + .006))), .62, 1.98, dk, X=T); m.box(3.70, 3.78, *sorted((s_ * (cab + .10), s_ * (cab + .24))), 1.42, 1.80, dk, X=T, bottom=True); m.tube(T(3.72, s_ * cab, 1.62), T(3.74, s_ * (cab + .14), 1.62), .015, dk, 5)
    for (x0, z0), (x1, z1) in zip(side[1:], side[2:]): m.face([T(x0, -cab, z0), T(x0, cab, z0), T(x1, cab, z1), T(x1, -cab, z1)], w)
    f_ = lambda u, y, e=.006: T(3.90 - .32 * u + e, y, 1.32 + .70 * u); m.face([f_(.06, -.82), f_(.06, .82), f_(.96, .74), f_(.96, -.74)], gls); m.face([T(2.38, cab, .52), T(2.38, -cab, .52), T(2.38, -cab, 2.12), T(2.38, cab, 2.12)], w); m.box(3.90, 4.06, -.93, .93, .42, .66, lg, X=T, bottom=True); m.box(3.94, 3.99, -.45, .45, .74, .90, dk, X=T); m.box(4.06, 4.07, -.22, .22, .47, .61, bm_['PlateBlue'], X=T)
    [m.box(3.93, 4.0, *sorted((s_ * .56, s_ * .86)), .72, .92, bm_['HeadLamp'], X=T) for s_ in (-1, 1)]; [m.box(-2.1, 3.8, y, y + .10, .50, .74, dk, X=T, bottom=True) for y in (-.42, .32)]; [m.box(-.75, 1.9, y, y + .03, .42, .62, lg, X=T, bottom=True) for y in (-.95, .92)]
    for x in (-1.25, 3.12):
        for y in (-.80, .80):
            for r, e, mt in ((.36, .13, dk), (.21, .135, bm_['Rim']), (.07, .15, dk)):
                pts = [(x + r * math.cos(t), .38 + r * math.sin(t)) for t in np.linspace(0, 6.283, 28, endpoint=False)]; [m.face([T(p, y + s_ * e, z) for p, z in (pts if s_ < 0 else pts[::-1])], mt) for s_ in (-1, 1)]
                if r > .3: [m.face([T(p[0], y - e, p[1]), T(q[0], y - e, q[1]), T(q[0], y + e, q[1]), T(p[0], y + e, p[1])], dk) for p, q in zip(pts, pts[1:] + pts[:1])]
            m.box(x - .48, x + .48, y - .16, y + .16, .80, .83, dk, X=T, bottom=True)
    m.build(cS)
    # bicycles (south side of Building C rack parked cleanly on z=0.14 sidewalk apron)
    BK = [o for o in bpy.data.meshes if o.name.startswith('Bicycle')]
    def bikes(x, y, a, n_, z=0., pitch=.52):
        for i in range(n_):
            if RT.random() < .12: continue
            e = i * pitch + RT.normal(0, .05); o = inst(BK[int(RT.integers(len(BK)))], cS, x + e * math.cos(a), y + e * math.sin(a), z, 1, rz=a + math.pi / 2 + .18 + RT.normal(0, .06), sc=(1, 1, 1)); o.rotation_euler[0] = .10 + RT.normal(0, .02)
    for a in ((131.4, -173.2, -.62, 6, .06), (128.4, -172.9, -.62, 9, .06), (128.6, -174.9, -.45, 7, .06), (135.7, -223.4, math.pi / 2, 14, -.02), (189.4, -233.0, math.pi / 2, 21, .14), (49.0 - 1.3, -218., math.pi / 2, 21, 0.), (60.8, -202.3, 0, 30, .05), (99.8, -201.0 - 1.3, 0, 7, .05)): bikes(*a)

def site(E, camp, cS, cV, protos, cars):
    M = mats(camp); g = ground(E, cS, M); furnish(E, cS, cV, M, protos, *g, cars)
    import campus_tb; campus_tb.site(E, cS, cV)

def cameras(E):
    import bpy as b; from mathutils import Matrix; look = E.look; C = b.data.objects
    def up(n, p, az, pitch, lens, size, roll=0.):
        az, pitch = math.radians(az), math.radians(pitch); o = look(n, p, (p[0] + math.sin(az) * math.cos(pitch), p[1] + math.cos(az) * math.cos(pitch), p[2] + math.sin(pitch)), lens, size)
        if roll: o.rotation_euler = (o.rotation_euler.to_matrix() @ Matrix.Rotation(math.radians(roll), 3, 'Z')).to_euler()
        return o
    o = up('Campus_P07_01', (191.061, -112.036, 20.227), 180.271, -.15, 1459.454 / 3000 * 36, (1500, 1000), .144); o.data.shift_y = 296.575 / 3000
    up('Campus_Drone1855', (-8.39, -138.75, 123.9), 118.88, -27.57, 1160.05 / 1280 * 36, (1600, 900)); up('Campus_Drone7950', (21.04, -240.15, 43.48), 36.84, -23.13, 807.47 / 1280 * 36, (1600, 900), 1.03)
    up('Campus_Courtyard', (161.6, -218.2, 1.65), 86.5, 4.6, 24, (1500, 1000)); look('Campus_CanteenSteps', (142.4, -178.2, 1.65), (135.3, -165.2, 6.6), 19, (1500, 1000)); look('Campus_CanteenRoad', (133.9, -188.7, 1.65), (146.9, -163.5, 4.6), 23, (1500, 1000)); look('Campus_Statue', (166.9, -219.3, 1.7), (174.5, -217.3, 3.1), 50, (1000, 1250)); look('Campus_StudentCentre', (33.4, -213.6, 1.7), (55, -190, 7.9), 23, (1500, 1000)); look('Campus_StudentStreet', (58.5, -198.6, 1.65), (112, -195.6, 5.), 26, (1500, 1000)); look('Campus_TowerCourt', (138.2, -211.6, 6.6), (172, -217.2, 5.4), 22, (1600, 900))
    # new verification cameras matching real Photos 1, 2, 6
    up('Campus_TowerBDoor', (151.8, -213.3, 1.6), 138., 13.4, 1070 / 1900 * 36, (1600, 900), 3.9)          # solved from BV1eu4y1B77N 00:16, then moved 7.6 m east with the canopy, see campus_tb.py
    look('Campus_MainHighAngle', (141.5, -221.5, 25.5), (126.0, -179.0, 3.5), 23, (1600, 1200))
    look('Campus_TowerANorth', (167.2, -141.5, 1.9), (195.0, -168.0, 23.0), 24, (1050, 1400))
    look('Campus_Planter', (125.4, -190.2, 1.72), (128.4, -197.6, 1.48), 30, (1500, 1000))
    for k, v in (('Campus_P07_01', .5), ('Campus_TowerBDoor', 1.15), ('Campus_Courtyard', .9), ('Campus_CanteenSteps', .5), ('Campus_CanteenRoad', .4), ('Campus_Statue', .1), ('Campus_StudentCentre', .4), ('Campus_StudentStreet', 1.15), ('Campus_TowerCourt', .7), ('Campus_MainHighAngle', .45), ('Campus_TowerANorth', .55), ('Campus_Planter', .5)): C[k]['ev'] = v
