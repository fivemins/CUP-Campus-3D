# South Campus Zone 2: South Campus North Gate (南校区北门 & 大门护栏), Underground Garage Ramp,
# Zhongyou Building A & B (中油大厦 A/B 座), Nano Petrophysics & Acoustic Logging Labs (蓝顶实验室),
# Red-roofed Bike Shed (红顶单车棚, p07_02), upgraded SE1-SE6 residential/teaching blocks (p01_08, p07_02),
# perimeter fence, parking lots, guardrails, recycling bins, and cameras. TRUE metres, scene frame.
#
# 依据与推测说明：
# - 南校区北门位置与北校区南门（SouthGate2, x=0.5, y=-281）相对：官方地图。
#   门房细部、地下车库坡道及白/橙反光分道护栏形制为 # 推测（按校园常见样式补全）。
# - 中油大厦 A/B 座位置与平面（第三教学楼西侧，中石路/燕平路转角）：官方地图。
#   中油大厦已由 campus_zy.py 按航拍重建；这里的旧版只建来保持随机数流，随即删除；
#   顶部常量可按后续实拍/视频直接调整。
# - 联合纳米岩石物理实验室、声波测井实验室（地质楼南侧蓝顶实验棚）：官方地图与卫星影像；立面细节为 # 推测。
# - 地质楼西侧红顶单车棚：p07_02.jpg；悬挑构造为 # 推测（避让公告栏与南侧道路）。
# - SE1-SE6 暖粉/奶油砖立面、白腰线、赤陶压顶及屋顶太阳能：p01_08.jpg / p07_02.jpg 背景，背面细部为 # 推测。
import bpy, math, os
import numpy as np
from kit2 import *
from kit import inst, line
from campus_b import rc, inset, inside

RZ2 = np.random.default_rng(202612)

# ---------------------------------------------------------------- configurable heights (# 推测, tweakable)
ZY_FLOORS = 14      # superseded first version, see campus_zy.py
ZY_B_FLOORS = 8      # superseded first version, see campus_zy.py
ZY_PODIUM_H = 10.2      # superseded first version, see campus_zy.py
ZY_FL_H = 3.85      # superseded first version, see campus_zy.py
ZY_B_FL_H = 3.70      # superseded first version, see campus_zy.py
ZY_H = ZY_PODIUM_H + (ZY_FLOORS - 2) * ZY_FL_H
ZY_B_H = 8.0 + (ZY_B_FLOORS - 2) * ZY_B_FL_H

# ---------------------------------------------------------------- footprints (TRUE ground coords, lean=False)
GDY = -12.7                                    # the gate stands level with the north wall of Teaching 4 (satellite image, official plan), not on the kerb of the city road
GATE_HOUSE = rc(5.0, 9.2, -303.6 + GDY, -299.2 + GDY)
GARAGE_RAMP = rc(66.0, 73.0, -333.6, -316.0)   # vaulted ramp east of Teaching 4 (satellite image)

ZY_A = rc(-228., -166., -348., -312.)
ZY_B = rc(-228., -176., -388., -354.)
ZY_LINK = rc(-208., -196., -354., -348.)

LAB_NANO = rc(-24.8, 20.8, -442.7, -431.2)        # both sheds: satellite outline, roofs blue in BV16G4y1Z7oD_0130/_0140
LAB_ACOUSTIC = rc(37.6, 74.7, -445.2, -431.4)

# Cantilevered red-roofed bike shed covering campus_t3 bikes at (-46.2, -403..-395.5),
# keeping clear of red notice board at (-47.2, -396.5) and road_south_ns (-56..-44).
BIKE_SHED = rc(-46.6, -43.3, -405.8, -393.8)

# Upgraded SE1-SE6 blocks (SE4 shifted slightly south of road_t4_geo y=-388; SE5/SE6 cleared of Kangshan curb)
SE_BLOCKS = (
    ('SE1', rc(78., 138., -322., -308.), 17.4, 'pink', 5),
    ('SE2', rc(78., 92., -352., -322.), 17.4, 'cream', 5),
    ('SE3', rc(92., 150., -369., -355.), 17.4, 'pink', 5),
    ('SE4', rc(92., 160., -405., -389.5), 17.4, 'cream', 5),
    ('SE5', rc(160., 224., -330., -312.), 17.4, 'cream', 5),
    ('SE6', rc(160., 222., -366., -350.), 17.4, 'pink', 5),
)

# New surface parking lots & aprons
LOT_ZY_NW = rc(-238., -206., -316.1, -310.1)
LOT_ZY_NE = rc(-188., -168., -316.1, -310.1)
LOT_ZY_N_DRIVE = rc(-240., -166., -310.4, -306.2)
LOT_ZY_N_ENTRY = rc(-205.5, -188.5, -317.4, -304.6)
LOT_ZY_W = rc(-233.5, -223.6, -376.5, -354.5)      # nose-in row west of the corridor (satellite image)
LOT_NE = rc(65.2, 75.8, -372., -334.)
LAB_APRON = rc(-44., 90., -448., -426.6)
GATE_APRON = rc(-7.9, 10.4, -316.9, -297.1)
RAMP_DRIVE = rc(64.6, 74.4, -316.6, -297.1)

import campus_zy
from campus_rd import SY, WS
FOOT_V1 = [GATE_HOUSE, GARAGE_RAMP, ZY_A, ZY_B, ZY_LINK, LAB_NANO, LAB_ACOUSTIC, BIKE_SHED] + [b[1] for b in SE_BLOCKS]      # as the general planting pass has always seen it (random stream)
FOOT = campus_zy.FOOT + [f for f in FOOT_V1 if f is not ZY_A and f is not ZY_B and f is not ZY_LINK]


# ---------------------------------------------------------------- materials (all prefixed Z2_)
def mats(c):
    M = c.M
    if 'z2_gwhite' in M:
        return M
    t = mat_tile
    p = mat_plain

    # Gate, guardrails, garage & fence
    M['z2_gwhite'] = p('Z2_GuardWhite', (.78, .79, .80), .38, .12, var=.03)
    M['z2_orange'] = p('Z2_Orange', (.82, .22, .02), .36, .08, var=.04)
    M['z2_red'] = p('Z2_Red', (.52, .045, .035), .40, .06, var=.05)
    M['z2_red_poly'] = mat_glass('Z2_ShedRedPoly', (.46, .055, .045), (.62, .12, .10), .28, .08, .05, .35)
    M['z2_yellow'] = p('Z2_HazardYellow', (.78, .54, .03), .45, var=.06)
    M['z2_dark'] = p('Z2_MetalDark', (.065, .072, .080), .42, .55, var=.05)
    M['z2_steel'] = p('Z2_SteelSilver', (.58, .60, .62), .30, .82, var=.05)
    M['z2_fence'] = p('Z2_FenceDarkGreen', (.055, .085, .070), .44, .48, var=.05)
    M['z2_stone_base'] = t('Z2_StoneBase', (.38, .37, .35), (.34, .33, .31), (.18, .175, .165), .8, .4, .010, .68, streak=.06, blotch=.10)
    M['z2_pier_cap'] = p('Z2_PierCap', (.50, .49, .47), .58, var=.06)
    M['z2_gar_glass'] = mat_glass('Z2_GarageGlass', (.04, .10, .12), (.22, .34, .38), .32, .03, .08, .65)
    M['z2_gar_sign'] = p('Z2_ParkSignBlue', (.03, .19, .54), .34, var=.04)
    M['z2_conc_dark'] = p('Z2_RampConc', (.18, .18, .185), .85, var=.14, scale=.6, bump=.25)
    M['z2_white_line'] = p('Z2_StallLine', (.72, .72, .70), .75, var=.06)
    M['z2_gold'] = p('Z2_SignGold', (.72, .56, .18), .28, .75, var=.04)
    M['z2_gate_wall'] = t('Z2_GateWall', (.48, .465, .44), (.45, .435, .41), (.26, .25, .23), 1.0, .6, .010, .50, streak=.05, blotch=.08)

    # Zhongyou Building A & B (modern pale-grey/white stone + dark blue-grey curtain wall)
    M['z2_zy_wall'] = t('Z2_ZyWall', (.53, .54, .55), (.50, .51, .52), (.28, .29, .30), 1.2, .8, .010, .38, streak=.04, blotch=.06)
    M['z2_zy_fin'] = p('Z2_ZyFin', (.46, .475, .49), .42, .18, var=.04)
    M['z2_zy_spand'] = p('Z2_ZySpand', (.14, .17, .20), .38, .35, var=.05)
    M['z2_zy_glass'] = mat_glass('Z2_ZyGlass', (.015, .042, .068), (.11, .21, .29), .28, .025, .14, .90)
    M['z2_zy_lobby'] = mat_glass('Z2_ZyLobby', (.02, .035, .045), (.16, .22, .25), .25, .02, .10, .92)
    M['z2_zy_emit'] = mat_emit('Z2_ZyLobbyLight', (1.0, .94, .82), 2.4)
    M['z2_zy_crown'] = p('Z2_ZyCrown', (.22, .25, .28), .40, .50, var=.05)
    M['z2_zy_plinth'] = t('Z2_ZyPlinth', (.20, .205, .21), (.18, .185, .19), (.08, .08, .085), 1.0, .5, .009, .52, streak=.05)

    # Blue-roofed Lab Sheds
    M['z2_lab_wall'] = t('Z2_LabWall', (.50, .515, .53), (.47, .485, .50), (.28, .29, .30), 60., .55, .012, .52, streak=.06, blotch=.08)
    M['z2_lab_blue'] = t('Z2_LabBlueRoof', (.07, .24, .44), (.06, .21, .40), (.025, .10, .22), .48, 60., .018, .38, streak=.05)
    M['z2_lab_blue_trim'] = p('Z2_LabBlueTrim', (.055, .19, .36), .40, .35, var=.04)
    M['z2_lab_door'] = t('Z2_LabRollDoor', (.36, .375, .39), (.33, .345, .36), (.16, .17, .18), 60., .18, .014, .45, streak=.04)

    # Upgraded SE1-SE6 (warm coral-pink & cream tile + terracotta cap + solar)
    M['z2_se_pink'] = t('Z2_SePink', (.49, .38, .35), (.46, .35, .32), (.29, .24, .22), .45, .24, .009, .48, .5, streak=.06, blotch=.09)
    M['z2_se_cream'] = t('Z2_SeCream', (.51, .45, .36), (.48, .42, .33), (.30, .27, .22), .45, .24, .009, .50, .5, streak=.06, blotch=.09)
    M['z2_se_terra'] = t('Z2_SeTerra', (.38, .15, .10), (.34, .13, .09), (.18, .07, .05), .34, .28, .010, .62, streak=.05, blotch=.10)
    M['z2_se_band'] = p('Z2_SeWhiteBand', (.58, .57, .55), .55, var=.05)
    M['z2_se_win'] = mat_glass('Z2_SeWinGlass', (.015, .025, .035), (.20, .24, .26), .26, .03, .05)
    M['z2_se_balc'] = mat_glass('Z2_SeBalcGlass', (.04, .07, .09), (.24, .30, .32), .30, .03, .05)
    M['z2_solar'] = t('Z2_SolarCell', (.014, .022, .055), (.018, .028, .068), (.18, .20, .22), 0.9, 1.5, .025, .16, streak=0, speck=0)

    # Bins & miscellaneous
    M['z2_bin_blue'] = p('Z2_BinBlue', (.05, .24, .52), .42, var=.04)
    M['z2_bin_grey'] = p('Z2_BinGrey', (.20, .21, .22), .48, var=.04)
    M['z2_bin_body'] = p('Z2_BinBody', (.44, .45, .46), .42, .25, var=.04)
    M['z2_roof_g'] = p('Z2_RoofGravel', (.24, .235, .22), .92, var=.24, scale=.25, bump=.35, bscale=28)
    M['z2_coping'] = p('Z2_Coping', (.52, .51, .49), .56, var=.06)
    M['z2_ac'] = p('Z2_ACWhite', (.56, .56, .54), .48, var=.07)
    M['z2_acg'] = p('Z2_ACGrille', (.10, .105, .11), .62)
    return M


# ---------------------------------------------------------------- small local helpers
def _lettering(E, P, t, z, d, text, size, mat, coll, font='simhei.ttf', space=1.05, ext=.04):
    a, b = np.array(P(0, 0, 0)), np.array(P(1, 0, 0))
    an = math.atan2(*(b - a)[:2][::-1])
    o = E.text(text, size, mat, coll, ext)
    o.data.bevel_depth = .005
    o.data.space_character = space
    fp = os.path.join(r'C:\Windows\Fonts', font)
    if os.path.exists(fp):
        o.data.font = bpy.data.fonts.load(fp, check_existing=True)
    o.location = P(t, z, d)
    o.rotation_euler = (math.pi / 2, 0, an)
    return o


def _flat_roof(m, poly, H, par, wall_mat, cop_mat, roof_mat):
    q = inset(poly, .30)
    o = inset(poly, -.08)
    zr = H - par
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        m.face([(*o[i], H), (*o[j], H), (*q[j], H), (*q[i], H)], cop_mat)
        m.face([(*o[i], H - .14), (*o[j], H - .14), (*o[j], H), (*o[i], H)], cop_mat)
        m.face([(*q[j], zr), (*q[i], zr), (*q[i], H), (*q[j], H)], wall_mat)
    m.face([(*p, zr) for p in q], roof_mat)
    return zr


def _ac_unit(m, M, P, t, z):
    pbox(m, P, t, t + .80, z, z + .56, .06, .36, M['z2_ac'])
    ctr = [P(t + .29 + .21 * math.cos(a), z + .28 + .21 * math.sin(a), .366)
           for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)]
    m.face(ctr, M['z2_acg'])
    pbox(m, P, t + .05, t + .09, z - .10, z, 0, .36, M['z2_acg'])
    pbox(m, P, t + .71, t + .75, z - .10, z, 0, .36, M['z2_acg'])


def _solar_bank(m, M, x0, x1, y0, y1, z, rows=2):
    """Rooftop solar water-heater rows (angled collector panel + silver horizontal tank)."""
    dy_step = (y1 - y0) / max(1, rows)
    for i in range(rows):
        yy = y0 + i * dy_step + .35
        dp = min(1.55, dy_step * .62)
        if dp < .7:
            continue
        q = [(x0, yy, z + .38), (x1, yy, z + .38), (x1, yy + dp, z + 1.38), (x0, yy + dp, z + 1.38)]
        m.face(q, M['z2_solar'], [(0, 0), (x1 - x0, 0), (x1 - x0, math.hypot(dp, 1.0)), (0, math.hypot(dp, 1.0))])
        # Silver insulated hot-water tank along the top edge
        tank_p0 = (x0 + .15, yy + dp + .05, z + 1.56)
        tank_p1 = (x1 - .15, yy + dp + .05, z + 1.56)
        m.tube(tank_p0, tank_p1, .21, M['z2_steel'], 10)
        # Support legs
        for xk in np.linspace(x0 + .4, x1 - .4, max(2, int((x1 - x0) / 2.2) + 1)):
            m.tube((xk, yy, z), (xk, yy, z + .38), .03, M['z2_dark'], 4)
            m.tube((xk, yy + dp, z), (xk, yy + dp, z + 1.42), .03, M['z2_dark'], 4)


def _guardrail(m, M, a, b, z=0., h=1.08, post_step=2.0, bar_step=0.22):
    """Crisp white steel pedestrian/vehicle traffic divider guardrail with orange-banded reflective tops."""
    P, L = line(a, b)
    if L < 0.4:
        return
    # Continuous bottom and mid rails
    pbox(m, P, 0., L, z + .14, z + .20, -.026, .026, M['z2_gwhite'])
    pbox(m, P, 0., L, z + h - .22, z + h - .17, -.022, .022, M['z2_gwhite'])
    # Segmented top horizontal bar with crisp alternating white & orange reflective bands
    seg = .45
    t = 0.
    idx = 0
    while t < L - 1e-4:
        t1 = min(L, t + seg)
        mat = M['z2_orange'] if (idx % 3 == 1) else M['z2_gwhite']
        pbox(m, P, t, t1, z + h - .07, z + h, -.036, .036, mat)
        t = t1
        idx += 1
    # Vertical balusters
    n_bal = max(1, int(L / bar_step))
    for i in range(n_bal + 1):
        tb = L * i / n_bal
        pbox(m, P, tb - .014, tb + .014, z + .20, z + h - .20, -.014, .014, M['z2_gwhite'])
    # Main square structural posts with welded base plates + orange neck band + cap
    n_post = max(1, round(L / post_step))
    for i in range(n_post + 1):
        tp = L * i / n_post
        pbox(m, P, tp - .042, tp + .042, z, z + h + .04, -.042, .042, M['z2_gwhite'])
        pbox(m, P, tp - .085, tp + .085, z, z + .028, -.085, .085, M['z2_dark'])
        pbox(m, P, tp - .045, tp + .045, z + h - .14, z + h - .07, -.045, .045, M['z2_orange'])
        pbox(m, P, tp - .052, tp + .052, z + h + .04, z + h + .08, -.052, .052, M['z2_gwhite'])


def _fence_seg(m, M, a, b, z=0., pier_step=4.0):
    """Perimeter fence: warm stone dwarf wall base + masonry piers + dark wrought-steel pickets."""
    P, L = line(a, b)
    if L < 1.0:
        return
    # Stone dwarf wall base + projecting granite coping cap
    pbox(m, P, 0., L, z - .08, z + .68, -.16, .16, M['z2_stone_base'], skip='B')
    pbox(m, P, -.04, L + .04, z + .68, z + .77, -.21, .21, M['z2_pier_cap'])
    # Upper & lower horizontal steel fence rails
    pbox(m, P, 0., L, z + .92, z + .97, -.025, .025, M['z2_fence'])
    pbox(m, P, 0., L, z + 1.88, z + 1.93, -.025, .025, M['z2_fence'])
    # Vertical steel pickets with pointed caps
    n_p = max(1, int(L / .18))
    for i in range(n_p + 1):
        tp = L * i / n_p
        pbox(m, P, tp - .011, tp + .011, z + .77, z + 2.02, -.011, .011, M['z2_fence'])
    # Masonry piers
    n_pier = max(1, round(L / pier_step))
    for i in range(n_pier + 1):
        tp = L * i / n_pier
        pbox(m, P, tp - .24, tp + .24, z - .08, z + 2.12, -.24, .24, M['z2_stone_base'], skip='B')
        pbox(m, P, tp - .30, tp + .30, z + 2.12, z + 2.24, -.30, .30, M['z2_pier_cap'])


def _barrier_arm(m, M, x, y, direction_x, arm_len=4.2, z=0.):
    """Red/white striped modern vehicle barrier gate pedestal + arm."""
    # Pedestal cabinet
    m.box(x - .22, x + .22, y - .20, y + .20, z, z + 1.06, M['z2_gwhite'], M['z2_orange'])
    m.box(x - .23, x + .23, y - .21, y + .21, z + .72, z + .88, M['z2_orange'])
    m.box(x - .26, x + .26, y - .24, y + .24, z, z + .08, M['z2_dark'])
    # Striped horizontal arm
    seg = .45
    n_s = max(1, int(arm_len / seg))
    for i in range(n_s):
        x0 = x + direction_x * (i * seg)
        x1 = x + direction_x * min(arm_len, (i + 1) * seg)
        xa, xb = min(x0, x1), max(x0, x1)
        mat = M['z2_red'] if (i % 2 == 0) else M['z2_gwhite']
        m.box(xa, xb, y - .035, y + .035, z + .84, z + .93, mat, mat)


# ---------------------------------------------------------------- 1. South Campus North Gate & Garage Ramp
def _south_north_gate(c, E, M, coll):
    """South Campus North Gate matching BV1V5hk6QEc5_0373/0374: single white/grey pyramid tent canopy over 5 stainless
    turnstiles (4 lanes), east dark-grey stone duty building, west stainless glass booth & traffic signs."""
    m = MB('Z2_SouthNorthGate')
    # 1. East modern dark-grey stone-tiled duty building (left of viewer walking south in _0373/_0374)
    q = GATE_HOUSE
    ops_ns = [dict(t=2.1, z=1.65, w=2.4, h=1.45, glass=M['z2_zy_glass'], frame=M['z2_dark'], mull=(2, 1), deep=.18)]
    ops_ew = [dict(t=2.2, z=1.65, w=2.2, h=1.45, glass=M['z2_zy_glass'], frame=M['z2_dark'], mull=(2, 1), deep=.18)]
    for i in range(4):
        P, L = line(q[i], q[(i + 1) % 4])
        facade(m, P, 0, L, 0, 3.35, M['z2_zy_plinth'], ops_ns if i in (0, 2) else ops_ew, M['z2_zy_plinth'])
    # Projecting dark-grey flat eaves canopy on west & north faces
    m.box(4.2, 9.4, -316.50, -311.40, 2.95, 3.42, M['z2_zy_plinth'], M['z2_dark'], bottom=True)

    # 2. West compact stainless-framed glass security booth (right of viewer walking south in _0373/_0374)
    m.box(-7.6, -4.8, -315.30, -312.50, 0.0, 0.14, M['z2_dark'])
    m.box(-7.55, -4.85, -315.25, -312.55, 0.14, 0.88, M['z2_steel'])
    m.box(-7.52, -4.88, -315.22, -312.58, 0.88, 2.38, M['z2_zy_glass'])
    for bx_ in (-7.58, -6.20, -4.82):
        for by_ in (-315.28, -312.52):
            m.box(bx_ - .04, bx_ + .04, by_ - .04, by_ + .04, 0.14, 2.48, M['z2_steel'])
    m.box(-7.75, -4.65, -315.45, -312.35, 2.38, 2.60, M['z2_steel'], M['z2_dark'], bottom=True)
    # Blue「来客登记 出入下车」sign board & red-white circular「禁止驶入」traffic sign in front of west booth
    m.cyl(-5.6, -311.50, .035, .035, 0.0, 1.48, M['z2_steel'], 8)
    m.box(-6.05, -5.15, -311.53, -311.47, 0.82, 1.48, M['z2_gar_sign'], M['z2_gwhite'])
    m.cyl(-7.1, -311.10, .045, .045, 0.0, 2.30, M['z2_dark'], 8)
    disc_r = [(-7.1 + 0.34 * math.cos(a), -311.05, 2.15 + 0.34 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
    m.face(disc_r[::-1], M['z2_red'])
    m.box(-7.36, -6.84, -311.04, -311.00, 2.09, 2.21, M['z2_gwhite'])

    # 3. Single pale-grey/white pyramid/hip-roofed steel-frame canopy tent over pedestrian turnstiles
    tx0, tx1, ty0, ty1 = -3.4, 3.8, -316.90, -311.90
    ze, zp = 2.95, 4.15
    cx_t, cy_t = 0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1)
    for px in (tx0, tx1):
        for py in (ty0, ty1):
            m.box(px - .055, px + .055, py - .055, py + .055, 0.0, ze, M['z2_steel'])
    for a_, b_ in (((tx0, ty0), (tx1, ty0)), ((tx1, ty0), (tx1, ty1)), ((tx1, ty1), (tx0, ty1)), ((tx0, ty1), (tx0, ty0))):
        m.tube((*a_, ze), (*b_, ze), .04, M['z2_steel'], 6)
    # 4 hipped tent roof slopes meeting at short central ridge
    m.face([(tx0 - .10, ty0 - .10, ze), (tx1 + .10, ty0 - .10, ze), (cx_t + .8, cy_t, zp), (cx_t - .8, cy_t, zp)], M['z2_gwhite'])
    m.face([(tx1 + .10, ty1 + .10, ze), (tx0 - .10, ty1 + .10, ze), (cx_t - .8, cy_t, zp), (cx_t + .8, cy_t, zp)], M['z2_gwhite'])
    m.face([(tx0 - .10, ty1 + .10, ze), (tx0 - .10, ty0 - .10, ze), (cx_t - .8, cy_t, zp)], M['z2_gwhite'])
    m.face([(tx1 + .10, ty0 - .10, ze), (tx1 + .10, ty1 + .10, ze), (cx_t + .8, cy_t, zp)], M['z2_gwhite'])
    # Valance eaves band
    m.box(tx0 - .05, tx1 + .05, ty0 - .05, ty0 + .05, ze - .20, ze + .04, M['z2_gwhite'])
    m.box(tx0 - .05, tx1 + .05, ty1 - .05, ty1 + .05, ze - .20, ze + .04, M['z2_gwhite'])

    # 4. 5 brushed stainless pedestrian turnstile pedestals -> 4 clean lanes
    t_xs = (-2.4, -1.0, 0.4, 1.8, 3.2)
    yt = -314.50
    for tx in t_xs:
        for k in range(5):
            ya = yt - .65 + 1.30 * k / 5
            yb = yt - .65 + 1.30 * (k + 1) / 5
            m.box(tx - .14, tx + .14, ya, yb, 0., .08, M['z2_yellow'] if k % 2 == 0 else M['z2_dark'])
        m.box(tx - .13, tx + .13, yt - .65, yt + .65, .08, .96, M['z2_steel'])
        m.box(tx - .14, tx + .14, yt - .66, yt + .66, .96, 1.00, M['z2_dark'])
        m.cyl(tx, yt + .12, .022, .022, 1.00, 1.46, M['z2_steel'], 10)
        m.box(tx - .065, tx + .065, yt + .09, yt + .15, 1.36, 1.58, M['z2_dark'])
        m.box(tx - .050, tx + .050, yt + .151, yt + .156, 1.41, 1.54, M['z2_zy_emit'])
    for xa, xb in zip(t_xs, t_xs[1:]):
        mx = 0.5 * (xa + xb)
        m.box(xa + .14, mx - .03, yt - .015, yt + .015, .26, .88, M['z2_gar_glass'])
        m.box(mx + .03, xb - .14, yt - .015, yt + .015, .26, .88, M['z2_gar_glass'])
    # Compact flanking stone gate piers
    for px_ in (-4.1, 4.4):
        m.box(px_ - .42, px_ + .42, -312.20, -310.70, -.05, 2.20, M['z2_gate_wall'], M['z2_pier_cap'])
        m.box(px_ - .48, px_ + .48, -312.26, -310.64, 2.20, 2.34, M['z2_pier_cap'], M['z2_pier_cap'])
    # Roadside white/orange curb guardrails outside fence (leaving x=-4.2..4.5 open to zebra crossing)
    _guardrail(m, M, (-51.0, SY(-51) - 4.95), (-8.6, SY(-8.6) - 4.95), z=0.)
    _guardrail(m, M, (10.8, SY(10.8) - 4.95), (56.0, SY(56) - 4.95), z=0.)
    # low fences from the road back to the gate, and a small canopy over the vehicle entrance on the lane west of the gardens (official plan; its form is inferred)
    for x_ in (-8.1, 10.6): _fence_seg(m, M, (x_, WS(x_)), (x_, -314.0), z=0.)
    for px in (-62.4, -55.6):
        for py in (-308.6, -305.4): m.box(px - .12, px + .12, py - .12, py + .12, 0., 4.5, M['z2_steel'])
    m.box(-63.4, -54.6, -309.4, -304.6, 4.5, 4.86, M['z2_gwhite'], M['z2_gwhite'], bottom=True); m.box(-55.4, -54.4, -308.4, -305.6, 0., 2.5, M['z2_zy_glass'], M['z2_dark'])
    m.build(coll)


def _underground_garage_ramp(c, E, M, coll):
    """Covered glass/steel sloped underground garage ramp east of Teaching 4 (satellite image)."""
    m = MB('Z2_UndergroundGarageRamp')
    x0, x1, y_mouth, y_deep = 66.0, 73.0, -316.0, -333.6
    # Retaining side walls with light granite coping
    for sx in (x0, x1 - .38):
        m.box(sx, sx + .38, y_deep, y_mouth, -2.9, .92, M['z2_gate_wall'], M['z2_pier_cap'])
        m.box(sx - .05, sx + .43, y_deep, y_mouth + .05, .92, 1.04, M['z2_pier_cap'], M['z2_pier_cap'])
    # South back headwall sealing the underground portal
    m.box(x0, x1, y_deep - .40, y_deep, -2.9, 2.5, M['z2_dark'], M['z2_pier_cap'])
    # Dark interior portal face
    m.face([(x0 + .38, y_deep + .02, -2.85), (x1 - .38, y_deep + .02, -2.85),
            (x1 - .38, y_deep + .02, 0.2), (x0 + .38, y_deep + .02, 0.2)], M['z2_conc_dark'])
    # Sloped concrete descending ramp floor (z=-0.02 at north mouth down to z=-2.80 at south end)
    m.face([(x0 + .38, y_mouth, -.02), (x1 - .38, y_mouth, -.02),
            (x1 - .38, y_deep, -2.80), (x0 + .38, y_deep, -2.80)], M['z2_conc_dark'])
    # Yellow/black safety curb strips along the descending sides
    for sx in (x0 + .42, x1 - .62):
        m.face([(sx, y_mouth, .04), (sx + .20, y_mouth, .04),
                (sx + .20, y_deep, -2.72), (sx, y_deep, -2.72)], M['z2_yellow'])
    # Curved glass-and-steel arch canopy over the ramp
    n_arch = 12
    n_len = 5
    xc = (x0 + x1) / 2
    half_w = (x1 - x0) / 2 - .10
    ys = np.linspace(y_mouth + .2, y_deep - .1, n_len + 1)
    def arch_pt(i, j):
        ang = math.pi * i / n_arch
        return (xc - half_w * math.cos(ang), ys[j], 1.02 + 2.05 * math.sin(ang))
    for j in range(n_len):
        for i in range(n_arch):
            m.face([arch_pt(i, j), arch_pt(i + 1, j), arch_pt(i + 1, j + 1), arch_pt(i, j + 1)], M['z2_gar_glass'])
    for j in range(n_len + 1):
        for i in range(n_arch):
            m.tube(arch_pt(i, j), arch_pt(i + 1, j), .055, M['z2_dark'], 6)
    for i in (0, 3, 6, 9, 12):
        m.tube(arch_pt(i, 0), arch_pt(i, n_len), .040, M['z2_dark'], 5)
    # Hazard-striped height-limit gantry bar at ramp mouth
    for sx in (x0 + .19, x1 - .19):
        m.tube((sx, y_mouth + .12, 0.), (sx, y_mouth + .12, 2.55), .055, M['z2_yellow'], 6)
    n_hz = 10
    for k in range(n_hz):
        xa = x0 + .20 + (x1 - x0 - .40) * k / n_hz
        xb = x0 + .20 + (x1 - x0 - .40) * (k + 1) / n_hz
        mat = M['z2_yellow'] if k % 2 == 0 else M['z2_dark']
        m.box(xa, xb, y_mouth + .06, y_mouth + .18, 2.38, 2.58, mat, mat)
    # Compact blue 'P' parking totem pole west of the mouth
    tx, ty = x0 - .45, y_mouth + .55
    m.cyl(tx, ty, .055, .055, 0., 2.25, M['z2_steel'], 8)
    m.box(tx - .38, tx + .38, ty - .06, ty + .06, 2.20, 2.98, M['z2_gar_sign'], M['z2_dark'])
    m.build(coll)
    P_p, _ = line((tx + .38, ty + .06), (tx - .38, ty + .06))
    _lettering(E, P_p, .38, 2.40, .02, 'P', .48, M['z2_gwhite'], coll, 'arialbd.ttf', 1.0, .01)


# ---------------------------------------------------------------- 2. Zhongyou Building A & B (中油大厦)
def _zhongyou_tower(c, name, poly, H, podium_h, fl_h, M, E, coll, has_north_lobby=False, has_east_entry=False):
    m = MB(name)
    for i in range(4):
        P, L = line(poly[i], poly[(i + 1) % 4])
        is_long = L > 42.
        bay_p = 4.6 if is_long else 4.2
        cnt = max(2, int((L - 5.2) / bay_p) + 1)
        off = (L - (cnt - 1) * bay_p) / 2
        ops = []
        # Podium glazing (1F & 2F)
        n_pod_fl = 2
        for j in range(cnt):
            tb = off + j * bay_p
            if has_north_lobby and i == 2 and L * .28 < tb < L * .72:
                continue
            if has_east_entry and i == 1 and L * .32 < tb < L * .68:
                continue
            ops.append(dict(t=tb, z=podium_h * .48, w=bay_p - 1.15, h=podium_h - 1.85,
                            glass=M['z2_zy_lobby'], frame=M['z2_dark'], mull=(3, 2),
                            zs=[0, .48, 1], deep=.26, sill=M['z2_coping']))
        # Upper office curtain-wall recessed window bays
        n_up = int((H - podium_h - 2.6) / fl_h)
        for k in range(n_up):
            zk = podium_h + k * fl_h + fl_h * .50
            for j in range(cnt):
                tb = off + j * bay_p
                ops.append(dict(t=tb, z=zk, w=bay_p - 1.10, h=fl_h - 1.05,
                                glass=M['z2_zy_glass'], frame=M['z2_dark'], mull=(2, 2),
                                zs=[0, .70, 1], deep=.28, sill=M['z2_zy_spand']))
        # Main north entrance lobby curtain wall (Zhongyou A)
        if has_north_lobby and i == 2:
            w_lob = L * .42
            ops.append(dict(t=L * .50, z=podium_h * .46, w=w_lob, h=podium_h - 1.35,
                            glass=M['z2_zy_lobby'], frame=M['z2_dark'], mull=(10, 3),
                            zs=[0, .42, .72, 1], deep=.45))
        if has_east_entry and i == 1:
            w_lob = L * .34
            ops.append(dict(t=L * .50, z=3.4, w=w_lob, h=6.4,
                            glass=M['z2_zy_lobby'], frame=M['z2_dark'], mull=(6, 2),
                            zs=[0, .55, 1], deep=.40))

        facade(m, P, 0, L, 0, H, M['z2_zy_wall'], ops, M['z2_zy_wall'], dirt=E.stM)
        # Vertical projecting stone fins framing curtain-wall bays
        for j in range(cnt + 1):
            tf = off - bay_p / 2 + j * bay_p
            if 0.6 < tf < L - 0.6:
                pbox(m, P, tf - .28, tf + .28, podium_h, H - .25, 0, .46, M['z2_zy_fin'])
        # Horizontal podium cap belt + top cornice band + plinth
        pbox(m, P, -.15, L + .15, podium_h - .55, podium_h + .15, 0, .62, M['z2_zy_wall'])
        pbox(m, P, -.20, L + .20, H - 1.55, H - .15, 0, .68, M['z2_zy_wall'])
        pbox(m, P, 0, L, -.10, .75, 0, .06, M['z2_zy_plinth'], skip='B')

        # Grand north entrance canopy + granite steps + warm lobby strip (A座)
        if has_north_lobby and i == 2:
            t0, t1 = L * .50 - 11.5, L * .50 + 11.5
            pbox(m, P, t0, t1, 5.4, 6.25, 0, 5.2, M['z2_zy_fin'])
            pbox(m, P, t0 - .12, t1 + .12, 6.25, 6.45, -.1, 5.35, M['z2_dark'])
            pbox(m, P, t0 + .6, t1 - .6, 5.32, 5.39, .5, 4.8, M['z2_zy_emit'], skip='T')
            for tc in (t0 + 1.2, t1 - 1.2):
                pbox(m, P, tc - .42, tc + .42, .45, 5.4, 4.0, 4.9, M['z2_zy_wall'])
            c.steps(m, P, t0 + .4, t1 - .4, 3, rise=.15, run=.36, landing=5.2)
            _lettering(E, P, L * .50, 6.58, 5.22, '中油大厦', 1.35, M['z2_red'], coll, 'simhei.ttf', 1.25, .06)

        # East entrance canopy (B座)
        if has_east_entry and i == 1:
            t0, t1 = L * .50 - 6.8, L * .50 + 6.8
            pbox(m, P, t0, t1, 4.4, 5.05, 0, 3.8, M['z2_zy_fin'])
            pbox(m, P, t0 - .1, t1 + .1, 5.05, 5.22, -.1, 3.9, M['z2_dark'])
            for tc in (t0 + .8, t1 - .8):
                m.cyl(*P(tc, 0, 3.2)[:2], .22, .22, .30, 4.4, M['z2_steel'], 12)
            c.steps(m, P, t0, t1, 2, rise=.15, run=.35, landing=3.8)

    zr = _flat_roof(m, poly, H, 1.25, M['z2_zy_wall'], M['z2_coping'], M['z2_roof_g'])
    # Architectural rooftop crown frame & mechanical penthouse
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    cx, cy = sum(xs) / 4, sum(ys) / 4
    hx, hy = (max(xs) - min(xs)) * .30, (max(ys) - min(ys)) * .28
    m.box(cx - hx, cx + hx, cy - hy, cy + hy, zr, H + 3.4, M['z2_zy_crown'], M['z2_roof_g'])
    m.box(cx - hx - .2, cx + hx + .2, cy - hy - .2, cy + hy + .2, H + 3.4, H + 3.7, M['z2_coping'], M['z2_roof_g'])
    # Open steel perimeter portal crown
    px0, px1, py0, py1 = min(xs) + 1.2, max(xs) - 1.2, min(ys) + 1.2, max(ys) - 1.2
    zc = H + 2.8
    for (ax, ay), (bx, by) in (((px0, py0), (px1, py0)), ((px1, py0), (px1, py1)),
                               ((px1, py1), (px0, py1)), ((px0, py1), (px0, py0))):
        m.tube((ax, ay, zc), (bx, by, zc), .28, M['z2_zy_fin'], 6)
        m.tube((ax, ay, H - .2), (ax, ay, zc + .1), .28, M['z2_zy_fin'], 6)
    m.build(coll)


# ---------------------------------------------------------------- 3. Lab Sheds (White + Blue roofs per BV16G4y1Z7oD_0131)
def _blue_lab_shed(name, poly, eave_h, ridge_rise, M, E, coll, roof_tone='blue'):
    m = MB(name)
    r_main = M['z2_gwhite'] if roof_tone == 'white' else M['z2_lab_blue']
    r_trim = M['z2_coping'] if roof_tone == 'white' else M['z2_lab_blue_trim']
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    ym = (y0 + y1) / 2
    for i in range(4):
        P, L = line(poly[i], poly[(i + 1) % 4])
        ops = []
        if i in (0, 2):
            # High clerestory ribbon windows along long north/south walls
            n_cl = max(2, int((L - 4.0) / 4.8))
            step = (L - 4.0) / n_cl
            for k in range(n_cl):
                tc = 2.0 + (k + .5) * step
                ops.append(dict(t=tc, z=eave_h - 1.0, w=step - .9, h=.9,
                                glass=M['z2_se_win'], frame=M['z2_dark'], mull=(3, 1), deep=.18))
            # Loading bay doors on north face (facing Geology service lane)
            if i == 2:
                door_ts = (9.0, L - 9.0)
                for td in door_ts:
                    ops.append(dict(t=td, z=1.5, w=3.0, h=3.0,
                                    glass=M['z2_lab_door'], frame=M['z2_dark'], mull=(1, 1), deep=.22))
        else:
            # Gable end windows
            ops.append(dict(t=L / 2, z=2.4, w=4.4, h=1.6,
                            glass=M['z2_se_win'], frame=M['z2_dark'], mull=(3, 1), deep=.18))
        facade(m, P, 0, L, 0, eave_h, M['z2_lab_wall'], ops, M['z2_lab_wall'], dirt=E.stM)
        pbox(m, P, 0, L, -.08, .95, 0, .06, M['z2_zy_plinth'], skip='B')
        # Safety yellow bollards flanking loading bay doors on north wall
        if i == 2:
            for td in (9.0, L - 9.0):
                for sgn in (-2.2, 2.2):
                    bx, by, _ = P(td + sgn, 0, .55)
                    m.cyl(bx, by, .09, .09, 0., .92, M['z2_yellow'], 10)
                    m.cyl(bx, by, .092, .092, .62, .74, M['z2_dark'], 10)
                # Small rain canopy over loading door
                pbox(m, P, td - 1.9, td + 1.9, 3.1, 3.3, 0, 1.35, M['z2_lab_blue_trim'])

    # Blue standing-seam gable metal roof with raised ribs & overhanging eaves
    ov = .48
    xa, xb, ya, yb = x0 - ov, x1 + ov, y0 - ov, y1 + ov
    sl_len = math.hypot((yb - ya) / 2, ridge_rise)
    L_x = xb - xa
    m.face([(xa, ya, eave_h), (xb, ya, eave_h), (xb, ym, eave_h + ridge_rise), (xa, ym, eave_h + ridge_rise)],
           r_main, [(0, 0), (L_x, 0), (L_x, sl_len), (0, sl_len)])
    m.face([(xb, yb, eave_h), (xa, yb, eave_h), (xa, ym, eave_h + ridge_rise), (xb, ym, eave_h + ridge_rise)],
           r_main, [(0, 0), (L_x, 0), (L_x, sl_len), (0, sl_len)])
    # Gable triangles
    m.face([(x0, y0, eave_h), (x0, y1, eave_h), (x0, ym, eave_h + ridge_rise)][::-1], M['z2_lab_wall'])
    m.face([(x1, y0, eave_h), (x1, y1, eave_h), (x1, ym, eave_h + ridge_rise)], M['z2_lab_wall'])
    # Fascia trim & gutters
    for yy in (ya, yb):
        m.box(xa, xb, yy - .08, yy + .08, eave_h - .22, eave_h + .05, r_trim, r_trim)
    # Raised standing-seam ribs every 1.4m
    for xr in np.arange(xa + .6, xb - .2, 1.4):
        m.tube((xr, ya, eave_h + .03), (xr, ym, eave_h + ridge_rise + .03), .035, r_trim, 4)
        m.tube((xr, yb, eave_h + .03), (xr, ym, eave_h + ridge_rise + .03), .035, r_trim, 4)
    # Ridge cap
    m.tube((xa, ym, eave_h + ridge_rise + .05), (xb, ym, eave_h + ridge_rise + .05), .12, r_trim, 6)
    # Rooftop exhaust vents
    for xv in np.linspace(x0 + 6.5, x1 - 6.5, 4):
        m.cyl(xv, ym + 2.2, .36, .36, eave_h + 1.4, eave_h + 2.7, M['z2_steel'], 12)
        m.cyl(xv, ym + 2.2, .52, .12, eave_h + 2.7, eave_h + 3.05, M['z2_dark'], 12)
    m.build(coll)


# ---------------------------------------------------------------- 4. Red-roofed Bike Shed (p07_02)
def _red_bike_shed(M, coll):
    """Cantilevered white steel & curved red translucent polycarbonate bike shelter west of the Geology lecture hall."""
    m = MB('Z2_RedBikeShed')
    x0, x1, y0, y1 = -46.6, -43.3, -405.8, -393.8
    # Structural white steel columns along the EAST edge (avoids red notice board & road_south_ns)
    ys_post = np.linspace(y0 + .4, y1 - .4, 5)
    for yp in ys_post:
        m.cyl(x1 - .22, yp, .075, .075, -.02, 2.55, M['z2_gwhite'], 10)
        # Diagonal brace supporting cantilever arm
        m.tube((x1 - .22, yp, 1.80), (x1 - 1.25, yp, 2.66), .045, M['z2_gwhite'], 6)
        # Curved arch rib sweeping from east post over the bikes
        pts = []
        for k in range(9):
            u = k / 8.0
            xx = x1 - (x1 - x0) * u
            zz = 2.48 + .52 * math.sin(u * math.pi) + .12 * u
            pts.append((xx, yp, zz))
        for a, b in zip(pts, pts[1:]):
            m.tube(a, b, .042, M['z2_gwhite'], 6)
    # Longitudinal steel purlins + red front fascia edge
    for k in (0, 2, 4, 6, 8):
        u = k / 8.0
        xx = x1 - (x1 - x0) * u
        zz = 2.48 + .52 * math.sin(u * math.pi) + .12 * u
        m.tube((xx, y0, zz), (xx, y1, zz), .038, M['z2_red'] if k in (0, 8) else M['z2_gwhite'], 6)
    # Curved red translucent polycarbonate canopy panels
    for k in range(8):
        u0, u1 = k / 8.0, (k + 1) / 8.0
        xa, xb = x1 - (x1 - x0) * u0, x1 - (x1 - x0) * u1
        za = 2.52 + .52 * math.sin(u0 * math.pi) + .12 * u0
        zb = 2.52 + .52 * math.sin(u1 * math.pi) + .12 * u1
        m.face([(xa, y0, za), (xa, y1, za), (xb, y1, zb), (xb, y0, zb)], M['z2_red_poly'])
    # Distinctive red vertical accent side panels along east back spine (seen in p07_02!)
    for a_y, b_y in zip(ys_post, ys_post[1:]):
        m.box(x1 - .25, x1 - .19, a_y + .18, b_y - .18, .25, 1.92, M['z2_red'], M['z2_red'])
    # Low ground wheel-rack rail
    m.tube((x1 - .55, y0 + .5, .14), (x1 - .55, y1 - .5, .14), .028, M['z2_steel'], 6)
    m.build(coll)


# ---------------------------------------------------------------- 5. Upgraded SE1-SE6 Blocks
def _se_block(name, poly, H, tone, floors, M, E, coll):
    m = MB('Z2_' + name)
    wall_mat = M['z2_se_pink'] if tone == 'pink' else M['z2_se_cream']
    fl_h = (H - 1.1) / floors
    for i in range(4):
        P, L = line(poly[i], poly[(i + 1) % 4])
        pitch = 3.6 if L > 22 else 3.4
        cnt = max(2, int((L - 3.6) / pitch) + 1)
        off = (L - (cnt - 1) * pitch) / 2
        ops = []
        # Identify stair core bay on long facades
        stair_idx = cnt // 2 if L > 34 else -1
        for k in range(floors):
            zk = .85 + k * fl_h + fl_h * .50
            for j in range(cnt):
                tb = off + j * pitch
                if j == stair_idx:
                    ops.append(dict(t=tb, z=zk + .55, w=2.2, h=fl_h * .72,
                                    glass=M['z2_se_balc'], frame=M['z2_se_band'], mull=(2, 2),
                                    zs=[0, .65, 1], deep=.20, sill=M['z2_se_band']))
                else:
                    ops.append(dict(t=tb, z=zk, w=1.95, h=1.65,
                                    glass=M['z2_se_win'], frame=M['z2_se_band'], mull=(2, 2),
                                    zs=[0, .70, 1], deep=.20, sill=M['z2_se_band']))
                    # Deterministic AC units on south/east sides using isolated RZ2
                    if i in (0, 1) and k >= 1 and RZ2.random() < .32:
                        _ac_unit(m, M, P, tb + .95, zk - .82)
        facade(m, P, 0, L, 0, H, wall_mat, ops, wall_mat, dirt=None)
        # Plinth, crisp white horizontal belt courses & terracotta cornice cap
        pbox(m, P, 0, L, -.10, .65, 0, .06, M['z2_zy_plinth'], skip='B')
        pbox(m, P, -.08, L + .08, .85 + fl_h - .16, .85 + fl_h + .14, 0, .18, M['z2_se_band'])
        pbox(m, P, -.08, L + .08, .85 + 3 * fl_h - .12, .85 + 3 * fl_h + .12, 0, .14, M['z2_se_band'])
        pbox(m, P, -.28, L + .28, H - .88, H + .02, 0, .42, M['z2_se_terra'])
        # Projecting white balcony stacks on long south facades (edge 0)
        if i == 0 and L > 28:
            balc_js = [j for j in range(1, cnt - 1, 3) if j != stair_idx]
            for bj in balc_js:
                tb = off + bj * pitch
                for k in range(1, floors):
                    zf = .85 + k * fl_h
                    pbox(m, P, tb - 1.35, tb + 1.35, zf - .10, zf + .10, 0, 1.05, M['z2_se_band'])
                    pbox(m, P, tb - 1.32, tb + 1.32, zf + .10, zf + 1.02, .96, 1.04, M['z2_se_band'])
                    pbox(m, P, tb - 1.35, tb + 1.35, zf + .10, zf + 1.02, 0, .96, M['z2_se_balc'], skip='TB')
        # Glazed vertical stair core projection
        if stair_idx >= 0:
            ts = off + stair_idx * pitch
            pbox(m, P, ts - 1.55, ts + 1.55, 0, H + 1.9, 0, .65, M['z2_se_band'])
            pbox(m, P, ts - 1.68, ts + 1.68, H + 1.9, H + 2.22, -.1, .78, M['z2_se_terra'])

    zr = _flat_roof(m, poly, H, .95, wall_mat, M['z2_se_terra'], M['z2_roof_g'])
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    # Rooftop stair penthouse + solar collector arrays
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    m.box(cx - 3.6, cx + 3.6, cy - 2.6, cy + 2.6, zr, H + 2.4, wall_mat, M['z2_se_terra'])
    if (x1 - x0) > 36.:
        _solar_bank(m, M, x0 + 4.5, cx - 5.5, y0 + 2.6, y1 - 2.6, zr, rows=2)
        _solar_bank(m, M, cx + 5.5, x1 - 4.5, y0 + 2.6, y1 - 2.6, zr, rows=2)
    else:
        _solar_bank(m, M, x0 + 2.4, x1 - 2.4, y0 + 3.5, cy - 4.0, zr, rows=2)
    m.build(coll)


# ---------------------------------------------------------------- 6. Perimeter Fence
def _perimeter_fence(M, coll):
    m = MB('Z2_PerimeterFence')
    # South side of 中石路 (leaving clear openings for Zhongyou driveway, T3 road_entry, North Gate & Garage Ramp)
    for a, b in ((-244.0, -205.5), (-188.5, -64.4), (-53.6, -8.1), (10.6, 64.2), (74.8, 230.0)):
        _fence_seg(m, M, (a, WS(a)), (b, WS(b)), z=0.)
    # East side of 燕平路
    _fence_seg(m, M, (-244.0, WS(-244)), (-244.0, -474.0), z=0.)
    # West side of 亢山路 (follows road curve with clean setback)
    for a, b in (((230.0, WS(230)), (226.0, -370.0)),
                 ((226.0, -370.0), (223.0, -430.0)),
                 ((223.0, -430.0), (221.0, -474.0))):
        _fence_seg(m, M, a, b, z=0.)
    m.build(coll)


# ---------------------------------------------------------------- public: buildings(c, E)
def buildings(c, E):
    """Build all Zone 2 structures while preserving shared campus_b.RB / kit2.RG RNG states."""
    import campus_b, kit2
    rb_state = campus_b.RB.bit_generator.state
    rg_state = kit2.RG.bit_generator.state
    try:
        M, coll = mats(c), c.coll
        _south_north_gate(c, E, M, coll)
        _underground_garage_ramp(c, E, M, coll)
        before = set(bpy.data.objects)       # first version: built only to keep the shared stain stream in step, then dropped
        _zhongyou_tower(c, 'Z2_ZhongyouA', ZY_A, ZY_H, ZY_PODIUM_H, ZY_FL_H, M, E, coll, has_north_lobby=True)
        _zhongyou_tower(c, 'Z2_ZhongyouB', ZY_B, ZY_B_H, 8.0, ZY_B_FL_H, M, E, coll, has_east_entry=True)
        for o in set(bpy.data.objects) - before: bpy.data.objects.remove(o)
        st = kit2.RG.bit_generator.state, campus_b.RB.bit_generator.state
        campus_zy.buildings(c, E)
        kit2.RG.bit_generator.state, campus_b.RB.bit_generator.state = st
        _blue_lab_shed('Z2_LabNano', LAB_NANO, 4.6, 1.5, M, E, coll)
        _blue_lab_shed('Z2_LabAcoustic', LAB_ACOUSTIC, 4.6, 1.5, M, E, coll)
        import kit2; [kit2.RG.random() for _ in range(20)]      # the shorter sheds have 10 openings fewer; keep the shared stain stream in step
        _red_bike_shed(M, coll)
        for nm, poly, h, tone, fl in SE_BLOCKS:
            _se_block(nm, poly, h, tone, fl, M, E, coll)
        _perimeter_fence(M, coll)
        for f in FOOT_V1:
            c.foot.append(f)
    finally:
        campus_b.RB.bit_generator.state = rb_state
        kit2.RG.bit_generator.state = rg_state


# ---------------------------------------------------------------- local recycling bin fallback
def _make_bin_mesh(M, coll):
    if 'Bin' in bpy.data.meshes:
        return bpy.data.meshes['Bin']
    m = MB('Z2_DualBin')
    m.box(-.42, .42, -.20, .20, 0., .86, M['z2_bin_body'], M['z2_dark'])
    m.box(-.40, -.02, -.21, .21, .10, .80, M['z2_bin_blue'], M['z2_bin_blue'])
    m.box(.02, .40, -.21, .21, .10, .80, M['z2_bin_grey'], M['z2_bin_grey'])
    # Hood caps
    m.box(-.41, -.01, -.22, .22, .86, .98, M['z2_bin_blue'], M['z2_bin_blue'])
    m.box(.01, .41, -.22, .22, .86, .98, M['z2_bin_grey'], M['z2_bin_grey'])
    ob = m.build(coll)
    me = ob.data
    bpy.data.objects.remove(ob)
    return me


# ---------------------------------------------------------------- public: site(E, camp, cS, cV, protos, cars)
def site(E, camp, cS, cV, protos, cars):
    M = mats(camp)
    asp = E.asphalt
    pw = bpy.data.materials['PavingPale']
    grassg = bpy.data.materials['CampusGrassGround']
    m = MB('Z2_GroundAndLots')

    ccw = lambda P: P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1]

    def flat(P, z, mat):
        P = ccw([tuple(map(float, p)) for p in P])
        m.face([(*p, z) for p in P], mat, P)

    def stall_row(x0, y0, count, pitch, depth, facing='N'):
        """White stall striping + concrete wheel stops."""
        sgn = 1.0 if facing == 'N' else -1.0
        for i in range(count + 1):
            xx = x0 + i * pitch
            m.face([(xx - .06, y0, -.012), (xx + .06, y0, -.012),
                    (xx + .06, y0 + sgn * depth, -.012), (xx - .06, y0 + sgn * depth, -.012)], M['z2_white_line'])
        for i in range(count):
            xc = x0 + (i + .5) * pitch
            # Wheel stop at the closed/inner end of each stall (opposite the drive aisle)
            wy = y0 + sgn * .85
            m.box(xc - .78, xc + .78, wy - .08, wy + .08, -.03, .08, M['z2_pier_cap'])

    def stall_col(x0, y0, count, pitch, depth, facing='E'):
        sgn = 1.0 if facing == 'E' else -1.0
        for i in range(count + 1):
            yy = y0 + i * pitch
            m.face([(x0, yy - .06, -.012), (x0 + sgn * depth, yy - .06, -.012),
                    (x0 + sgn * depth, yy + .06, -.012), (x0, yy + .06, -.012)], M['z2_white_line'])
        for i in range(count):
            yc = y0 + (i + .5) * pitch
            # Wheel stop at the closed/inner end of each stall (opposite the drive aisle)
            wx = x0 + sgn * .85
            m.box(wx - .08, wx + .08, yc - .78, yc + .78, -.03, .08, M['z2_pier_cap'])

    def arrow(cx, cy, heading='E'):
        """Simple crisp white directional arrow painted on asphalt."""
        if heading in ('E', 'W'):
            s = 1.0 if heading == 'E' else -1.0
            m.face([(cx - s * 1.1, cy - .14, -.011), (cx + s * .4, cy - .14, -.011),
                    (cx + s * .4, cy + .14, -.011), (cx - s * 1.1, cy + .14, -.011)], M['z2_white_line'])
            m.face([(cx + s * .4, cy - .42, -.011), (cx + s * 1.25, cy, -.011),
                    (cx + s * .4, cy + .42, -.011)], M['z2_white_line'])
        else:
            s = 1.0 if heading == 'N' else -1.0
            m.face([(cx - .14, cy - s * 1.1, -.011), (cx + .14, cy - s * 1.1, -.011),
                    (cx + .14, cy + s * .4, -.011), (cx - .14, cy + s * .4, -.011)], M['z2_white_line'])
            m.face([(cx - .42, cy + s * .4, -.011), (cx, cy + s * 1.25, -.011),
                    (cx + .42, cy + s * .4, -.011)], M['z2_white_line'])

    # Clean grass backdrop for outer west & far-south Zone 2 areas (below Teaching3Ground at -0.062)
    flat(rc(-246., -164., -476., -296.5), -.064, grassg)
    flat(rc(134., 232., -476., -296.5), -.064, grassg)
    flat(rc(-166., 136., -476., -464.5), -.064, grassg)

    # Gate & garage paved aprons + Zhongyou plaza walkways (pedestrian-only gate, no asphalt driveway)
    flat(GATE_APRON, -.028, pw); flat(RAMP_DRIVE, -.032, asp)
    flat(rc(-240., -164., -424., -310.), -.036, pw)         # Zhongyou perimeter paved plaza

    # Paved asphalt surface parking lots
    for lot in (LOT_ZY_NW, LOT_ZY_NE, LOT_ZY_N_DRIVE, LOT_ZY_N_ENTRY, LOT_ZY_W, LOT_NE, LAB_APRON):
        flat(lot, -.034, asp)

    # White stall striping & arrows
    stall_row(-236.5, -315.8, 10, 2.9, 5.2, facing='N')
    stall_row(-186.5, -315.8, 6, 2.9, 5.2, facing='N')
    arrow(-216.0, -308.2, 'E')
    arrow(-178.0, -308.2, 'W')

    stall_col(-223.9, -376., 7, 3.0, 5.2, facing='W')

    stall_col(65.6, -370.8, 12, 3.0, 5.2, facing='E')
    arrow(73.2, -353.0, 'N')

    # White steel pedestrian guardrails with orange-banded reflective tops along Zhongyou & T3 driveways
    _guardrail(m, M, (-240.0, WS(-240) - .8), (-206.5, WS(-206.5) - .8), z=0.)
    _guardrail(m, M, (-187.5, WS(-187.5) - .8), (-158.0, WS(-158) - .8), z=0.)
    _guardrail(m, M, (-148.0, WS(-148) - 1.1), (-66.5, WS(-66.5) - 1.1), z=0.)

    m.build(cS)

    # ---- Clear conflicting general-pass instances inside FOOT (+margin) or on new paved lots ----
    paved_zones = [LOT_ZY_NW, LOT_ZY_NE, LOT_ZY_N_DRIVE, LOT_ZY_N_ENTRY, LOT_ZY_W, LOT_NE, LAB_APRON,
                   GATE_APRON, RAMP_DRIVE, GARAGE_RAMP, BIKE_SHED]
    near_tree = [inset(f, -3.8) for f in FOOT]
    tight_b = [inset(f, -.6) for f in FOOT]
    n_rem = 0
    for o in list(cV.objects) + list(cS.objects):
        if o.type != 'MESH' or o.data.users < 2:
            continue
        x, y = o.location[:2]
        if not (-246. < x < 232. and -476. < y < -296.8):
            continue
        is_tree = o.data.name[0] == 'C' and o.data.name[1:2].isupper()
        if (any(inside((x, y), q) for q in paved_zones)
                or any(inside((x, y), f) for f in (near_tree if is_tree else tight_b))):
            bpy.data.objects.remove(o)
            n_rem += 1
    print('zone2: %d general instances replaced' % n_rem)

    # ---- Parked Auto* instances (strictly on asphalt, >= 2.8m spacing) ----
    if cars:
        def park_car(x, y, rz, dry=False):
            if RZ2.random() < .18:
                return
            ck = int(RZ2.integers(len(cars)))
            if dry: return
            inst(cars[ck], cS, x, y, -.032, 1, rz=rz, sc=(1, 1, 1))

        # Zhongyou North West & East lots
        for i in range(10):
            park_car(-236.5 + (i + .5) * 2.9, -313.1, math.pi / 2)
        for i in range(6):
            park_car(-186.5 + (i + .5) * 2.9, -313.1, math.pi / 2)
        for i in range(34): park_car(0, 0, 0, dry=True)      # the old south lot stood where the south slab is; draws kept for the cars and trees after it
        for i, k in enumerate((3, 0, 5, 1, 4, 2)): inst(cars[k % len(cars)], cS, -226.6, -376. + (i + .5) * 3., -.032, 1, rz=0., sc=(1, 1, 1))
        # NE Teaching 4 / SE2 parking bay
        for i in range(12):
            park_car(68.2, -370.8 + (i + .5) * 3.0, 0.)

    # ---- Dual-compartment recycling bins neatly tucked along walkways ----
    bin_me = _make_bin_mesh(M, cS)
    for bx, by, brz in (
        (-11.2, -303.8, 0.), (12.2, -303.8, 0.),
        (-183.0, -317.2, 0.), (-210.5, -317.2, 0.),
        (-165.2, -374.5, math.pi / 2),
        (75.6, -314.0, math.pi / 2), (90.0, -360.0, math.pi / 2),
        (28.8, -432.5, 0.),
    ):
        inst(bin_me, cS, bx, by, -.026, 1, rz=brz, sc=(1, 1, 1))

    # ---- Selective perimeter & lawn trees (well clear of walls, roads & parking lots) ----
    GK, BR, PL = protos['GK'], protos['BR'], protos['PL']
    z2_trees = [
        (-236.5, -326., GK, .86), (-236.5, -342., BR, .88), (-236.5, -362., GK, .84), (-236.5, -378., PL, .86),
        (-159.0, -322., GK, .84),
        (96.0, -460.0, PL, .86),
        (134.0, -422.0, GK, .86), (154.0, -422.0, BR, .88), (176.0, -402.0, GK, .88),
        (196.0, -384.0, PL, .90), (206.0, -412.0, BR, .88),
    ]
    for tx, ty, grp, sc in z2_trees:
        if (not any(inside((tx, ty), f) for f in near_tree)
                and not any(inside((tx, ty), q) for q in paved_zones)):
            inst(grp[int(RZ2.integers(len(grp)))], cV, tx, ty, -.055, 1,
                 rz=float(RZ2.uniform(0, 6.28)), sc=(sc, sc, sc * float(RZ2.uniform(.95, 1.06))))


# ---------------------------------------------------------------- public: cameras(E)
def cameras(E):
    look = E.look
    C = bpy.data.objects
    look('Campus_SouthNorthGate', (0.5, -298.5, 1.95), (0.0, -314.5, 1.95), 24, (1500, 1000))
    look('Campus_Zhongyou', (-134.0, -284.0, 18.0), (-198.0, -338.0, 20.0), 26, (1500, 1000))
    campus_zy.cameras(E)
    look('Campus_BlueLabs', (93.0, -462.0, 17.0), (22.0, -430.0, 6.0), 26, (1500, 1000))
    look('Campus_SouthZoneSE', (215.0, -475.0, 88.0), (105.0, -365.0, 8.0), 26, (1600, 1000))
    for k, v in (('Campus_SouthNorthGate', .25), ('Campus_Zhongyou', .25),
                 ('Campus_BlueLabs', .30), ('Campus_SouthZoneSE', .15)):
        C[k]['ev'] = v
