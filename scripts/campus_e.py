# East Campus (Fifth Teaching Building precinct, Huicai Dorms 2-7, Third Canteen,
# Express Service Center, Youth《青春》sculpture, Song Stone, health track, west athletic courts,
# South Gate guardrails & perimeter fence).
# TRUE metres, scene frame (library centre = origin, +Y = campus axis north).
# Isolated RNG (RE) & unique material prefix (E_) so earlier buildings/vegetation stay unchanged.
#
# Public interface:
#   WEST_LOT_MODE  = 'courts' | 'park'
#   YOUTH_POS      = (486.0, -456.0)
#   SONGSTONE_POS  = (534.0, -562.0)
#   FOOT           = [poly, ...]  (populated at import for check_placement & campus_s)
#   buildings(c, E)
#   site(E, camp, cS, cV, protos, cars)
#   cameras(E)

import bpy, math, os
import numpy as np
from kit2 import *
from kit import inst, line
from campus_b import rc, inset, inside
import campus_e2      # second pass: re-traced buildings, courts, roads, pond

# ================================================================ top-level config
WEST_LOT_MODE = 'construction'  # 'construction' (active site w/ cranes, hoarding, dust net) | 'courts' | 'park'
YOUTH_POS     = (486.0, -456.0)
SONGSTONE_POS = (534.0, -562.0)

RE = np.random.default_rng(202613)

# ================================================================ exact true-metre plans
# Replacing all 16 coarse ContextMain boxes from build.py + express/locker shed + east lab.
# MainBuilding bbox is x=[423.01, 522.21], y=[-576.69, -515.39]; keep >=1.2 m clear!
POND_C  = (572.4, -545.65)
POND_RX = 20.3
POND_RY = 25.4
SOUTH_GATE_C = (474.89, -654.91)
SOUTH_ROAD_N = -681.12

# (name, x0, x1, y0, y1, height_m, kind)
HUICAI_BARS = [
    ('E_Huicai_S1', 505.4, 579.3, -413.4, -393.4, 18.2, 'coral'),
    ('E_Huicai_S2', 587.5, 666.0, -412.7, -392.3, 18.2, 'coral'),
    ('E_Huicai_M1', 505.8, 579.7, -367.8, -344.4, 18.2, 'soft'),
    ('E_Huicai_M2', 587.9, 666.4, -366.2, -343.2, 18.2, 'soft'),
    ('E_Huicai_N1', 506.2, 580.1, -313.6, -291.9, 18.2, 'soft'),
    ('E_Huicai_N2', 588.3, 666.8, -311.2, -289.1, 18.2, 'soft'),
]
NORTH_DORMS = [
    ('E_Dorm_N1', 429.2, 470.7, -400.6, -354.1, 16.8, 'cream'),
    ('E_Dorm_N2', 369.6, 413.9, -406.9, -299.5, 16.2, 'soft'),
]
WEST_HALLS = [
    ('E_WestHall_N', 377.7, 415.3, -520.2, -499.2, 11.4, 'rose'),
    ('E_WestHall_S', 377.3, 418.4, -566.0, -539.8, 11.4, 'rose'),
]
EXPRESS_WINGS = [
    ('E_Express_L1', 304.4, 363.8, -376.1, -364.9, 12.5, 'grey'),
    ('E_Express_L2', 317.0, 334.8, -361.3, -312.8, 12.5, 'grey'),
]
ANNEX_BOX   = (503.6, 524.0, -514.2, -466.5)   # E_RedLow, 1.2 m north of MainBuilding
CANTEEN3    = (404.9, 449.2, -613.6, -596.7)   # W_Canteen3, 3F rose & cream
SUPERMARKET = (378.5, 410.9, -635.2, -617.7)   # W_GreyS, 2F retail
EAST_LAB    = (612.0, 658.9, -520.5, -497.6)   # E_Block, 3-4F modern lab
EXPRESS_SHED = (336.0, 358.0, -382.5, -377.8)  # self-pickup shed + smart lockers (p12_19/20)
CARPORT_E   = (542.0, 566.0, -456.0, -448.8)   # solar carport canopy (p12_37)
CARPORT_NW  = (336.0, 354.0, -396.0, -389.5)   # solar bike carport near express
WEST_LOT    = (287.0, 356.5, -650.0, -442.0)   # replaces DustNet (z=0.0..0.06)

# Populated at import so campus_s / check_placement see true world footprints
FOOT = [
    *[rc(x0, x1, y0, y1) for _, x0, x1, y0, y1, _, _ in HUICAI_BARS], *campus_e2.FOOT,
]

# Smooth health track spine (p12_16, p12_35): runs along Huicai south court & east bend
HEALTH_TRACK = [
    (472.0, -442.0), (492.0, -432.0), (508.0, -424.5), (534.0, -422.5),
    (568.0, -422.5), (596.0, -424.0), (620.0, -430.0), (646.0, -430.0),
    (672.0, -426.0), (681.0, -438.0), (680.0, -468.0), (664.0, -482.0),
    (622.0, -486.0), (586.0, -484.0), (558.0, -470.0), (534.0, -460.0),
    (508.0, -446.0), (484.0, -446.0),
]

# ================================================================ materials (E_ prefix)
_MATS = {}

def mats(c=None):
    if _MATS:
        return _MATS
    M = _MATS
    t = mat_tile
    p = mat_plain
    # coral tones of p01_00 / p12_04: kept for the two northern dormitories (the Huicai bars use campus_hc.py)
    M['coral']      = t('E_Coral',      (.58, .125, .085), (.53, .112, .076), (.34, .075, .052), 2.4, 2.8, .008, .66, streak=.06, blotch=.10, speck=.04)
    M['coral_soft'] = t('E_CoralSoft',  (.46, .165, .158), (.42, .150, .145), (.28, .105, .102), 2.4, 2.8, .008, .68, streak=.06, blotch=.10, speck=.04)
    M['cream_bay']  = t('E_CreamBay',   (.62, .560, .430), (.57, .515, .395), (.38, .340, .260), 1.4, 2.6, .006, .58, streak=.05, blotch=.08, speck=.03)
    M['cream_wall'] = t('E_CreamWall',  (.55, .500, .410), (.51, .465, .380), (.33, .300, .245), 2.8, 3.0, .008, .65, streak=.07, blotch=.10)
    M['belt_w']     = p('E_BeltWhite',  (.64, .630, .600), .52, var=.04)
    M['shop_blue']  = p('E_ShopBlue',   (.028, .135, .330), .42, var=.06)
    M['awn_blue']   = mat_glass('E_AwningBlue', (.04, .22, .52), (.12, .38, .72), .22, .05, .12)
    M['door_blue']  = p('E_DoorBlue',   (.045, .260, .540), .40, var=.06)
    M['rail_w']     = p('E_RailWhite',  (.68, .685, .675), .36, .25, var=.04)
    M['plinth_d']   = t('E_PlinthDark', (.14, .140, .145), (.12, .120, .125), (.05, .05, .055), .9, .45, .008, .55, streak=.05)
    M['engrave']    = p('E_MarbleEngrave', (.72, .705, .680), .78, var=.04)
    # Third Canteen (p11_03, p01_03) + interior dining table colors (BV1V5hk6QEc5, BV1eu4y1B77N)
    M['can_rose']   = t('E_CanteenRose',  (.42, .165, .165), (.38, .150, .150), (.24, .095, .095), 2.2, 2.8, .008, .62, streak=.06, blotch=.10)
    M['can_cream']  = t('E_CanteenCream', (.56, .510, .460), (.52, .475, .425), (.34, .310, .280), 2.2, 2.8, .008, .60, streak=.05, blotch=.08)
    M['sign_blue']  = p('E_SignBlue',     (.015, .120, .460), .30, var=.04)
    M['tbl_green']  = p('E_TableGreen',   (.08, .36, .20), .48, var=.06)
    M['tbl_blue']   = p('E_TableBlue',    (.06, .24, .48), .48, var=.06)
    M['sky_w']      = mat_glass('E_SkylightWhite', (.52, .58, .62), (.72, .76, .78), .42, .05, .08)
    # East Wing Annex (brick-red low wing)
    M['annex_red']  = t('E_AnnexBrick', (.34, .105, .068), (.30, .092, .060), (.18, .072, .052), .48, .22, .012, .72, .5, streak=.08, blotch=.12)
    # East Lab Center & Supermarket (crisp modern light grey/white)
    M['lab_w']      = t('E_LabWhite', (.52, .530, .540), (.48, .490, .500), (.22, .225, .235), 1.6, 1.2, .010, .44, streak=.05, blotch=.07)
    M['lab_g']      = t('E_LabGrey',  (.18, .200, .225), (.16, .180, .205), (.08, .09, .10), 1.2, 1.2, .010, .46, streak=.05)
    M['cop']        = p('E_Coping',   (.50, .495, .480), .56, var=.07)
    M['rf_d']       = p('E_RoofFelt', (.12, .122, .128), .90, var=.30, scale=.18, bump=.3)
    M['rf_g']       = p('E_RoofGravel', (.24, .235, .220), .92, var=.25, scale=.22, bump=.35)
    # Glass & frames & AC
    M['gl_b']       = mat_glass('E_GlassBlue', (.012, .036, .078), (.07, .14, .22), .22, .025, .12)
    M['gl_d']       = mat_glass('E_GlassDark', (.008, .014, .020), (.05, .07, .085), .20, .02, .08)
    M['gl_c']       = mat_glass('E_GlassShop', (.016, .028, .036), (.16, .19, .20), .24, .03, .04)
    M['fr_w']       = p('E_FrameWhite', (.62, .63, .62), .36, .08, var=.03)
    M['fr_d']       = p('E_FrameDark',  (.055, .062, .072), .38, .42, var=.04)
    M['ac_w']       = p('E_ACWhite',    (.58, .58, .56), .48, var=.08)
    M['ac_g']       = p('E_ACGrille',   (.08, .085, .09), .62)
    # Express center & smart lockers (p12_19, p12_20)
    M['exp_red']    = p('E_ExpressRed',   (.56, .022, .018), .34, var=.04)
    M['exp_blue']   = p('E_CanopyBlue',   (.028, .260, .640), .44, var=.06)
    M['loc_w']      = p('E_LockerWhite',  (.66, .66, .65), .38, var=.04)
    M['loc_dk']     = p('E_LockerDark',   (.04, .045, .055), .35, .35)
    M['loc_yel']    = p('E_LockerYellow', (.72, .50, .04), .38, var=.04)
    M['loc_ora']    = p('E_LockerOrange', (.68, .22, .04), .38, var=.04)
    M['kiosk']      = p('E_KioskSilver',  (.46, .48, .50), .28, .72, var=.05)
    M['kiosk_scr']  = mat_emit('E_KioskScreen', (.22, .52, .95), 1.4)
    # Solar panels (p12_37)
    M['solar']      = t('E_SolarPanel', (.045, .052, .072), (.038, .044, .062), (.62, .64, .66), 1.02, 1.65, .028, .15, streak=0, speck=0, grime=0)
    M['galv']       = p('E_GalvSteel',  (.38, .40, .42), .36, .78, var=.08)
    # 《青春》sculpture (p00_08, p01_00, p01_09, p01_12)
    M['silver']     = p('E_SilverSculpt', (.78, .80, .82), .18, .96, var=.05, scale=4.0)
    M['ibeam']      = p('E_IBeam',        (.055, .058, .062), .38, .65, var=.06)
    M['plinth_t']   = t('E_PlinthTile',   (.055, .060, .066), (.045, .050, .055), (.28, .28, .27), .30, .10, .008, .28, streak=.04, blotch=.06)
    # 「我为祖国献石油」Song Stone
    M['marble']     = p('E_MarbleWhite',  (.76, .75, .72), .32, var=.09, scale=2.2, bump=.08, bscale=8.0)
    M['gran_dk']    = t('E_GraniteDark',  (.085, .090, .095), (.072, .076, .082), (.035, .038, .040), .8, .4, .008, .42, blotch=.14)
    M['song_gold']  = p('E_SongGold',     (.66, .34, .05), .25, .86, var=.04)
    M['song_red']   = p('E_SongRed',      (.48, .025, .020), .42, var=.04)
    # Health track, pergola & bench (p12_16, p12_35)
    M['health_r']   = p('E_HealthRed',    (.36, .088, .055), .88, var=.12, scale=4.0, bump=.35, bscale=45.0)
    M['bench_br']   = p('E_BenchBrown',   (.22, .095, .048), .48, var=.14, scale=3.0)
    M['picket_w']   = p('E_PicketWhite',  (.68, .68, .66), .40, var=.04)
    M['notice_r']   = p('E_NoticeRed',    (.50, .045, .035), .42, var=.05)
    M['wisteria']   = mat_leaf('E_WisteriaLeaf', (.048, .135, .022), (.210, .335, .042), .32)
    # Construction site materials (replaces west courts per user field correction)
    M['site_dirt']  = p('E_SiteDirt',     (.26, .22, .165), .94, var=.24, scale=.18, bump=.45, bscale=16.0)
    M['site_gravel'] = p('E_SiteGravel',  (.32, .315, .305), .92, var=.20, scale=.35, bump=.42, bscale=28.0)
    M['dust_net']   = p('E_DustNetMesh',  (.065, .195, .135), .92, var=.22, scale=.35, bump=.35, bscale=22.0)
    M['hoard_w']    = p('E_HoardWhite',   (.74, .75, .76), .42, .15, var=.04)
    M['hoard_b']    = p('E_HoardBlue',    (.035, .185, .48), .38, .25, var=.05)
    M['hoard_g']    = p('E_HoardGreen',   (.028, .165, .062), .48, .18, var=.05)
    M['raw_conc']   = p('E_RawConcrete',  (.34, .345, .34), .85, var=.18, scale=.45, bump=.28, bscale=24.0)
    M['safe_net']   = p('E_SafetyNet',    (.040, .265, .105), .78, var=.14, scale=.8, bump=.22, bscale=30.0)
    M['crane_y']    = p('E_CraneYellow',  (.78, .54, .02), .36, .30, var=.05)
    M['rebar_dk']   = p('E_RebarDark',    (.11, .105, .10), .55, .65, var=.08)
    # West sports courts (blue running track + red/green courts per BV1Ke4y1s7Bp @03:35)
    M['ct_red']     = p('E_CourtRed',     (.34, .078, .058), .82, var=.08, scale=1.2)
    M['ct_grn']     = p('E_CourtGreen',   (.052, .165, .072), .84, var=.08, scale=1.2)
    M['ct_blu']     = p('E_CourtBlue',    (.048, .135, .300), .82, var=.06, scale=1.2)
    M['track_r']    = p('E_TrackRed',     (.38, .095, .062), .88, var=.10, scale=2.0, bump=.28, bscale=40.0)
    M['track_b']    = p('E_TrackBlue',    (.055, .185, .380), .86, var=.10, scale=2.0, bump=.26, bscale=40.0)
    M['chain_g']    = p('E_ChainGreen',   (.035, .145, .062), .48, .35)
    M['hoop_org']   = p('E_HoopOrange',   (.74, .16, .02), .36, .35)
    M['flood_on']   = mat_emit('E_FloodOn', (1.0, .96, .88), 2.2)
    # South Gate guardrails & barriers
    M['gd_w']       = p('E_GuardWhite',   (.74, .75, .74), .30, .20, var=.03)
    M['gd_o']       = p('E_GuardOrange',  (.82, .20, .02), .28, var=.05)
    M['bar_red']    = p('E_BarrierRed',   (.58, .025, .02), .32, var=.04)
    M['bar_yel']    = p('E_BarrierYellow', (.72, .46, .03), .34, var=.05)
    M['fence_dk']   = p('E_FenceDark',    (.07, .075, .085), .45, .40)
    # Landscaping & paving
    M['paint_w']    = p('E_PaintWhite',   (.72, .72, .69), .68, var=.08)
    M['forsythia']  = mat_leaf('E_ForsythiaYel', (.46, .30, .010), (.84, .62, .030), .35)
    M['rose_p']     = mat_leaf('E_RosePink',     (.38, .08, .12), (.68, .20, .28), .25)
    M['rose_r']     = mat_leaf('E_RoseRed',      (.28, .018, .022), (.54, .045, .055), .25)
    M['deck_wood']  = p('E_DeckWood',     (.24, .12, .055), .62, var=.20, scale=2.5, bump=.25, bscale=20.0)
    M['bin_ss']     = p('E_BinStainless', (.54, .56, .58), .28, .82, var=.05)
    M['bin_bl']     = p('E_BinBlue',      (.035, .18, .48), .40)
    M['bin_dk']     = p('E_BinDark',      (.07, .075, .08), .45)
    M['pond_cop']   = t('E_PondCoping',   (.36, .35, .33), (.32, .31, .29), (.14, .14, .13), 1.0, .4, .008, .62, blotch=.14)
    return M

# ================================================================ small geometry helpers
def _text(E, text, size, mat, coll, loc, rot, font='simhei.ttf', ext=.025, space=1.0, align='CENTER'):
    o = E.text(text, size, mat, coll, ext)
    o.data.bevel_depth = .003
    o.data.space_character = space
    o.data.align_x = align
    f = os.path.join(r'C:\Windows\Fonts', font)
    if os.path.exists(f):
        o.data.font = bpy.data.fonts.load(f, check_existing=True)
    o.location = loc
    o.rotation_euler = rot
    return o

def _ac_unit(mb, P, t, z, M, d=0.0):
    pbox(mb, P, t - .40, t + .40, z, z + .54, d, d + .28, M['ac_w'])
    mb.face([P(t - .28, z + .08, d + .285), P(t + .12, z + .08, d + .285),
             P(t + .12, z + .46, d + .285), P(t - .28, z + .46, d + .285)], M['ac_g'])

def _roof_solar_bank(mb, x0, x1, y0, y1, z0, M, rows=2):
    """Rooftop solar module arrays on concrete piers & steel struts (p12_37)."""
    if x1 - x0 < 6.0 or y1 - y0 < 5.0:
        return
    dy = (y1 - y0) / max(1, rows)
    for r in range(rows):
        yr = y0 + (r + .5) * dy
        w = min(3.4, dy * .68)
        n_mod = max(2, int((x1 - x0) / 1.45))
        dx = (x1 - x0) / n_mod
        # concrete piers & diagonal struts every 3 modules
        for i in range(0, n_mod + 1, 3):
            px = x0 + min(i * dx, x1 - x0)
            mb.box(px - .18, px + .18, yr - w * .38, yr - w * .38 + .36, z0, z0 + .35, M['cop'])
            mb.box(px - .18, px + .18, yr + w * .38 - .36, yr + w * .38, z0, z0 + .35, M['cop'])
            mb.tube((px, yr - w * .34, z0 + .32), (px, yr - w * .34, z0 + .72), .035, M['galv'], 5)
            mb.tube((px, yr + w * .34, z0 + .32), (px, yr + w * .34, z0 + 1.52), .035, M['galv'], 5)
            mb.tube((px, yr - w * .34, z0 + .40), (px, yr + w * .34, z0 + 1.38), .022, M['galv'], 4)
        # sloped glass-cell face (facing south, normal +Y/-Z? No, CCW looking from +Z -> +Z/+Y upward-south!)
        mb.face([(x0, yr - w / 2, z0 + .68), (x1, yr - w / 2, z0 + .68),
                 (x1, yr + w / 2, z0 + 1.58), (x0, yr + w / 2, z0 + 1.58)],
                M['solar'], [(0, 0), (x1 - x0, 0), (x1 - x0, w), (0, w)])
        # silver frame rails
        mb.tube((x0, yr - w / 2, z0 + .67), (x1, yr - w / 2, z0 + .67), .028, M['galv'], 4)
        mb.tube((x0, yr + w / 2, z0 + 1.57), (x1, yr + w / 2, z0 + 1.57), .028, M['galv'], 4)

def _bay_window(mb, P, t, z0, fh, M, w=2.35, proj=.68):
    """Cream protruding trapezoidal 3-face bay window matching p12_04.jpg."""
    hw = w / 2
    hw2 = hw - .30
    zb, zt = z0 + .35, z0 + fh - .28
    zw0, zw1 = z0 + .90, z0 + fh - .52
    # bottom & top cream soffit/hood slabs (trapezoid)
    pts_b = [P(t - hw, zb, 0), P(t + hw, zb, 0), P(t + hw2, zb, proj), P(t - hw2, zb, proj)]
    pts_t = [P(t - hw, zt, 0), P(t + hw, zt, 0), P(t + hw2, zt, proj), P(t - hw2, zt, proj)]
    mb.face(pts_b[::-1], M['cream_bay'])
    mb.face(pts_t, M['cream_bay'])
    # lower cream apron & upper lintel (3 faces)
    def _wrap_band(za, zc, mat):
        for (a, da), (b, db) in (
            ((-hw, 0), (-hw2, proj)),
            ((-hw2, proj), (hw2, proj)),
            ((hw2, proj), (hw, 0)),
        ):
            mb.face([P(t + a, za, da), P(t + b, za, db), P(t + b, zc, db), P(t + a, zc, da)], mat)
    _wrap_band(zb, zw0, M['cream_bay'])
    _wrap_band(zw1, zt, M['cream_bay'])
    # angled glass panes & white vertical mullions
    _wrap_band(zw0, zw1, M['gl_b'])
    for a, da in ((-hw, 0), (-hw2, proj), (hw2, proj), (hw, 0)):
        mb.tube(P(t + a, zw0, da), P(t + a, zw1, da), .042, M['fr_w'], 5)
    # center mullion & transom on front face
    mb.tube(P(t, zw0, proj + .01), P(t, zw1, proj + .01), .032, M['fr_w'], 4)
    zm_ = zw0 + (zw1 - zw0) * .68
    mb.tube(P(t - hw2, zm_, proj + .01), P(t + hw2, zm_, proj + .01), .028, M['fr_w'], 4)

def _arched_awning(mb, P, t0, t1, z_base, proj, M, n_arc=8):
    """Translucent blue arched ground-floor shop awning (p12_04.jpg)."""
    for i in range(n_arc):
        u0, u1 = i / n_arc, (i + 1) / n_arc
        d0, d1 = proj * u0, proj * u1
        z0 = z_base + .58 * math.cos(u0 * math.pi * .5)
        z1 = z_base + .58 * math.cos(u1 * math.pi * .5)
        mb.face([P(t0, z0, d0), P(t1, z0, d0), P(t1, z1, d1), P(t0, z1, d1)], M['awn_blue'])
    # end ribs & intermediate steel hoops
    for t in np.linspace(t0, t1, max(3, int((t1 - t0) / 2.8) + 1)):
        for i in range(n_arc):
            u0, u1 = i / n_arc, (i + 1) / n_arc
            mb.tube(P(t, z_base + .58 * math.cos(u0 * math.pi * .5), proj * u0),
                    P(t, z_base + .58 * math.cos(u1 * math.pi * .5), proj * u1), .022, M['galv'], 4)
        mb.tube(P(t, 0, proj - .06), P(t, z_base, proj - .06), .032, M['galv'], 5)
    mb.tube(P(t0, z_base, proj), P(t1, z_base, proj), .028, M['galv'], 4)

def _open_stairwell(mb, P, t0, t1, nf, fh, M):
    """Open-air white-railed end stairwell recess seen in p12_04.jpg."""
    for f in range(nf):
        z0 = f * fh
        pbox(mb, P, t0, t1, z0, z0 + .18, -.9, .05, M['belt_w'])
        if f > 0:
            # white metal vertical balustrade railing
            pbox(mb, P, t0 + .05, t1 - .05, z0 + 1.12, z0 + 1.18, .02, .08, M['rail_w'])
            for t in np.arange(t0 + .15, t1 - .10, .18):
                mb.tube(P(t, z0 + .16, .04), P(t, z0 + 1.15, .04), .013, M['rail_w'], 4)
            # angled stair flight hint behind landing
            mb.face([P(t0 + .2, z0 - fh * .45, -.75), P(t1 - .2, z0 + .12, -.25),
                     P(t1 - .2, z0 + .12, -.85), P(t0 + .2, z0 - fh * .45, -.85)], M['cop'])

# ================================================================ building builders
def _build_huicai(name, x0, x1, y0, y1, h, kind, M, coll):
    """walls, windows and the open stair: campus_hc.py, after the user photo"""
    L = x1 - x0 + (19.1 if x0 > 580 else 0); n = max(3, int((L - 4.0) / 5.2)); [RE.random() for _ in range(12 * (n - (2 if n >= 5 else 1)))]      # keep the shared random stream of the later blocks
    import campus_hc
    campus_hc.bar(name, x0, x1, y0, y1, h, M, coll, _ac_unit, stub='_N' not in name, shed=name.endswith('S1'))

def _build_residential_ns(name, x0, x1, y0, y1, h, kind, M, coll):
    """Tall N-S oriented dorm/apartment bar (N_G1, N_G2, Express_L2)."""
    mb = MB(name)
    nf = max(3, round(h / 3.1))
    fh = h / nf
    wall = M['coral_soft'] if kind == 'soft' else (M['cream_wall'] if kind == 'cream' else M['lab_w'])
    poly = rc(x0, x1, y0, y1)
    for i in range(4):
        P, L = line(poly[i], poly[(i + 1) % 4])
        n_w = max(1, int((L - 2.6) / 3.8))
        ops = []
        if L > 8.0:
            pitch = (L - 2.6) / max(1, n_w)
            for j in range(n_w):
                tw = 1.3 + (j + .5) * pitch
                for f in range(nf):
                    if f == 0 and kind == 'grey':
                        ops.append(dict(t=tw, z=1.65, w=min(2.6, pitch * .68), h=2.4, glass=M['gl_c'], frame=M['fr_d'], mull=(2, 1), deep=.18))
                    else:
                        ops.append(dict(t=tw, z=f * fh + fh * .54, w=min(2.15, pitch * .58), h=fh * .54, glass=M['gl_b'], frame=M['fr_w'], mull=(2, 1), deep=.18, sill=M['belt_w']))
                        if f > 0 and RE.random() < .55:
                            _ac_unit(mb, P, tw + min(1.25, pitch * .33), f * fh + .45, M)
        facade(mb, P, 0, L, 0, h, wall, ops, M['fr_w'])
        pbox(mb, P, 0, L, -.1, .50, 0, .06, M['plinth_d'], skip='B')
        for f in range(1, nf):
            pbox(mb, P, -.03, L + .03, f * fh - .09, f * fh + .09, 0, .08, M['belt_w'], skip='B')
    par = .75
    zr = h - par
    q = inset(poly, .30)
    mb.face([(*pt, zr) for pt in q], M['rf_g'])
    for i in range(4):
        j = (i + 1) % 4
        mb.face([(*poly[i], h), (*poly[j], h), (*q[j], h), (*q[i], h)], M['cop'])
        mb.face([(*q[j], zr), (*q[i], zr), (*q[i], h), (*q[j], h)], wall)
    _roof_solar_bank(mb, x0 + 4.0, x1 - 4.0, y0 + 8.0, y1 - 8.0, zr + .02, M, rows=max(2, int((y1 - y0) / 14.0)))
    mb.build(coll)

def _build_west_hall(name, x0, x1, y0, y1, h, M, coll):
    """3F dusty rose-pink & cream framed hall (replaces W_PinkN / W_PinkS)."""
    mb = MB(name)
    nf = 3
    fh = h / nf
    poly = rc(x0, x1, y0, y1)
    for i in range(4):
        P, L = line(poly[i], poly[(i + 1) % 4])
        n_w = max(2, int((L - 3.0) / 4.2))
        pitch = (L - 3.0) / n_w
        ops = []
        for j in range(n_w):
            tw = 1.5 + (j + .5) * pitch
            for f in range(nf):
                ops.append(dict(t=tw, z=f * fh + fh * .54, w=min(2.6, pitch * .64), h=fh * .54,
                                glass=M['gl_b'], frame=M['fr_w'], mull=(3, 1), deep=.20, sill=M['can_cream']))
        facade(mb, P, 0, L, 0, h, M['can_rose'], ops, M['fr_w'])
        for f in range(1, nf):
            pbox(mb, P, -.04, L + .04, f * fh - .12, f * fh + .12, 0, .10, M['can_cream'], skip='B')
        pbox(mb, P, 0, L, -.1, .48, 0, .06, M['plinth_d'], skip='B')
    zr = h - .65
    q = inset(poly, .28)
    mb.face([(*pt, zr) for pt in q], M['rf_d'])
    for i in range(4):
        j = (i + 1) % 4
        mb.face([(*poly[i], h), (*poly[j], h), (*q[j], h), (*q[i], h)], M['cop'])
        mb.face([(*q[j], zr), (*q[i], zr), (*q[i], h), (*q[j], h)], M['can_rose'])
    mb.build(coll)

def _build_canteen3(E, M, coll):
    """Third Canteen matching p11_03.jpg (3F dusty rose & cream vertical pilasters,
    wide 6-pane white windows, blue sign fascia) AND p01_03.jpg left side."""
    x0, x1, y0, y1 = CANTEEN3
    h = 12.6
    nf = 3
    fh = h / nf
    mb = MB('E_Canteen3')
    poly = rc(x0, x1, y0, y1)
    # Main rectangular body
    for i in range(4):
        P, L = line(poly[i], poly[(i + 1) % 4])
        if i == 0:
            # South street front (p11_03.jpg): 3 wide bays + projecting rose right wing!
            ops = []
            for f in (1, 2):
                for tw in (8.0, 17.5, 27.0):
                    ops.append(dict(t=tw, z=f * fh + 2.05, w=7.2, h=2.15, glass=M['gl_c'], frame=M['fr_w'], mull=(6, 2), zs=[0, .68, 1], deep=.22, sill=M['can_cream']))
            # ground floor doors/glazing + subtle interior columns & green/blue 4-seat tables (BV1V5hk6QEc5, BV1eu4y1B77N)
            for tw in (8.0, 17.5, 27.0):
                ops.append(dict(t=tw, z=1.65, w=6.8, h=2.65, glass=M['gl_c'], frame=M['fr_w'], mull=(4, 1), deep=.22))
                # interior column + two 4-seat dining tables set back behind glazing
                pbox(mb, P, tw - .20, tw + .20, .02, 3.05, -2.6, -2.2, M['belt_w'])
                for dt, tm in ((-1.7, M['tbl_green']), (1.7, M['tbl_blue'])):
                    pbox(mb, P, tw + dt - .65, tw + dt + .65, .72, .78, -1.9, -1.1, tm)
                    pbox(mb, P, tw + dt - .55, tw + dt + .55, .42, .47, -2.15, -.85, M['fr_w'])
            # right projecting stair/wing panel
            for f in (1, 2):
                ops.append(dict(t=38.8, z=f * fh + 2.05, w=4.2, h=2.05, glass=M['gl_c'], frame=M['fr_w'], mull=(2, 2), zs=[0, .68, 1], deep=.20))
            facade(mb, P, 0, L, 0, h, M['can_rose'], ops, M['fr_w'])
            # cream vertical pilasters & horizontal floor bands
            for tp in (2.6, 12.7, 22.2, 31.8):
                pbox(mb, P, tp - .45, tp + .45, 0, h, 0, .28, M['can_cream'])
            for f in range(1, nf + 1):
                pbox(mb, P, -.06, 33.4, f * fh - .20, f * fh + .18, 0, .22, M['can_cream'])
            # Right rose-pink projecting wing block
            pbox(mb, P, 33.4, L + .2, 0, h + .4, 0, 1.4, M['can_rose'])
            pbox(mb, P, 33.3, L + .3, h + .25, h + .55, -.1, 1.55, M['cop'])
            # Blue fascia sign board restricted to central entrance bay (p11_03.jpg)
            pbox(mb, P, 13.18, 21.72, 3.38, 4.52, .08, .36, M['sign_blue'])
            pbox(mb, P, 13.15, 21.75, 3.33, 3.40, .08, .40, M['fr_w'])
            pbox(mb, P, 13.15, 21.75, 4.50, 4.57, .08, .40, M['fr_w'])
            # Canopy overhang at entrance
            pbox(mb, P, 13.5, 21.5, 3.05, 3.30, 0, 2.2, M['fr_w'])
            for tx in (13.8, 21.2):
                mb.cyl(*P(tx, 0, 2.05)[:2], .08, .08, 0, 3.05, M['fr_w'], 10)
        elif i == 1:
            # East end seen clearly from South Gate (p01_03.jpg left side!)
            ops = []
            for f in (1, 2):
                for tw in (4.5, 11.8):
                    ops.append(dict(t=tw, z=f * fh + 2.05, w=3.2, h=2.0, glass=M['gl_b'], frame=M['fr_w'], mull=(2, 1), deep=.20, sill=M['can_cream']))
            facade(mb, P, 0, L, 0, h, M['can_rose'], ops, M['fr_w'])
            for f in range(1, nf):
                pbox(mb, P, -.04, L + .04, f * fh - .16, f * fh + .16, 0, .14, M['can_cream'])
        else:
            n_w = max(2, int((L - 4.0) / 5.5))
            pitch = (L - 4.0) / n_w
            ops = [dict(t=2.0 + (j + .5) * pitch, z=f * fh + 2.05, w=min(3.8, pitch * .68), h=2.0, glass=M['gl_b'], frame=M['fr_w'], mull=(3, 1), deep=.20, sill=M['can_cream'])
                   for j in range(n_w) for f in (1, 2)]
            facade(mb, P, 0, L, 0, h, M['can_rose'], ops, M['fr_w'])
            for f in range(1, nf):
                pbox(mb, P, -.04, L + .04, f * fh - .14, f * fh + .14, 0, .10, M['can_cream'])
        pbox(mb, P, 0, L, -.1, .50, 0, .06, M['plinth_d'], skip='B')

    zr = h - .65
    q = inset(poly, .30)
    mb.face([(*pt, zr) for pt in q], M['rf_d'])
    for i in range(4):
        j = (i + 1) % 4
        mb.face([(*poly[i], h), (*poly[j], h), (*q[j], h), (*q[i], h)], M['cop'])
        mb.face([(*q[j], zr), (*q[i], zr), (*q[i], h), (*q[j], h)], M['can_rose'])
    # rooftop exhaust units + parallel white skylight strips on dark-gray roof (BV1Ke4y1s7Bp @02:35)
    mb.box(x0 + 6, x0 + 13, y0 + 4, y1 - 4, zr, h + 1.4, M['lab_w'], M['cop'])
    mb.box(x0 + 20, x0 + 24, y0 + 5, y0 + 9, zr, h + 1.1, M['ac_w'])
    for sy_ in np.linspace(y0 + 3.2, y1 - 3.2, 3):
        mb.box(x0 + 14.5, x1 - 5.5, sy_ - .55, sy_ + .55, zr, zr + .22, M['fr_w'])
        mb.face([(x0 + 14.6, sy_ - .48, zr + .24), (x1 - 5.6, sy_ - .48, zr + .24),
                 (x1 - 5.6, sy_ + .48, zr + .24), (x0 + 14.6, sy_ + .48, zr + .24)], M['sky_w'])
    mb.build(coll)

    # Blue sign text — full confirmed name '中国石油大学（北京）第三食堂' inside central bay
    _text(E, '中国石油大学（北京）第三食堂', 0.56, M['fr_w'], coll,
          (x0 + 17.45, y0 - .39, 3.66), (math.pi / 2, 0, 0),
          font='STXINGKA.TTF', ext=.022, space=1.00, align='CENTER')

def _build_supermarket(E, M, coll):
    """2F pale-grey retail building with 「石大年华超市」 overhanging entrance canopy (BV1V5hk6QEc5_0590.jpg)."""
    x0, x1, y0, y1 = SUPERMARKET
    h = 7.8
    mb = MB('E_Supermarket')
    poly = rc(x0, x1, y0, y1)
    for i in range(4):
        P, L = line(poly[i], poly[(i + 1) % 4])
        ops = []
        if i in (0, 1, 2):
            n_w = max(2, int((L - 3.0) / 5.0))
            pitch = (L - 3.0) / n_w
            for j in range(n_w):
                tw = 1.5 + (j + .5) * pitch
                ops.append(dict(t=tw, z=1.9, w=min(3.8, pitch * .72), h=2.8, glass=M['gl_c'], frame=M['fr_d'], mull=(3, 1), deep=.18))
                ops.append(dict(t=tw, z=5.6, w=min(3.2, pitch * .64), h=1.8, glass=M['gl_b'], frame=M['fr_w'], mull=(2, 1), deep=.18, sill=M['cop']))
        facade(mb, P, 0, L, 0, h, M['lab_w'], ops, M['fr_d'])
        pbox(mb, P, -.04, L + .04, 3.55, 3.92, 0, .20, M['lab_g'])
        pbox(mb, P, 0, L, -.1, .45, 0, .06, M['plinth_d'], skip='B')
        if i == 0:
            # 「石大年华超市」 projecting white entrance canopy + burgundy accent stripe + 3 granite steps (BV1V5hk6QEc5_0590)
            tc = L * .50
            pbox(mb, P, tc - 2.8, tc + 2.8, 3.25, 4.65, 0.0, 1.45, M['belt_w'])
            pbox(mb, P, tc - 2.82, tc + 2.82, 3.25, 3.54, 0.0, 1.48, M['exp_red'])
            for k in range(3):
                pbox(mb, P, tc - 2.7, tc + 2.7, 0.0, .42 - .14 * k, 0.0, 1.2 + .34 * k, E.granite, skip='B')
    zr = h - .55
    q = inset(poly, .28)
    mb.face([(*pt, zr) for pt in q], M['rf_g'])
    for i in range(4):
        j = (i + 1) % 4
        mb.face([(*poly[i], h), (*poly[j], h), (*q[j], h), (*q[i], h)], M['cop'])
        mb.face([(*q[j], zr), (*q[i], zr), (*q[i], h), (*q[j], h)], M['lab_w'])
    mb.build(coll)
    _text(E, '石大年华超市', 0.62, M['exp_red'], coll,
          ((x0 + x1) * .5, y0 - 1.50, 3.68), (math.pi / 2, 0, 0),
          font='simhei.ttf', ext=.025, space=1.08, align='CENTER')

def _build_east_annex(M, coll):
    """Refined 2F warm brick-red annex replacing blank E_RedLow."""
    x0, x1, y0, y1 = ANNEX_BOX
    h = 7.4
    mb = MB('E_EastWingAnnex')
    poly = rc(x0, x1, y0, y1)
    for i in range(4):
        P, L = line(poly[i], poly[(i + 1) % 4])
        n_w = max(2, int((L - 3.0) / 4.4))
        pitch = (L - 3.0) / n_w
        ops = []
        for j in range(n_w):
            tw = 1.5 + (j + .5) * pitch
            for zc in (1.95, 5.15):
                ops.append(dict(t=tw, z=zc, w=min(2.4, pitch * .58), h=1.85,
                                glass=M['gl_b'], frame=M['fr_d'], mull=(2, 1), deep=.22, sill=M['cop']))
        facade(mb, P, 0, L, 0, h, M['annex_red'], ops, M['fr_d'])
        pbox(mb, P, -.04, L + .04, 3.45, 3.72, 0, .14, M['cop'])
        pbox(mb, P, 0, L, -.1, .50, 0, .06, M['plinth_d'], skip='B')
        # recessed canopy on east face
        if i == 1:
            pbox(mb, P, L * .5 - 3.2, L * .5 + 3.2, 2.85, 3.15, 0, 1.8, M['lab_g'])
    zr = h - .60
    q = inset(poly, .28)
    mb.face([(*pt, zr) for pt in q], M['rf_d'])
    for i in range(4):
        j = (i + 1) % 4
        mb.face([(*poly[i], h), (*poly[j], h), (*q[j], h), (*q[i], h)], M['cop'])
        mb.face([(*q[j], zr), (*q[i], zr), (*q[i], h), (*q[j], h)], M['annex_red'])
    mb.box(x0 + 4.5, x1 - 4.5, y0 + 14.0, y0 + 21.0, zr, h + 1.2, M['lab_g'], M['cop'])
    mb.build(coll)

def _build_east_lab(M, coll):
    """Crisp 4F modern laboratory center (replaces E_Block near 教学实验中心)."""
    x0, x1, y0, y1 = EAST_LAB
    h = 14.6
    nf = 4
    fh = h / nf
    mb = MB('E_EastLabCenter')
    poly = rc(x0, x1, y0, y1)
    for i in range(4):
        P, L = line(poly[i], poly[(i + 1) % 4])
        ops = []
        if i in (0, 2):
            # continuous recessed modern ribbon windows + stair core on west end
            for f in range(nf):
                ops.append(dict(t=L * .56, z=f * fh + fh * .54, w=L * .72, h=fh * .54,
                                glass=M['gl_b'], frame=M['fr_d'], mull=(10, 1), deep=.22, sill=M['cop']))
            ops.append(dict(t=4.4, z=h * .48, w=4.6, h=h - 1.6, glass=M['gl_c'], frame=M['fr_d'], mull=(3, 8), deep=.24))
        else:
            n_w = max(2, int((L - 3.0) / 4.8))
            pitch = (L - 3.0) / n_w
            for j in range(n_w):
                tw = 1.5 + (j + .5) * pitch
                for f in range(nf):
                    ops.append(dict(t=tw, z=f * fh + fh * .54, w=2.8, h=fh * .54,
                                    glass=M['gl_b'], frame=M['fr_d'], mull=(2, 1), deep=.22))
        facade(mb, P, 0, L, 0, h, M['lab_w'], ops, M['fr_d'])
        # horizontal dark-grey louver bands
        for f in range(1, nf):
            pbox(mb, P, -.04, L + .04, f * fh - .14, f * fh + .14, 0, .16, M['lab_g'])
        pbox(mb, P, 0, L, -.1, .55, 0, .06, M['plinth_d'], skip='B')
        if i == 0:
            pbox(mb, P, 2.0, 9.2, 3.25, 3.60, 0, 2.6, M['lab_g'])
            for tx in (2.3, 8.9):
                mb.cyl(*P(tx, 0, 2.4)[:2], .10, .10, 0, 3.25, M['galv'], 8)
    zr = h - .75
    q = inset(poly, .32)
    mb.face([(*pt, zr) for pt in q], M['rf_g'])
    for i in range(4):
        j = (i + 1) % 4
        mb.face([(*poly[i], h), (*poly[j], h), (*q[j], h), (*q[i], h)], M['cop'])
        mb.face([(*q[j], zr), (*q[i], zr), (*q[i], h), (*q[j], h)], M['lab_w'])
    _roof_solar_bank(mb, x0 + 6.0, x1 - 6.0, y0 + 4.5, y1 - 4.5, zr + .02, M, rows=2)
    mb.build(coll)

def _build_express_center(E, M, coll):
    """Smart locker bank + vivid red-sign self-pickup shed (p12_19, p12_20)."""
    x0, x1, y0, y1 = EXPRESS_SHED
    mb = MB('E_ExpressCenter')
    # --- Part A: smart parcel locker bank (west half, p12_19.jpg)
    lx0, lx1 = x0, x0 + 12.6
    ly0, ly1 = y0 + .4, y1 - .6
    mb.box(lx0 - .2, lx1 + .2, ly0 - .3, ly1 + .3, 0, .38, M['pond_cop'])
    mb.box(lx0, lx1, ly0 + .55, ly1, .38, 2.42, M['loc_w'])
    # overhanging dark canopy roof
    mb.face([(lx0 - .25, ly0 - .45, 2.46), (lx1 + .25, ly0 - .45, 2.46),
             (lx1 + .25, ly1 + .25, 2.68), (lx0 - .25, ly1 + .25, 2.68)], M['loc_dk'])
    mb.box(lx0 - .25, lx1 + .25, ly0 - .45, ly0 - .38, 2.38, 2.48, M['loc_dk'])
    # 5 modular locker columns with dark square glass windows & yellow/orange headers
    cols = 5
    cw = (lx1 - lx0) / cols
    for i in range(cols):
        xa, xb = lx0 + i * cw + .06, lx0 + (i + 1) * cw - .06
        hm = M['loc_yel'] if i % 2 == 1 else M['loc_ora']
        mb.box(xa, xb, ly0 + .50, ly0 + .56, 2.12, 2.36, hm)
        for ix in range(3):
            for iz in range(5):
                dx = (xb - xa) / 3
                bx0, bx1 = xa + ix * dx + .04, xa + (ix + 1) * dx - .04
                bz0, bz1 = .48 + iz * .32, .48 + (iz + 1) * .32 - .05
                if (i + ix + iz) % 3 != 0:
                    mb.box(bx0, bx1, ly0 + .49, ly0 + .56, bz0, bz1, M['loc_dk'])

    # --- Part B: red-banner self-pickup shed (east half, p12_20.jpg)
    sx0, sx1 = lx1 + .4, x1
    sy0, sy1 = y0, y1
    mb.box(sx0, sx1, sy0, sy1, 0, .06, M['cop'])
    # white slotted steel posts
    for px in (sx0 + .08, (sx0 + sx1) / 2, sx1 - .08):
        for py in (sy0 + .10, sy1 - .10):
            mb.box(px - .05, px + .05, py - .05, py + .05, .06, 2.85, M['fr_w'])
    # bright red lower front fascia banner + red back wall
    mb.box(sx0, sx1, sy0 + .02, sy0 + .18, .06, 1.05, M['exp_red'])
    mb.box(sx0, sx1, sy1 - .18, sy1 - .04, .06, 2.68, M['exp_red'])
    # blue canopy roof tarp sloping slightly south
    mb.face([(sx0 - .18, sy0 - .25, 2.75), (sx1 + .18, sy0 - .25, 2.75),
             (sx1 + .18, sy1 + .22, 3.05), (sx0 - .18, sy1 + .22, 3.05)], M['exp_blue'])
    mb.face([(sx1 + .18, sy0 - .25, 2.71), (sx0 - .18, sy0 - .25, 2.71),
             (sx0 - .18, sy1 + .22, 3.01), (sx1 + .18, sy1 + .22, 3.01)], M['exp_blue'])
    # 4 upright self-checkout kiosks inside (p12_20)
    for k in range(4):
        kx = sx0 + 1.15 + k * 2.15
        mb.box(kx - .22, kx + .22, sy0 + 1.45, sy0 + 1.72, .06, 1.98, M['kiosk'])
        mb.box(kx - .18, kx + .18, sy0 + 1.42, sy0 + 1.46, 1.12, 1.78, M['kiosk_scr'])
        mb.box(kx - .28, kx + .28, sy0 + 1.38, sy0 + 1.78, 1.98, 2.04, M['kiosk'])
    mb.build(coll)

    # 100% legible red banner text from p12_20.jpg!
    _text(E, '中国石油大学（北京）快递服务中心', .42, M['fr_w'], coll,
          ((sx0 + sx1) / 2, sy0 - .02, .38), (math.pi / 2, 0, 0),
          font='simhei.ttf', ext=.012, space=1.02, align='CENTER')

# Note: The white pointed gable arch portal (「中国石油大学 / 石油大学学生公寓」) seen in
# BV1Ke4y1s7Bp @02:15 & BV16G4y1Z7oD @02:45 belongs to off-campus Runjie Student Apartments
# (润杰学生公寓), NOT East Campus Huicai Apartments (汇才学生公寓), which are pure coral-pink
# 6F dormitory slabs with bay windows & blue arched ground-floor awnings (p12_04, p12_16).

def buildings(c, E):
    M = mats(c)
    coll = c.coll
    for name, x0, x1, y0, y1, h, kind in HUICAI_BARS:
        _build_huicai(name, x0, x1, y0, y1, h, kind, M, coll)
    for name, x0, x1, y0, y1, h, kind in NORTH_DORMS + EXPRESS_WINGS:
        _build_residential_ns(name, x0, x1, y0, y1, h, kind, M, coll)
    for name, x0, x1, y0, y1, h, _ in WEST_HALLS:
        _build_west_hall(name, x0, x1, y0, y1, h, M, coll)
    _build_east_annex(M, coll)
    _build_canteen3(E, M, coll)
    _build_supermarket(E, M, coll)
    _build_east_lab(M, coll)
    _build_express_center(E, M, coll)
    c.foot.extend(FOOT)

# ================================================================ sculptures & landmarks
def _limb(mb, pts, r0, r1, mat, seg=10):
    """Smooth tapered articulated limb along polyline pts."""
    n = max(1, len(pts) - 1)
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        ra = r0 + (r1 - r0) * t0
        rb = r0 + (r1 - r0) * t1
        a, b = pts[i], pts[i + 1]
        mb.tube(a, b, (ra + rb) * .5, mat, seg)
        mb.ball(*b, rb * .98, mat, seg)

def _build_youth_sculpture(E, M, cS, cV):
    """Silver modern《青春》group sculpture on dark tiled plinth & steel I-beam bench.
    Reference: p00_08.jpg, p01_00.jpg, p01_09.jpg, p01_12.jpg, p10_00.jpg."""
    cx, cy = YOUTH_POS
    mb = MB('E_YouthSculpture')
    T = lambda lx, ly, lz: (cx + lx, cy + ly, lz)
    sv = M['silver']
    ib = M['ibeam']

    # Stepped dark grey glossy brick-tiled plinth (p00_08.jpg)
    mb.box(-4.6, 4.6, -1.25, 1.25, -.05, .14, M['gran_dk'], X=T)
    mb.box(-4.4, 4.4, -1.05, 1.05, .14, .72, M['plinth_t'], M['gran_dk'], X=T)
    mb.box(-4.46, 4.46, -1.11, 1.11, .70, .75, M['gran_dk'], X=T)

    # Dark steel I-beam bench spanning plinth (z_top = 1.28)
    zt = 1.28
    zb = .75
    mb.box(-4.05, 4.05, -.22, .22, zt - .04, zt, ib, X=T)          # top flange
    mb.box(-4.05, 4.05, -.03, .03, zt - .24, zt - .04, ib, X=T)    # web
    mb.box(-4.05, 4.05, -.22, .22, zt - .28, zt - .24, ib, X=T)    # bottom flange
    for lx in (-3.6, -1.1, 1.3, 3.6):
        mb.box(lx - .12, lx + .12, -.16, .16, zb, zt - .26, ib, X=T)

    # Helper to place a capsule torso/head in local sculpture coords
    def fig_head(lx, ly, lz, r=.115):
        mb.ball(*T(lx, ly, lz), r, sv, 12)

    # Figure 1 (x=-3.25): seated girl with outstretched legs & open silver laptop (p00_08 right / p01_00 left)
    x1 = -3.15
    _limb(mb, [T(x1, -.04, zt + .08), T(x1 + .02, .0, zt + .52)], .14, .12, sv)
    fig_head(x1 + .03, .03, zt + .72)
    _limb(mb, [T(x1 - .07, -.02, zt + .08), T(x1 - .10, .38, zt + .12), T(x1 - .12, .72, zt + .22)], .085, .058, sv)
    _limb(mb, [T(x1 + .09, -.02, zt + .08), T(x1 + .11, .38, zt + .12), T(x1 + .12, .72, zt + .22)], .085, .058, sv)
    _limb(mb, [T(x1 - .14, .0, zt + .48), T(x1 - .18, .26, zt + .30), T(x1 - .10, .36, zt + .32)], .052, .036, sv)
    _limb(mb, [T(x1 + .14, .0, zt + .48), T(x1 + .18, .26, zt + .30), T(x1 + .10, .36, zt + .32)], .052, .036, sv)
    # silver open laptop
    mb.box(x1 - .18, x1 + .18, .26, .48, zt + .22, zt + .25, sv, X=T)
    mb.box(x1 - .18, x1 + .18, .44, .47, zt + .24, zt + .50, sv, X=T)

    # Figure 2 (x=-2.42): perched girl with beanie & tall boots facing slightly right (p00_08)
    x2 = -2.42
    _limb(mb, [T(x2, -.02, zt + .10), T(x2 - .04, -.04, zt + .62)], .14, .12, sv)
    fig_head(x2 - .04, -.04, zt + .82, .12)
    mb.ball(*T(x2 - .04, -.06, zt + .89), .115, sv, 10)  # beanie dome
    _limb(mb, [T(x2 - .08, .02, zt + .08), T(x2 - .12, .30, zt - .10), T(x2 - .10, .34, zt - .48)], .085, .055, sv)
    _limb(mb, [T(x2 + .08, .02, zt + .08), T(x2 + .18, .22, zt - .02), T(x2 + .06, .34, zt - .28)], .085, .055, sv)
    _limb(mb, [T(x2 - .15, -.02, zt + .56), T(x2 - .22, .08, zt + .24)], .055, .038, sv)
    _limb(mb, [T(x2 + .14, -.02, zt + .56), T(x2 + .20, .06, zt + .22)], .055, .038, sv)

    # Figure 3 (x=-0.35): central seated electric guitarist singing upward (p01_12.jpg)
    x3 = -.35
    _limb(mb, [T(x3, -.02, zt + .08), T(x3 + .02, .04, zt + .58)], .145, .13, sv)
    fig_head(x3 + .04, .08, zt + .78, .12)
    _limb(mb, [T(x3 - .10, .04, zt + .08), T(x3 - .24, .34, zt - .16), T(x3 - .26, .36, zt - .50)], .085, .055, sv)
    _limb(mb, [T(x3 + .10, .04, zt + .08), T(x3 + .28, .36, zt - .14), T(x3 + .34, .44, zt - .50)], .085, .055, sv)
    _limb(mb, [T(x3 - .16, .04, zt + .52), T(x3 - .18, .28, zt + .30), T(x3 - .04, .34, zt + .30)], .055, .036, sv)
    _limb(mb, [T(x3 + .16, .04, zt + .52), T(x3 + .32, .24, zt + .38), T(x3 + .42, .30, zt + .44)], .055, .036, sv)
    # electric guitar (body + neck + headstock)
    mb.box(x3 - .18, x3 + .14, .22, .30, zt + .20, zt + .44, sv, X=T)
    mb.tube(T(x3 + .06, .27, zt + .36), T(x3 + .68, .34, zt + .58), .028, sv, 6)
    mb.box(x3 + .66, x3 + .80, .31, .37, zt + .56, zt + .66, sv, X=T)

    # Figure 4 (x=+0.65): crouching guy in baseball cap watching intently (p01_12.jpg)
    x4 = .65
    _limb(mb, [T(x4, -.04, zt + .18), T(x4 - .02, .12, zt + .56)], .155, .135, sv)
    fig_head(x4 - .02, .18, zt + .74, .12)
    mb.box(x4 - .12, x4 + .10, -.02, .20, zt + .82, zt + .86, sv, X=T)  # cap brim
    _limb(mb, [T(x4 - .12, .0, zt + .20), T(x4 - .22, .26, zt + .36), T(x4 - .18, .12, zt + .04)], .088, .058, sv)
    _limb(mb, [T(x4 + .12, .0, zt + .20), T(x4 + .22, .26, zt + .36), T(x4 + .18, .12, zt + .04)], .088, .058, sv)
    _limb(mb, [T(x4 - .15, .10, zt + .52), T(x4 - .20, .28, zt + .36), T(x4 - .12, .32, zt + .22)], .054, .036, sv)
    _limb(mb, [T(x4 + .15, .10, zt + .52), T(x4 + .20, .28, zt + .36), T(x4 + .12, .32, zt + .22)], .054, .036, sv)

    # Figure 5 (x=+2.05): dramatic one-arm handstand breakdancer with flared V-legs (p01_09.jpg!)
    x5 = 2.05
    _limb(mb, [T(x5, .0, zt + .02), T(x5 + .02, .02, zt + .44), T(x5 + .08, .04, zt + .76)], .055, .072, sv)   # supporting arm
    fig_head(x5 - .12, .08, zt + .56, .115)
    _limb(mb, [T(x5 + .06, .02, zt + .64), T(x5 - .06, -.02, zt + 1.08)], .135, .145, sv)   # inverted torso
    _limb(mb, [T(x5 - .08, .04, zt + .74), T(x5 - .36, .10, zt + .98), T(x5 - .44, .12, zt + 1.24)], .052, .034, sv)  # raised free arm
    _limb(mb, [T(x5 - .06, -.02, zt + 1.08), T(x5 - .38, -.06, zt + 1.44), T(x5 - .64, -.04, zt + 1.66)], .092, .055, sv)  # flared leg L
    _limb(mb, [T(x5 - .04, .0, zt + 1.08), T(x5 + .30, .06, zt + 1.50), T(x5 + .42, .02, zt + 1.26)], .092, .055, sv)     # bent leg R

    # Figure 6 (x=+3.45): seated student with backpack at right end (p01_00.jpg far right)
    x6 = 3.45
    _limb(mb, [T(x6, .0, zt + .08), T(x6 - .02, .04, zt + .56)], .14, .125, sv)
    fig_head(x6 - .02, .08, zt + .76, .115)
    mb.box(x6 - .13, x6 + .13, -.24, -.08, zt + .22, zt + .54, sv, X=T)  # backpack
    _limb(mb, [T(x6 - .09, .04, zt + .08), T(x6 - .12, .34, zt - .12), T(x6 - .12, .36, zt - .48)], .082, .055, sv)
    _limb(mb, [T(x6 + .09, .04, zt + .08), T(x6 + .12, .34, zt - .12), T(x6 + .12, .36, zt - .48)], .082, .055, sv)

    # Low stone flowerbed around sculpture
    mb.box(-5.6, 5.6, -2.5, 2.5, -.04, .08, E.granite, X=T)
    mb.build(cS)

    # Forsythia golden shrub border using dense fine-leaf bushes (matches p01_00.jpg!)
    fleaf = mat_leaf('E_LeafForsythia', (.48, .35, .010), (.88, .70, .030), .28)
    fbush = make_bush('E_ForsythiaBush', 202614, 5200, .052, fleaf)
    for fx in np.linspace(cx - 5.4, cx + 5.4, 14):
        for fy in (cy - 3.6, cy + 3.4):
            sc = float(RE.uniform(.82, 1.12))
            inst(fbush, cV, fx + float(RE.uniform(-.2, .2)), fy + float(RE.uniform(-.2, .2)), 0.0, 1, rz=float(RE.uniform(0, 6.28)), sc=(sc * 1.15, sc, sc * .92))
            if RE.random() < .35:
                inst(E.BU[int(RE.integers(len(E.BU)))], cV, fx + float(RE.uniform(-.3, .3)), fy + float(RE.uniform(-.25, .25)), 0.0, 1, rz=float(RE.uniform(0, 6.28)), sc=(sc * .85, sc * .85, sc * .78))

def _build_song_stone(E, M, cS):
    """「我为祖国献石油」white Hanbaiyu marble stele (1.25 x 0.42 x 2.80 m) on stepped dark granite plinth."""
    cx, cy = SONGSTONE_POS
    mb = MB('E_SongStone')
    T = lambda lx, ly, lz: (cx + lx, cy + ly, lz)
    # circular/rectangular stepped dark granite platform
    mb.box(-1.6, 1.6, -1.2, 1.2, -.04, .08, E.granite, X=T)
    mb.box(-1.10, 1.10, -.58, .58, .08, .32, M['gran_dk'], X=T)
    mb.box(-.88, .88, -.42, .42, .32, .56, M['gran_dk'], X=T)
    # Hanbaiyu white marble stele: 1.25 m wide x 0.42 m thick x 2.80 m tall (official specs)
    mb.box(-.625, .625, -.21, .21, .56, 3.05, M['marble'], X=T)
    mb.box(-.54, .54, -.19, .19, 3.05, 3.24, M['marble'], X=T)
    mb.box(-.38, .38, -.16, .16, 3.24, 3.36, M['marble'], X=T)
    # subtle engraved verse lines on south & north faces
    for z in np.linspace(1.05, 2.05, 6):
        mb.box(-.40, .40, -.213, -.210, z, z + .008, M['engrave'], X=T)
        mb.box(-.40, .40, .210, .213, z, z + .008, M['engrave'], X=T)
    mb.build(cS)

    # Incised red/gold title「我为祖国献石油」on south face (facing approaching visitors)
    _text(E, '我为祖国献石油', .18, M['song_red'], cS,
          (cx, cy - .222, 2.52), (math.pi / 2, 0, 0),
          font='STXINGKA.TTF', ext=.012, space=1.08, align='CENTER')
    _text(E, '我为祖国献石油', .18, M['song_gold'], cS,
          (cx, cy + .222, 2.52), (math.pi / 2, 0, math.pi),
          font='STXINGKA.TTF', ext=.012, space=1.08, align='CENTER')

# ================================================================ Huicai courtyard walkways (Runjie track/pergola removed)
def _build_health_track_and_pergola(E, M, cS, cV):
    """Clean East Campus Huicai paved concrete courtyard paths (p12_04/p12_16/p12_34/p12_35 red track,
    wisteria pergola & folded bench belong to off-campus Runjie Apartments and have been removed here)."""
    from campus_s import fillet, resample, normals
    mb = MB('E_HealthTrack')
    P, sl = resample(fillet(HEALTH_TRACK, 7.0), 1.6)
    N, _ = normals(P)
    hw = 1.45
    A, B = P + N * hw, P - N * hw
    z_tr = .024
    for i in range(len(P) - 1):
        mb.face([(*A[i + 1], z_tr), (*B[i + 1], z_tr), (*B[i], z_tr), (*A[i], z_tr)],
                M['pond_cop'], [(2.9, sl[i + 1]), (0, sl[i + 1]), (0, sl[i]), (2.9, sl[i])])
    mb.build(cS)

# ================================================================ solar carport canopy (p12_37)
def _build_solar_carport(name, box, M, cS):
    x0, x1, y0, y1 = box
    mb = MB(name)
    mb.face([(x0, y0, .012), (x1, y0, .012), (x1, y1, .012), (x0, y1, .012)], M['cop'])
    n_bay = max(2, int((x1 - x0) / 4.5))
    for i in range(n_bay + 1):
        px = x0 + (x1 - x0) * i / n_bay
        for py in (y0 + 1.1, y1 - 1.1):
            mb.box(px - .18, px + .18, py - .18, py + .18, 0, .38, M['cop'])
            mb.tube((px, py, .35), (px, py, 2.65 if py < (y0 + y1) / 2 else 3.25), .06, M['galv'], 6)
        mb.tube((px, y0 + 1.1, 2.15), (px, y1 - 1.1, 3.10), .04, M['galv'], 5)
    # angled solar panel canopy roof
    mb.face([(x0 - .3, y0 - .2, 2.55), (x1 + .3, y0 - .2, 2.55),
             (x1 + .3, y1 + .2, 3.45), (x0 - .3, y1 + .2, 3.45)],
            M['solar'], [(0, 0), (x1 - x0 + .6, 0), (x1 - x0 + .6, y1 - y0 + .4), (0, y1 - y0 + .4)])
    mb.build(cS)

# ================================================================ west plot (courts or park)
def _build_west_lot(E, M, cS, cV, protos):
    x0, x1, y0, y1 = WEST_LOT
    mb = MB('E_WestLot')
    if WEST_LOT_MODE == 'park':
        # Clean tree-lined landscaped park & meandering granite promenade
        mb.face([(x0, y0, .006), (x1, y0, .006), (x1, y1, .006), (x0, y1, .006)], E.lawn)
        mb.face([(x0 + 28, y0, .016), (x0 + 34, y0, .016), (x0 + 34, y1, .016), (x0 + 28, y1, .016)], E.paveg)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        mb.cyl(cx, cy, 12.0, 12.0, .0, .022, E.pave, 28)
        mb.cyl(cx, cy, 6.0, 6.0, .0, .14, M['pond_cop'], 24)
        mb.cyl(cx, cy, 5.4, 5.4, .0, .16, E.soil, 24)
        mb.build(cS)
        for y in np.arange(y0 + 18, y1 - 16, 22):
            for x in (x0 + 12, x1 - 12):
                inst(protos['GK'][int(RE.integers(len(protos['GK'])))], cV, x, y, 0, float(RE.uniform(.9, 1.15)))
        return

    if WEST_LOT_MODE == 'construction':
        # Active construction site (user field correction): hoarding, dust-net earth mounds,
        # scaffolded 3F concrete structure, 2 yellow lattice tower cranes, blue/white site offices.
        mb.face([(x0, y0, .010), (x1, y0, .010), (x1, y1, .010), (x0, y1, .010)], M['site_dirt'])
        # Gravel haul road from south gate up west spine + turning pad
        mb.face([(294.5, -648.0, .025), (301.5, -648.0, .025), (301.5, -465.0, .025), (294.5, -465.0, .025)], M['site_gravel'])
        mb.face([(301.5, -648.0, .025), (314.0, -648.0, .025), (314.0, -640.0, .025), (301.5, -640.0, .025)], M['site_gravel'])
        mb.face([(294.5, -540.0, .025), (350.0, -540.0, .025), (350.0, -532.0, .025), (294.5, -532.0, .025)], M['site_gravel'])

        # 1. Dark-green corrugated steel construction hoarding (h=2.60m, matching BV1V5hk6QEc5_0653-0655.jpg)
        fx0, fx1, fy0, fy1 = x0 + 1.4, x1 - 1.4, y0 + 2.0, y1 - 2.0
        h_segs = [
            ((fx0, fy0), (302.0, fy0)), ((311.0, fy0), (fx1, fy0)),
            ((fx1, fy0), (fx1, fy1)), ((fx1, fy1), (fx0, fy1)), ((fx0, fy1), (fx0, fy0)),
        ]
        for a, b in h_segs:
            P_h, L_h = line(a, b)
            pbox(mb, P_h, 0, L_h, 0.0, 0.26, -.06, .06, M['bar_yel'])
            pbox(mb, P_h, 0, L_h, 0.26, 2.60, -.05, .05, M['hoard_g'])
            n_p = max(1, int(L_h / 3.2))
            for i in range(n_p + 1):
                tp = L_h * i / n_p
                pbox(mb, P_h, tp - .035, tp + .035, 0.0, 2.64, -.07, .07, M['hoard_w'])
        # South construction gate green/blue portal arch (x=302..311, h=5.4m)
        for gx_ in (302.0, 311.0):
            mb.box(gx_ - .35, gx_ + .35, fy0 - .35, fy0 + .35, 0.0, 5.4, M['hoard_g'])
            mb.box(gx_ - .37, gx_ + .37, fy0 - .37, fy0 + .37, 0.0, 1.2, M['bar_yel'])
        mb.box(301.6, 311.4, fy0 - .30, fy0 + .30, 4.7, 5.6, M['hoard_g'])
        mb.box(302.0, 311.0, fy0 - .32, fy0 + .32, 4.95, 5.35, M['hoard_w'])

        # 2. Undulating green dust-control mesh earthwork mounds (north sector & NW strip)
        def _mound_grid(mx0, mx1, my0, my1, nx, ny, peaks):
            xs = np.linspace(mx0, mx1, nx)
            ys = np.linspace(my0, my1, ny)
            Z = np.full((nx, ny), 0.05)
            for px, py, ph, sx_, sy_ in peaks:
                for i in range(nx):
                    for j in range(ny):
                        d2 = ((xs[i] - px) / sx_) ** 2 + ((ys[j] - py) / sy_) ** 2
                        Z[i, j] += ph * math.exp(-d2)
            # Taper outer rim smoothly down to earth pad
            for i in range(nx):
                for j in range(ny):
                    ex = min(i, nx - 1 - i) / max(1, 2.5)
                    ey = min(j, ny - 1 - j) / max(1, 2.5)
                    Z[i, j] = 0.04 + (Z[i, j] - 0.04) * min(1.0, ex) * min(1.0, ey)
            for i in range(nx - 1):
                for j in range(ny - 1):
                    mb.face([(xs[i], ys[j], Z[i, j]), (xs[i + 1], ys[j], Z[i + 1, j]),
                             (xs[i + 1], ys[j + 1], Z[i + 1, j + 1]), (xs[i], ys[j + 1], Z[i, j + 1])], M['dust_net'])
        _mound_grid(304.0, 352.0, -526.0, -450.0, 16, 22, (
            (318.0, -502.0, 3.6, 12.0, 14.0),
            (338.0, -482.0, 4.3, 13.0, 16.0),
            (316.0, -464.0, 2.8, 10.0, 12.0),
            (342.0, -512.0, 2.4, 9.0, 10.0),
        ))
        _mound_grid(292.0, 302.0, -510.0, -455.0, 7, 14, (
            (297.0, -492.0, 2.2, 4.2, 10.0),
            (297.0, -468.0, 1.9, 4.0, 9.0),
        ))

        # 3. Active 3-story bare concrete structural frame + scaffolding + green safety net
        bx0, bx1, by0, by1 = 305.0, 345.0, -608.0, -552.0
        mb.box(bx0 - 1.5, bx1 + 1.5, by0 - 1.5, by1 + 1.5, 0.01, 0.32, M['raw_conc'])
        # Excavation bay north of frame w/ exposed column stubs
        mb.box(bx0, bx1, -552.0, -534.0, 0.01, 0.14, M['site_dirt'])
        for cx_ in np.linspace(bx0 + 2.0, bx1 - 2.0, 5):
            for cy_ in np.linspace(-550.0, -536.0, 3):
                mb.box(cx_ - .35, cx_ + .35, cy_ - .35, cy_ + .35, 0.05, 1.15, M['raw_conc'])
                mb.tube((cx_, cy_, 1.15), (cx_, cy_, 1.95), .04, M['rebar_dk'], 4)
        # 3F concrete slabs & 5x7 column grid
        for fl in range(1, 4):
            zf = 0.32 + fl * 3.8
            mb.box(bx0, bx1, by0, by1, zf - .28, zf, M['raw_conc'])
        for cx_ in np.linspace(bx0 + 1.2, bx1 - 1.2, 5):
            for cy_ in np.linspace(by0 + 1.2, by1 - 1.2, 7):
                mb.box(cx_ - .28, cx_ + .28, cy_ - .28, cy_ + .28, 0.32, 11.72, M['raw_conc'])
        # Concrete elevator core shaft rising above top deck
        mb.box(321.0, 329.0, -584.0, -574.0, 0.32, 14.9, M['raw_conc'])
        # Outer steel scaffold poles + ledgers + green construction safety mesh (leaving partial bays open)
        sx0, sx1, sy0, sy1 = bx0 - 1.0, bx1 + 1.0, by0 - 1.0, by1 + 1.0
        for p_a, p_b, skip_mid in (
            ((sx0, sy0), (sx1, sy0), False), ((sx1, sy0), (sx1, sy1), True),
            ((sx1, sy1), (sx0, sy1), False), ((sx0, sy1), (sx0, sy0), True),
        ):
            P_s, L_s = line(p_a, p_b)
            n_st = max(4, int(L_s / 3.8))
            for k in range(n_st + 1):
                t_ = L_s * k / n_st
                mb.tube(P_s(t_, 0, 0.0), P_s(t_, 12.6, 0.0), .04, M['rebar_dk'], 5)
            for z_l in (1.6, 3.6, 5.6, 7.6, 9.6, 11.6, 12.4):
                mb.tube(P_s(0, z_l, 0.0), P_s(L_s, z_l, 0.0), .035, M['rebar_dk'], 4)
            # Green safety mesh panels (skip 1 bay on side faces so raw concrete reads inside)
            for k in range(n_st):
                if skip_mid and k == n_st // 2:
                    continue
                t0_, t1_ = L_s * k / n_st, L_s * (k + 1) / n_st
                mb.face([P_s(t0_, 1.2, -.05), P_s(t1_, 1.2, -.05),
                         P_s(t1_, 12.2, -.05), P_s(t0_, 12.2, -.05)], M['safe_net'])

        # 4. Two yellow lattice tower cranes
        def _tower_crane(cx_, cy_, mast_h, jib_len, yaw_deg):
            yw = math.radians(yaw_deg)
            ca, sa = math.cos(yw), math.sin(yw)
            CT = lambda lx, ly, lz: (cx_ + lx * ca - ly * sa, cy_ + lx * sa + ly * ca, lz)
            # Concrete foundation block
            mb.box(cx_ - 2.2, cx_ + 2.2, cy_ - 2.2, cy_ + 2.2, 0.0, 0.65, M['raw_conc'])
            hm = 0.80
            corners = ((-hm, -hm), (hm, -hm), (hm, hm), (-hm, hm))
            for ox, oy in corners:
                mb.tube((cx_ + ox, cy_ + oy, 0.65), (cx_ + ox, cy_ + oy, mast_h), .09, M['crane_y'], 6)
            nb = int((mast_h - 0.65) / 2.4)
            for k in range(nb):
                z0_, z1_ = 0.65 + k * 2.4, min(mast_h, 0.65 + (k + 1) * 2.4)
                for j in range(4):
                    a_, b_ = corners[j], corners[(j + 1) % 4]
                    mb.tube((cx_ + a_[0], cy_ + a_[1], z1_), (cx_ + b_[0], cy_ + b_[1], z1_), .045, M['crane_y'], 4)
                    mb.tube((cx_ + a_[0], cy_ + a_[1], z0_), (cx_ + b_[0], cy_ + b_[1], z1_), .035, M['crane_y'], 4)
            # Operator cab (white/glass) + slewing collar
            mb.box(-1.1, 1.1, -1.1, 1.1, mast_h - 1.2, mast_h + 0.4, M['crane_y'], X=CT)
            mb.box(0.8, 2.2, -1.5, -0.5, mast_h - 2.5, mast_h - 0.7, M['hoard_w'], X=CT)
            mb.box(1.1, 2.25, -1.54, -0.46, mast_h - 2.1, mast_h - 0.9, M['gl_b'], X=CT)
            # A-frame apex
            apex = CT(0.0, 0.0, mast_h + 6.0)
            for ox, oy in corners:
                mb.tube(CT(ox, oy, mast_h + 0.4), apex, .065, M['crane_y'], 5)
            # Horizontal jib (+lx) & counter-jib (-lx)
            jz = mast_h + 0.4
            jib_end = CT(jib_len, 0.0, jz)
            c_len = 11.0
            for sg in (-0.65, 0.65):
                mb.tube(CT(-c_len, sg, jz), CT(jib_len, sg, jz), .06, M['crane_y'], 5)
            mb.tube(CT(-c_len, 0, jz + 1.1), CT(jib_len, 0, jz + 1.1), .065, M['crane_y'], 5)
            for lx_ in np.arange(-c_len, jib_len - 1.5, 2.8):
                for sg in (-0.65, 0.65):
                    mb.tube(CT(lx_, sg, jz), CT(lx_ + 1.4, 0, jz + 1.1), .032, M['crane_y'], 4)
                    mb.tube(CT(lx_ + 2.8, sg, jz), CT(lx_ + 1.4, 0, jz + 1.1), .032, M['crane_y'], 4)
            # Concrete counterweights on counter-jib
            mb.box(-c_len + 0.4, -c_len + 3.2, -1.1, 1.1, jz - 0.8, jz + 1.6, M['raw_conc'], X=CT)
            # Steel pendant stay cables from apex
            mb.tube(apex, CT(jib_len * 0.72, 0.0, jz + 1.1), .028, M['rebar_dk'], 4)
            mb.tube(apex, CT(-c_len * 0.88, 0.0, jz + 1.1), .028, M['rebar_dk'], 4)
            # Trolley + hoist cable + hook block
            tr_x = jib_len * 0.58
            mb.box(tr_x - .45, tr_x + .45, -.55, .55, jz - .35, jz + .10, M['rebar_dk'], X=CT)
            mb.tube(CT(tr_x, 0, jz - .35), CT(tr_x, 0, 16.5), .020, M['rebar_dk'], 4)
            mb.box(tr_x - .28, tr_x + .28, -.18, .18, 15.8, 16.6, M['crane_y'], X=CT)
        _tower_crane(301.5, -584.0, 35.0, 34.0, 32.0)
        _tower_crane(344.0, -536.0, 29.0, 28.0, -128.0)

        # 5. 2-story blue/white prefab site office containers (活动板房, SE corner)
        ox0, ox1, oy0, oy1 = 328.0, 350.0, -642.0, -628.0
        mb.box(ox0, ox1, oy0, oy1, 0.0, 5.8, M['hoard_w'])
        for z_b in (0.0, 2.85, 5.65):
            mb.box(ox0 - .08, ox1 + .08, oy0 - .08, oy1 + .08, z_b, z_b + .22, M['hoard_b'])
        for px_ in np.linspace(ox0, ox1, 7):
            mb.box(px_ - .08, px_ + .08, oy0 - .06, oy1 + .06, 0.0, 5.8, M['hoard_b'])
        # Modular sliding windows
        for fl in (0, 1):
            zw = fl * 2.9 + 1.45
            for wx in np.linspace(ox0 + 1.8, ox1 - 1.8, 6):
                mb.box(wx - .65, wx + .65, oy0 - .09, oy0 - .01, zw - .50, zw + .50, M['gl_b'])
                mb.box(wx - .65, wx + .65, oy1 + .01, oy1 + .09, zw - .50, zw + .50, M['gl_b'])
        # Pitched blue metal roof
        mid_y = 0.5 * (oy0 + oy1)
        mb.face([(ox0 - .3, oy0 - .3, 5.85), (ox1 + .3, oy0 - .3, 5.85), (ox1 + .3, mid_y, 7.1), (ox0 - .3, mid_y, 7.1)], M['hoard_b'])
        mb.face([(ox1 + .3, oy1 + .3, 5.85), (ox0 - .3, oy1 + .3, 5.85), (ox0 - .3, mid_y, 7.1), (ox1 + .3, mid_y, 7.1)], M['hoard_b'])
        # West exterior balcony walkway + railing + stair
        mb.box(ox0 - 1.35, ox0, oy0, oy1, 2.82, 2.95, M['galv'])
        mb.tube((ox0 - 1.30, oy0, 3.92), (ox0 - 1.30, oy1, 3.92), .035, M['hoard_w'], 5)
        mb.tube((ox0 - 1.30, oy0, 3.45), (ox0 - 1.30, oy1, 3.45), .028, M['hoard_w'], 4)
        for sy_ in np.linspace(oy0 + .2, oy1 - .2, 8):
            mb.tube((ox0 - 1.30, sy_, 2.95), (ox0 - 1.30, sy_, 3.95), .030, M['hoard_w'], 4)
        mb.face([(ox0 - 1.3, oy0, 2.90), (ox0 - .2, oy0, 2.90), (ox0 - .2, oy0 - 4.2, 0.05), (ox0 - 1.3, oy0 - 4.2, 0.05)], M['galv'])

        # 6. Material laydown yard: blue-roofed open rebar shed + pallets/bundles + orange cones
        sx0_, sx1_, sy0_, sy1_ = 305.0, 315.0, -636.0, -630.0
        for px_ in (sx0_, sx1_):
            for py_ in (sy0_, sy1_):
                mb.tube((px_, py_, 0.0), (px_, py_, 3.6), .08, M['hoard_b'], 6)
        mb.box(sx0_ - .4, sx1_ + .4, sy0_ - .4, sy1_ + .4, 3.6, 3.9, M['hoard_b'])
        for st_x, st_y, sw, sl, sh, sm in (
            (317.5, -634.0, 3.6, 2.0, 1.1, M['raw_conc']),
            (317.5, -629.0, 4.2, 1.6, 0.65, M['rebar_dk']),
            (308.0, -624.5, 5.2, 2.4, 0.85, M['deck_wood']),
            (316.0, -623.0, 3.2, 2.8, 1.25, M['raw_conc']),
        ):
            mb.box(st_x - sw / 2, st_x + sw / 2, st_y - sl / 2, st_y + sl / 2, 0.02, sh, sm)
        for cy_c in np.arange(-642.0, -544.0, 12.0):
            mb.cyl(301.8, cy_c, .16, .04, 0.02, .68, M['gd_o'], 8)
            mb.cyl(294.2, cy_c, .16, .04, 0.02, .68, M['gd_o'], 8)

        mb.build(cS)
        # Tree-lined border east of construction site separating from WestHall_N/S
        for y in np.arange(y0 + 18, y1 - 18, 16.0):
            inst(protos['GK'][int(RE.integers(len(protos['GK'])))], cV, x1 + 4.8, y, 0, float(RE.uniform(.90, 1.12)))
        return

    # 'courts' mode: blue running track loop + red/green outdoor sports courts (BV1Ke4y1s7Bp @03:35, layout # 推测)
    mb.face([(x0, y0, .008), (x1, y0, .008), (x1, y1, .008), (x0, y1, .008)], M['ct_grn'])
    # Outer 3-lane warm-up mini track loop (blue rubber track per BV1Ke4y1s7Bp @03:35!)
    tx0, tx1, ty0, ty1 = x0 + 6.0, x1 - 6.0, y0 + 12.0, y1 - 12.0
    for off, mat in ((0.0, M['track_b']), (4.2, M['ct_grn'])):
        mb.face([(tx0 + off, ty0 + off, .016 + off * .001), (tx1 - off, ty0 + off, .016 + off * .001),
                 (tx1 - off, ty1 - off, .016 + off * .001), (tx0 + off, ty1 - off, .016 + off * .001)], mat)
    # white lane divider lines on track
    for off in (.15, 1.45, 2.75, 4.05):
        for a, b in (
            ((tx0 + off, ty0 + off), (tx1 - off, ty0 + off)),
            ((tx1 - off, ty0 + off), (tx1 - off, ty1 - off)),
            ((tx1 - off, ty1 - off), (tx0 + off, ty1 - off)),
            ((tx0 + off, ty1 - off), (tx0 + off, ty0 + off)),
        ):
            mb.tube((*a, .022), (*b, .022), .04, M['paint_w'], 4)

    # 2 full basketball courts (oriented N-S, 15 m x 28 m)
    def _bball(cx, cy):
        hw, hl = 7.5, 14.0
        mb.face([(cx - hw, cy - hl, .026), (cx + hw, cy - hl, .026),
                 (cx + hw, cy + hl, .026), (cx - hw, cy + hl, .026)], M['ct_red'])
        # blue keys
        for sg in (-1, 1):
            y_end = cy + sg * hl
            y_key = cy + sg * (hl - 5.8)
            ya, yb = sorted((y_end, y_key))
            mb.face([(cx - 2.45, ya, .028), (cx + 2.45, ya, .028),
                     (cx + 2.45, yb, .028), (cx - 2.45, yb, .028)], M['ct_blu'])
        # white boundary & center line
        for a, b in (
            ((cx - hw, cy - hl), (cx + hw, cy - hl)), ((cx + hw, cy - hl), (cx + hw, cy + hl)),
            ((cx + hw, cy + hl), (cx - hw, cy + hl)), ((cx - hw, cy + hl), (cx - hw, cy - hl)),
            ((cx - hw, cy), (cx + hw, cy)),
        ):
            mb.tube((*a, .032), (*b, .032), .04, M['paint_w'], 4)
        # center circle
        pts = [(cx + 1.8 * math.cos(t), cy + 1.8 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24)]
        for a, b in zip(pts, pts[1:]):
            mb.tube((*a, .032), (*b, .032), .035, M['paint_w'], 4)
        # basketball hoop stanchions + glass backboards + orange rims
        for sg in (-1, 1):
            py = cy + sg * (hl + 1.2)
            mb.cyl(cx, py, .11, .11, .02, 3.25, M['galv'], 8)
            mb.tube((cx, py, 3.05), (cx, cy + sg * (hl - 1.2), 3.05), .07, M['galv'], 6)
            yb = cy + sg * (hl - 1.2)
            mb.box(cx - .90, cx + .90, yb - .04, yb + .04, 2.90, 3.95, M['gl_c'])
            mb.box(cx - .92, cx + .92, yb - .05, yb + .05, 2.88, 2.96, M['fr_w'])
            mb.cyl(cx, yb - sg * .32, .24, .24, 3.02, 3.07, M['hoop_org'], 14, cap=False)

    _bball(321.5, -592.0)
    _bball(321.5, -550.0)

    # 2 volleyball courts (north half of athletic complex)
    for cy in (-506.0, -480.0):
        hw, hl = 9.0, 4.5
        mb.face([(321.5 - hw, cy - hl, .026), (321.5 + hw, cy - hl, .026),
                 (321.5 + hw, cy + hl, .026), (321.5 - hw, cy + hl, .026)], M['ct_blu'])
        for a, b in (
            ((321.5 - hw, cy - hl), (321.5 + hw, cy - hl)), ((321.5 + hw, cy - hl), (321.5 + hw, cy + hl)),
            ((321.5 + hw, cy + hl), (321.5 - hw, cy + hl)), ((321.5 - hw, cy + hl), (321.5 - hw, cy - hl)),
            ((321.5, cy - hl), (321.5, cy + hl)),
        ):
            mb.tube((*a, .032), (*b, .032), .038, M['paint_w'], 4)
        # net posts & top tape
        for sg in (-1, 1):
            mb.cyl(321.5, cy + sg * (hl + .6), .055, .055, .02, 2.52, M['galv'], 8)
        mb.tube((321.5, cy - hl - .6, 2.40), (321.5, cy + hl + .6, 2.40), .028, M['paint_w'], 4)

    # Green chain-link perimeter fencing (h=3.6 m) with gate openings
    fx0, fx1, fy0, fy1 = tx0 + 3.2, tx1 - 3.2, ty0 + 3.2, ty1 - 3.2
    segs = [
        ((fx0, fy0), (fx1, fy0)), ((fx1, fy0), (fx1, -540.0)), ((fx1, -532.0), (fx1, fy1)),
        ((fx1, fy1), (fx0, fy1)), ((fx0, fy1), (fx0, fy0)),
    ]
    for a, b in segs:
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        n = max(1, int(L / 4.2))
        for i in range(n + 1):
            p = a + (b - a) * i / n
            mb.tube((*p, 0), (*p, 3.65), .045, M['chain_g'], 6)
        for z in (.12, 1.85, 3.62):
            mb.tube((*a, z), (*b, z), .030, M['chain_g'], 4)
        # sparse vertical mesh bars so it reads crisply without heavy polygons
        for i in range(int(L / .85)):
            p = a + (b - a) * (i + .5) * .85 / L
            mb.tube((*p, .12), (*p, 3.62), .010, M['chain_g'], 3)

    # 8 tall stadium floodlight poles
    for px in (fx0 - 1.2, fx1 + 1.2):
        for py in (fy0 + 18.0, fy0 + 68.0, fy1 - 68.0, fy1 - 18.0):
            mb.cyl(px, py, .16, .08, 0, 11.5, M['galv'], 10)
            s_dir = 1 if px < 320 else -1
            mb.box(px, px + s_dir * 1.1, py - .9, py + .9, 11.3, 11.75, M['fr_d'])
            mb.box(px + s_dir * .15, px + s_dir * 1.05, py - .75, py + .75, 11.24, 11.30, M['flood_on'])
    mb.build(cS)

    # Clean tree-lined border east of courts separating from WestHall_N/S
    for y in np.arange(y0 + 18, y1 - 18, 16.0):
        inst(protos['GK'][int(RE.integers(len(protos['GK'])))], cV, x1 + 4.8, y, 0, float(RE.uniform(.90, 1.12)))

# ================================================================ South Gate guardrails & East Campus fence
def _build_gate_guardrails_and_fence(E, M, cS):
    mb = MB('E_GateGuardrails')

    # 1. Outer roadside guardrails along SouthRoad N curb ONLY (keep South Gate forecourt open per BV1Ke4y1s7Bp_0069!)
    gy = SOUTH_ROAD_N + .55
    rail_runs = [
        (285.0, 448.0),
        (510.0, 686.0),
    ]
    for xa, xb in rail_runs:
        n_post = max(2, int((xb - xa) / 2.8) + 1)
        for i in range(n_post):
            px = xa + (xb - xa) * i / (n_post - 1)
            mb.box(px - .045, px + .045, gy - .045, gy + .045, 0, .92, M['gd_w'])
            mb.box(px - .052, px + .052, gy - .052, gy + .052, .56, .74, M['gd_o'])
        mb.box(xa, xb, gy - .032, gy + .032, .80, .86, M['gd_w'])
        mb.box(xa, xb, gy - .025, gy + .025, .28, .33, M['gd_w'])
        for bx in np.arange(xa + .22, xb - .18, .22):
            mb.tube((bx, gy, .31), (bx, gy, .82), .012, M['gd_w'], 4)

    # 2. lodge, piers, booths, gates, lions and stone balls of the south gate: campus_g5.py
    # 3. East Campus perimeter fence (granite piers + dark steel pickets matching campus_s.py)
    fence_runs = [
        ((284.0, -650.4), (444.6, -650.4)),   # south-west connecting to SouthGate W booth
        ((511.8, -650.4), (796.0, -650.4)),   # south-east connecting to SouthGate E booth
        ((283.5, -650.4), (283.5, -430.6)), ((283.5, -417.4), (283.5, -286.5)),   # west edge, open at the north-west entrance
        ((283.5, -286.5), (497.0, -286.5)), ((497.0, -286.5), (497.0, -275.0)), ((497.0, -275.0), (688.0, -275.0)),   # north edge, behind the Huicai bars further out (images 2024-01, 2026-08)
        ((688.0, -500.5), (688.0, -275.0)), ((688.0, -500.5), (796.0, -500.5)), ((796.0, -650.4), (796.0, -500.5)),   # east edge, round the courts
    ]
    for a, b in fence_runs:
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        n = max(1, int(L / 4.2))
        an = math.atan2(*(b - a)[::-1])
        ca, sa = math.cos(an), math.sin(an)
        for i in range(n + 1):
            c = a + (b - a) * i / n
            X = lambda lx, ly, lz, c=c, ca=ca, sa=sa: (c[0] + lx * ca - ly * sa, c[1] + lx * sa + ly * ca, lz)
            mb.box(-.24, .24, -.24, .24, 0, 2.08, M['lab_w'], M['cop'], X=X)
            mb.box(-.29, .29, -.29, .29, 2.06, 2.16, M['cop'], X=X, bottom=True)
        # Solid masonry dwarf-wall base + overhanging coping along the perimeter fence
        mid = (a + b) / 2
        Xm = lambda lx, ly, lz, mid=mid, ca=ca, sa=sa: (mid[0] + lx * ca - ly * sa, mid[1] + lx * sa + ly * ca, lz)
        mb.box(-L / 2, L / 2, -.16, .16, -.05, .52, M['lab_w'], X=Xm)
        mb.box(-L / 2, L / 2, -.20, .20, .52, .585, M['cop'], X=Xm, bottom=True)
        for z in (.82, 1.68):
            mb.tube((*a, z), (*b, z), .024, M['fence_dk'], 4)
        for i in range(int(L / .24)):
            p = a + (b - a) * (i + .5) * .24 / L
            mb.tube((*p, .58), (*p, 1.84), .010, M['fence_dk'], 3)
    mb.build(cS)

# ================================================================ parking, pond rim, bins, bikes, roses
def _build_parking_pond_bins_bikes(E, M, cS, cV, cars):
    mb = MB('E_ParkingAndPond')
    # 1. Asphalt parking bay east of Fifth Teaching Plaza (clear of Pond x=552..593 & SONGSTONE!)
    px0, px1, py0, py1 = 526.0, 540.0, -622.0, -576.0
    mb.face([(px0, py0, .012), (px1, py0, .012), (px1, py1, .012), (px0, py1, .012)], E.asphalt)
    n_stalls = 14
    pitch = (py1 - py0 - 2.0) / n_stalls   # ~3.14 m >= 2.8 m spacing!
    for i in range(n_stalls + 1):
        sy = py0 + 1.0 + i * pitch
        mb.face([(px0 + .6, sy - .05, .016), (px0 + 5.8, sy - .05, .016),
                 (px0 + 5.8, sy + .05, .016), (px0 + .6, sy + .05, .016)], M['paint_w'])
    mb.face([(px0 + .6, py0 + 1.0, .016), (px0 + .72, py0 + 1.0, .016),
             (px0 + .72, py1 - 1.0, .016), (px0 + .6, py1 - 1.0, .016)], M['paint_w'])
    if cars:
        for i in range(n_stalls):
            if RE.random() < .28:
                continue
            sy = py0 + 1.0 + (i + .5) * pitch
            inst(cars[int(RE.integers(len(cars)))], cS, px0 + 3.2, sy, .015, 1, rz=0.0, sc=(1, 1, 1))

    # 2. Asphalt parking strip south of Third Canteen (shifted slightly south so sign stays clear!)
    cx0, cx1, cy0, cy1 = 414.5, 446.5, -640.5, -627.0
    mb.face([(cx0, cy0, .012), (cx1, cy0, .012), (cx1, cy1, .012), (cx0, cy1, .012)], E.asphalt)
    n_cs = 10
    cpitch = (cx1 - cx0 - 2.0) / n_cs      # 3.0 m >= 2.8 m spacing!
    for i in range(n_cs + 1):
        sx = cx0 + 1.0 + i * cpitch
        mb.face([(sx - .05, cy0 + .6, .016), (sx + .05, cy0 + .6, .016),
                 (sx + .05, cy0 + 5.8, .016), (sx - .05, cy0 + 5.8, .016)], M['paint_w'])
    if cars:
        for i in range(n_cs):
            if RE.random() < .35:
                continue
            sx = cx0 + 1.0 + (i + .5) * cpitch
            inst(cars[int(RE.integers(len(cars)))], cS, sx, cy0 + 3.2, .015, 1, rz=math.pi / 2, sc=(1, 1, 1))

    # 3. pond, bridges, shore paths: campus_e2.py

    # 4. Dual-compartment recycling bins (reuse bpy.data.meshes['Bin'] else local build)
    bin_locs = [
        (422.5, -616.0, 0.0), (441.0, -616.0, 0.0),
        (526.0, -417.0, 0.0), (562.0, -417.0, 0.0), (618.0, -416.0, 0.0),
        (356.0, -384.0, 0.0), (359.5, -540.0, math.pi / 2),
        (536.0, -568.0, 0.0), (616.0, -523.0, 0.0),
        (468.0, -651.5, 0.0), (481.5, -651.5, 0.0),
    ]
    bin_me = bpy.data.meshes.get('Bin')
    for bx, by, rz in bin_locs:
        if bin_me is not None:
            inst(bin_me, cS, bx, by, .0, 1, rz=rz, sc=(1, 1, 1))
        else:
            mb.box(bx - .42, bx - .02, by - .18, by + .18, 0, .94, M['bin_ss'])
            mb.box(bx + .02, bx + .42, by - .18, by + .18, 0, .94, M['bin_ss'])
            mb.box(bx - .44, bx - .01, by - .19, by + .19, .94, 1.02, M['bin_bl'])
            mb.box(bx + .01, bx + .44, by - .19, by + .19, .94, 1.02, M['bin_dk'])
    mb.build(cS)

    # 5. Street lamps along East Campus internal roads
    lamp_me = bpy.data.meshes.get('LampStreet')
    if lamp_me is not None:
        for lx, ly, rz in [
            (450.0, -640.0, 0.0), (498.0, -640.0, math.pi),
            (462.0, -430.0, 0.0), (520.0, -434.0, 0.0), (582.0, -434.0, 0.0), (642.0, -434.0, 0.0),
            (544.0, -520.0, 0.0), (598.0, -520.0, 0.0),
            (372.0, -456.0, 0.0), (372.0, -520.0, 0.0), (372.0, -584.0, 0.0),
        ]:
            inst(lamp_me, cS, lx, ly, 0, 1, rz=rz, sc=(1, 1, 1))

    # 6. Bicycle rows beside Third Canteen, Huicai south court, and solar carport
    bks = [m for m in bpy.data.meshes if m.name.startswith('Bicycle')]
    if bks:
        for x0, y0, ang, cnt in [
            (409.0, -616.8, 0.0, 12),
            (543.5, -452.4, 0.0, 18),
            (338.0, -392.8, 0.0, 14),
            (598.0, -416.2, 0.0, 16),
        ]:
            for i in range(cnt):
                if RE.random() < .15:
                    continue
                px = x0 + i * .68 * math.cos(ang)
                py = y0 + i * .68 * math.sin(ang)
                o = inst(bks[int(RE.integers(len(bks)))], cS, px, py, 0, 1, rz=ang + math.pi / 2 + float(RE.normal(0, .08)), sc=(1, 1, 1))
                o.rotation_euler[0] = .09 + float(RE.normal(0, .02))

    # 7. Autumn ginkgo & fine-petal rose beds around MainBuilding north/east greenbelt (p00_10.jpg!)
    rmat_p = mat_leaf('E_RosePetalPink', (.48, .08, .18), (.82, .24, .34), .32)
    rmat_r = mat_leaf('E_RosePetalRed', (.38, .025, .04), (.72, .07, .09), .30)
    r_p = make_bush('E_RoseBushP', 202616, 1600, .042, rmat_p)
    r_r = make_bush('E_RoseBushR', 202617, 1600, .042, rmat_r)
    for rx, ry in [(478.0, -448.0), (496.0, -448.0), (464.0, -462.0), (508.0, -460.0), (532.0, -556.0)]:
        for _ in range(10):
            dx = float(RE.uniform(-2.6, 2.6))
            dy = float(RE.uniform(-1.6, 1.6))
            sc = float(RE.uniform(.55, .85))
            inst(E.BU[int(RE.integers(len(E.BU)))], cV, rx + dx, ry + dy, 0, sc)
            inst(r_p if RE.random() < .55 else r_r, cV, rx + dx, ry + dy, .20, sc * .68)

    # Autumn ginkgo framing near《青春》sculpture & Canteen 3 (kept clear of Canteen 3 front sign!)
    for gx, gy, sc in [
        (476.0, -458.0, .95), (496.0, -458.0, 1.02), (482.0, -444.0, .88),
        (384.0, -616.0, .90), (452.5, -615.0, .86),
        (528.0, -554.0, .92), (542.0, -558.0, .85),
    ]:
        inst(E.GK[int(RE.integers(len(E.GK)))], cV, gx, gy, 0, sc)

def _clear_replaced_veg(cV, E=None):
    """Remove stray legacy build.py vegetation (both cVeg & cV) inside new buildings/courts/parking/sightlines."""
    keep_boxes = [
        *[inset(f, -1.6) for f in FOOT],
        rc(WEST_LOT[0] - 2.0, WEST_LOT[1] + 2.0, WEST_LOT[2] - 2.0, WEST_LOT[3] + 2.0),
        rc(525.0, 541.5, -623.0, -575.0),     # east parking lot
        rc(413.5, 447.5, -641.5, -626.0),     # canteen 3 parking
        rc(414.0, 440.0, -627.5, -612.5),     # keep Third Canteen blue sign & entrance sightline clear
        rc(466.0, 483.5, -685.0, -668.0),     # keep East Campus South Gate name wall sightline clear
        rc(CARPORT_E[0] - 1, CARPORT_E[1] + 1, CARPORT_E[2] - 1, CARPORT_E[3] + 1),
        rc(CARPORT_NW[0] - 1, CARPORT_NW[1] + 1, CARPORT_NW[2] - 1, CARPORT_NW[3] + 1),
        rc(YOUTH_POS[0] - 6.5, YOUTH_POS[0] + 6.5, YOUTH_POS[1] - 4.2, YOUTH_POS[1] + 4.2),
        rc(SONGSTONE_POS[0] - 2.4, SONGSTONE_POS[0] + 2.4, SONGSTONE_POS[1] - 2.0, SONGSTONE_POS[1] + 2.0),
        rc(526.0, 555.0, -425.0, -415.0),     # pergola & notice board terrace
    ]
    n = 0
    colls = [cV] + ([E.cVeg] if E is not None and hasattr(E, 'cVeg') else [])
    for col in colls:
        for o in list(col.objects):
            if o.type != 'MESH' or o.name.startswith('E_'):
                continue
            x, y = o.location[:2]
            if not (280.0 < x < 695.0 and -688.0 < y < -280.0):
                continue
            if any(inside((x, y), box) for box in keep_boxes):
                bpy.data.objects.remove(o)
                n += 1
    print('campus_e: %d stray legacy vegetation instances cleared' % n)

def site(E, camp, cS, cV, protos, cars):
    M = mats(camp)
    _clear_replaced_veg(cV, E)
    _build_youth_sculpture(E, M, cS, cV)
    _build_song_stone(E, M, cS)
    _build_health_track_and_pergola(E, M, cS, cV)
    _build_solar_carport('E_SolarCarport_E', CARPORT_E, M, cS)
    _build_solar_carport('E_SolarCarport_NW', CARPORT_NW, M, cS)
    _build_west_lot(E, M, cS, cV, protos)
    _build_gate_guardrails_and_fence(E, M, cS)
    import campus_g5; campus_g5.east_south_gate(E, camp.M, cS, cV)
    _build_parking_pond_bins_bikes(E, M, cS, cV, cars)
    campus_e2.site(E, camp, cS, cV, protos, cars)

# ================================================================ cameras
def cameras(E):
    look = E.look
    C = bpy.data.objects
    look('Campus_EastOverview',  (245.0, -735.0, 145.0), (490.0, -475.0, 6.0), 28, (1600, 1000))
    look('Campus_EastCanteen3',  (422.4, -631.0, 1.75),  (422.4, -613.5, 4.4), 32, (1500, 1000))
    look('Campus_EastHuicai',    (495.5, -424.5, 1.8),   (521.0, -409.5, 8.2), 26, (1500, 1000))      # south-west corner of the first bar, as in the user photo
    look('Campus_EastSculpture', (YOUTH_POS[0] + 1.5, YOUTH_POS[1] - 11.5, 1.55), (YOUTH_POS[0], YOUTH_POS[1] + 2.0, 2.0), 34, (1500, 1000))
    look('Campus_EastSongStone', (SONGSTONE_POS[0] - 1.2, SONGSTONE_POS[1] - 6.8, 1.60), (SONGSTONE_POS[0], SONGSTONE_POS[1], 1.95), 35, (1500, 1000))
    look('Campus_EastCourts',    (268.0, -664.0, 28.0),  (322.0, -558.0, 6.0), 26, (1600, 1000))
    import campus_g5; campus_g5.cameras(E)
    for k, v in (
        ('Campus_EastOverview',  .05),
        ('Campus_EastCanteen3',  .25),
        ('Campus_EastHuicai',    .20),
        ('Campus_EastSculpture', .15),
        ('Campus_EastSongStone', .15),
        ('Campus_EastCourts',    .10),
        ('Campus_EastSouthGate', .20),
    ):
        C[k]['ev'] = v
    campus_e2.cameras(E)
