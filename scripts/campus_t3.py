# South Teaching Zone: Third Teaching Building (第三教学楼), Fourth Teaching Building (第四教学楼),
# Geology Building (地质楼), Campus Motto Stone (校风石「實事求是 艱苦奮鬥」), Asphalt Vein Specimen,
# and south campus roads, plazas, parking and planting. TRUE metres, scene frame.
# Evidence: local official photos p07_02.jpg, p06_00.jpg, p01_08.jpg; official cup.edu.cn building records
# (Teaching 3 8F language labs 801-809, Geology 11F rooms 1105/1108/1110, Asphalt Vein 2019-09-20 donation).
import bpy, math, os
import numpy as np
from kit2 import *
from kit import inst, line, arc, _nt, setp
from campus_b import rc, inset, inside, LEAN

RT3 = np.random.default_rng(202603)

# ---------------------------------------------------------------- footprints (true ground coords, lean=False)
import campus_t3a                                # Third Teaching Building: own module

import campus_t4

import campus_geo                                # Geology Building lives in its own module

FOOT = campus_t3a.FOOT + campus_t4.FOOT + campus_geo.FOOT

# The two gardens between Teaching 3 and Teaching 4. Layout (which bed is where, the curved lane between them, stone at the west end of the
# leaf-shaped south bed, asphalt specimen at the south-east corner of the north bed): plane view of map.cup.edu.cn. Metric positions: satellite
# image and the solved drone frame BV16G4y1Z7oD_0130 (island edge and stone, about +-1 m). The map itself is only drawn to about +-5 m.
MOTTO_POS = (-52.0, -351.8)
MOTTO_DIR = np.array([0.47, 0.88])            # front face outward normal (NNE): long axis measured in the drone frame, inscription side from p07_02
MOTTO_DIR /= np.linalg.norm(MOTTO_DIR)
MOTTO_ISLAND = [                              # leaf-shaped south bed, clockwise from its north-west tip
    (-57.6, -349.0), (-55.6, -347.2), (-52.4, -346.1), (-48.0, -345.6), (-43.6, -345.8), (-38.0, -346.7), (-32.0, -347.7), (-27.0, -347.9),
    (-22.0, -347.2), (-17.6, -345.8), (-15.2, -346.0), (-14.2, -347.6), (-14.2, -352.6), (-14.9, -354.8), (-16.6, -355.8), (-22.0, -356.2),
    (-28.0, -356.4), (-32.0, -357.2), (-36.0, -358.8), (-41.0, -361.4), (-45.4, -364.4), (-48.6, -367.4), (-50.8, -369.0), (-53.0, -369.0),
    (-54.4, -367.4), (-55.8, -362.0), (-57.6, -356.0), (-58.6, -351.6),
]
NORTH_GARDEN = [                              # north bed; its south edge follows the lane, its south-east corner is cut off where the lane forks
    (-54.2, -323.2), (-14.6, -323.2), (-13.4, -324.4), (-13.4, -332.0), (-15.4, -335.6), (-18.6, -338.6), (-22.0, -340.4), (-26.0, -341.2),
    (-32.0, -341.0), (-38.0, -340.0), (-44.0, -339.2), (-48.6, -339.6), (-52.4, -341.0), (-54.6, -342.2), (-55.4, -341.0), (-55.4, -324.4),
]
TREE_BELT = rc(-53.0, -13.0, -315.8, -303.4)  # tree belt between the city road and the lane, east part
WEST_BELT = [(-156., -315.8), (-65., -315.8), (-65., -303.5), (-156., -305.7)] # the same belt west of the vehicle entrance
T4_WEST_BED = campus_t4.WEST_BED              # hedge bed round the corner of the north block (p01_08)

ASPHALT_POS = (-18.6, -328.6)                 # Asphalt Vein Specimen: south-east part of the north garden (map marker, about +-5 m)


def old_foot(c):
    """Preserve the original lean-shifted footprints in c.foot so campus_s.planting() draws identical RNG."""
    ln = lambda P, h: [(x, y + LEAN * h) for x, y in P]
    c.foot += [
        ln(rc(18, 55, -343, -321), 21.),
        ln(rc(42, 63, -379, -343), 22.),
        ln(rc(-150, -62, -350, -331), 19.6),
        ln(rc(-150, -124, -405, -350), 19.6),
        ln(rc(-122, -100, -418, -372), 15.),
        ln(rc(-100, -78, -378, -352), 9.4),
        ln(rc(-150, -72, -440, -420), 19.6),
        ln(rc(-26, 60, -418, -398), 18.),
        ln(rc(-26, 118, -452, -432), 19.),
    ]


# ---------------------------------------------------------------- materials
def _mat_motto_stone(name):
    """High-contrast white-and-charcoal swirled/marbled gneiss stone for the Campus Motto Stone (p06_00, p07_02)."""
    m, nt, b = _nt(name)
    if nt is None:
        return m
    N, L = nt.nodes, nt.links
    setp(b, rough=.76)
    g = N.new('ShaderNodeNewGeometry')
    mp = N.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (.08, .12, .25)
    mp.inputs['Scale'].default_value = (.48, .48, 2.35)
    L.new(g.outputs['Position'], mp.inputs['Vector'])
    w = N.new('ShaderNodeTexNoise')
    w.inputs['Scale'].default_value = .92
    w.inputs['Detail'].default_value = 9
    w.inputs['Roughness'].default_value = .58
    w.inputs['Distortion'].default_value = 3.1
    L.new(mp.outputs[0], w.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB')
    e = r.color_ramp.elements
    W1 = (.68, .68, .66, 1)
    W2 = (.54, .545, .53, 1)
    GR = (.25, .255, .255, 1)
    DK = (.045, .048, .052, 1)
    e[0].position = .26; e[0].color = W1
    e[1].position = .76; e[1].color = W1
    for pos, col in ((.32, W2), (.365, DK), (.395, GR), (.435, W1), (.475, W2), (.505, DK),
                     (.535, W1), (.575, W1), (.610, GR), (.640, DK), (.670, W2), (.715, W1)):
        q = e.new(pos); q.color = col
    L.new(w.outputs['Fac'], r.inputs['Fac'])
    n = N.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 3.5; n.inputs['Detail'].default_value = 10; n.inputs['Roughness'].default_value = .68
    L.new(g.outputs['Position'], n.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = .25; mr.inputs['From Max'].default_value = .75
    mr.inputs['To Min'].default_value = .78; mr.inputs['To Max'].default_value = 1.12
    L.new(n.outputs['Fac'], mr.inputs['Value'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.
    L.new(r.outputs['Color'], mx.inputs['A']); L.new(mr.outputs['Result'], mx.inputs['B'])
    L.new(mx.outputs['Result'], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .65; bp.inputs['Distance'].default_value = .04
    L.new(n.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def _mat_asphalt_vein(name):
    """Dark rough rock with shiny black bitumen/asphalt veins (Asphalt Vein Specimen)."""
    m, nt, b = _nt(name)
    if nt is None:
        return m
    N, L = nt.nodes, nt.links
    g = N.new('ShaderNodeNewGeometry')
    w = N.new('ShaderNodeTexNoise')
    w.inputs['Scale'].default_value = 1.8; w.inputs['Detail'].default_value = 8; w.inputs['Distortion'].default_value = 2.4
    L.new(g.outputs['Position'], w.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB')
    e = r.color_ramp.elements
    e[0].position = .38; e[0].color = (.008, .008, .010, 1)
    e[1].position = .62; e[1].color = (.075, .072, .068, 1)
    q = e.new(.48); q.color = (.012, .012, .014, 1)
    L.new(w.outputs['Fac'], r.inputs['Fac']); L.new(r.outputs['Color'], b.inputs['Base Color'])
    mr = N.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = .38; mr.inputs['From Max'].default_value = .60
    mr.inputs['To Min'].default_value = .14; mr.inputs['To Max'].default_value = .82
    L.new(w.outputs['Fac'], mr.inputs['Value']); L.new(mr.outputs['Result'], b.inputs['Roughness'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .7; bp.inputs['Distance'].default_value = .04
    L.new(w.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def mats(c):
    M = c.M
    if 't3wall' in M:
        return M
    t = mat_tile; p = mat_plain
    # Third Teaching Building
    M['t3wall'] = t('T3WallTile', (.495, .500, .506), (.465, .470, .476), (.295, .300, .308), .45, .25, .009, .45, .5, streak=.06, blotch=.07)
    M['t3band'] = p('T3BandGrey', (.365, .372, .380), .50, var=.06)
    M['t3glass'] = mat_glass('T3HallGlass', (.005, .024, .022), (.020, .060, .054), .22, .022, .16, .95)
    M['t3win'] = mat_glass('T3WinGlass', (.014, .038, .040), (.18, .25, .24), .28, .03)
    M['t3frame'] = p('T3FrameTeal', (.095, .185, .175), .38, .35, var=.05)
    M['t3can'] = p('T3CanopyDark', (.022, .044, .040), .35, .32, var=.05)
    M['t3led'] = mat_emit('T3SignLED', (1.0, .035, .012), 3.2)
    M['t3ledbg'] = p('T3LedBack', (.012, .012, .014), .35, .2, var=.03)
    M['t3alu'] = p('T3AluSilver', (.62, .63, .63), .32, .55, var=.04)
    M['t3planter'] = p('T3DoorPlanter', (.24, .075, .048), .55, var=.10)
    # Fourth Teaching Building
    M['t4wall'] = t('T4WallPanel', (.485, .482, .476), (.455, .452, .446), (.26, .26, .255), 1.2, .75, .010, .42, streak=.06, blotch=.08)
    M['t4mag'] = mat_glass('T4GlassMagenta', (.095, .014, .068), (.36, .09, .26), .42, .035, .05)
    M['t4mull'] = p('T4MullTeal', (.08, .22, .20), .36, .40, var=.05)
    M['t4flor'] = p('T4FloralRed', (.52, .045, .030), .58, var=.12)
    M['t4flor2'] = p('T4FloralOrange', (.64, .22, .030), .58, var=.12)
    # Geology Building
    M['geowall'] = t('GeoStone', (.44, .40, .34), (.41, .37, .315), (.235, .21, .178), 1.1, .65, .010, .48, streak=.07, blotch=.09)
    M['geodrum'] = t('GeoDrumTile', (.49, .45, .385), (.46, .42, .36), (.26, .235, .20), .50, .25, .009, .45, .5, streak=.06, blotch=.08)
    M['geoemb'] = p('GeoEmblem', (.36, .33, .28), .45, .15, var=.06)
    M['geoban'] = p('GeoBannerRed', (.48, .018, .018), .5, var=.05)
    # Motto Stone, Asphalt Vein, site props
    M['motto'] = _mat_motto_stone('MottoStone')
    M['mottored'] = p('MottoRed', (.58, .016, .010), .36, var=.04)
    M['asphvein'] = _mat_asphalt_vein('AsphaltVein')
    M['t3pave'] = t('T3ForecourtPave', (.44, .435, .42), (.41, .405, .39), (.25, .248, .24), 2.5, 2.5, .010, .75, streak=0, blotch=.14, speck=.06)
    M['coneg'] = p('ConeGreen', (.02, .26, .16), .40, var=.05)
    M['rosefl'] = mat_leaf('RoseFlowers', (.48, .035, .085), (.78, .16, .28), .25)
    M['bamblf'] = mat_leaf('BambooLeaf', (.065, .145, .032), (.18, .28, .065), .40)
    M['bambst'] = p('BambooStem', (.14, .22, .055), .48, var=.10)
    M['t3lamp'] = mat_emit('T3InteriorLamp', (1., .95, .84), 2.2)
    return M


def _lettering(E, P, t, z, d, text, size, mat, coll, font='simhei.ttf', space=1., ext=.05, vert=False, gap=1.08):
    a, b = np.array(P(0, 0, 0)), np.array(P(1, 0, 0))
    an = math.atan2(*(b - a)[:2][::-1])
    fpath = 'C:\\Windows\\Fonts\\' + font
    fnt = bpy.data.fonts.load(fpath, check_existing=True) if os.path.exists(fpath) else None
    objs = []
    for i, ch in enumerate(text if vert else [text]):
        o = E.text(ch, size, mat, coll, ext)
        o.data.bevel_depth = min(.005, ext * .25)
        o.data.space_character = space
        if fnt:
            o.data.font = fnt
        o.location = P(t, z - i * size * gap, d)
        o.rotation_euler = (math.pi / 2, 0, an)
        objs.append(o)
    return objs


def _flat_roof(m, poly, h, par, wall_mat, cop_mat, top_mat):
    q = inset(poly, .28); o = inset(poly, -.06); zr = h - par; n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        m.face([(*o[i], h), (*o[j], h), (*q[j], h), (*q[i], h)], cop_mat)
        m.face([(*o[i], h - .14), (*o[j], h - .14), (*o[j], h), (*o[i], h)], cop_mat)
        m.face([(*q[j], zr), (*q[i], zr), (*q[i], h), (*q[j], h)], wall_mat)
    m.face([(*p, zr) for p in q], top_mat)
    return zr


def _roof_chillers(m, M, x0, y0, z, nx, ny, dx=1.6, dy=2.2):
    for ix in range(nx):
        for iy in range(ny):
            x, y = x0 + ix * dx, y0 + iy * dy
            m.box(x, x + 1.15, y, y + 1.05, z + .15, z + 1.35, M['ac'], bottom=True)
            m.face([(x + .575 + .38 * math.cos(u), y + .525 + .38 * math.sin(u), z + 1.356)
                    for u in np.linspace(0, 2 * math.pi, 14, endpoint=False)], M['acg'])


# ================================================================ 1. Third Teaching Building (第三教学楼)
def teaching3(c, E):
    import time; t0 = time.time(); campus_t3a.build(c, E); print('teaching 3 %.1fs' % (time.time() - t0))


# ================================================================ 2. Fourth Teaching Building (第四教学楼 — p01_08)
def teaching4(c, E):
    campus_t4.build(c, E)


# ================================================================ 3. Geology Building (地质楼 — 11F + 2F Curved Drum)
def geology(c, E):
    campus_geo.geology(mats(c), E, c.coll, _lettering)


def buildings(c, E):
    """Build Third Teaching Building, Fourth Teaching Building, and Geology Building.
    Saves/restores shared campus_b.RB and kit2.RG RNG states so no other building drifts."""
    import campus_b, kit2
    sb = campus_b.RB.bit_generator.state
    sg = kit2.RG.bit_generator.state
    teaching3(c, E)
    teaching4(c, E)
    geology(c, E)
    campus_b.RB.bit_generator.state = sb
    kit2.RG.bit_generator.state = sg


# ================================================================ 4. Site: Motto Stone, Asphalt Vein, Roads, Plazas, Planting
def _sculpt_boulder(name, loc, scale, rz, mat, coll, seed, flat_front=True, asym=True):
    """Sculpted natural horizontal boulder with optional flatter front face for inscriptions."""
    from mathutils import noise, Vector
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1.)
    o = bpy.context.active_object
    o.name = name
    for c_ in list(o.users_collection):
        c_.objects.unlink(o)
    coll.objects.link(o)
    g = np.random.default_rng(seed)
    me = o.data
    n = len(me.vertices)
    v = np.empty(n * 3)
    me.vertices.foreach_get('co', v)
    v = v.reshape(-1, 3)
    # Shape: slightly wider base, natural boulder squircle profile
    v = np.sign(v) * np.abs(v) ** .78
    # Asymmetric natural peak (higher on -X / viewer's left-center for Motto Stone, gentle right shoulder)
    if asym:
        peak = 1.0 + 0.16 * np.exp(-((v[:, 0] + 0.18) / 0.42) ** 2) - 0.12 * np.maximum(0., v[:, 0] - 0.25)
        v[:, 2] = np.where(v[:, 2] > 0, v[:, 2] * peak, v[:, 2] * 0.72)
        # Keep lower half wide and flared down into the ground (no inward undercut / floating shadow)
        low_t = np.clip(-v[:, 2] / 0.72, 0., 1.)
        skirt = 1.0 + 0.24 * low_t
        v[:, 0] *= skirt
        v[:, 1] *= (1.0 + 0.28 * low_t)
    if flat_front:
        # Local +Y is front face: gently flatten the central front zone so carved calligraphy sits cleanly
        front_mask = np.clip((v[:, 1] - 0.30) / 0.70, 0., 1.) * np.exp(-(v[:, 0] / 0.90) ** 4)
        v[:, 1] = v[:, 1] * (1. - 0.30 * front_mask) + 0.80 * front_mask
    v *= np.array(scale)
    off = Vector(g.uniform(0, 40, 3))
    d = np.array([
        0.18 * noise.fractal(Vector(p) * 0.65 + off, 1., 2., 4)
        + 0.09 * abs(noise.fractal(Vector((p[0] * 1.4, p[1] * 1.4, p[2] * 2.2)) + off, 1., 2., 4))
        + 0.025 * noise.fractal(Vector(p) * 5.0 + off, 1., 2., 3)
        for p in v
    ])
    if flat_front:
        # reduce high-amplitude bulge right over the inscription area
        inscr = np.exp(-((v[:, 0] / (scale[0] * 0.78)) ** 4)) * np.exp(-(((v[:, 2] - scale[2] * 0.08) / (scale[2] * 0.45)) ** 2))
        d *= np.where(v[:, 1] > 0, 1. - 0.55 * inscr, 1.)
    nr = v / (np.array(scale) ** 2)
    nr /= (np.linalg.norm(nr, axis=1)[:, None] + 1e-9)
    v = v + nr * d[:, None]
    # Flatten bottom well below turf surface (loc[2] + min_z <= -0.05) so boulder sits solidly embedded in lawn
    v[:, 2] = np.maximum(v[:, 2], -scale[2] * 0.72)
    me.vertices.foreach_set('co', v.ravel())
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(mat)
    me.update()
    o.location = loc
    o.rotation_euler = (0., 0., rz)
    return o


def _motto_stone(E, M, cS):
    """Build the 校风石「實事求是 艱苦奮鬥」boulder and project the 8 right-to-left red carved characters onto its face."""
    from mathutils import Vector
    cx, cy = MOTTO_POS
    # Local +Y of boulder -> world MOTTO_DIR (nx, ny)
    # Local +X -> (-ny, nx) = left-to-right when viewed from outside? Let's check:
    # For rotation rz around Z: local (0, 1, 0) -> (-sin(rz), cos(rz), 0).
    # We want (-sin(rz), cos(rz)) = (nx, ny) -> rz = atan2(-nx, ny).
    # Then local (+1, 0, 0) -> (cos(rz), sin(rz)) = (ny, -nx) = viewer's LEFT when looking from +MOTTO_DIR!
    # Wait: let's check cross((0,0,1), (nx,ny,0)) = (-ny, nx, 0) which is viewer's RIGHT when looking toward -MOTTO_DIR!
    # Wait: if you stand at +MOTTO_DIR looking toward -MOTTO_DIR:
    # forward F = (-nx, -ny), up U = (0, 0, 1), viewer's RIGHT R = F x U = (-ny, nx).
    # At rz = atan2(-nx, ny): local +X = (cos rz, sin rz) = (ny, -nx) = viewer's LEFT!
    # Local -X = (-ny, nx) = viewer's RIGHT!
    nx, ny = float(MOTTO_DIR[0]), float(MOTTO_DIR[1])
    rz = math.atan2(-nx, ny)
    # Seat boulder firmly into the z=0.08 lawn (bottom extends to z ~ -0.09 -> zero floating gap!)
    o = _sculpt_boulder('MottoStone', (cx, cy, .76), (2.15, .74, 1.18), rz, M['motto'], cS, seed=42, flat_front=True, asym=True)
    bpy.context.view_layer.update()
    # Raycast onto the front surface of MottoStone so every character hugs the stone surface cleanly
    inv_mw = o.matrix_world.inverted()
    mw = o.matrix_world
    # Viewer's left-to-right axis along the rock face: T = (-ny, nx) (goes from SSE -> NNW)
    T = np.array([-ny, nx])
    P_face = lambda t, z, d: (cx + T[0] * t + nx * d, cy + T[1] * t + ny * d, z)
    # Traditional Chinese right-to-left inscription: left-to-right order is 鬥 奮 苦 艱  是 求 事 實
    chars = list('鬥奮苦艱是求事實')
    # Positions along viewer's left-to-right t (metres from boulder center)
    ts = [-1.40, -1.03, -0.66, -0.28, 0.24, 0.62, 1.00, 1.38]
    # Use FZSTK.TTF (方正舒体, calligraphic brush with full Traditional glyph coverage for 實艱奮鬥)
    fnt = None
    for fn in ('FZSTK.TTF', 'STKAITI.TTF', 'simkai.ttf'):
        fpath = 'C:\\Windows\\Fonts\\' + fn
        if os.path.exists(fpath):
            fnt = bpy.data.fonts.load(fpath, check_existing=True)
            break
    an = math.atan2(T[1], T[0])
    for ch, t_pos in zip(chars, ts):
        z_pos = .80 + .02 * math.sin(t_pos * 1.4)
        # Cast ray from 2.5m in front of stone back toward stone center to find exact surface depth d
        p_start = Vector(P_face(t_pos, z_pos + .16, 2.5))
        p_end = Vector(P_face(t_pos, z_pos + .16, -1.0))
        ro = inv_mw @ p_start
        rd = (inv_mw @ p_end - ro).normalized()
        hit, loc_h, _, _ = o.ray_cast(ro, rd)
        if hit:
            w_hit = mw @ loc_h
            d_surf = (w_hit.x - cx) * nx + (w_hit.y - cy) * ny
        else:
            d_surf = .68
        ob = E.text(ch, .44, M['mottored'], cS, .028)
        ob.data.bevel_depth = 0.
        if fnt:
            ob.data.font = fnt
        ob.location = P_face(t_pos, z_pos, d_surf + .022)
        ob.rotation_euler = (math.pi / 2, 0, an)
    # Small traditional red artist seal on far left of inscription (p06_00)
    ms = MB('MottoSeal')
    p_s = Vector(P_face(-1.66, .74, 2.5))
    ro = inv_mw @ p_s; rd = (inv_mw @ Vector(P_face(-1.66, .74, -1.0)) - ro).normalized()
    hit, loc_h, _, _ = o.ray_cast(ro, rd)
    d_s = ((mw @ loc_h).x - cx) * nx + ((mw @ loc_h).y - cy) * ny if hit else .56
    pbox(ms, P_face, -1.72, -1.60, .68, .80, d_s - .02, d_s + .035, M['mottored'])
    ms.build(cS)


def _asphalt_specimen(E, M, cS):
    """Build the Asphalt Vein Specimen (沥青脉标本) on a low display plinth in the north garden."""
    ax, ay = ASPHALT_POS
    m = MB('AsphaltSpecimenPlinth')
    m.box(ax - 1.35, ax + 1.35, ay - .95, ay + .95, -.04, .34, E.granite, M['plinth'])
    m.box(ax - 1.42, ax + 1.42, ay - 1.02, ay + 1.02, .30, .38, E.granite)
    # small sloping stone info plaque on the east edge, facing the main road
    q = [(ax + 1.42, ay - .35, .20), (ax + 1.42, ay + .35, .20), (ax + 1.22, ay + .33, .48), (ax + 1.22, ay - .33, .48)]
    m.face(q, E.granite)
    for a_, b_ in zip(q, q[1:] + q[:1]):
        m.face([(*a_[:2], 0), (*b_[:2], 0), b_, a_], E.granite)
    m.build(cS)
    _sculpt_boulder('AsphaltVeinSpecimen', (ax, ay, .76), (1.02, .66, .62), .22, M['asphvein'], cS, seed=109, flat_front=False, asym=True)


def site(E, camp, cS, cV, protos, cars):
    """South Teaching Zone hardscape, roads, Motto Stone green island, parking, planting and furniture."""
    from campus_s import fillet, resample, normals, hedge, dist
    import campus_s
    M = mats(camp)
    asp, gran, soil = E.asphalt, E.granite, E.soil
    ker = bpy.data.materials['Kerb']
    pw = bpy.data.materials['PavingPale']
    pag = E.paveg
    lawnm = bpy.data.materials['LawnGreen']
    grassg = bpy.data.materials['CampusGrassGround']
    mh = bpy.data.materials['Manhole']
    u = RT3.uniform

    ccw = lambda P: P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1]
    m = MB('Teaching3Ground')
    def flat(P, z, mat):
        P = ccw([tuple(map(float, p)) for p in P])
        m.face([(*p, z) for p in P], mat, P)
    def raised(P, mat, z=.08, k=.16, zk=.12):
        P = ccw([tuple(map(float, p)) for p in P])
        q = inset(P, k)
        flat(q, z, mat)
        n = len(P)
        for i in range(n):
            j = (i + 1) % n
            L = math.dist(P[i], P[j])
            m.face([(*P[i], zk), (*P[j], zk), (*q[j], zk), (*q[i], zk)], ker, [(0, 0), (L, 0), (L, k), (0, k)])
            m.face([(*P[i], -.08), (*P[j], -.08), (*P[j], zk), (*P[i], zk)], ker, [(0, 0), (L, 0), (L, .18), (0, .18)])
            if zk > z:
                m.face([(*q[j], z), (*q[i], z), (*q[i], zk), (*q[j], zk)], ker)

    # ---- Ground surfaces ----
    # Clean campus grass backdrop extending south of city south road (y=-296.5 .. -465)
    flat(rc(-165., 135., -465., -296.5), -.062, grassg)

    # Paved asphalt access roads & central plaza loop around the Motto Stone island
    road_entry = rc(-64., -54., -317., -296.5)              # vehicle entrance from the city road (official plan, satellite image)
    road_north = rc(-156., 13., -322., -316.8)              # E-W lane just south of the gate, along Teaching 3 and the north garden
    plaza_loop = [(-61.6, -319.), (4., -319.), (4., -374.), (-3.6, -379.4), (-26., -380.), (-54., -394.), (-61.6, -394.)]   # lanes around both gardens
    road_south_ns = rc(-56., -44., -458., -386.)            # N-S road west of Geology
    t3_lane = [(-73.4, -458.), (-61.4, -458.), (-61.4, -321.), (-65.4, -321.), (-65.4, -339.), (-86., -350.), (-86., -353.4), (-73.4, -353.4)]      # lane along the east edge of the car park (p07_02, satellite)
    t3_path = rc(-119., -111., -458., -434.8)               # lit path to the south side (satellite)
    road_t4_geo = rc(-12., 126., -381.4, -373.2)              # E-W road between Teaching4_E and the Geology Building
    t4_west = rc(4., 18., -373.2, -322.)                    # paved strip between the main road and Teaching 4
    t3_forecourt = campus_t3a.FOOT_XY[:1] + [(-99.4, -412.5), (-76.9, -412.5), (-73.4, -412.5), (-73.4, -350.), (-131., -350.), (-131., -366.8), (-105.2, -369.), (-98.4, -373.5)]
    t4_forecourt = rc(16., 42., -373.4, -337.)
    geo_north_walk = rc(-3.6, 21., -379.2, -376.6)

    geo_court = rc(-9., 5., -374., -345.)                    # open asphalt court in front of the Geology entrance (BV16G4y1Z7oD_0130)
    for k_, p_ in enumerate((geo_court, road_entry, road_north, plaza_loop, road_south_ns, road_t4_geo, t3_lane)):
        flat(p_, -.040 + .0015 * k_, asp)                   # overlapping sheets must not be coplanar: they shade each other
    # Bright pale concrete forecourt parking plaza in front of Third Teaching Building (p07_02!)
    flat(t3_forecourt, -.020, M['t3pave']); flat(t3_path, -.024, pw); flat(rc(-149., -137.5, -388.9, -373.4), -.02, M['t3pave'])
    # Pale stone forecourt of Fourth Teaching Building (p01_08!)
    flat(t4_forecourt, -.020, pw)
    flat(t4_west, -.026, pw)
    flat(geo_north_walk, -.018, pag)

    # Raised Motto Stone green island (p07_02, p06_00)
    raised(MOTTO_ISLAND, lawnm, z=.08, k=.18, zk=.12)
    for q_ in (NORTH_GARDEN, TREE_BELT, WEST_BELT, T4_WEST_BED):
        raised(q_, lawnm, z=.08, k=.18, zk=.12)
    # 2 flush circular concrete manhole covers in the Motto Stone island lawn (p07_02)
    for mx_, my_ in ((-54.8, -350.2), (-49.4, -356.6)):
        ring = np.linspace(0, 2 * math.pi, 20, endpoint=False)
        m.face([(mx_ + .52 * math.cos(t), my_ + .52 * math.sin(t), .088) for t in ring], E.granite)
        m.face([(mx_ + .36 * math.cos(t), my_ + .36 * math.sin(t), .093) for t in ring], mh)

    # Shrub planter against the east end of Teaching3_N, across the lane from the stone (far right of p07_02)
    north_planter = [(-72.6, -349.6), (-64.6, -341.2), (-64.6, -344.6), (-70.2, -350.4)]
    raised(north_planter, lawnm, z=.08, k=.15, zk=.12)
    t3_nbed = rc(-91., -75., -357.2, -353.5); raised(t3_nbed, lawnm, z=.08, k=.15, zk=.12)      # bed along the north wing (p07_02 far right, BV1Ke4y1s7Bp 00:56)
    # Beds around the Geology lecture hall and beside the entrance (BV16G4y1Z7oD_0130)
    geo_bed = [(-18., -373.2), (-17.6, -364.8), (-26.5, -363.6), (-36.0, -365.2), (-44.0, -370.8), (-49.0, -378.0), (-51.4, -387.5), (-46.5, -391.5), (-34., -384.), (-26., -376.)]
    geo_bed2 = rc(-18.6, -4.4, -386.4, -380.2)
    raised(geo_bed, lawnm); raised(geo_bed2, lawnm)

    # Narrow raised bamboo planting strip right against the base of Teaching3_S east facade (p07_02)
    bamb_bed = rc(-98.8, -82.4, -412.5, -410.7)
    raised(bamb_bed, soil, z=.12, k=.12, zk=.18)

    # Hedge bed under the class-room windows of the south wing (p01_08)
    t4_lawn = campus_t4.SOUTH_BED
    raised(t4_lawn, lawnm, z=.10, k=.16, zk=.14)

    # Stepped red/orange floral display block in center of Teaching4 forecourt (p01_08!)
    fx, fy = 18.5, -355.
    m.box(fx - 1.1, fx + 1.1, fy - 2.5, fy + 2.5, -.02, .55, M['t4flor'], M['t4flor2'])
    m.box(fx - .8, fx + .8, fy - .7, fy + .7, .55, 1.15, M['t4flor'], M['t4flor2'])

    # Green plastic traffic cones/bollards along edge of Teaching3 forecourt (p07_02)
    for cx_, cy_ in ((-73.7, -366.0), (-73.7, -372.6), (-73.7, -379.2), (-73.7, -386.6)):
        m.cyl(cx_, cy_, .18, .18, -.02, .05, M['coneg'], 12)
        m.cyl(cx_, cy_, .12, .05, .05, .68, M['coneg'], 12)
        m.cyl(cx_, cy_, .09, .075, .40, .54, M['fr'], 12)

    # White CCTV dome-camera pole right beside the Motto Stone island tip (p07_02 foreground!)
    px_, py_ = -57.4, -351.4
    m.cyl(px_, py_, .09, .065, .06, 4.45, M['fr'], 12)
    m.box(px_ - .14, px_ + .14, py_ - .14, py_ + .14, .06, .35, M['fr'])
    # Curved arm extending west toward forecourt + hanging dome camera
    m.tube((px_, py_, 4.15), (px_ - .95, py_ - .15, 4.55), .032, M['fr'], 8)
    m.tube((px_ - .95, py_ - .15, 4.55), (px_ - 1.35, py_ - .20, 4.28), .030, M['fr'], 8)
    m.cyl(px_ - 1.35, py_ - .20, .14, .14, 4.12, 4.30, M['fr'], 16)
    m.ball(px_ - 1.35, py_ - .20, 4.12, .12, M['fd'], 14)

    # Red-framed campus notice board SW of the Motto Stone island (p07_02 background-left of stone)
    nb_x, nb_y = -47.2, -396.5
    for dy in (-2.0, 2.0):
        m.cyl(nb_x, nb_y + dy, .05, .05, -.02, 2.35, E.red, 8)
    m.box(nb_x - .08, nb_x + .08, nb_y - 1.95, nb_y + 1.95, .75, 2.15, M['ac'], bottom=True)
    m.box(nb_x - .09, nb_x + .09, nb_y - 1.80, nb_y + 1.80, .85, 2.05, M['fr'])
    m.box(nb_x - .35, nb_x + .35, nb_y - 2.25, nb_y + 2.25, 2.32, 2.44, E.red, bottom=True)

    # Slender bamboo culms along Teaching3_S base bed (organic leaf tufts added below via E.SH/E.BU)
    for by in np.arange(-410.8, -384.6, .48):
        bx = -69.1 + u(-.48, .48)
        bh = u(2.3, 3.9); bx, by_ = -98. + (by + 410.8) * .58, -411.6 + (bx + 69.1)
        m.tube((bx, by_, .10), (bx + u(-.18, .18), by_ + u(-.18, .18), bh), .020, M['bambst'], 5)

    # Organic rose blossom clusters scattered over the SE rose bushes on Motto Stone island (p07_02)
    for rx, ry, rs in ((-46.2, -349.4, .85), (-44.9, -350.6, .82), (-46.4, -351.4, .75), (-43.8, -349.2, .78)):
        for _ in range(16):
            ang = u(0, 6.283); rr_ = u(.15, .72 * rs); zz_ = u(.35, .95 * rs)
            m.ball(rx + rr_ * math.cos(ang), ry + rr_ * math.sin(ang), .08 + zz_, u(.055, .095), M['rosefl'], 8)

    m.build(cS)

    # ---- Sculpted landmarks ----
    _motto_stone(E, M, cS)
    _asphalt_specimen(E, M, cS)

    # ---- Clear general-pass instances from campus_s that collide with our new buildings, roads or plazas ----
    paved_zones = [road_entry, road_north, plaza_loop, road_south_ns, road_t4_geo, t4_west,
                   t3_forecourt, t3_lane, t3_path, t3_nbed, t4_forecourt, geo_north_walk, MOTTO_ISLAND, NORTH_GARDEN, TREE_BELT, WEST_BELT, north_planter, bamb_bed, t4_lawn, geo_bed, geo_bed2, geo_court]
    near_tree = [inset(f, -4.6) for f in FOOT]
    tight_b = [inset(f, -.8) for f in FOOT]
    # Also keep sightline corridor from Campus_Teaching3 & Campus_MottoStone clean
    sight_clear = [(-60., -368.), (-14., -368.), (-14., -338.), (-60., -338.)]
    n_rem = 0
    for o in list(cV.objects) + list(cS.objects):
        if o.type != 'MESH' or o.data.users < 2:
            continue
        x, y = o.location[:2]
        if not (-165. < x < 135. and -465. < y < -297.):
            continue
        is_tree = o.data.name[0] == 'C' and o.data.name[1:2].isupper()
        if (any(inside((x, y), q) for q in paved_zones)
                or any(inside((x, y), f) for f in (near_tree if is_tree else tight_b))
                or (is_tree and inside((x, y), sight_clear))):
            bpy.data.objects.remove(o)
            n_rem += 1
    # Also resolve any overly close (<1.2m) general-pass tree pairs in the south teaching zone (e.g. near y=-300)
    south_trees = [o for o in cV.objects if o.type == 'MESH' and o.data.users > 1
                   and o.data.name[0] == 'C' and o.data.name[1:2].isupper()
                   and -165. < o.location.x < 135. and -465. < o.location.y < -296.]
    removed_ids = set()
    for i, a in enumerate(south_trees):
        if id(a) in removed_ids:
            continue
        for b in south_trees[i + 1:]:
            if id(b) in removed_ids:
                continue
            if math.hypot(a.location.x - b.location.x, a.location.y - b.location.y) < 1.2:
                bpy.data.objects.remove(b)
                removed_ids.add(id(b))
                n_rem += 1
    print('south teaching zone: %d general instances replaced' % n_rem)

    # ---- Planting: Motto Stone Island, Teaching 3/4/Geology greenery ----
    GK, GG, BR, PL, CO, MP = (protos[k] for k in ('GK', 'GG', 'BR', 'PL', 'CO', 'MP'))
    tree = lambda me, x, y, sc, z=.0: inst(me, cV, x, y, z, 1, rz=u(0, 6.28), sc=(sc, sc, sc * u(.95, 1.06)))
    bush = lambda x, y, sc, z=.06: inst(E.BU[int(RT3.integers(len(E.BU)))], cV, x, y, z, 1, rz=u(0, 6.28), sc=(sc, sc, sc))
    shrub = lambda x, y, sc, z=.06: inst(E.SH[int(RT3.integers(len(E.SH)))], cV, x, y, z, 1, rz=u(0, 6.28), sc=(sc, sc, sc))

    # Grass tufts on Motto Stone island & Teaching4 lawn (inset cleanly from curb, growing right up to boulder base)
    for poly_g, zg, ins_m in ((MOTTO_ISLAND, .08, .55), (t4_lawn, .10, .35), (NORTH_GARDEN, .08, .55), (T4_WEST_BED, .08, .5)):
        q_in = inset(ccw(poly_g), ins_m)
        xs = [p[0] for p in q_in]; ys = [p[1] for p in q_in]
        for gx in np.arange(min(xs) + .4, max(xs), .95):
            for gy in np.arange(min(ys) + .4, max(ys), .95):
                if inside((gx, gy), q_in) and math.hypot(gx - MOTTO_POS[0], gy - MOTTO_POS[1]) > .85 and math.hypot(gx - ASPHALT_POS[0], gy - ASPHALT_POS[1]) > 2.:
                    inst(E.GP[int(RT3.integers(len(E.GP)))], cV, gx, gy, zg, 1,
                         rz=int(RT3.integers(4)) * math.pi / 2, sc=(.5, .5, u(.55, .85)))

    # 3 young ginkgo trees on Motto Stone green island (behind/flanking stone, matching p07_02!)
    for tx, ty, sc, idx in ((-47.6, -357.0, .56, 0), (-52.6, -359.6, .52, 1), (-42.4, -353.2, .58, 2), (-37.0, -350.8, .60, 0), (-24.0, -351.6, .56, 1)):
        tree(GK[idx % len(GK)], tx, ty, sc, .06)
    # Organic rounded green rose bushes on SE corner of Motto Stone island (blossoms built in mesh above)
    for rx, ry, rs in ((-46.2, -349.4, 1.05), (-44.9, -350.6, .98), (-46.4, -351.4, .90), (-43.8, -349.2, .92)):
        bush(rx, ry, rs, .08)
    # Organic bamboo-like tall slender foliage clusters along Teaching3_S base bed (replaces blocky cubes!)
    for by in np.arange(-410.5, -385.0, 1.35):
        inst(E.SH[int(RT3.integers(len(E.SH)))], cV, *(lambda e: (-98. + (by + 410.5) * .59, -411.6 + e))(u(-.25, .25)), .12, 1,
             rz=u(0, 6.28), sc=(u(.55, .75), u(.55, .75), u(1.35, 1.95)))
    # Small green shrubs near island north tip
    for sx, sy, ss in ((-55.6, -353.6, .95), (-55.2, -355.4, .85), (-53.6, -365.6, .75)):
        bush(sx, sy, ss, .08)

    # Dense clipped shrubs in the north forecourt planter (far-right of p07_02!)
    for px_s, py_s, ps in ((-70.6, -349.2, .95), (-68.2, -346.9, .95), (-65.8, -343.6, .9)):
        bush(px_s, py_s, ps, .08)

    for k in range(9): f = (k + .5) / 9; shrub_z = (1.15, 1.75, 2.35)[k // 3]; inst(E.BU[k % len(E.BU)], cV, -95.4 - 9.4 * f, -372.3 + 3.55 * f, shrub_z - .02, 1, rz=k * 1.7, sc=(.72, .72, .62))
    for k in range(5): inst(E.BU[k % len(E.BU)], cV, -89.6 + 3.2 * k, -355.4, .06, 1, rz=k * 2.1, sc=(.95, .95, .95))
    # Row trees along south campus avenues (generous >6.0m wall clearance -> zero CROWN IN WALL)
    ave_trees = [
        (-17.5, -309.6, GK, .80), (-25.5, -309.2, GG, .80), (-33.5, -310.0, GK, .80),
        (-41.5, -309.4, PL, .76), (-49.0, -309.8, BR, .72), (13.6, -333., GK, .50),
        (-70.0, -309.6, BR, .78), (-79.0, -309.2, GK, .82), (-102.0, -309.8, PL, .85), (-126.0, -309.4, GK, .85),
        (-36.0, -424., BR, .85), (-36.0, -438., PL, .85), (-58.7, -430., GK, .62), (-58.7, -444., BR, .62),
        (72.0, -366., GK, .85), (72.0, -350., BR, .85), (72.0, -340., GK, .85),
    ]
    for tx, ty, grp, sc in ave_trees:
        if not any(inside((tx, ty), f) for f in near_tree):
            tree(grp[int(RT3.integers(len(grp)))], tx, ty, sc, -.05)

    # Clipped hedges along north road border & Teaching4 forecourt west edge
    s_rs = campus_s.RS.bit_generator.state
    hedge(E, cV, -53.6, -324.3, -15.2, -324.3, .8, .55, None, .06)
    hedge(E, cV, 20., -372.6, 32., -372.6, .85, .60, None, -.02)
    campus_s.RS.bit_generator.state = s_rs

    # ---- Lamps, Cars & Bicycles ----
    me = bpy.data.meshes
    ST, GL, BN = me['LampStreet'], me['LampGarden'], me['Bench2']
    # Dark-charcoal flat-cap garden lamp right at Motto Stone island tip (p07_02!) + forecourt lamps
    for lx, ly, lz in ((-56.4, -349.4, .08), (-20.6, -354.6, .08), (18.5, -344.0, -.02),
                       (18.5, -366.0, -.02), (-16.0, -333.0, .08)):
        inst(GL, cS, lx, ly, lz, 1, rz=0., sc=(1, 1, 1))
    # Street lamps along main drives
    for lx, ly, lr in ((-14.0, -325.5, 0.), (-15.2, -352.6, 0.), (4.8, -324.5, 3.14), (4.8, -352., 3.14),
                       (4.8, -372., 3.14), (34.0, -374.0, -1.57), (64.0, -374.0, -1.57),
                       (-57.0, -408., 0.), (-57.0, -434., 0.)):
        inst(ST, cS, lx, ly, -.04, 1, rz=lr, sc=(1, 1, 1))
    # Benches along Teaching4 forecourt & north Geology walkway
    for bx, by, br in ((-15.2, -379.0, 0.), (-11.8, -379.0, 0.)):
        inst(BN, cS, bx, by, -.02, 1, rz=br, sc=(1, 1, 1))

    # Parked cars on Third Teaching Building forecourt (p07_02! Spaced >= 3.2m so zero CLOSE warnings)
    # Row 1: facing west/SW in front of the grand steps; Row 2: along the south edge facing north/NW
    g3 = np.random.default_rng(303); car_list = []          # double rows running east-west, cars nose north or south (satellite, BV1Ke4y1s7Bp 00:56, BV16G4y1Z7oD_0130)
    for y_, xa, n_, fill in ((-407.6, -96.4, 7, .85), (-394.6, -94.2, 7, .9), (-388.9, -92.6, 6, .8), (-377.2, -91.6, 6, .85), (-371.4, -91.6, 6, .8)):
        for i in range(n_):
            if g3.random() < fill: car_list.append((int(g3.integers(len(cars))), xa + 3.06 * i, y_ + g3.uniform(-.15, .15), math.pi / 2 * (1 if g3.random() < .5 else -1)))
    for ck, cx_, cy_, ca in car_list:
        inst(cars[ck % len(cars)], cS, cx_, cy_, -.018, 1, rz=ca, sc=(1, 1, 1))

    # Bicycles SW of the Motto Stone island (p07_02) and along the Geology north front (p01_08 bottom-right!)
    BK = [o for o in bpy.data.meshes if o.name.startswith('Bicycle')]
    if BK:
        def bikes(x0, y0, ang, n_, z=-.018, pitch=.58):
            for i in range(n_):
                if RT3.random() < .14:
                    continue
                e = i * pitch + RT3.normal(0, .04)
                ob = inst(BK[int(RT3.integers(len(BK)))], cS,
                          x0 + e * math.cos(ang), y0 + e * math.sin(ang), z, 1,
                          rz=ang + math.pi / 2 + .18 + RT3.normal(0, .06), sc=(1, 1, 1))
                ob.rotation_euler[0] = .10 + RT3.normal(0, .02)
        bikes(-46.2, -403.0, math.pi / 2, 14, -.02)
        bikes(14.4, -377.7, 0., 22, -.018)
        bikes(-60.2, -398.0, -math.pi / 2, 10, -.05)

    # Geology beds: ginkgo by the entrance, low shrubs under the curved beam, trees along the lane south of the building (own random stream)
    g = np.random.default_rng(20261227)
    put = lambda me, x, y, sc, z: inst(me, cV, x, y, z, 1, rz=float(g.uniform(0, 6.28)), sc=(sc, sc, sc * float(g.uniform(.94, 1.06))))
    put(GK[0], -13.4, -382.4, .52, .06)
    ring = [campus_geo._on(a, campus_geo.RING1 + .7) for a in np.linspace(campus_geo.A1 - .04, campus_geo.A0 - .03, 15)]
    for x, y in ring + [(-25.6, -365.6), (-23.4, -365.8), (-21.0, -366.0), (-19.6, -367.6), (-19.4, -369.8)]:
        put(E.BU[int(g.integers(len(E.BU)))], x, y, float(g.uniform(.55, .85)), .06)
    # Teaching 4: clipped hedge filling both beds, young ginkgo in the west one, bicycles by the south-west corner (p01_08)
    g4 = np.random.default_rng(404); s_rs = campus_s.RS.bit_generator.state
    for x0, y0, x1, y1, w in ((8.7, -338.6, 8.7, -327.9, 5.2), (12.4, -337.95, 26.6, -337.95, 2.1), (27.9, -365.9, 27.9, -352.2, 4.2)): hedge(E, cV, x0, y0, x1, y1, w, .75, None, .08)
    campus_s.RS.bit_generator.state = s_rs; inst(GK[0], cV, 7.4, -332.6, .08, 1, rz=1., sc=(.42, .42, .42))
    for i in range(16):
        ob = inst(BK[int(g4.integers(len(BK)))], cS, 21.2 + .56 * i + g4.normal(0, .04), -370.4, -.02, 1, rz=math.pi / 2 + .18 + g4.normal(0, .06), sc=(1, 1, 1)); ob.rotation_euler[0] = .10
    # North garden: dense mixed trees (satellite, p01_08), kept clear of the specimen, of the lane and of the p07_02 view line
    pts, view = [], [(-49., -345.), (-49., -336.), (-39., -336.), (-39., -345.)]
    q_in = inset(NORTH_GARDEN if ccw(NORTH_GARDEN) is NORTH_GARDEN else NORTH_GARDEN[::-1], 2.6)
    for _ in range(900):
        x, y = float(g.uniform(-54., -15.)), float(g.uniform(-341., -324.))
        if len(pts) < 17 and inside((x, y), q_in) and not inside((x, y), view) and math.dist((x, y), ASPHALT_POS) > 5.6 and all(math.dist((x, y), p) > 5.6 for p in pts):
            pts.append((x, y)); grp = (GK, BR, GG, PL, BR, MP)[int(g.integers(6))]; put(grp[int(g.integers(len(grp)))], x, y, float(g.uniform(.55, .78)), .06)
    for x in np.arange(30., 88., 7.2):
        put((BR if g.random() < .5 else GK)[0], x + float(g.uniform(-.8, .8)), -424.4, float(g.uniform(.42, .55)), -.05)


# ================================================================ 5. Cameras (all prefixed Campus_)
def cameras(E):
    look = E.look
    C = bpy.data.objects
    # 1. Main Teaching 3 + Motto Stone perspective (matches p07_02 framing!)
    look('Campus_Teaching3', (-50.2, -338.1, 5.7), (-67.21, -384.95, 3.13), 24.8, (1600, 900))         # pose solved from p07_02
    look('Campus_Teaching3Hall', (-52.0, -372.5, 9.5), (-112.0, -392.0, 9.0), 27, (1600, 900))
    look('Campus_Teaching3Deck', (-127.6, -391.0, 15.6), (-126.6, -353.5, 15.6), 22, (1600, 900))      # roof terrace (BV16G4y1Z7oD 01:59)
    # 2. Campus Motto Stone close/medium view with Teaching 3 curved glass hall & skybridge behind (matches p06_00!)
    look('Campus_MottoStone', (-48.1, -344.6, 1.32), (-52.0, -351.8, 1.12), 48, (1500, 1000))
    # 3. Elevated overview of the entire South Teaching Zone
    look('Campus_Teaching3Air', (-12.0, -308.0, 68.0), (-45.0, -386.0, 6.0), 26, (1600, 1000))
    # 4. Elevated Fourth Teaching Building + Geology + Main Towers view (inspired by p01_08)
    look('Campus_Teaching4', (-44.0, -342.0, 24.5), (36.0, -350.0, 11.0), 26, (1500, 1000))
    # 5. Geology Building: north front from the court, and the two solved drone positions (BV16G4y1Z7oD_0130, BV1Ke4y1s7Bp_0062)
    look('Campus_Geology', (-12.0, -343.0, 1.7), (11.2, -384.8, 16.3), 17, (1500, 1000))
    look('Campus_GeologyAir', (72.6, -295.4, 74.5), (22.4, -372.4, 35.1), 27.9, (1600, 900))
    look('Campus_GeologySouth', (20.1, -481.2, 72.9), (8.6, -390.0, 33.5), 26.4, (1600, 900))
    for k, v in (('Campus_Teaching3', .45), ('Campus_Teaching3Hall', .15), ('Campus_Teaching3Deck', -.55), ('Campus_MottoStone', .35), ('Campus_Teaching3Air', .15),
                 ('Campus_Teaching4', .25), ('Campus_Geology', .80), ('Campus_GeologyAir', .30), ('Campus_GeologySouth', -.25)):
        C[k]['ev'] = v
