# Zone 1 detailed architecture and campus landmarks: North Gate (guardian lions,
# sloped black-gold granite name wall, curved wing gatehouses, steel-truss canopies,
# extensive white traffic divider guardrails), South Gate 2, East Gate, perimeter
# fence dwarf-wall base, Gym East burgundy curved pergola, Mengxi Yuan (Shen Kuo
# bronze statue, slanted white marble stele, red granite slab benches, tulip beds),
# I love CUP 3D landmark, and Fitness Hall south parking curb stops / bollards.
#
# TRUE metres, scene frame (+X east, +Y campus north, z=0 ground plane).
# References: p07_03.jpg, p02_04.jpg, p13_01.png, p13_03.png, p00_07.jpg,
#             p12_10.jpg, p12_14.jpg, p02_05.jpg, p01_14.jpg.
import bpy, math, os
import numpy as np
from kit2 import *
from kit2 import _nt, _n, _noise, _mul, _map
from kit import inst, line
from campus_b import rc, inset, inside

RZ1 = np.random.default_rng(202611)

# Adjustable landmark placements (update here if survey refines exact corner)
MENGXI_POS = (44.0, -24.5)
MENGXI_YAW = math.radians(215)
MENGXI_NEW, MENGXI_TURN = (51.6, -38.4), math.radians(-74.)      # true place, in the garden east of the library (BV1eu4y1B77N 00:47-00:53, p12_14). Built at the old place, moved by campus_gd.mengxi()
ILOVECUP_POS = (-35.2, -137.0)
ILOVECUP_YAW = math.radians(-82)

# Exact 8 CampusFence segments matching campus_s.py
FENCE_SEGS = (
    ((-240.0, 166.4), (-27.0, 168.2)),
    ((28.0, 168.6), (161.14, 169.856)), ((168.86, 169.929), (240.0, 170.6)),
    ((244.6, 168.0), (244.6, -125.6)),
    ((244.6, -163.6), (238.9, -274.7)),
    ((-20.0, -281.5), (-236.0, -281.5)),
    ((22.0, -281.5), (101.0, -278.3)),
    ((110.0, -278.0), (199.0, -275.5)),
    ((204.5, -275.4), (236.0, -274.7)),
)

# Register landmark footprints immediately for check_placement.py / callers
def _xf2(pos, yaw, lx, ly):
    c, s = math.cos(yaw), math.sin(yaw)
    return (pos[0] + lx * c - ly * s, pos[1] + lx * s + ly * c)

def _xf3(pos, yaw, lx, ly, lz):
    c, s = math.cos(yaw), math.sin(yaw)
    return (pos[0] + lx * c - ly * s, pos[1] + lx * s + ly * c, lz)

FOOT = [
    [_xf2(MENGXI_NEW, MENGXI_TURN, x, y) for x, y in ((-2.6, -0.8), (3.0, -0.8), (3.0, 2.1), (-2.6, 2.1))],
    [_xf2(ILOVECUP_POS, ILOVECUP_YAW, x, y) for x, y in ((-3.8, -0.55), (3.8, -0.55), (3.8, 0.65), (-3.8, 0.65))],
]

# ---------------------------------------------------------------- helpers & materials
def _font(name='STXINGKA.TTF'):
    for cand in (name, 'simhei.ttf', 'simkai.ttf', 'arialbd.ttf'):
        p = os.path.join(r'C:\Windows\Fonts', cand)
        if os.path.exists(p):
            return bpy.data.fonts.load(p, check_existing=True)
    return None

def _text(E, body, size, mat, coll, loc, rot, ext=.03, bevel=.004, font='STXINGKA.TTF', space=1.0, name=None):
    ob = E.text(body, size, mat, coll, ext)
    if name:
        ob.name = name
    ob.data.bevel_depth = bevel
    ob.data.space_character = space
    f = _font(font)
    if f:
        ob.data.font = f
    ob.location = loc
    ob.rotation_euler = rot
    return ob

def _mats(M):
    """Create all Zone 1 materials idempotently with unique Z1_ names."""
    if 'z1_ready' in M:
        return M

    # North Gate lion marble: warm pale-grey carved marble with dark crevice AO via Pointiness
    lm, nt, bs = _nt('Z1_LionMarble')
    if nt is not None:
        N, L = nt.nodes, nt.links
        g = _n(N, 'NewGeometry')
        rp = _n(N, 'ValToRGB')
        el = rp.color_ramp.elements
        el[0].position = 0.44; el[0].color = (0.31, 0.305, 0.285, 1)
        el[1].position = 0.56; el[1].color = (0.64, 0.625, 0.585, 1)
        m_el = el.new(0.50); m_el.color = (0.52, 0.505, 0.475, 1)
        L.new(g.outputs['Pointiness'], rp.inputs[0])
        nz = _noise(N, L, g.outputs['Position'], 2.4, 8, 0.62)
        vein = _noise(N, L, g.outputs['Position'], 0.9, 6, 0.55)
        col = _mul(N, L, rp.outputs[0], _map(N, L, nz, 0.28, 0.72, 0.78, 1.12))
        col = _mul(N, L, col, _map(N, L, vein, 0.35, 0.65, 0.88, 1.06))
        L.new(col, bs.inputs['Base Color'])
        L.new(_map(N, L, nz, 0.3, 0.7, 0.38, 0.58), bs.inputs['Roughness'])
        bp = _n(N, 'Bump'); bp.inputs['Strength'].default_value = 0.16; bp.inputs['Distance'].default_value = 0.015
        L.new(nz, bp.inputs['Height']); L.new(bp.outputs['Normal'], bs.inputs['Normal'])
    M['z1_lion'] = lm

    # Black-gold granite sloped name wall (polished, crisp sky reflection)
    bg, nt, bs = _nt('Z1_BlackGoldGranite')
    if nt is not None:
        N, L = nt.nodes, nt.links
        g = _n(N, 'NewGeometry')
        n1 = _noise(N, L, g.outputs['Position'], 8.0, 6, 0.65)
        n2 = _noise(N, L, g.outputs['Position'], 26.0, 4, 0.72)
        rp = _n(N, 'ValToRGB')
        el = rp.color_ramp.elements
        el[0].position = 0.0; el[0].color = (0.016, 0.020, 0.028, 1)
        el[1].position = 0.76; el[1].color = (0.045, 0.048, 0.056, 1)
        g_el = el.new(0.84); g_el.color = (0.28, 0.21, 0.10, 1)
        L.new(n2, rp.inputs[0])
        col = _mul(N, L, rp.outputs[0], _map(N, L, n1, 0.3, 0.7, 0.72, 1.25))
        L.new(col, bs.inputs['Base Color'])
        setp(bs, rough=0.14, metal=0.12, coat=0.78)
        bs.inputs['Coat Roughness'].default_value = 0.04
    M['z1_bkgran'] = bg

    # Gatehouse cladding & curved blue-grey metallic wing roof
    M['z1_gpanel'] = mat_tile('Z1_GatePanel', (.44, .455, .475), (.405, .42, .44), (.16, .17, .185),
                              1.25, 0.85, .012, .38, streak=.05, blotch=.08, speck=.04)
    M['z1_gwing'] = mat_tile('Z1_GateWingMetal', (.31, .39, .47), (.28, .36, .44), (.10, .13, .16),
                             1.15, 0.90, .014, .28, streak=.04, blotch=.05, speck=.03)
    M['z1_gwing'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0.55
    M['z1_gsoff'] = mat_plain('Z1_GateSoffit', (.10, .11, .125), .45, .45, var=.06)
    M['z1_gsteel'] = mat_plain('Z1_GateSteel', (.58, .59, .60), .30, .72, var=.05)
    M['z1_gdark'] = mat_plain('Z1_GateDarkSteel', (.045, .048, .054), .38, .65, var=.05)
    M['z1_notice_b'] = mat_plain('Z1_NoticeBlue', (.015, .13, .46), .38, var=.04)

    # Traffic divider guardrails, orange reflective bands, rubber base, speed bumps
    M['z1_rail_w'] = mat_plain('Z1_RailWhite', (.78, .79, .78), .28, .12, var=.03, coat=.35)
    M['z1_rail_o'] = mat_plain('Z1_ReflectOrange', (.86, .20, .025), .24, .05, var=.02, coat=.65)
    M['z1_rail_r'] = mat_plain('Z1_BarrierRed', (.66, .028, .025), .30, .05, var=.03, coat=.5)
    M['z1_rubber'] = mat_plain('Z1_RubberBlack', (.022, .023, .025), .85, var=.06)
    M['z1_bump_y'] = mat_plain('Z1_SpeedBumpYellow', (.78, .52, .03), .55, var=.08)
    M['z1_cab_y'] = mat_plain('Z1_BarrierCabinet', (.74, .46, .04), .35, .15, var=.05, coat=.35)
    M['z1_gate_grn'] = mat_plain('Z1_AccordionGreen', (.032, .185, .085), .45, .35, var=.05)
    M['z1_uplight'] = mat_emit('Z1_UplightEmit', (1.0, .93, .78), 2.4)

    # Fence masonry dwarf wall & stone coping
    M['z1_fence_wall'] = mat_tile('Z1_FenceDwarfWall', (.39, .385, .368), (.35, .345, .33), (.18, .175, .165),
                                  0.60, 0.25, .009, .72, offset=.5, streak=.08, blotch=.14, speck=.06)
    M['z1_fence_cap'] = mat_plain('Z1_FenceCap', (.47, .458, .432), .58, var=.08, scale=1.4, bump=.1, bscale=40)

    # Gym East burgundy pergola & flagstone
    M['z1_burg'] = mat_plain('Z1_Burgundy', (.20, .026, .020), .44, .05, var=.08, scale=1.8, bump=.08, bscale=35, coat=.16)
    M['z1_flag'] = mat_tile('Z1_Flagstone', (.34, .342, .336), (.285, .288, .282), (.13, .13, .125),
                            0.55, 0.38, .016, .68, offset=.5, streak=0, blotch=.18, speck=.08, relief=.35)

    # Mengxi Yuan: weathered slate-blue patinated cast bronze (AO + Pointiness + fine clay texture)
    sb, nt, bs = _nt('Z1_ShenBronze')
    if nt is not None:
        N, L = nt.nodes, nt.links
        g = _n(N, 'NewGeometry')
        ao = _n(N, 'AmbientOcclusion'); ao.samples = 4; ao.only_local = True; ao.inputs['Distance'].default_value = 0.28
        # Blend AO with Pointiness so drapery crevices go deep bronze-charcoal & ridges catch slate-blue patina
        mix_f = N.new('ShaderNodeMix'); mix_f.data_type = 'FLOAT'
        mix_f.inputs['Factor'].default_value = 0.42
        L.new(ao.outputs['AO'], mix_f.inputs['A'])
        L.new(_map(N, L, g.outputs['Pointiness'], 0.44, 0.56, 0.0, 1.0), mix_f.inputs['B'])
        rp = _n(N, 'ValToRGB')
        el = rp.color_ramp.elements
        el[0].position = 0.20; el[0].color = (0.018, 0.032, 0.042, 1)
        el[1].position = 0.84; el[1].color = (0.235, 0.310, 0.345, 1)
        m_el = el.new(0.52); m_el.color = (0.095, 0.162, 0.195, 1)
        L.new(mix_f.outputs['Result'], rp.inputs[0])
        nz = _noise(N, L, g.outputs['Position'], 7.5, 8, 0.65)
        nz_fine = _noise(N, L, g.outputs['Position'], 34.0, 6, 0.72)
        L.new(_mul(N, L, rp.outputs[0], _map(N, L, nz, 0.26, 0.74, 0.74, 1.22)), bs.inputs['Base Color'])
        L.new(_map(N, L, nz_fine, 0.25, 0.75, 0.46, 0.68), bs.inputs['Roughness'])
        bp = _n(N, 'Bump'); bp.inputs['Strength'].default_value = 0.32; bp.inputs['Distance'].default_value = 0.012
        L.new(nz_fine, bp.inputs['Height']); L.new(bp.outputs['Normal'], bs.inputs['Normal'])
        setp(bs, metal=0.56)
    M['z1_shen_br'] = sb
    M['z1_shen_plinth'] = mat_plain('Z1_ShenBronzePlinth', (.048, .068, .080), .36, .62, var=.07)

    wm, nt, bs = _nt('Z1_WhiteMarble')
    if nt is not None:
        N, L = nt.nodes, nt.links
        g = _n(N, 'NewGeometry')
        vein = _noise(N, L, g.outputs['Position'], 1.6, 7, 0.58)
        rp = _n(N, 'ValToRGB')
        el = rp.color_ramp.elements
        el[0].position = 0.30; el[0].color = (0.68, 0.70, 0.72, 1)
        el[1].position = 0.68; el[1].color = (0.90, 0.91, 0.92, 1)
        L.new(vein, rp.inputs[0])
        L.new(rp.outputs[0], bs.inputs['Base Color'])
        bp = _n(N, 'Bump'); bp.inputs['Strength'].default_value = 0.07; bp.inputs['Distance'].default_value = 0.008
        L.new(vein, bp.inputs['Height']); L.new(bp.outputs['Normal'], bs.inputs['Normal'])
        setp(bs, rough=0.36, coat=0.14)
    M['z1_wmarble'] = wm
    M['z1_ink'] = mat_plain('Z1_SteleInk', (.12, .128, .136), .72, var=.06)
    M['z1_seal'] = mat_plain('Z1_SteleSeal', (.56, .035, .025), .60, var=.05)
    M['z1_gran_rough'] = mat_plain('Z1_RoughGranite', (.56, .58, .60), .82, var=.20, scale=7.5, bump=.52, bscale=38)
    M['z1_taihu'] = mat_plain('Z1_TaihuRock', (.34, .28, .20), .86, var=.26, scale=4.2, bump=.55, bscale=24)
    M['z1_hosta'] = mat_leaf('Z1_HostaLeaf', (.045, .145, .022), (.18, .32, .048), .40)

    rg, nt, bs = _nt('Z1_RedGranite')
    if nt is not None:
        N, L = nt.nodes, nt.links
        g = _n(N, 'NewGeometry')
        sp1 = _noise(N, L, g.outputs['Position'], 38.0, 4, 0.75)
        sp2 = _noise(N, L, g.outputs['Position'], 110.0, 3, 0.80)
        rp = _n(N, 'ValToRGB')
        el = rp.color_ramp.elements
        el[0].position = 0.25; el[0].color = (0.14, 0.042, 0.032, 1)
        el[1].position = 0.72; el[1].color = (0.48, 0.21, 0.16, 1)
        m_el = el.new(0.50); m_el.color = (0.31, 0.115, 0.088, 1)
        L.new(sp1, rp.inputs[0])
        L.new(_mul(N, L, rp.outputs[0], _map(N, L, sp2, 0.3, 0.7, 0.82, 1.18)), bs.inputs['Base Color'])
        setp(bs, rough=0.18, coat=0.68)
        bs.inputs['Coat Roughness'].default_value = 0.05
    M['z1_redgran'] = rg

    M['z1_step_st'] = mat_plain('Z1_StepStone', (.30, .31, .305), .76, var=.16, scale=3.5, bump=.25, bscale=45)
    M['z1_stem'] = mat_plain('Z1_TulipStem', (.055, .145, .028), .62, var=.12, scale=12)
    M['z1_tulip_o'] = mat_plain('Z1_TulipOrange', (.82, .20, .02), .42, var=.12, scale=18)
    M['z1_tulip_m'] = mat_plain('Z1_TulipMagenta', (.66, .035, .24), .42, var=.12, scale=18)

    # I love CUP landmark
    M['z1_cup_red'] = mat_plain('Z1_LandmarkRed', (.58, .020, .018), .26, .04, var=.03, coat=.62)
    M['z1_cup_heart'] = mat_plain('Z1_HeartRed', (.66, .015, .015), .14, .06, var=.02, coat=.88)
    M['z1_cup_w'] = mat_plain('Z1_LandmarkWhite', (.84, .85, .84), .24, .05, var=.02, coat=.48)

    M['z1_ready'] = True
    return M

# ---------------------------------------------------------------- geometry primitives
def _mb_loft(mb, rings, mat, cap0=True, cap1=True, close_ring=True):
    """Connect sequence of vertex rings (each list of (x,y,z)) with quads."""
    nr = len(rings)
    n = len(rings[0])
    for i in range(nr - 1):
        r0, r1 = rings[i], rings[i + 1]
        lim = n if close_ring else n - 1
        for j in range(lim):
            k = (j + 1) % n
            mb.face([r0[j], r0[k], r1[k], r1[j]], mat)
    if cap0 and close_ring and n >= 3:
        mb.face(list(rings[0][::-1]), mat)
    if cap1 and close_ring and n >= 3:
        mb.face(list(rings[-1]), mat)

def _ell_ring(cx, cy, cz, rx, ry, n=16, twist=0.0, squash_y=1.0, lobe=0.0, lobe_n=6, lobe_ph=0.0):
    pts = []
    for i in range(n):
        a = 2.0 * math.pi * i / n + twist
        rm = 1.0 + lobe * math.cos(lobe_n * a + lobe_ph)
        x = cx + rx * rm * math.cos(a)
        y = cy + ry * rm * math.sin(a) * (squash_y if math.sin(a) < 0 else 1.0)
        pts.append((x, y, cz))
    return pts

def _mb_ellipsoid(mb, cx, cy, cz, rx, ry, rz, mat, nu=14, nv=9):
    rings = []
    for j in range(1, nv):
        ph = -math.pi / 2 + math.pi * j / nv
        cph, sph = math.cos(ph), math.sin(ph)
        rings.append([(cx + rx * cph * math.cos(2 * math.pi * i / nu),
                       cy + ry * cph * math.sin(2 * math.pi * i / nu),
                       cz + rz * sph) for i in range(nu)])
    _mb_loft(mb, rings, mat, cap0=False, cap1=False)
    bp = (cx, cy, cz - rz)
    tp = (cx, cy, cz + rz)
    r0, r1 = rings[0], rings[-1]
    for i in range(nu):
        k = (i + 1) % nu
        mb.face([bp, r0[k], r0[i]], mat)
        mb.face([tp, r1[i], r1[k]], mat)

def _guardrail(mb, a, b, M, post_step=2.6, picket_step=0.14, h=1.08, rubber=True, orange_posts=True):
    """White steel traffic divider guardrail matching p07_03.jpg:
    weighted black rubber bases, orange reflective post bands, twin rails, dense pickets."""
    a, b = np.array(a, float), np.array(b, float)
    L = float(np.linalg.norm(b - a))
    if L < 0.25:
        return
    u = (b - a) / L
    n = np.array([u[1], -u[0]])
    T = lambda s, w, z: (a[0] + u[0] * s + n[0] * w, a[1] + u[1] * s + n[1] * w, z)

    wm, om, rm = M['z1_rail_w'], M['z1_rail_o'], M['z1_rubber']
    # Horizontal top/mid/bottom rails
    for z, r in ((h - 0.14, 0.028), (0.22, 0.024)):
        mb.tube(T(0, 0, z), T(L, 0, z), r, wm, 6)
    mb.box(0.0, L, -0.024, 0.024, h - 0.165, h - 0.115, wm, X=T, bottom=True)

    # Dense vertical pickets (flat rectangular bars casting crisp striped shadows)
    npk = max(1, int(L / picket_step))
    for i in range(1, npk):
        s = L * i / npk
        mb.box(s - 0.011, s + 0.011, -0.015, 0.015, 0.22, h - 0.14, wm, X=T)

    # Main vertical posts with weighted black rubber base & orange reflective top collar
    npst = max(1, int(round(L / post_step)))
    for i in range(npst + 1):
        s = L * i / npst
        px, py = a[0] + u[0] * s, a[1] + u[1] * s
        if rubber:
            mb.box(s - 0.14, s + 0.14, -0.19, 0.19, 0.0, 0.11, rm, X=T, bottom=True)
            mb.box(s - 0.11, s + 0.11, -0.14, 0.14, 0.11, 0.145, rm, X=T)
        mb.cyl(px, py, 0.044, 0.044, 0.10 if rubber else 0.0, h, wm, 12)
        if orange_posts:
            mb.cyl(px, py, 0.047, 0.047, h - 0.24, h - 0.08, om, 12, cap=False)
        mb.cyl(px, py, 0.048, 0.036, h, h + 0.045, wm, 12)

def _barrier_arm(mb, x, y, yaw, arm_len, M, raised=False):
    """Automatic barrier gate cabinet + red/white striped rectangular boom arm."""
    c, s = math.cos(yaw), math.sin(yaw)
    T = lambda lx, ly, lz: (x + lx * c - ly * s, y + lx * s + ly * c, lz)
    # Concrete plinth + yellow cabinet + dark top cap
    mb.box(-0.24, 0.24, -0.22, 0.22, 0.0, 0.08, M['z1_fence_cap'], X=T)
    mb.box(-0.18, 0.18, -0.16, 0.16, 0.08, 0.96, M['z1_cab_y'], X=T)
    mb.box(-0.19, 0.19, -0.17, 0.17, 0.96, 1.04, M['z1_gdark'], X=T)
    mb.cyl(*T(0.0, -0.17, 0.80)[:2], 0.06, 0.06, 0.74, 0.86, M['z1_gdark'], 10)
    # Striped boom arm extending along +lx (pitched up if raised)
    nseg = max(4, int(round(arm_len / 0.45)))
    ang = math.radians(68 if raised else 0)
    ca, sa = math.cos(ang), math.sin(ang)
    for k in range(nseg):
        u0 = 0.12 + (arm_len - 0.12) * k / nseg
        u1 = 0.12 + (arm_len - 0.12) * (k + 1) / nseg
        mt = M['z1_rail_r'] if k % 2 == 0 else M['z1_rail_w']
        p00 = T(u0 * ca, -0.025, 0.82 + u0 * sa)
        p10 = T(u1 * ca, -0.025, 0.82 + u1 * sa)
        p11 = T(u1 * ca, -0.025, 0.91 + u1 * sa)
        p01 = T(u0 * ca, -0.025, 0.91 + u0 * sa)
        q00 = T(u0 * ca, 0.025, 0.82 + u0 * sa)
        q10 = T(u1 * ca, 0.025, 0.82 + u1 * sa)
        q11 = T(u1 * ca, 0.025, 0.91 + u1 * sa)
        q01 = T(u0 * ca, 0.025, 0.91 + u0 * sa)
        mb.face([p00, p10, p11, p01], mt)
        mb.face([q10, q00, q01, q11], mt)
        mb.face([p01, p11, q11, q01], mt)
        mb.face([q00, q10, p10, p00], mt)

def _accordion_gate(mb, a, b, M, mat_key='z1_gdark', h=1.58, step=0.32):
    """Retractable scissor-lattice steel accordion gate between points a and b."""
    a, b = np.array(a, float), np.array(b, float)
    L = float(np.linalg.norm(b - a))
    if L < 0.3:
        return
    u = (b - a) / L
    n = np.array([u[1], -u[0]])
    T = lambda s, w, z: (a[0] + u[0] * s + n[0] * w, a[1] + u[1] * s + n[1] * w, z)
    mt = M[mat_key]
    hw = 0.24
    # Top and bottom tracks + motor box at a
    mb.box(-0.08, 0.34, -hw - 0.04, hw + 0.04, 0.0, h + 0.08, mt, X=T)
    mb.box(0.0, L, -hw, hw, 0.02, 0.09, mt, X=T)
    mb.box(0.0, L, -hw, hw, h - 0.04, h + 0.04, mt, X=T)
    ns = max(2, int(round(L / step)))
    for i in range(ns + 1):
        s = L * i / ns
        for sg in (-1, 1):
            mb.tube(T(s, sg * hw, 0.06), T(s, sg * hw, h), 0.022, mt, 5)
            mb.ball(*T(s, sg * hw, h + 0.05), 0.030, M['z1_gsteel'], 6)
        if i < ns:
            s2 = L * (i + 1) / ns
            for sg in (-1, 1):
                mb.tube(T(s, sg * hw, 0.14), T(s2, sg * hw, h - 0.08), 0.015, mt, 4)
                mb.tube(T(s2, sg * hw, 0.14), T(s, sg * hw, h - 0.08), 0.015, mt, 4)
            mb.tube(T(s, -hw, h * 0.52), T(s2, hw, h * 0.52), 0.012, mt, 4)

def _speed_bump(mb, a, b, M):
    """Alternating yellow/black rubber speed bump across traffic lane."""
    a, b = np.array(a, float), np.array(b, float)
    L = float(np.linalg.norm(b - a))
    u = (b - a) / L
    n = np.array([u[1], -u[0]])
    k = max(2, int(round(L / 0.5)))
    prof = ((-0.19, 0.0), (-0.09, 0.048), (0.09, 0.048), (0.19, 0.0))
    for i in range(k):
        p = a + u * (L * i / k)
        q = a + u * (L * (i + 1) / k)
        mt = M['z1_bump_y'] if i % 2 == 0 else M['z1_rubber']
        for (w0, z0), (w1, z1) in zip(prof, prof[1:]):
            mb.face([(p[0] + n[0] * w0, p[1] + n[1] * w0, z0),
                     (q[0] + n[0] * w0, q[1] + n[1] * w0, z0),
                     (q[0] + n[0] * w1, q[1] + n[1] * w1, z1),
                     (p[0] + n[0] * w1, p[1] + n[1] * w1, z1)], mt)

def _build_lion(name, cx, cy, male, M, coll):
    """Sculpted guardian marble lion + ornate Xumi lotus/relief pedestal facing +Y (p07_03.jpg)."""
    mt = M['z1_lion']
    # ---- Pedestal (sharp-edged architectural carved marble, z=0..1.30)
    pm = MB(name + '_Pedestal')
    # Stepped base slab
    pm.box(cx - 0.72, cx + 0.72, cy - 0.92, cy + 0.92, 0.0, 0.16, mt)
    pm.box(cx - 0.66, cx + 0.66, cy - 0.86, cy + 0.86, 0.16, 0.24, mt)
    # Sculpted lotus cushion tier (z=0.24..0.52)
    rings = []
    for k, (z, sx, sy, lb) in enumerate((
            (0.24, 0.64, 0.84, 0.055),
            (0.34, 0.67, 0.88, 0.085),
            (0.45, 0.61, 0.80, 0.060),
            (0.52, 0.56, 0.74, 0.015))):
        pts = []
        for i in range(28):
            a = 2.0 * math.pi * i / 28
            ca, sa = math.cos(a), math.sin(a)
            # Superellipse rounded rectangle + lotus petal lobes
            rx = math.copysign(abs(ca) ** 0.55, ca) * sx
            ry = math.copysign(abs(sa) ** 0.55, sa) * sy
            rm = 1.0 + lb * abs(math.cos(8 * a))
            pts.append((cx + rx * rm, cy + ry * rm, z))
        rings.append(pts)
    _mb_loft(pm, rings, mt, cap0=False, cap1=True)
    # Recessed Xumi waist (z=0.52..1.04)
    pm.box(cx - 0.53, cx + 0.53, cy - 0.71, cy + 0.71, 0.52, 1.04, mt)
    # Characteristic triangular carved relief aprons on all 4 faces (p07_03.jpg)
    for sg_y in (-1, 1):
        yf = cy + sg_y * 0.71
        yd = cy + sg_y * 0.78
        pts = [(cx - 0.44, yf, 1.04), (cx + 0.44, yf, 1.04), (cx, yf, 0.54)]
        ptd = [(cx - 0.39, yd, 1.01), (cx + 0.39, yd, 1.01), (cx, yd, 0.58)]
        pm.face(ptd if sg_y < 0 else ptd[::-1], mt)
        for i in range(3):
            j = (i + 1) % 3
            q = [pts[i], pts[j], ptd[j], ptd[i]]
            pm.face(q if sg_y < 0 else q[::-1], mt)
    for sg_x in (-1, 1):
        xf = cx + sg_x * 0.53
        xd = cx + sg_x * 0.60
        pts = [(xf, cy - 0.56, 1.04), (xf, cy + 0.56, 1.04), (xf, cy, 0.54)]
        ptd = [(xd, cy - 0.50, 1.01), (xd, cy + 0.50, 1.01), (xd, cy, 0.58)]
        pm.face(ptd if sg_x > 0 else ptd[::-1], mt)
        for i in range(3):
            j = (i + 1) % 3
            q = [pts[i], pts[j], ptd[j], ptd[i]]
            pm.face(q if sg_x > 0 else q[::-1], mt)
    # Overhanging lotus upper cornice + inscription plinth band (z=1.04..1.30)
    pm.box(cx - 0.60, cx + 0.60, cy - 0.78, cy + 0.78, 1.04, 1.12, mt, bottom=True)
    pm.box(cx - 0.67, cx + 0.67, cy - 0.85, cy + 0.85, 1.12, 1.22, mt, bottom=True)
    pm.box(cx - 0.58, cx + 0.58, cy - 0.76, cy + 0.76, 1.22, 1.30, mt)
    pm.build(coll, smooth=False)

    # ---- Sculpted Lion (smooth-shaded organic forms, local +Y forward, z0=1.30..3.00)
    m = MB(name)
    z0 = 1.30
    sx = 1.0 if male else -1.0  # male: right (+X) paw on ball; female: left (-X) paw on ball/cub
    # Main torso loft: crouched haunches rising into proud upright barrel chest
    torso = [
        _ell_ring(cx, cy - 0.28, z0 + 0.04, 0.36, 0.42, 18),
        _ell_ring(cx, cy - 0.22, z0 + 0.22, 0.39, 0.45, 18),
        _ell_ring(cx, cy - 0.14, z0 + 0.44, 0.35, 0.40, 18),
        _ell_ring(cx, cy - 0.04, z0 + 0.66, 0.32, 0.34, 18),
        _ell_ring(cx, cy + 0.06, z0 + 0.88, 0.37, 0.36, 18),
        _ell_ring(cx, cy + 0.10, z0 + 1.04, 0.38, 0.34, 18),
        _ell_ring(cx, cy + 0.12, z0 + 1.18, 0.27, 0.26, 18),
    ]
    _mb_loft(m, torso, mt, cap0=True, cap1=True)

    # Broad muscular haunches (hind thighs + tucked rear paws)
    for sg in (-1, 1):
        _mb_ellipsoid(m, cx + sg * 0.30, cy - 0.32, z0 + 0.26, 0.20, 0.28, 0.24, mt, 14, 8)
        _mb_ellipsoid(m, cx + sg * 0.30, cy - 0.10, z0 + 0.07, 0.13, 0.19, 0.08, mt, 12, 6)

    # Decorative chest collar (璎珞项圈) & suspended bronze bell (p07_03.jpg)
    collar = []
    for k in range(13):
        a = math.radians(-125 + 250 * k / 12)
        px = cx + 0.36 * math.sin(a)
        py = cy + 0.10 + 0.36 * math.cos(a)
        pz = z0 + 1.05 - 0.20 * (max(0.0, math.cos(a)) ** 1.4)
        collar.append((px, py, pz))
    for p, q in zip(collar, collar[1:]):
        m.tube(p, q, 0.042, mt, 8)
    _mb_ellipsoid(m, cx, cy + 0.48, z0 + 0.72, 0.11, 0.10, 0.12, mt, 14, 8)
    m.cyl(cx, cy + 0.46, 0.032, 0.032, z0 + 0.80, z0 + 0.88, mt, 10)

    # Planted straight front leg (opposite side of ball)
    px_f = cx - sx * 0.27
    leg_p = [
        _ell_ring(px_f, cy + 0.32, z0 + 0.02, 0.13, 0.16, 12),
        _ell_ring(px_f, cy + 0.28, z0 + 0.18, 0.11, 0.12, 12),
        _ell_ring(px_f, cy + 0.24, z0 + 0.44, 0.12, 0.13, 12),
        _ell_ring(px_f, cy + 0.21, z0 + 0.68, 0.14, 0.14, 12),
        _ell_ring(px_f, cy + 0.19, z0 + 0.88, 0.17, 0.16, 12),
    ]
    _mb_loft(m, leg_p, mt)
    # 4 sculpted toes / claws on planted paw
    for tx in (-0.09, -0.03, 0.03, 0.09):
        _mb_ellipsoid(m, px_f + tx, cy + 0.44, z0 + 0.045, 0.036, 0.068, 0.042, mt, 8, 5)

    # Raised front leg resting on carved embroidered ball (绣球) or cub
    bx = cx + sx * 0.28
    by = cy + 0.44
    if male:
        _mb_ellipsoid(m, bx, by, z0 + 0.18, 0.185, 0.185, 0.185, mt, 16, 10)
        # Raised ribbon ridges on embroidered ball
        for ang in (0.0, math.pi / 3, -math.pi / 3):
            ca, sa = math.cos(ang), math.sin(ang)
            pts = [(bx + 0.192 * ca * math.cos(t), by + 0.192 * math.sin(t), z0 + 0.18 + 0.192 * sa * math.cos(t))
                   for t in np.linspace(0, 2 * math.pi, 18)]
            for p, q in zip(pts, pts[1:]):
                m.tube(p, q, 0.012, mt, 5)
    else:
        # Playful miniature crouching cub under east lion's left paw
        _mb_ellipsoid(m, bx, by, z0 + 0.14, 0.16, 0.22, 0.13, mt, 12, 8)
        _mb_ellipsoid(m, bx, by + 0.14, z0 + 0.24, 0.11, 0.11, 0.10, mt, 12, 7)

    leg_r = [
        _ell_ring(bx, by - 0.02, z0 + 0.34, 0.12, 0.13, 12),
        _ell_ring(bx, by - 0.06, z0 + 0.48, 0.11, 0.12, 12),
        _ell_ring(bx - sx * 0.01, cy + 0.28, z0 + 0.68, 0.135, 0.135, 12),
        _ell_ring(bx - sx * 0.02, cy + 0.19, z0 + 0.88, 0.17, 0.16, 12),
    ]
    _mb_loft(m, leg_r, mt)
    for tx in (-0.08, -0.026, 0.026, 0.08):
        _mb_ellipsoid(m, bx + tx, by + 0.07, z0 + 0.33, 0.032, 0.058, 0.036, mt, 8, 5)

    # Curled tail sweeping up the rear flank
    tail_pts = [(cx, cy - 0.62, z0 + 0.12), (cx - sx * 0.12, cy - 0.68, z0 + 0.30),
                (cx - sx * 0.18, cy - 0.62, z0 + 0.54), (cx - sx * 0.12, cy - 0.52, z0 + 0.72)]
    for p, q in zip(tail_pts, tail_pts[1:]):
        m.tube(p, q, 0.058, mt, 8)
    _mb_ellipsoid(m, *tail_pts[-1], 0.095, 0.095, 0.11, mt, 10, 6)

    # Noble roaring lion head (z=2.45..2.98)
    hx, hy, hz = cx, cy + 0.15, z0 + 1.38
    _mb_ellipsoid(m, hx, hy, hz, 0.31, 0.30, 0.27, mt, 18, 10)
    # Brow ridge & cheek muzzle
    _mb_ellipsoid(m, hx, hy + 0.22, hz + 0.10, 0.26, 0.14, 0.10, mt, 14, 7)
    _mb_ellipsoid(m, hx, hy + 0.30, hz + 0.02, 0.20, 0.16, 0.10, mt, 14, 7)
    # Broad snout / nose
    _mb_ellipsoid(m, hx, hy + 0.42, hz + 0.04, 0.085, 0.065, 0.055, mt, 10, 6)
    # Roaring open dark cavity + lower jaw + fangs
    _mb_ellipsoid(m, hx, hy + 0.29, hz - 0.09, 0.16, 0.12, 0.075, M['z1_gdark'], 10, 6)
    _mb_ellipsoid(m, hx, hy + 0.27, hz - 0.16, 0.19, 0.17, 0.075, mt, 14, 6)
    for sg in (-1, 1):
        m.cyl(hx + sg * 0.10, hy + 0.35, 0.024, 0.008, hz - 0.08, hz - 0.01, mt, 6)
        m.cyl(hx + sg * 0.10, hy + 0.34, 0.022, 0.008, hz - 0.13, hz - 0.06, mt, 6)
        # Fierce bulging eyes + ears
        _mb_ellipsoid(m, hx + sg * 0.14, hy + 0.28, hz + 0.12, 0.055, 0.045, 0.048, mt, 10, 6)
        _mb_ellipsoid(m, hx + sg * 0.29, hy - 0.02, hz + 0.17, 0.07, 0.06, 0.09, mt, 8, 5)
    # Lush crown of spiral mane curls (螺髻卷毛) enveloping crown, sides & nape
    for row_z, rad_c, n_c, r_ball in (
            (0.24, 0.22, 9, 0.088),
            (0.14, 0.31, 12, 0.095),
            (0.01, 0.34, 13, 0.098),
            (-0.13, 0.33, 12, 0.092),
            (-0.27, 0.30, 10, 0.088)):
        for i in range(n_c):
            a = 2.0 * math.pi * i / n_c + row_z * 2.1
            # Keep face (+Y front) clear of mane curls
            if math.sin(a) > 0.42 and row_z > -0.22:
                continue
            _mb_ellipsoid(m, hx + rad_c * math.cos(a), hy - 0.03 + rad_c * 0.96 * math.sin(a),
                          hz + row_z, r_ball, r_ball * 0.92, r_ball * 0.88, mt, 8, 5)
    # Beard tuft under chin
    for bx_ in (-0.09, 0.0, 0.09):
        _mb_ellipsoid(m, hx + bx_, hy + 0.26, hz - 0.24, 0.065, 0.055, 0.10, mt, 8, 5)

    m.build(coll, smooth=True)

# ---------------------------------------------------------------- 1. North Gate: campus_g5.py
def north_gate(c, E):
    import campus_g5; campus_g5.north_gate(c, E)

def _turnstile_pedestal(mb, cx, cy, M, depth=1.35, h=1.02):
    """Brushed stainless pedestrian/bike speed-gate pedestal with yellow/black plinth & blue arrow LED (BV1V5hk6QEc5_0369)."""
    hw, hd = 0.14, depth / 2
    # Yellow/black striped rubber base plinth
    for k in range(5):
        ya = cy - hd + depth * k / 5
        yb = cy - hd + depth * (k + 1) / 5
        mb.box(cx - hw - 0.015, cx + hw + 0.015, ya, yb, 0.0, 0.085, M['z1_bump_y'] if k % 2 == 0 else M['z1_rubber'])
    mb.box(cx - hw, cx + hw, cy - hd, cy + hd, 0.085, h - 0.04, M['z1_gsteel'])
    mb.box(cx - hw - 0.008, cx + hw + 0.008, cy - hd - 0.012, cy + hd + 0.012, h - 0.04, h, M['z1_gdark'])
    # Blue circular up-arrow LED indicator on north & south front ends
    for sg_y in (-1, 1):
        yf = cy + sg_y * (hd + 0.006)
        pts = [(cx + 0.075 * math.cos(a), yf, 0.68 + 0.075 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
        mb.face(pts if sg_y < 0 else pts[::-1], M['z1_notice_b'])
    # Facial recognition vertical pole + compact dark terminal head
    mb.cyl(cx, cy - hd * 0.12, 0.022, 0.022, h, 1.48, M['z1_gsteel'], 10)
    mb.box(cx - 0.075, cx + 0.075, cy - hd * 0.12 - 0.032, cy - hd * 0.12 + 0.032, 1.38, 1.62, M['z1_gdark'])
    mb.box(cx - 0.055, cx + 0.055, cy - hd * 0.12 - 0.036, cy - hd * 0.12 - 0.031, 1.43, 1.58, M['z1_uplight'])
    mb.box(cx - 0.055, cx + 0.055, cy - hd * 0.12 + 0.031, cy - hd * 0.12 + 0.036, 1.43, 1.58, M['z1_uplight'])

def _turnstile_flaps(mb, x0, x1, cy, M):
    """Tubular stainless swing barrier arms spanning clear lane between two pedestals."""
    mx = 0.5 * (x0 + x1)
    for xa, xb in ((x0 + 0.15, mx - 0.03), (mx + 0.03, x1 - 0.15)):
        if xb > xa + 0.06:
            mb.tube((xa, cy, 0.82), (xb, cy, 0.82), 0.018, M['z1_gsteel'], 6)
            mb.tube((xa, cy, 0.54), (xb, cy, 0.54), 0.016, M['z1_gsteel'], 6)
            mb.tube((xb, cy, 0.54), (xb, cy, 0.82), 0.016, M['z1_gsteel'], 6)

# ---------------------------------------------------------------- 2. SouthGate2, EastGate & Fence Base
def south_east_gates(c, E):
    """SouthGate2 (white tents in a T, 7 turnstiles, BV1V5hk6QEc5 06:08 + Esri images) + EastGate."""
    M, coll = _mats(c.M), c.coll

    # ---- SouthGate2 (north campus, south gate)
    m = MB('SouthGate2')

    def _white_tent(tx0, tx1, ty0, ty1, ze, zr, ridge_ew=True):
        """Gabled aluminum-frame white canopy tent with gathered corner fabric drapes."""
        for px in (tx0, tx1):
            for py in (ty0, ty1):
                m.box(px - 0.055, px + 0.055, py - 0.055, py + 0.055, 0.0, ze, M['z1_gsteel'])
                # gathered white fabric curtain wrapped around pole
                m.cyl(px + (0.08 if px == tx0 else -0.08), py + (0.08 if py == ty0 else -0.08),
                      0.14, 0.09, 0.04, ze - 0.12, M['z1_rail_w'], 10)
        # perimeter eave beams
        for a_, b_ in (((tx0, ty0), (tx1, ty0)), ((tx1, ty0), (tx1, ty1)), ((tx1, ty1), (tx0, ty1)), ((tx0, ty1), (tx0, ty0))):
            m.tube((*a_, ze), (*b_, ze), 0.042, M['z1_gsteel'], 6)
        # white canvas valance skirts around eaves
        m.box(tx0 - 0.04, tx1 + 0.04, ty0 - 0.04, ty0 + 0.04, ze - 0.24, ze + 0.04, M['z1_rail_w'])
        m.box(tx0 - 0.04, tx1 + 0.04, ty1 - 0.04, ty1 + 0.04, ze - 0.24, ze + 0.04, M['z1_rail_w'])
        m.box(tx0 - 0.04, tx0 + 0.04, ty0 - 0.04, ty1 + 0.04, ze - 0.24, ze + 0.04, M['z1_rail_w'])
        m.box(tx1 - 0.04, tx1 + 0.04, ty0 - 0.04, ty1 + 0.04, ze - 0.24, ze + 0.04, M['z1_rail_w'])
        if ridge_ew:
            ym = 0.5 * (ty0 + ty1)
            m.face([(tx0 - 0.08, ty0 - 0.08, ze), (tx1 + 0.08, ty0 - 0.08, ze),
                    (tx1 + 0.08, ym, zr), (tx0 - 0.08, ym, zr)], M['z1_rail_w'])
            m.face([(tx1 + 0.08, ty1 + 0.08, ze), (tx0 - 0.08, ty1 + 0.08, ze),
                    (tx0 - 0.08, ym, zr), (tx1 + 0.08, ym, zr)], M['z1_rail_w'])
            m.face([(tx0 - 0.04, ty0, ze), (tx0 - 0.04, ty1, ze), (tx0 - 0.04, ym, zr)][::-1], M['z1_rail_w'])
            m.face([(tx1 + 0.04, ty0, ze), (tx1 + 0.04, ty1, ze), (tx1 + 0.04, ym, zr)], M['z1_rail_w'])
            m.tube((tx0, ym, zr - 0.04), (tx1, ym, zr - 0.04), 0.040, M['z1_gsteel'], 6)
        else:
            xm = 0.5 * (tx0 + tx1)
            m.face([(tx0 - 0.08, ty0 - 0.08, ze), (xm, ty0 - 0.08, zr),
                    (xm, ty1 + 0.08, zr), (tx0 - 0.08, ty1 + 0.08, ze)], M['z1_rail_w'])
            m.face([(xm, ty0 - 0.08, zr), (tx1 + 0.08, ty0 - 0.08, ze),
                    (tx1 + 0.08, ty1 + 0.08, ze), (xm, ty1 + 0.08, zr)], M['z1_rail_w'])
            m.face([(tx0, ty0 - 0.04, ze), (tx1, ty0 - 0.04, ze), (xm, ty0 - 0.04, zr)], M['z1_rail_w'])
            m.face([(tx1, ty1 + 0.04, ze), (tx0, ty1 + 0.04, ze), (xm, ty1 + 0.04, zr)], M['z1_rail_w'])
            m.tube((xm, ty0, zr - 0.04), (xm, ty1, zr - 0.04), 0.040, M['z1_gsteel'], 6)

    # Plan: Esri Wayback 2024-01, 2025-04, 2026-08 (T-shaped white roof), checked against the camera solved from BV1V5hk6QEc5 06:08,
    # which was filmed INSIDE the campus looking south (geology building behind).  Everything stands north of the fence line.
    # 1. Main tent, three bays of 3 m, gables to the north and south; turnstiles in the middle bay
    x0, x1, yS, yN = -2.3, 3.9, -278.2, -269.2; xc = .5 * (x0 + x1)
    _white_tent(x0, x1, yS, yN, 2.85, 4.0, ridge_ew=False)
    for py in (yS + 3., yS + 6.):
        for px, sg in ((x0, 1), (x1, -1)):
            m.box(px - .055, px + .055, py - .055, py + .055, 0., 2.85, M['z1_gsteel'])
            m.cyl(px + sg * .08, py, .14, .09, .04, 2.73, M['z1_rail_w'], 10)
            m.tube((px, py, 2.83), (xc, py, 3.94), .035, M['z1_gsteel'], 6)
    for py in (yS, yN): m.box(xc - .045, xc + .045, py - .045, py + .045, 0., 2.85, M['z1_gsteel'])      # centre post of each gable
    for px in (x0, x1): m.tube((px, yS, 2.42), (px, yN, 2.42), .03, M['z1_gsteel'], 6)
    m.cyl(xc, yN - 4., .22, .08, 3.45, 3.6, M['z1_gdark'], 10); m.tube((xc, yN - 4., 3.6), (xc, yN - 4., 3.95), .008, M['z1_gdark'], 4)
    t_xs, ty = np.linspace(-1.95, 3.5, 7), -274.5
    for tx in t_xs:
        _turnstile_pedestal(m, tx, ty, M)
    for xa, xb in zip(t_xs, t_xs[1:]):
        _turnstile_flaps(m, xa, xb, ty, M)

    # 2. A 3 m tent on either side of the southern bay; steel counter under the west one
    _white_tent(-5.55, -2.5, yS, yS + 3., 2.6, 3.3, ridge_ew=False)
    _white_tent(4.1, 7.15, yS, yS + 3., 2.6, 3.3, ridge_ew=False)
    for k in range(6):
        xa, xb = -4.2 + 1.3 * k / 6, -4.2 + 1.3 * (k + 1) / 6
        m.box(xa, xb, -276.12, -275.48, 0.0, 0.10, M['z1_bump_y'] if k % 2 == 0 else M['z1_rubber'])
    m.box(-4.2, -2.9, -276.1, -275.5, 0.10, 1.05, M['z1_gsteel'], M['z1_fence_cap'])

    # Gate piers in the fence line, retractable gate folded against the west one
    for a, b in ((-5.5, -4.1), (2.6, 3.6)): m.box(a, b, -281.25, -280.55, -.06, 1.9, M['z1_gpanel'], M['z1_fence_cap'])
    for k in range(9): m.box(-4.0 + .17 * k, -3.9 + .17 * k, -281.2, -280.75, .08, 1.35, M['z1_gdark'])
    m.box(-4.02, -2.52, -281.12, -280.83, .02, .1, M['z1_gdark'])

    # 3. Grey glazed security kiosk inside the fence, east of the tents
    q = rc(7.4, 9.8, -280.6, -278.4)
    w = c.punch('z1_gpanel', 2.4, 1, 2.0, 1.3, 1.25, sill=.90, glass='gd', frame='fd', deep=.14)
    for k in range(4):
        w(m, *line(q[k], q[(k + 1) % 4]), 0, 2.65)
    m.box(7.28, 9.92, -280.72, -278.28, 2.65, 2.82, M['z1_gsteel'], M['z1_fence_cap'], bottom=True)

    # 4. Close remainder of perimeter opening along y=-281.0 with matching stone dwarf-wall & dark steel picket fence
    for fx0, fx1 in ((-21.0, -5.5), (3.6, 21.0)):
        L_f = fx1 - fx0
        m.box(fx0, fx1, -281.16, -280.84, -0.06, 0.52, M['z1_fence_wall'])
        m.box(fx0 - 0.03, fx1 + 0.03, -281.20, -280.80, 0.52, 0.585, M['z1_fence_cap'], bottom=True)
        for z_r in (0.76, 1.88):
            m.box(fx0, fx1, -281.03, -280.97, z_r, z_r + 0.04, M['z1_gdark'])
        np_ = max(2, int(L_f / 0.18))
        for k in range(np_ + 1):
            px = fx0 + L_f * k / np_
            m.box(px - 0.012, px + 0.012, -281.015, -280.985, 0.585, 1.98, M['z1_gdark'])
        n_pr = max(1, int(round(L_f / 3.6)))
        for k in range(n_pr + 1):
            px = fx0 + L_f * k / n_pr
            m.box(px - 0.24, px + 0.24, -281.24, -280.76, -0.06, 2.05, M['z1_fence_wall'])
            m.box(px - 0.29, px + 0.29, -281.29, -280.71, 2.05, 2.15, M['z1_fence_cap'], bottom=True)
    # Granite ball bollards along south pedestrian apron
    for bx_ in (-6.4, -4.6, 3.1, 5.0):
        m.cyl(bx_, -283.0, 0.17, 0.15, 0.0, 0.16, M['z1_fence_cap'], 12)
        m.ball(bx_, -283.0, 0.32, 0.19, M['z1_fence_cap'], 12)
    m.build(coll)
    c.foot.append(rc(-8.4, 6.8, -282.2, -276.8))      # first-version outline, kept so that the planting draws the same random numbers

    import campus_g5; campus_g5.east_gate(c, E)      # Kangshan Road gate

def fence_upgrade(E, cS, M):
    """Add continuous solid dwarf-wall base + overhanging stone coping + pier caps along ALL 8 fence segments."""
    M = _mats(M)
    m = MB('CampusFenceBase')
    for a, b in FENCE_SEGS:
        a, b = np.array(a, float), np.array(b, float)
        L = float(np.linalg.norm(b - a))
        an = math.atan2(b[1] - a[1], b[0] - a[0])
        ca, sa = math.cos(an), math.sin(an)
        T = lambda x, y, z: (a[0] + x * ca - y * sa, a[1] + x * sa + y * ca, z)
        # Solid masonry dwarf wall base + overhanging stone coping cap
        m.box(0.0, L, -0.16, 0.16, -0.06, 0.52, M['z1_fence_wall'], X=T)
        m.box(-0.04, L + 0.04, -0.20, 0.20, 0.52, 0.585, M['z1_fence_cap'], X=T, bottom=True)
        # Crisp pier caps & pedestal collars matching CampusFence spacing (n = int(L / 4.2))
        n = int(L / 4.2)
        for i in range(n + 1):
            cx = L * i / n
            m.box(cx - 0.27, cx + 0.27, -0.27, 0.27, 0.585, 0.66, M['z1_fence_cap'], X=T)
            m.box(cx - 0.29, cx + 0.29, -0.29, 0.29, 2.03, 2.13, M['z1_fence_cap'], X=T, bottom=True)
    m.build(cS)

# ---------------------------------------------------------------- 3. Gym East Burgundy Pergola
def gym_pergola(c, E, ctr=(-62., -123.), th=(-14., 62.), r=(7.4, 14.6), n=(11, 58)):
    """Curved deep burgundy pergola matching p13_01.png / p13_03.png."""
    M, coll = _mats(c.M), c.coll
    m = MB('GymPergola')
    ctr = np.array(ctr); th0, th1 = map(math.radians, th); r_in, r_out = r
    q = lambda r, t, z: (ctr[0] + r * math.cos(t), ctr[1] + r * math.sin(t), z)
    bm = M['z1_burg']

    # Curved grey flagstone walkway beneath pergola (z=0.015m)
    nw = 36
    th_w = np.linspace(th0 - 0.06, th1 + 0.06, nw)
    for a, b in zip(th_w, th_w[1:]):
        ua, ub = (a - th0) * 11.0, (b - th0) * 11.0
        m.face([q(r_in - 0.15, a, 0.015), q(r_out + 0.15, a, 0.015),
                q(r_out + 0.15, b, 0.015), q(r_in - 0.15, b, 0.015)],
               M['z1_flag'], [(ua, 0), (ua, r_out - r_in + 0.3), (ub, r_out - r_in + 0.3), (ub, 0)])

    # Continuous curved low bench seat walls along BOTH inner & outer edges (p13_01.png)
    for rc_ in (r_in, r_out):
        th_b = np.linspace(th0, th1, 36)
        for a, b in zip(th_b, th_b[1:]):
            # Wall body
            m.face([q(rc_ - 0.23, a, -0.02), q(rc_ - 0.23, b, -0.02), q(rc_ - 0.23, b, 0.44), q(rc_ - 0.23, a, 0.44)][::-1], bm)
            m.face([q(rc_ + 0.23, a, -0.02), q(rc_ + 0.23, b, -0.02), q(rc_ + 0.23, b, 0.44), q(rc_ + 0.23, a, 0.44)], bm)
            # Overhanging rounded seat lip (0.58m wide, z=0.44..0.50m)
            m.face([q(rc_ - 0.29, a, 0.44), q(rc_ - 0.29, b, 0.44), q(rc_ - 0.29, b, 0.50), q(rc_ - 0.29, a, 0.50)][::-1], bm)
            m.face([q(rc_ + 0.29, a, 0.44), q(rc_ + 0.29, b, 0.44), q(rc_ + 0.29, b, 0.50), q(rc_ + 0.29, a, 0.50)], bm)
            m.face([q(rc_ - 0.29, a, 0.50), q(rc_ + 0.29, a, 0.50), q(rc_ + 0.29, b, 0.50), q(rc_ - 0.29, b, 0.50)], bm)
            m.face([q(rc_ + 0.29, a, 0.44), q(rc_ - 0.29, a, 0.44), q(rc_ - 0.29, b, 0.44), q(rc_ + 0.29, b, 0.44)], bm)
            # Twin curved longitudinal header beams overhead (z=3.60..3.88m)
            m.face([q(rc_ - 0.13, a, 3.60), q(rc_ - 0.13, b, 3.60), q(rc_ - 0.13, b, 3.88), q(rc_ - 0.13, a, 3.88)][::-1], bm)
            m.face([q(rc_ + 0.13, a, 3.60), q(rc_ + 0.13, b, 3.60), q(rc_ + 0.13, b, 3.88), q(rc_ + 0.13, a, 3.88)], bm)
            m.face([q(rc_ - 0.13, a, 3.88), q(rc_ + 0.13, a, 3.88), q(rc_ + 0.13, b, 3.88), q(rc_ - 0.13, b, 3.88)], bm)
            m.face([q(rc_ + 0.13, a, 3.60), q(rc_ - 0.13, a, 3.60), q(rc_ - 0.13, b, 3.60), q(rc_ + 0.13, b, 3.60)], bm)
        # Solid end-block caps on bench wall (outward normals)
        for te, sg in ((th0, -1), (th1, 1)):
            f = [q(rc_ - 0.29, te, 0.44), q(rc_ + 0.29, te, 0.44), q(rc_ + 0.29, te, 0.50), q(rc_ - 0.29, te, 0.50)]
            m.face(f if sg < 0 else f[::-1], bm)
            fw = [q(rc_ - 0.23, te, -0.02), q(rc_ + 0.23, te, -0.02), q(rc_ + 0.23, te, 0.44), q(rc_ - 0.23, te, 0.44)]
            m.face(fw if sg < 0 else fw[::-1], bm)
            fh = [q(rc_ - 0.13, te, 3.60), q(rc_ + 0.13, te, 3.60), q(rc_ + 0.13, te, 3.88), q(rc_ - 0.13, te, 3.88)]
            m.face(fh if sg < 0 else fh[::-1], bm)

    # Tall square burgundy columns (0.28x0.28m) anchored cleanly on bench walls
    for t in np.linspace(th0, th1, n[0]):
        X = lambda x, y, z, t=t: (ctr[0] + y * math.cos(t) - x * math.sin(t),
                                  ctr[1] + y * math.sin(t) + x * math.cos(t), z)
        for rc_ in (r_in, r_out):
            m.box(-0.14, 0.14, rc_ - 0.14, rc_ + 0.14, 0.50, 3.62, bm, X=X)

    # Dense radial cross-purlin slats overhanging past both sides (r=6.4..15.6m)
    for t in np.linspace(th0 - 0.015, th1 + 0.015, n[1]):
        X = lambda x, y, z, t=t: (ctr[0] + y * math.cos(t) - x * math.sin(t),
                                  ctr[1] + y * math.sin(t) + x * math.cos(t), z)
        m.box(-0.036, 0.036, r_in - 1.0, r_out + 1.0, 3.86, 4.06, bm, X=X, bottom=True)

    m.build(coll)

# ---------------------------------------------------------------- 4. Mengxi Yuan (Shen Kuo) & I love CUP
def stele(name, cS, M, T):
    """monolith with sawn faces and split ends. Local x runs from the high end (-2.4) to the low end (2.8)"""
    g = np.random.default_rng(202634); X0, X1, YF, YB = -2.40, 2.80, 1.00, 1.95
    kx = np.array([0., .12, .30, .55, .85, 1.2, 1.6, 2.0, 2.6, 3.1, 3.8, 4.45, 4.95, 5.2]) + X0; kz = np.array([1.02, 1.17, 1.30, 1.39, 1.445, 1.47, 1.462, 1.42, 1.285, 1.145, .945, .765, .62, .47])
    H = lambda x: float(np.interp(x, kx, kz))
    NZ, NY, NX = 26, 22, 64
    wav = lambda n, a: a * np.convolve(g.normal(size=n + 4), np.ones(3) / 3, 'same')[2:-2]
    W = np.linspace(0, 1, NZ + 1); V = np.linspace(0, 1, NY + 1)
    # where the sawn faces stop: x at each height, front and back; more rock at the foot of the low end, at the top and the foot of the high end
    lo = [X1 - .16 * (1 - W) ** 1.2 - .02 + wav(NZ + 1, .022) for _ in (0, 1)]; hi = [X0 + .07 + .20 * np.abs(2 * W - 1) ** 2.2 + wav(NZ + 1, .03) for _ in (0, 1)]
    top = lambda e: e[0][-1] * (1 - V) + e[1][-1] * V + np.where((V > 0) & (V < 1), wav(NY + 1, .03), 0)
    tlo, thi = top(lo), top(hi); m = MB(name); w, r = M['z1_wmarble'], mat_plain('Z1_SplitMarble', (.50, .515, .53), .9, var=.34, scale=9., bump=1., bscale=26)
    S = np.linspace(0, 1, NX + 1)
    for y, a, b, f in ((YF, hi[0], lo[0], 1), (YB, hi[1], lo[1], -1)):
        P = [[T(x := a[k] + (b[k] - a[k]) * t, y, -.06 + W[k] * (H(x) + .06)) for k in range(NZ + 1)] for t in S]
        for i in range(NX):
            for k in range(NZ): m.face([P[i][k], P[i + 1][k], P[i + 1][k + 1], P[i][k + 1]][::f], w)
    P = [[T(x := thi[k] + (tlo[k] - thi[k]) * t, YF + (YB - YF) * V[k], H(x)) for k in range(NY + 1)] for t in S]
    for i in range(NX):
        for k in range(NY): m.face([P[i][k], P[i + 1][k], P[i + 1][k + 1], P[i][k + 1]], w)
    # split rock: tilted chips around random seeds, pushed out from the frame of the four sawn edges
    for e, te, sg, bulge in ((lo, tlo, 1, .13), (hi, thi, -1, .20)):
        n = 46; sd = np.c_[g.uniform(0, YB - YF, n), g.uniform(0, 1.3, n)]; of, tl = g.uniform(-.075, .075, n), g.normal(0, .42, (n, 2)); G = []
        for k in range(NZ + 1):
            row = []
            for q in range(NY + 1):
                v = V[q]; x = e[0][k] * (1 - v) + e[1][k] * v; t = W[k] ** 3; x = x * (1 - t) + te[q] * t; z = -.06 + W[k] * (H(x) + .06); y = YF + (YB - YF) * v
                d = min(1., 7 * v, 7 * (1 - v), 5 * (1 - W[k])); p = np.array([(YB - YF) * v, z]); c = int(np.argmin(((sd - p) ** 2 * (1, 1.6)).sum(1)))
                push = bulge * (1 - (2 * v - 1) ** 4) * math.sin(math.pi * min(1., .22 + .74 * (1 - W[k]))) ** .7 + of[c] + float((p - sd[c]) @ tl[c]) + float(g.normal(0, .004)); row.append(T(x + sg * max(0., push) * d, y, z - (.02 * d if k == NZ else 0)))
            G.append(row)
        for k in range(NZ):
            for q in range(NY): m.face([G[k][q], G[k][q + 1], G[k + 1][q + 1], G[k + 1][q]][::sg], r)
    m.build(cS); return (lambda x: YF), (lambda x: YB), H

def _build_mengxi(E, cS, M):
    """Refined Mengxi Yuan matching p00_07.jpg, p12_14.jpg, BV1eu4y1B77N_0048/0052:
    crisp pale-grey quarry granite pedestal, museum-grade high-res sculpted bronze Shen Kuo statue
    (3/4 turned pose, deep layered Song robe drapery, anatomical head/face/cap, SUBSURF + cast texture),
    thick white marble stele tucked BEHIND & to the right of Shen Kuo (NO background boulder!),
    lush organic broadleaf canna/hosta mound on the left, 7-bench semi-circular plaza & 「园溪梦」 boulder."""
    pos, yaw = MENGXI_POS, MENGXI_YAW
    T = lambda lx, ly, lz: _xf3(pos, yaw, lx, ly, lz)
    # Shen Kuo stands turned ~22 deg toward viewer's left; head gazes further left (~42 deg, exact p00_07.jpg)
    s_yaw = yaw + math.radians(10)          # faces away from the stele: p00_07 is taken 25 deg off the long axis of the stele from the low end, p12_10 21 deg off it from the high end
    PT = T          # block and plinth are parallel to the stele (both photos)

    # ---- 1. Crisp Pale-Grey Quarry-Split Granite Pedestal + Dark Slate-Bronze Plinth
    pm = MB('MengxiPedestal')
    g_rings = []
    for rz_i, zz in enumerate((-0.04, 0.04, 0.14, 0.24, 0.34, 0.40, 0.42)):
        pts = []
        n_g = 36
        for i in range(n_g):
            a = 2.0 * math.pi * i / n_g
            ca, sa = math.cos(a), math.sin(a)
            bx = math.copysign(abs(ca) ** 0.28, ca) * 0.62
            by = math.copysign(abs(sa) ** 0.28, sa) * 0.62
            jit = 0.0 if rz_i >= 5 else (0.022 * math.sin(7 * a + rz_i * 1.4) + float(RZ1.uniform(-0.026, 0.026)))
            pts.append(PT(bx + jit * ca, by + jit * sa, zz))
        g_rings.append(pts)
    _mb_loft(pm, g_rings, M['z1_gran_rough'], cap0=False, cap1=True)
    # Dark cast bronze sub-plinth (1.04 x 0.70 x 0.20, z=0.42..0.62)
    pm.box(-0.39, 0.39, -0.39, 0.39, 0.42, 0.62, M['z1_shen_plinth'], X=PT)
    pm.build(cS)

    # ---- 2. White marble stele, measured in BV1eu4y1B77N 00:48.6 (scale from the horizon and the bronze), checked with p00_07 and p12_10:
    # 5.2 m long, .95 thick, highest (1.47) 1.2 m from the high end, .46 at the low end; both ends are left as split rock
    [float(RZ1.uniform(-0.02, 0.02)) for _ in range(44)]          # keeps the shared stream in step
    sy_f, sy_b, _stele_z = stele('MengxiStele', cS, M, T)

    # front, read from right to left: 沈括, then the columns of 梦溪笔谈; two seals under the name (p00_07, p12_10)
    cols_text = (
        '鄜延境内有石油', '旧说高奴县出脂', '水即此也生于水', '际沙石与泉水相',
        '杂惘惘而出土人', '以雉尾裛之乃采', '入缶中颇似淳漆', '燃之如麻但烟甚',
        '浓所沾幄幕皆黑', '予疑其烟可用试', '扫其煤以为墨黑', '光如漆松墨不及',
        '也遂大为之其识', '文为延川石液者', '是也此物后必大', '行于世自予始为',
    )
    for ci, col_str in enumerate(cols_text):
        lx_c = 0.86 - ci * 0.148
        o_c = _text(E, '\n'.join(col_str), 0.064, M['z1_ink'], cS, T(lx_c, sy_f(lx_c) - 0.002, 0.56),
                    (math.pi / 2, 0.0, yaw), ext=0.0018, bevel=0.0003, font='simkai.ttf', name='MengxiCol%02d' % ci)
        o_c.data.space_line = 1.08
        o_c.data.align_y = 'CENTER'
    _text(E, '括沈', 0.21, M['z1_ink'], cS, T(1.34, sy_f(1.34) - 0.002, 0.46), (math.pi / 2, 0.0, yaw), ext=0.003, bevel=0.0005, font='STXINGKA.TTF', space=1.08, name='MengxiSteleTitleF')
    sl = MB('MengxiSeals')
    for z0 in (0.31, 0.375):
        sl.face([T(1.03, sy_f(1.03) - 0.004, z0), T(1.09, sy_f(1.09) - 0.004, z0), T(1.09, sy_f(1.09) - 0.004, z0 + 0.055), T(1.03, sy_f(1.03) - 0.004, z0 + 0.055)], M['z1_seal'])
    sl.build(cS)
    # back: 夢溪園, read from right to left (BV1eu4y1B77N 00:48, p12_14); the small signature beside it is not legible and is left out
    for ch, lx_c in (('夢', -1.0), ('溪', -0.4), ('園', 0.2)):
        o_c = _text(E, ch, 0.50, M['z1_ink'], cS, T(lx_c, sy_b(lx_c) + 0.002, 0.40), (math.pi / 2, 0.0, yaw + math.pi), ext=0.003, bevel=0.0005, font='simkai.ttf', name='MengxiBack' + ch)
        o_c.scale = (0.78, 1, 1)
    # ---- 3. Bronze Shen Kuo, 2.32 m, see campus_sk.py
    import campus_sk
    campus_sk.figure('ShenKuoStatue', cS, campus_sk.patina(), T(0, 0, 0.615), s_yaw)

    # ---- 4. 7 Red Granite Slab Benches in Semi-Circular Curved Plaza (BV1eu4y1B77N_0052.jpg + p12_14.jpg)
    # Sized at arc_r=5.25m to stay clear of south lawn planters while framing Campus_Mengxi cleanly
    bm = MB('MengxiBenches')
    arc_cx, arc_cy, arc_r = 0.4, -0.2, 5.25
    th_arc = np.linspace(math.radians(-148), math.radians(-32), 28)
    for ta, tb in zip(th_arc, th_arc[1:]):
        q_a = [_xf3(pos, yaw, arc_cx + r_ * math.cos(t_), arc_cy + r_ * math.sin(t_), 0.014)
               for r_, t_ in ((arc_r - 0.72, ta), (arc_r + 0.72, ta), (arc_r + 0.72, tb), (arc_r - 0.72, tb))]
        bm.face(q_a, M['z1_flag'])
    for deg_b in (-142, -124, -107, -90, -73, -56, -38):
        ang_b = math.radians(deg_b)
        bx = arc_cx + (arc_r + 0.12) * math.cos(ang_b)
        by = arc_cy + (arc_r + 0.12) * math.sin(ang_b)
        byaw = ang_b + math.pi / 2
        c_, s_ = math.cos(yaw + byaw), math.sin(yaw + byaw)
        ox, oy = _xf2(pos, yaw, bx, by)
        BT = lambda x, y, z, ox=ox, oy=oy, c_=c_, s_=s_: (ox + x * c_ - y * s_, oy + x * s_ + y * c_, z)
        for lx in (-0.52, 0.52):
            bm.box(lx - 0.06, lx + 0.06, -0.20, 0.20, -0.02, 0.37, M['z1_redgran'], X=BT)
        bm.box(-0.76, 0.76, -0.20, 0.20, 0.37, 0.46, M['z1_redgran'], X=BT, bottom=True)
        for sy in (-0.20, 0.20):
            bm.tube(BT(-0.76, sy, 0.415), BT(0.76, sy, 0.415), 0.045, M['z1_redgran'], 10)
        for sx in (-0.76, 0.76):
            bm.tube(BT(sx, -0.20, 0.415), BT(sx, 0.20, 0.415), 0.045, M['z1_redgran'], 8)
    [float(RZ1.uniform(-0.02, 0.02)) for _ in range(6)]          # keeps the shared stream in step (the former separate name stone was the back of the stele)
    bm.build(cS)

    # ---- 5. Lush Organic Canna/Hosta Bush Mound on Left (p00_07.jpg): fine-leaf core + smooth arching fronds
    # long glossy canna-like blades arching out of dense clumps (p00_07), own random stream
    [float(RZ1.uniform(0, 6.28)) for _ in range(6)]
    gl = np.random.default_rng(202632); lm = MB('MengxiCanna')
    for cx_b, cy_b, hb in ((-3.4, 0.9, .95), (-2.7, 0.6, 1.15), (-2.0, 1.0, 1.35), (-1.35, 0.75, 1.10), (-2.9, 1.5, 1.2), (-2.1, 1.7, 1.3), (-1.5, 0.2, .80), (-2.3, 0.1, .85)):
        for _ in range(30):
            a0 = gl.uniform(0, 6.283); r0 = .30 * math.sqrt(gl.random()); bx0, by0 = cx_b + r0 * math.cos(a0), cy_b + r0 * math.sin(a0); hs = hb * gl.uniform(.55, 1.); lean = gl.uniform(.05, .32)
            for lf in range(4):
                a = a0 + gl.normal(0, .9) + lf * 2.4; z0 = hs * (.30 + .21 * lf); ln_ = gl.uniform(.42, .66); w = gl.uniform(.045, .075); up_ = gl.uniform(.5, 1.0); ca, sa = math.cos(a), math.sin(a); prev = None; sx_, sy_ = bx0 + lean * z0 * math.cos(a0), by0 + lean * z0 * math.sin(a0)
                for u in np.linspace(0, 1, 7):
                    x = ln_ * u * .86; z = z0 + ln_ * (up_ * u - 1.05 * u * u); wd = w * math.sin(math.pi * min(1., .10 + .90 * u)) ** .8 + .002; cur = [T(sx_ + x * ca - s_ * wd * sa, sy_ + x * sa + s_ * wd * ca, max(.03, z + (.30 * wd if s_ else 0.))) for s_ in (-1, 0, 1)]
                    if prev: lm.face([prev[0], cur[0], cur[1], prev[1]], M['z1_hosta']); lm.face([prev[1], cur[1], cur[2], prev[2]], M['z1_hosta'])
                    prev = cur
    lm.build(cS, smooth=True)
    gm = MB('MengxiGarden')
    # Ground-stake uplight fixture aimed at statue (p12_10.jpg)
    gm.cyl(*T(-0.25, -1.25, 0.0)[:2], 0.035, 0.035, 0.0, 0.14, M['z1_gdark'], 8)
    gm.tube(T(-0.25, -1.25, 0.12), T(-0.18, -1.08, 0.22), 0.048, M['z1_gdark'], 8)
    # Flush irregular slate-grey stepping stones (汀步石) in front lawn
    stone_pts = [
        (-2.6, -2.4), (-1.9, -2.0), (-1.2, -1.8), (-0.4, -1.7), (0.3, -1.8),
        (1.0, -2.0), (1.7, -2.3), (2.4, -2.5), (3.1, -2.6), (3.8, -2.4),
        (-1.6, -2.9), (-0.9, -3.0), (-0.1, -2.9), (0.7, -2.9), (1.5, -3.1),
    ]
    for sx_, sy_ in stone_pts:
        rad = float(RZ1.uniform(0.24, 0.36))
        asp = float(RZ1.uniform(0.75, 1.28))
        n_ = 8
        poly = [(sx_ + rad * asp * math.cos(2 * math.pi * k / n_ + float(RZ1.uniform(-0.18, 0.18))),
                 sy_ + rad * math.sin(2 * math.pi * k / n_ + float(RZ1.uniform(-0.18, 0.18))))
                for k in range(n_)]
        gm.prism([_xf2(pos, yaw, px, py) for px, py in poly], -0.01, 0.016, M['z1_step_st'])

    fm = MB('MengxiTulips')      # tulips flower in April (p12_10) and the scene is late autumn: only the random numbers are used, the mesh is never built
    # Richer twin flowerbed soil mounds & ~170 6-petal cupped orange/magenta tulips (positioned forward-right so open lawn surrounds pedestal like p00_07.jpg)
    for bed_cx, bed_cy, rx, ry, count, pal in (
            (0.1, -4.15, 2.25, 0.65, 108, ('z1_tulip_o', 'z1_tulip_m')),
            (3.45, -2.55, 1.30, 0.46, 64, ('z1_tulip_m', 'z1_tulip_m'))):
        bed_poly = [_xf2(pos, yaw, bed_cx + rx * math.cos(a), bed_cy + ry * math.sin(a))
                    for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
        fm.prism(bed_poly, -0.02, 0.035, E.soil)
        for _ in range(count):
            ang = float(RZ1.uniform(0, 2 * math.pi))
            rr_ = math.sqrt(float(RZ1.uniform(0.0, 0.94)))
            lx = bed_cx + rx * rr_ * math.cos(ang)
            ly = bed_cy + ry * rr_ * math.sin(ang)
            h_ = float(RZ1.uniform(0.24, 0.42))
            lean_x = float(RZ1.uniform(-0.04, 0.04))
            lean_y = float(RZ1.uniform(-0.04, 0.04))
            fm.tube(T(lx, ly, 0.03), T(lx + lean_x, ly + lean_y, h_), 0.008, M['z1_stem'], 4)
            for la in (float(RZ1.uniform(0, 6.28)), float(RZ1.uniform(0, 6.28)), float(RZ1.uniform(0, 6.28))):
                dx, dy = math.cos(la) * 0.065, math.sin(la) * 0.065
                fm.face([T(lx, ly, 0.04), T(lx + dx, ly + dy, h_ * 0.55),
                         T(lx + dx * 0.7, ly + dy * 0.7, h_ * 0.82), T(lx + dx * 0.1, ly + dy * 0.1, h_ * 0.45)],
                        M['z1_stem'])
            bmat = M[pal[int(RZ1.integers(len(pal)))]] if ly > bed_cy else M['z1_tulip_m']
            bx_, by_, bz_ = T(lx + lean_x, ly + lean_y, h_)
            for pk in range(6):
                pa = pk * math.pi / 3 + float(RZ1.uniform(-0.18, 0.18))
                c_p, s_p = math.cos(pa), math.sin(pa)
                fm.face([(bx_, by_, bz_),
                         (bx_ + c_p * 0.040 - s_p * 0.018, by_ + s_p * 0.040 + c_p * 0.018, bz_ + 0.038),
                         (bx_ + c_p * 0.030, by_ + s_p * 0.030, bz_ + 0.088),
                         (bx_ + c_p * 0.040 + s_p * 0.018, by_ + s_p * 0.040 - c_p * 0.018, bz_ + 0.038)], bmat)
    gm.build(cS)

def _build_ilovecup(E, cS, M):
    """「I love CUP」3D landmark matching p02_05.jpg."""
    pos, yaw = ILOVECUP_POS, ILOVECUP_YAW
    T = lambda lx, ly, lz: _xf3(pos, yaw, lx, ly, lz)

    m = MB('ILoveCUP')
    # Low red plinth (7.20m wide x 0.92m deep x 0.56m high)
    m.box(-3.60, 3.60, -0.46, 0.46, -0.02, 0.56, M['z1_cup_red'], X=T)
    m.box(-3.64, 3.64, -0.49, 0.49, 0.52, 0.57, M['z1_cup_red'], X=T, bottom=True)

    # White stylized derrick / M key-arch gateway on the right end (p02_05.jpg)
    # Extrude cleanly in two solid arch legs + upper cross-crown so center cutout stays hollow
    def _quad_ext(poly2, y0, y1, mat):
        n_ = len(poly2)
        m.face([T(x, y0, z) for x, z in poly2], mat)
        m.face([T(x, y1, z) for x, z in poly2[::-1]], mat)
        for i in range(n_):
            j = (i + 1) % n_
            m.face([T(poly2[i][0], y0, poly2[i][1]), T(poly2[j][0], y0, poly2[j][1]),
                    T(poly2[j][0], y1, poly2[j][1]), T(poly2[i][0], y1, poly2[i][1])], mat)
    leg_l = [(1.42, 0.56), (1.76, 1.88), (2.12, 1.88), (2.06, 1.24), (1.76, 0.56)]
    leg_r = [(2.92, 0.56), (2.62, 1.24), (2.56, 1.88), (2.92, 1.88), (3.26, 0.56)]
    crown = [(2.04, 1.24), (2.12, 1.88), (2.34, 1.58), (2.56, 1.88), (2.64, 1.24), (2.34, 1.40)]
    for part in (leg_l, leg_r, crown):
        _quad_ext(part, -0.14, 0.14, M['z1_cup_w'])

    # Sweeping curved red steel ribbon arcs behind letters (p02_05.jpg)
    def _ribbon(pts_xz, w, y0, y1):
        P = np.array(pts_xz, float)
        for i in range(len(P) - 1):
            d = P[i + 1] - P[i]
            l = float(np.linalg.norm(d)) + 1e-9
            n_ = np.array([-d[1], d[0]]) / l * (w / 2)
            _quad_ext([tuple(P[i] - n_), tuple(P[i + 1] - n_), tuple(P[i + 1] + n_), tuple(P[i] + n_)],
                      y0, y1, M['z1_cup_red'])
    # Three parallel slanted sweeping ribbons on the left edge
    for ox in (-0.36, -0.02, 0.32):
        ts = np.linspace(0, 1, 14)
        arc_l = [(-2.60 + ox - 1.35 * t, 0.56 + 1.55 * t ** 0.85) for t in ts]
        _ribbon(arc_l, 0.085, 0.24, 0.36)
    # Two bold overarching red ribbons sweeping over CUP & the white arch
    ts = np.linspace(0, 1, 28)
    for dy, h_arc in ((0.0, 2.02), (0.14, 1.78)):
        arch_r = [(-1.25 + 4.95 * t, 0.56 + (h_arc - 0.56) * math.sin(math.pi * t) ** 0.78) for t in ts]
        _ribbon(arch_r, 0.095, 0.26 + dy * 0.4, 0.38 + dy * 0.4)
    m.build(cS)

    # Sculpted glossy smooth-shaded 3D red heart (♥), outward CCW normals
    hm = MB('ILoveCUP_Heart')
    nu = 30
    profile = []
    for i in range(nu):
        t = 2.0 * math.pi * i / nu
        hx = 0.032 * (16.0 * math.sin(t) ** 3)
        hz = 0.032 * (13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t))
        profile.append((hx, hz))
    profile.reverse()
    # Puff heart cleanly front & back for lush sculptural look, firmly seated in plinth
    h_cx, h_cz = -1.92, 1.07
    rings = []
    for sc, yy in ((0.45, -0.22), (0.85, -0.15), (1.0, -0.05), (1.0, 0.05), (0.85, 0.15), (0.45, 0.22)):
        rings.append([T(h_cx + x * sc, yy, h_cz + z * sc) for x, z in profile])
    _mb_loft(hm, rings, M['z1_cup_heart'], cap0=True, cap1=True)
    hm.build(cS, smooth=True)

    # Bold white 3D front plinth slogan (E.text uses align_y='BOTTOM')
    _text(E, '厚积薄发  开物成务', 0.33, M['z1_cup_w'], cS, T(0.0, -0.475, 0.14),
          (math.pi / 2, 0.0, yaw), ext=0.025, bevel=0.004, font='STXINGKA.TTF', space=1.18,
          name='ILoveCUP_Motto')
    # Chunky 3D white extruded I and CUP letters resting firmly on plinth top (z=0.56)
    _text(E, 'I', 1.38, M['z1_cup_w'], cS, T(-2.82, 0.0, 0.55),
          (math.pi / 2, 0.0, yaw), ext=0.18, bevel=0.015, font='arialbd.ttf', name='ILoveCUP_I')
    _text(E, 'CUP', 1.36, M['z1_cup_w'], cS, T(0.05, 0.0, 0.55),
          (math.pi / 2, 0.0, yaw), ext=0.18, bevel=0.015, font='arialbd.ttf', space=1.08, name='ILoveCUP_CUP')

def _fitness_details(cS, M):
    """Subtle wheel curb stops inside existing bay(-107, -200.8) & pedestrian bollards (p01_14.jpg)."""
    m = MB('FitnessHallBollards')
    # Concrete wheel stops near rear of each of the 18 stalls at y=-200.8
    for i in range(18):
        cx = -107.0 + 2.5 * i + 1.25
        m.box(cx - 0.78, cx + 0.78, -200.18, -199.98, -0.02, 0.11,
              M['z1_bump_y'] if i % 2 == 0 else M['z1_rail_w'])
    # White pedestrian curb bollards along south walk, keeping entrance clear (-85.8..-77.8)
    for bx in np.arange(-105.0, -49.0, 3.6):
        if -86.2 < bx < -77.4:
            continue
        m.cyl(bx, -192.45, 0.058, 0.055, -0.02, 0.76, M['z1_rail_w'], 12)
        m.cyl(bx, -192.45, 0.060, 0.060, 0.56, 0.65, M['z1_rail_o'], 12, cap=False)
        m.ball(bx, -192.45, 0.77, 0.056, M['z1_rail_w'], 10)
    m.build(cS)

def _clear_veg(cV, E=None):
    """Remove conflicting general-pass trees/bushes/litter inside Mengxi Yuan & I love CUP footprints."""
    kill_pref = ('CG', 'CB', 'CP', 'CC', 'CM', 'CT', 'Bush', 'Hedge', 'Flower', 'LeafSparse', 'Litter', 'Broad', 'Ginkgo', 'Shrub')
    colls = [cV] + ([E.cVeg] if E is not None and hasattr(E, 'cVeg') else [])
    for col in colls:
        for o in list(col.objects):
            if o.type != 'MESH' or not o.data or o.data.users <= 1:
                continue
            if not o.data.name.startswith(kill_pref):
                continue
            px, py = o.location[0], o.location[1]
            if math.hypot(px - MENGXI_POS[0], py - MENGXI_POS[1]) < 7.5 or \
               math.hypot(px - ILOVECUP_POS[0], py - ILOVECUP_POS[1]) < 4.8:
                bpy.data.objects.remove(o)

def site(E, camp, cS, cV, protos, cars):
    """Build Zone 1 site details: fence dwarf walls, Mengxi Yuan, I love CUP, Fitness Hall bollards."""
    M = _mats(camp.M)
    _clear_veg(cV, E)
    fence_upgrade(E, cS, M)
    _build_mengxi(E, cS, M)
    _build_ilovecup(E, cS, M)
    _fitness_details(cS, M)

# ---------------------------------------------------------------- 5. Cameras
def cameras(E):
    """Add Zone 1 hero cameras matching reference compositions."""
    look = E.look
    look('Campus_NorthGate', (-20.6, 170.6, 2.2), (.5, 156.4, 2.6), 28, (1500, 1000))
    look('Campus_SouthGate', (-6.0, -292.5, 1.95), (-0.4, -279.8, 1.8), 28, (1500, 1000))
    look('Campus_SouthGateIn', (-4.26, -263.9, 1.6), (-4.26 + 3.85, -263.9 - 9.23, 1.6), 24.5, (1600, 900))      # solved from BV1V5hk6QEc5 06:08
    look('Campus_Mengxi', _xf3(MENGXI_NEW, MENGXI_TURN, 9.0, -4.2, 1.50),
         _xf3(MENGXI_NEW, MENGXI_TURN, 0.9, 0.5, 1.40), 40, (1500, 1000))
    look('Campus_ILoveCUP', _xf3(ILOVECUP_POS, ILOVECUP_YAW, 0.0, -5.4, 1.55),
         _xf3(ILOVECUP_POS, ILOVECUP_YAW, 0.0, 0.0, 1.25), 24, (1500, 1000))
    for k, ev in (('Campus_ILoveCUP', 0.15),):
        bpy.data.objects[k]['ev'] = ev
