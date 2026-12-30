# Build the CUP (Beijing) sample: library campus + Teaching Building No.5 precinct.
# Sections 01-05 are written in the units of the first two stages, which turned out 18 % too large (image scale misread);
# they are scaled by SF = 1/1.1826 at the end. campus_b.py / campus_s.py are written directly in true metres.
# Frames: L = library (origin: centre of W-E corner line), M = main building (origin: centre of south facade)
import bpy, sys, os, math, random, json, time
import numpy as np
from types import SimpleNamespace
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from kit2 import *
import monument, campus_b, campus_s, campus_n
SF = 1 / 1.1826
T0 = time.time(); random.seed(5); RNG = np.random.default_rng(5)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.unit_settings.system = 'METRIC'
D = json.load(open(os.path.join(ROOT, 'assets', 'dims.json'))); G = D['lib']['dims']; H = D['main']['dims']
MO = json.load(open(os.path.join(ROOT, 'assets', 'layout.json')))['main_minus_lib']; MG = 2.55; TH = .0268   # campus axis vs. image north (rad)
MO = [MO[0] + TH * MO[1], MO[1] - TH * MO[0]]   # main building floor above ground
def C(n, parent=None): c = bpy.data.collections.new(n); (parent or S.collection).children.link(c); return c
cLib, cMain, cSite, cBg, cVeg = C('01_Library'), C('02_MainBuilding'), C('03_Site'), C('04_Context'), C('05_Vegetation')

# ---------------------------------------------------------------- materials
libw = mat_tile('LibTile', (.362, .352, .322), (.335, .326, .298), (.095, .088, .074), .9356, .707, .0105, .38, streak=.09, u0=13.4 - .4678, v0=-.018)   # wings: 0.94 x 0.71 m stones
liba = mat_tile('LibCurved', (.362, .352, .322), (.335, .326, .298), (.105, .098, .082), 30.2 * math.radians(3.2) / 2, 1., .0085, .40, streak=.10, u0=30.2 * math.radians(10.6) - 30.2 * math.radians(3.2) / 4)
roof = mat_plain('RoofGrey', (.20, .20, .19), .9, var=.35, scale=.25, bump=.3)
brown = mat_glass('BrownGlass', (.012, .007, .005), (.052, .031, .015), .26, .03, .05)
bronze = mat_plain('Bronze', (.105, .078, .046), .45, .5); cwf = mat_plain('FrameCurtainWall', (.150, .100, .058), .42, .35, var=.12)
blue = mat_glass('BlueGlass', (.006, .018, .045), (.018, .045, .085), .10, .02, .10)
wing_g = mat_glass('WindowGlass', (.018, .026, .032), (.30, .29, .26), .22, .03)
wing_t = mat_glass('WindowTeal', (.020, .045, .050), (.24, .30, .29), .25, .03)
alu = mat_plain('AluWhite', (.60, .60, .58), .35, .1, var=.05); alug = mat_plain('AluDark', (.10, .11, .12), .4, .4)
steel = mat_plain('SphereSteel', (.74, .76, .76), .35, .35, var=.06); silver = mat_plain('Silver', (.55, .56, .56), .28, .8, var=.05)
red = mat_plain('SignRed', (.40, .003, .003), .55, var=.05); white = mat_plain('WhitePaint', (.440, .431, .410), .5, var=.09)
panel = mat_tile('MainWhite', (.365, .357, .340), (.345, .337, .322), (.34, .33, .32), 3.87, 1.07, .006, .5, streak=.07, v0=8.61 + 2.14 - 1.05)
gpan = mat_tile('MainGreyPanel', (.33, .335, .335), (.31, .315, .315), (.15, .15, .15), 3.6, 4.27, .025, .5, streak=.07)
pil = mat_plain('MainPilaster', (.235, .23, .225), .6, var=.08); dark = mat_tile('MainDark', (.105, .108, .108), (.095, .098, .098), (.04, .04, .04), 1.8, 2.13, .02, .45, streak=.06)
base = mat_tile('MainBase', (.155, .155, .15), (.135, .135, .13), (.06, .06, .06), 1.2, .6, .012, .4, streak=.06)
canop = mat_plain('Canopy', (.43, .355, .26), .5, var=.08); granite = mat_tile('GraniteLight', (.275, .262, .24), (.245, .234, .215), (.13, .12, .11), .9, .45, .005, .6, .5, streak=0, blotch=.26, speck=.12)
asphalt = mat_asphalt('Asphalt')
pave = mat_tile('PavingWarm', (.335, .298, .252), (.29, .262, .225), (.17, .15, .13), .6, .6, .006, .72, 0, streak=0, blotch=.22, speck=.08)
paveg = mat_tile('PavingGrey', (.262, .254, .24), (.225, .22, .208), (.13, .125, .12), .6, .6, .006, .8, .5, streak=0, blotch=.22, speck=.08)
poolf = mat_pool('PoolFloor', (.36, .39, .43), (.42, .44, .46), (.50, .40, .29))
mosaic = mat_pool('PoolMosaic', (.15, .25, .36), (.22, .33, .44), (.46, .40, .30), rowh=50.)
soil = mat_plain('Soil', (.15, .115, .08), .95, var=.4, scale=1.2, bump=.6); lawn = mat_plain('LawnBase', (.060, .082, .022), .95, var=.45, scale=.5, bump=.6, bscale=20)
litter = mat_ground('GrassSoil', (.050, .068, .020), (.125, .096, .050))
conc = mat_plain('Concrete', (.27, .245, .21), .85, var=.25, scale=1.2, bump=.5, bscale=30); rock = mat_rock('Rock')
blackst = mat_tile('GateBlack', (.006, .007, .017), (.010, .012, .026), (.003, .003, .006), .62, .21, .012, .45, .37, streak=.03, bump=1.); setp(next(n for n in blackst.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), spec=.25)
gold = mat_plain('Gold', (.80, .52, .16), .28, .9, var=.05)
sfr = mat_plain('SashGrey', (.13, .15, .155), .4, .3); netm = mat_plain('DustNet', (.13, .24, .21), .95, var=.3, scale=.15, bump=.4, bscale=2); carg = mat_plain('CarGlass', (.012, .014, .016), .05, var=.02, coat=.6)
pink = mat_tile('PinkWall', (.40, .245, .215), (.37, .225, .195), (.33, .16, .13), 3.3, 3.3, .02, .7); brickr = mat_plain('RedWall', (.36, .085, .05), .75, var=.15)
beige = mat_tile('Beige', (.42, .365, .285), (.39, .34, .27), (.30, .27, .23), 3.6, 4.2, .02, .6); lgrey = mat_tile('PaleGrey', (.44, .43, .41), (.40, .39, .375), (.25, .25, .24), 1.8, 1.2, .015, .6)
gymw = mat_plain('GymRoofWhite', (.62, .64, .65), .4, .3, var=.08); gymb = mat_plain('GymRoofBlue', (.05, .27, .42), .35, .3, var=.1); wood = mat_plain('BenchRed', (.42, .09, .05), .55, var=.15); track = mat_plain('Track', (.38, .13, .085), .9, var=.12)
turf = mat_plain('Turf', (.05, .16, .035), .9, var=.12); paint = mat_plain('RoadPaint', (.7, .7, .66), .7, var=.15)
Lg = mat_leaf('LeafGinkgo', (.52, .30, .006), (.88, .63, .025)); Lgn = mat_leaf('LeafGinkgoGreen', (.11, .15, .012), (.46, .43, .028)); Lb = mat_leaf('LeafBroad', (.04, .08, .013), (.19, .205, .028)); Lr = mat_leaf('LeafRust', (.17, .065, .014), (.42, .20, .030))
Lc = mat_leaf('LeafConifer', (.010, .030, .012), (.035, .070, .025), .12); Lbx = mat_leaf('LeafBox', (.035, .070, .010), (.15, .19, .03), .2); Lfl = mat_leaf('LeafRed', (.13, .012, .012), (.34, .055, .035), .2); gr = mat_leaf('Grass', (.07, .11, .02), (.30, .29, .07), .3)
bark = mat_plain('Bark', (.13, .10, .075), .95, var=.4, scale=6, bump=.8, bscale=20)

# ---- close-up materials: glazing, interiors, weathering
CLEAR = {'WindowGlass': mat_pane('PaneClear', (.80, .86, .86), .055, 1.7, (.95, 1., 1.)), 'WindowTeal': mat_pane('PaneTeal', (.50, .68, .66), .085, 1.7, (.86, 1., .98)), 'BlueGlass': mat_pane('PaneBlue', (.13, .20, .31), .15, 1.4, (.56, .70, .86), wob=.004), 'BrownGlass': mat_pane('PaneBrown', (.40, .325, .215), .05, 1.25, (.95, .92, .86), wob=.004, dust=.02)}
IM = dict(on=mat_emit('LampOn', (1., .97, .90), 3.4), off=mat_plain('LampOff', (.75, .75, .73), .4), wall=[mat_plain('RoomWall%d' % i, c, .85, var=.05) for i, c in enumerate(((.66, .64, .59), (.60, .61, .60), (.64, .58, .48)))], ceil=mat_tile('RoomCeil', (.72, .72, .70), (.68, .68, .66), (.42, .42, .41), .6, .6, .010, .9, streak=0, bump=.1), floor=mat_tile('RoomFloor', (.36, .34, .31), (.32, .305, .28), (.18, .17, .16), .8, .8, .004, .25, streak=0, bump=.05),
          door=mat_plain('RoomDoor', (.20, .10, .05), .45), cab=mat_plain('RoomCabinet', (.44, .45, .44), .5), desk=mat_plain('RoomDesk', (.42, .29, .17), .5), books=mat_books('RoomBooks'), cream=mat_plain('RoomCream', (.68, .56, .36), .75, var=.05), slab=mat_plain('RoomSlab', (.44, .40, .34), .8), rail=mat_plain('RoomRail', (.07, .045, .03), .4, .5), beam=mat_plain('RoomBeam', (.09, .10, .12), .8), blue=mat_plain('RoomPanel', (.10, .16, .28), .6), plant=mat_leaf('RoomPlant', (.02, .06, .015), (.06, .13, .03)),
          cur=[mat_cloth('CurtainWhite', (.78, .77, .73)), mat_cloth('CurtainCream', (.70, .65, .54)), mat_cloth('CurtainGrey', (.36, .41, .47), .3)], blind=mat_cloth('Blind', (.62, .60, .54), .35), stuff=[mat_plain('Stuff%d' % i, c, .6) for i, c in enumerate(((.55, .10, .06), (.10, .20, .40), (.62, .58, .48), (.08, .20, .06), (.08, .08, .09)))])
stL = mat_stain('StainLib', (.070, .058, .042), .42); stM = mat_stain('StainMain', (.060, .056, .050), .40); spl = mat_stain('StainSplash', (.085, .072, .055), .55, True); stC = mat_stain('StainConcrete', (.035, .030, .024), .85)
brf = mat_plain('FrameBrown', (.060, .030, .022), .38, .25, var=.15); seal = mat_plain('Sealant', (.17, .105, .06), .8, var=.3); railr = mat_plain('RailRust', (.20, .070, .048), .6, var=.3, scale=3); soff = mat_tile('SoffitStone', (.36, .355, .335), (.33, .325, .305), (.12, .11, .10), .94, .94, .008, .5, streak=0); gdark = mat_plain('EntranceDark', (.10, .10, .10), .4)
mat_red = mat_plain('DoorMat', (.20, .022, .018), .98, var=.25, scale=4, bump=.8, bscale=140); colw = mat_plain('ColumnPaint', (.56, .55, .52), .6, var=.10, scale=1.4); grille = mat_plain('GrilleGold', (.48, .33, .10), .42, .45); grate = mat_tile('Grate', (.10, .10, .10), (.12, .12, .115), (.008, .008, .008), .03, .30, .008, .5, streak=0, speck=0, bump=1.); riserm = mat_tile('RiserStone', (.215, .204, .187), (.19, .18, .166), (.12, .11, .10), .9, 5., .004, .65, streak=.1)
terr = mat_tile('TerraceStone', (.275, .258, .230), (.235, .222, .20), (.11, .10, .088), .6, .6, .004, .55, .0, streak=0, blotch=.34, speck=.12); gstone = mat_tile('CanopyStone', (.235, .23, .215), (.205, .20, .19), (.09, .09, .085), .9, .62, .007, .42, streak=.08); colst = mat_tile('ColumnStone', (.41, .397, .365), (.385, .37, .34), (.20, .19, .175), .65, .93, .006, .42, streak=.05); soffm = mat_tile('SoffitMetal', (.66, .65, .62), (.64, .63, .60), (.20, .20, .19), 1.2, .6, .006, .35, 0, streak=0, speck=0)
blockd = mat_tile('BlockDark', (.092, .100, .105), (.062, .070, .076), (.030, .030, .030), .60, .29, .010, .75, .5, streak=.05, bump=1., relief=1.6, blotch=.15, grime=.3); plazac = mat_tile('PlazaConcrete', (.265, .254, .232), (.24, .23, .212), (.10, .095, .085), 5., 5., .009, .82, streak=0, blotch=.30, speck=.10, relief=.25)

# ---------------------------------------------------------------- 01 library
yc, yk, R = G['yc'], G['yk'], 30.2; cy = yc - 9.2 + R; Ha, Hc, Hk = G['Ha'], G['Hc'], G['Hk']; zP, zG_, DZ = .3, -1.1, 1.1      # terrace / lawn level relative to the window sills (p08_02, p09_02); the library is lifted by DZ at the end
WD = 9.93      # depth of the four wings: 8.4 m true, parapet lines of the straight-down drone frame (BV16G4y1Z7oD, 190 s)
roofL = mat_tile('LibRoofBoard', (.074, .078, .083), (.055, .059, .064), (.27, .27, .265), 2.4, .62, .016, .82, .37, streak=0, blotch=.30, speck=.10)
L = MB('Library'); A = arc(0, cy, R); lim = R * math.asin(18.6 / R); RL = Rooms('LibraryInterior', IM, CLEAR, cur=.72, lit=.22, kind='lib', tied=.45, open_=.05)
# joints of the curved wall: one stone per half window pitch, rows at sill / lintel / mid-spandrel (read from photo p06_01)
PW = R * math.radians(3.2) / 2; ZL = [-1.95, 3.05, 8.0, 12.85, 17.8, 22.75, 27.7]; CUT = [z + q for z, z2_ in zip(ZL, ZL[1:]) for q in (0, 2.15, 2.15 + (z2_ - z - 2.15) / 2)]
def uva(t, z): k = int(np.searchsorted(CUT, z + 1e-6) - 1); k = min(max(k, 0), len(CUT) - 2); return abs(t), k + (z - CUT[k]) / (CUT[k + 1] - CUT[k])
ops = []; PN = .955
tiers = [(Ha - .05, 17.8, 5, 2.2), (17.8, 12.85, 9, 2.2), (12.85, 8.0, 13, 2.15), (8.0, 4.0, 17, 1.72)]
for zt, zb, n, lo in tiers: ops.append(dict(t=0, z=(zt + zb) / 2, w=n * PN, h=zt - zb, glass=blue, mull=(n, 2), zs=[0, lo / (zt - zb), 1], deep=.12, fw=.065, fd=.07, room='none', stain=False, frame=cwf, **(dict(alt=lambda p, r: CLEAR['BrownGlass'] if p > 4.4 * PN else None) if n == 13 else {})))
for z, i0 in ((18.875, 0), (13.925, 1), (9.075, 2)):
    for i in range(i0, 7):
        for sg in (-1, 1): ops.append(dict(t=sg * R * math.radians(10.6 + 3.2 * i), z=z, w=PW - .03, h=2.12, glass=wing_g, style='N2', deep=.34, reveal=liba, room=dict(rw=1.62, depth=6.)))
for t in (-13.2, -10.6, 10.6, 13.2): ops.append(dict(t=t, z=2.75, w=2.0, h=2.0, glass=wing_g, style='T3', deep=.34, reveal=liba, room=dict(depth=5., sill=.35)))
ops.append(dict(t=0, z=(zP + 4.0) / 2, w=16.24, h=4.0 - zP, hole=True, deep=1.7, reveal=soff, glass=blue))
facade(L, A, -lim, lim, zP, Ha, liba, ops, brf, seg=.8, uvf=uva, cuts=CUT, rooms=RL, dirt=stL)
for zt, zb, n, lo in tiers:      # storeys behind the blue curtain wall: rooms low, back-painted spandrel above
    w = n * PN / 2; zc = zb + lo + .12; RL.hall(A, -w, w, zb - (.55 if zb > 5 else -.02), zc, -.14, 6.5, seg=1.2, lit=zb == 12.85)
    pbox(RL.b, A, -w, w, zc, zt - .02, -.6, -.34, IM['beam'], seg=1.2)
    for i in range(n):
        u = -w + PN * (i + .5)
        if RG.random() < (.75 if zb == 12.85 else .35): curtain(RL.c, A, u - .46, u + .40 * RG.uniform(-.3, 1), zb - (.3 if zb > 5 else -.04), zb + lo + .05, -.36, IM['cur'][int(RG.integers(2))], RG.random() < .3)
band(L, A, -lim, lim, Ha, Ha + .18, -.35, .06, alu, seg=1.2)
for z in ZL[2:5]:      # brown sealant line and rain marks at every sill course
    for sg in (-1, 1): a_, b_ = sorted((sg * (dict(zip(ZL[2:5], (17, 13, 9)))[z] * PN / 2 + .1), sg * lim)); band(L, A, a_, b_, z - .012, z + .012, 0, .006, seal, seg=.8)
stain(L, A, -lim, lim, Ha, 2.6, stL, seg=.8); stain(L, A, -lim, lim, zP + .75, .75, spl, seg=.8); [stain(L, A, *sorted((sg * n * PN / 2, sg * (n * PN / 2 + .5))), zb + .02, 1.5, stL, seg=.5) for zt, zb, n, lo in tiers for sg in (-1, 1)]
# recessed entrance under the curtain wall
Ar = lambda t, z, d: A(t, z, d - 1.7); zE = 3.92
facade(L, Ar, -8.12, 8.12, zP, 4.0, gdark, [dict(t=sg * 5.62, z=(zP + .12 + zE) / 2, w=4.75, h=zE - zP - .12, glass=wing_g, mull=(5, 2), zs=[0, .30, 1], deep=.10, fw=.055, room='none') for sg in (-1, 1)] + [dict(t=0, z=(zP + zE) / 2, w=6.0, h=zE - zP, hole=True, deep=.10, reveal=brf, glass=blue)], brf, seg=.8, rooms=RL)
doors(L, Ar, -3.0, 3.0, zP, zP + 2.55, -.06, 3, brf, CLEAR['WindowGlass'], silver)
for i in range(6): a_ = -3.0 + i; L.face([Ar(a_, zP + 2.62, -.06), Ar(a_ + 1, zP + 2.62, -.06), Ar(a_ + 1, zE, -.06), Ar(a_, zE, -.06)], CLEAR['WindowGlass']); pbox(L, Ar, a_ - .02, a_ + .02, zP + 2.62, zE, -.09, -.02, brf)
RL.hall(Ar, -8.1, 8.1, zP + .005, zE + .06, -.12, 10., wall=IM['wall'][0], lit=True, floor='floor', seg=1.6)
for t in (-5.6, 5.6): x, y, _ = Ar(t, 0, -4.); RL.b.cyl(x, y, .32, .32, zP, zE + .05, IM['wall'][0], 24, cap=False)
for t in np.arange(-2.7, 2.8, .9): pbox(RL.b, Ar, t - .09, t + .09, zP, zP + 1.0, -5.0, -3.7, silver); pbox(RL.b, Ar, t + .1, t + .5, zP + .35, zP + .9, -4.40, -4.36, CLEAR['WindowGlass'])
pbox(RL.b, Ar, -7.4, -4.6, zP, zP + 1.05, -6.6, -5.9, IM['desk']); pbox(RL.b, Ar, 4.4, 7.6, zP + .3, zP + 1.9, -9.9, -9.8, IM['books']); pbox(RL.b, Ar, -3.2, 3.2, zP + .9, zP + 2.1, -9.95, -9.9, IM['blue'])
for t in np.linspace(-7, 7, 8): x, y, z = A(t, 3.985, -.85); L.cyl(x, y, .09, .09, z - .01, z, alu, 16, cap=False); L.face([(x + .08 * math.cos(q), y + .08 * math.sin(q), z - .012) for q in np.linspace(0, -2 * math.pi, 14, endpoint=False)], IM['on'])
for t in (-2.0, 0, 2.0): band(L, Ar, t - .85, t + .85, zP, zP + .016, .15, 1.25, mat_red, seg=.5)
# brown glazed stair towers with the stairs inside
rowz = [Hc - .3, 22.75, 19.95, 17.8, 15.0, 12.85, 10.1, 8.0, 5.2, 3.05, zP]
for sx in (-1, 1):
    cx = sx * 21.7; r = 3.65; n = 22; pt = lambda a, z, q=0.: (cx + (r + q) * math.cos(2 * math.pi * a / n), yc + (r + q) * math.sin(2 * math.pi * a / n), z)
    for a in range(n):
        for u, v in zip(rowz[1:], rowz): L.face([pt(a, u, -.02), pt(a + 1, u, -.02), pt(a + 1, v, -.02), pt(a, v, -.02)], CLEAR['BrownGlass'])
        for z0, z1 in zip(rowz[1:], rowz): L.tube(pt(a, z0), pt(a, z1), .034, bronze, 6); L.tube(pt(a, z1), pt(a + 1, z1), .036, bronze, 6)
        if a % 2 == 0:
            for zv in (20.6, 15.6, 10.7, 5.8):      # small opening lights seen on the photo
                e = lambda s, z, q=.012: tuple(np.array(pt(a, z, q)) * (1 - s) + np.array(pt(a + 1, z, q)) * s)
                for p, q in ((e(.08, zv), e(.92, zv)), (e(.08, zv + .62), e(.92, zv + .62)), (e(.08, zv), e(.08, zv + .62)), (e(.92, zv), e(.92, zv + .62))): L.tube(p, q, .024, bronze, 4)
    L.cyl(cx, yc, r + .05, r + .05, Hc - .32, Hc - .12, bronze, 44); L.cyl(cx, yc, r + .13, r + .13, Hc - .12, Hc + .10, alu, 44, top=roof); L.cyl(cx, yc, r + .05, r + .05, zP - .1, zP + .22, libw, 44)
    stair_tower(RL.b, cx, yc, r, (21.85, 16.9, 11.95, 7.0), IM, 4.95, zP, Hc - .36)
    for q in range(12): a0, a1 = [cx + (r - .15) * math.cos(t) for t in (2 * math.pi * q / 12, 2 * math.pi * (q + 1) / 12)], 0; t0_, t1_ = 2 * math.pi * q / 12, 2 * math.pi * (q + 1) / 12; c0, c1 = [(cx + (r - .1) * math.cos(t), yc + (r - .1) * math.sin(t), Hc + .62) for t in (t0_, t1_)]; L.tube(c0, c1, .018, railr, 5); L.tube(c0, (c0[0], c0[1], Hc), .016, railr, 5)
# four wings (outer walls) – SE measured from photos, others mirrored
WT = list(13.4 + .9356 * np.cumsum([0, 5, 4, 5, 4, 5, 4]))      # windows sit 5 and 4 stones apart in turn
def wing(P0, P1, flip, blockend, name):
    P, Ln = line(P0, P1); o = []; f = (lambda t: Ln - t) if flip else (lambda t: t); ov = 42.7 if blockend else 1e9; uvw = lambda t, z: (f(t), z); rr = RL if blockend else None; dd = stL if blockend else None
    for z in (17.95, 12.95, 8.0):
        for t in WT: o.append(dict(t=f(t), z=z, w=2.80, h=2.0, glass=wing_g, style='T3', deep=.36, reveal=libw))
    zr = 22.6; zS, zN, dW = 3.1, 4.55, 2.3      # soffit, soffit of the raised first bay, depth of the walkway behind the wall line (p09_02)
    lo, hi = sorted((f(3.2), f(min(ov, Ln)))); facade(L, P, lo, hi, zN if blockend else zS, zr if not blockend else 16.6, libw, [q for q in o if not (blockend and q['z'] > 17)], brf, uvf=uvw, rooms=rr, dirt=dd)
    if blockend:
        a, b, c = f(3.2), f(24.1), f(31.2); E = f(Ln)
        top = [q for q in o if q['z'] > 17]; lo2, hi2 = sorted((a, b)); 
        # strip 16.6..top is cut so the rising parapet and the see-through openings can be modelled
        lo3, hi3 = sorted((a, f(ov))); facade(L, P, lo3, hi3, 16.6, 20.9, libw, top, brf, uvf=uvw, rooms=rr, dirt=dd); lo3, hi3 = sorted((f(ov), E)); facade(L, P, lo3, hi3, 18.0, 20.9, libw, [], brf, uvf=uvw)
        holes = [dict(t=f(t), z=22.35, w=1.75, h=1.9, glass=wing_g, hole=True, deep=.45, reveal=libw) for t in (34.5, 38.4, 43.9, 47.6)]
        lo4, hi4 = sorted((c, E)); facade(L, P, lo4, hi4, 20.9, Hk + .62, libw, holes, alu, uvf=uvw)
        q0, q1 = lambda t, z: P(t, z, 0), lambda t, z: P(t, z, -.45)
        s = [(a, 20.9), (b, 20.9), (c, 20.9), (c, Hk + .62), (b, zr), (a, zr)]; s = s if not flip else s[::-1]
        L.face([q0(*k) for k in s], libw, [uvw(*k) for k in s]); L.face([q1(*k) for k in s[::-1]], libw, s[::-1])
        lo5, hi5 = sorted((c, E)); B_, _ = line(P0, P1); inner = lambda t, z, d: P(lo5 + hi5 - t, z, -.45 - d)
        facade(L, inner, lo5, hi5, 20.9, Hk + .62, libw, [dict(h_, t=lo5 + hi5 - h_['t'], deep=.0) for h_ in holes], alu)
        for u, v in (((a, zr), (b, zr)), ((b, zr), (c, Hk + .62)), ((c, Hk + .62), (E, Hk + .62))): L.face([P(*u, .08), P(*v, .08), P(*v, -.5), P(*u, -.5)][:: 1 if not flip else -1], alu)
        pc = P(f(47.0), 0, -1.6); L.cyl(pc[0], pc[1], .55, .55, zP, 18, silver, 96, cap=False)
        e0, e1 = f(ov), f(ov); Q, qn = line(P(f(ov), 0, 0)[:2], P(f(ov), 0, -WD)[:2]) if not flip else line(P(f(ov), 0, -WD)[:2], P(f(ov), 0, 0)[:2]); facade(L, Q, 0, qn, zP, 18, libw, [dict(t=qn / 2, z=z, w=2.4, h=2, glass=wing_g, deep=.25) for z in (15.4, 11, 7)], alu)
        for z in (16.95, 11.95, 7.0): lo7, hi7 = sorted((f(3.4), f(ov))); band(L, P, lo7, hi7, z - .012, z + .012, 0, .006, seal)
        lo7, hi7 = sorted((f(3.4), f(24.1))); stain(L, P, lo7, hi7, zr, 2.4, stL); lo7, hi7 = sorted((f(31.2), E)); stain(L, P, lo7, hi7, Hk + .62, 2.2, stL); lo7, hi7 = sorted((f(3.4), f(ov))); stain(L, P, lo7, hi7, zS + .8, .8, spl)
        for t in (8.2, 13.9, 19.6): x, y, z = P(f(t), zr, -.2); flood(L, x, y, z, math.atan2(P(1, 0, 0)[1] - P(0, 0, 0)[1], P(1, 0, 0)[0] - P(0, 0, 0)[0]), white, alug)
        rl = [P(f(t), zr + .42, -.12) for t in np.linspace(3.4, 24, 12)]; [L.tube(p, q, .018, railr, 5) for p, q in zip(rl, rl[1:])]; [L.tube(p, (p[0], p[1], zr), .016, railr, 5) for p in rl]
        cable(L, P(f(4.0), zr - .1, .03), P(f(8.2), zr + .2, .03), 1.5, alug); cable(L, P(f(19.6), zr + .2, .03), P(f(24.0), zr, .03), .35, alug); camera_dome(L, P, f(41.6), 5.6, white, alug); pbox(L, P, f(40.4) - .45, f(40.4) + .45, 5.1, 5.75, .15, .48, white)
    # covered walkway under the wing: round columns every 8 stones; next to the stair tower a raised entrance bay and an open passage to the court (p09_02)
    end = min(ov, Ln - 1); V = lambda x, y, z: P(f(x), z, y); rec = lambda t, z, d: P(t, z, d - dW); COL = [t for t in 9.6 + 7.485 * np.arange(12) if t < end - 1]; ga = 24.9 if blockend else 3.2
    bays = [(p + q) / 2 for p, q in zip([ga - 1.4 if not blockend else COL[2]] + [c for c in COL if c > ga], [c for c in COL if c > ga] + [end + .5]) if q - p > 4.5]
    a, b = sorted((f(ga), f(end))); facade(L, rec, a, b, zP, zS, base, [dict(t=f(t), z=1.94, w=5.2, h=2.0, glass=wing_g, mull=(4, 2), zs=[0, .72, 1], deep=.15, stain=False, room=dict(sill=.68, rw=6.6, depth=6.)) for t in bays], brf, rooms=rr)
    down = lambda x, y, z: L.face([V(x + .11 * math.cos(q), y + .11 * math.sin(q), z - .012) for q in np.linspace(0, -2 * math.pi, 14, endpoint=False)], IM['on'])
    for t in COL:
        x, y, _ = V(t, -.95, 0); L.cyl(x, y, .56, .56, zP, zN if blockend and t < 15 else zS, colw, 96, cap=False); L.cyl(x, y, .60, .60, zP, zP + .16, base, 36)
        if t + 3.7 < end: down(t + 3.7, -1.2, zS)
    if blockend:
        for t0, t1 in ((3.2, 4.6), (15.4, end)): lo, hi = sorted((f(t0), f(t1))); facade(L, P, lo, hi, zS, zN, libw, [], brf, uvf=uvw)
        for t0, t1, d0, z in ((3.2, 4.6, -dW, zS), (4.6, 15.4, -6, zN), (15.4, 16.95, -6, zS), (16.95, 24.7, .02 - WD, zS), (24.7, end, -dW, zS)): L.box(t0, t1, d0, -.004, z, z + .1, soff, X=V, bottom=True)
        L.box(4.5, 4.6, -6, -.006, zS, zN, libw, X=V); L.box(15.4, 15.5, -6, -.006, zS, zN, libw, X=V); L.box(3.2, 4.5, -dW, -.25, zP, zS, libw, X=V); L.box(3.0, 3.2, -6, -dW, zP, zN, libw, X=V)
        for t in (16.75, 24.7): L.box(t, t + .2, .02 - WD, -dW, zP, zN if t < 20 else zS, libw, X=V)
        lo, hi = sorted((f(3.2), f(16.75))); bk = lambda t, z, d: P(t, z, d - 6); facade(L, bk, lo, hi, zP, zN, base, [dict(t=f(10.), z=(zP + 3.5) / 2 + .01, w=7.6, h=3.5 - zP, glass=wing_g, mull=(6, 2), zs=[0, .74, 1], deep=.15, stain=False, room=dict(depth=3.4, rw=9.))], brf, rooms=rr)
        x, y, _ = V(18.4, -8., 0); L.cyl(x, y, .5, .5, zP, zS, colw, 30, cap=False); [down(20.8, d, zS) for d in (-4.5, -8.)]; [down(t, -3.2, zN) for t in (7.4, 12.6)]
        t = bays[0]      # gilded security bars on the first windows after the passage
        for x in np.linspace(t - 2.7, t + 2.7, 40): L.tube(rec(f(x), .9, .06), rec(f(x), 3.0, .06), .012, grille, 5)
        for z in (.95, 2.0, 2.95): L.tube(rec(f(t - 2.7), z, .06), rec(f(t + 2.7), z, .06), .018, grille, 5)
    else:
        L.box(3.2, end, -dW, -.004, zS, zS + .1, soff, X=V, bottom=True); L.box(1.6, Ln, -dW, 1.6, zG_, zP, granite, terr, X=V)
    a, b = sorted((f(0), Ln if not flip else 0)) if not blockend else sorted((f(3.0), f(Ln)))
    L.face([P(a, 21.6, 0), P(b, 21.6, 0), P(b, 21.6, -WD), P(a, 21.6, -WD)], roofL, [(a, 0), (b, 0), (b, -WD), (a, -WD)])
    inn = lambda t, z, d: P(a + b - t, z, -WD - d); hp = a + b - f(20.8); facade(L, inn, a, b, zG_, 22.2, libw, [dict(t=t, z=z, w=2.35, h=2, glass=wing_g, deep=.2) for z in (17.95, 12.95, 8, 2.2) for t in np.arange(a + 6, b - 5, 4.21) if 8. < f(a + b - t) < 33.5 and not (blockend and z < 3 and abs(t - hp) < 5.6)] + ([dict(t=hp, z=(zP + zS) / 2, w=7.7, h=zS - zP, glass=wing_g, hole=True, deep=.1, reveal=libw)] if blockend else []), alu)
    band(L, P, a, b, 21.6, 22.2, -WD, .3 - WD, libw)
CLp, CRp, Wp, Ep = (-21.7, yc), (21.7, yc), (-58.6, yk), (58.6, yk)
wing(CRp, Ep, False, True, 'SE'); wing(Wp, CLp, True, True, 'SW')
# south fan body, spine, north head
fan = [(R * math.sin(a), cy - R * math.cos(a)) for a in np.linspace(-lim / R, lim / R, 40)]
# court side of the hall: the edges run parallel to the wings, step in to a neck of 10.4 m and out again to two square shoulders under the dome (drone frames 188-192 s, official plan)
ys, rs, zs = G['ys'], G['r'], G['zs']; z2 = 35.4; RD = 11.1; HE_ = [(19.3, -22.85), (6.15, -10.15), (13.0, -4.1), (7.6, 1.35)]
body = fan + [(24.0, -32.1)] + HE_ + [(-x, y) for x, y in HE_[::-1]] + [(-24.0, -32.1)]
L.face([(x, y, Ha - .6) for x, y in body], roofL)
for q in (HE_, [(-x, y) for x, y in HE_[::-1]]):
    for a, b in zip(q, q[1:]): P, n_ = line(a, b); facade(L, P, 0, n_, zG_, Ha, libw, [dict(t=t, z=z, w=2.3, h=2, glass=wing_g, deep=.2) for z in (18, 13, 8, 2.2) for t in np.arange(4, n_ - 3, 4.2)], alu); band(L, P, 0, n_, Ha - .02, Ha + .06, -.45, .05, alu)
# one plain drum under the dome, down to the courts, with a dark window behind the roof sign (front view, BV1Ke4y1s7Bp 5 s)
L.cyl(0, ys, RD, RD, zG_, z2, libw, 72, top=roofL); L.cyl(0, ys, RD + .15, RD + .15, z2 - .2, z2 + .1, alu, 72, top=roofL)
DS = lambda t, z, d: ((RD + d) * math.sin(t / RD), ys - (RD + d) * math.cos(t / RD), z); wd = RD * math.asin(.41); facade(L, lambda t, z, d: DS(t, z, d + .12), -wd, wd, Ha - .6, 29.6, brf, [dict(t=0, z=(Ha + 29.0) / 2, w=2 * wd - .3, h=6.4, glass=wing_g, mull=(8, 3), deep=.08)], brf, seg=.9)
campus_n.library_north(SimpleNamespace(**{k_: v for k_, v in globals().items() if not k_.startswith('__')} | dict(roof=roofL)))
# terrace + steps on the south
ring = lambda r, a: (r * math.sin(a), cy - r * math.cos(a)); am = math.radians(37); aa = np.linspace(-am, am, 48)
for k in range(8):     # steps
    r1, z = 51.5 - k * .38, zG_ + .175 * (k + 1)
    for a, b in zip(aa, aa[1:]):
        r0 = r1 - .38 if k < 7 else R - .6; rn = r1 + .018; L.face([(*ring(r1, a), z - .175), (*ring(r1, b), z - .175), (*ring(r1, b), z - .035), (*ring(r1, a), z - .035)], riserm); L.face([(*ring(rn, a), z - .035), (*ring(rn, b), z - .035), (*ring(rn, b), z), (*ring(rn, a), z)], granite); L.face([(*ring(r1, a), z - .035), (*ring(r1, b), z - .035), (*ring(rn, b), z - .035), (*ring(rn, a), z - .035)], granite)
        r8 = r0 if k < 7 else r1 - .40; L.face([(*ring(rn, a), z), (*ring(rn, b), z), (*ring(r8, b), z), (*ring(r8, a), z)], granite)
        if k == 7: L.face([(*ring(r8, a), z), (*ring(r8, b), z), (*ring(r0, b), z), (*ring(r0, a), z)], terr)
for sg in (-1, 1): L.prism([ring(41, sg * am), ring(52, sg * am), ring(52, sg * (am + .02)), ring(41, sg * (am + .02))][::sg], zG_, zG_ + 1.9, granite)
for q in (-.36, -.12, .12, .36): handrail(L, [(*ring(48.35, q), zP), (*ring(48.75, q), zP), (*ring(51.55, q), zG_), (*ring(51.95, q), zG_)], silver)
for a, b in zip(aa, aa[1:]): L.face([(*ring(R + .62, a), zP + .006), (*ring(R + .62, b), zP + .006), (*ring(R + .34, b), zP + .006), (*ring(R + .34, a), zP + .006)], grate)
Pse, LnE = line(CRp, Ep); xy = lambda t, d: Pse(t, 0, d)[:2]; TE = 52.8      # plan position beside the east wing: t from the stair tower, d outward
for sg in (-1, 1):
    pr = lambda q, z0, z1, m, top=None: L.prism([(sg * x, y) for x, y in q][::sg], z0, z1, m, top); rt = lambda t0, t1, d0, d1: [xy(t0, d1), xy(t1, d1), xy(t1, d0), xy(t0, d0)]
    for q in (rt(3.2, TE, -2.3, 2.0), rt(3.2, 16.75, -6, -2.3), rt(16.75, 24.9, -WD, -2.3), rt(42.7, TE, -.6 - WD, -2.3)): pr(q, zG_, zP, granite, terr)
    pr([ring(30.5, am), ring(41, am), xy(2.0, 8.5), xy(7.6, 8.5), xy(7.6, 2.0), xy(3.2, 2.0), xy(3.2, -2.3)], zG_, zP, granite, terr)
    XM = lambda g_: lambda x, y, z: (lambda q: (sg * q[0], q[1], z))(xy(*g_(x, y)))
    for g_, w0, w1 in ((lambda x, y: (x, 8.5 - y), 2.0, 7.6), (lambda x, y: (TE - y, x), -10., -3.6), (lambda x, y: (x, -WD + y), 17., 24.6)):
        stairs(L, XM(g_), w0, w1, 8, .175, .36, zP, 0., granite, riserm)
        for w_ in (w0 + .12, w1 - .12): X_ = XM(g_); handrail(L, [X_(w_, .5, zP), X_(w_, .1, zP), X_(w_, -2.62, zG_)], silver)
    pr(rt(2.0, 7.6, 11.0, 32.4), zG_ - .1, zG_ + .03, granite, terr); pr(rt(TE + 2.5, TE + 15.2, -10., -3.6), zG_ - .1, zG_ + .03, granite, terr)
    handrail(L, [(sg * x, y, zP) for x, y in (ring(41.0, am), xy(1.9, 8.4))], silver)
camera_dome(L, A, 10.4, 21.9, white, alug); camera_dome(L, A, -10.4, 21.9, white, alug)
for t in (-13.4, 13.4): x, y, _ = A(t, 0, -.5); flood(L, x, y, Ha + .15, t / R, white, alug)
lib = L.build(cLib); RL.build(cLib)
import kit2; kit2.RG.bit_generator.state = {'bit_generator': 'PCG64', 'state': {'state': 75072227570235401200030060845800115347, 'inc': 336983293413220778415499640756163231851}, 'has_uint32': 0, 'uinteger': 1857918430}      # state after the library before its roof was redrawn, so that stains and rooms of all later buildings stay the same
# geodesic space-frame sphere (frequency 5 icosahedron, measured strut length ~2.6 m)
phi = (1 + 5 ** .5) / 2; IV = np.array([(-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0), (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi), (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1)], float); IV /= np.linalg.norm(IV[0])
IF = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
nq = 6; E = {}; 
for f in IF:
    a, b, c = IV[list(f)]; pt = lambda i, j: (lambda v: tuple(np.round(v / np.linalg.norm(v), 4)))(a * (nq - i - j) + b * i + c * j)
    for i in range(nq):
        for j in range(nq - i):
            t = (pt(i, j), pt(i + 1, j), pt(i, j + 1))
            for u in range(3): E[tuple(sorted((t[u], t[(u + 1) % 3])))] = 1
SP = MB('LibrarySphere'); zc = z2 - zs; nodes = set()
for p, q in E:
    p, q = np.array(p) * rs, np.array(q) * rs
    if p[2] < zc and q[2] < zc: continue
    if p[2] < zc or q[2] < zc: lo, hi = (p, q) if p[2] < q[2] else (q, p); lo = hi + (lo - hi) * (hi[2] - zc) / (hi[2] - lo[2]); p, q = lo, hi
    o = np.array([0, ys, zs]); SP.tube(p + o, q + o, .062, steel, 6); nodes |= {tuple(np.round(p + o, 2)), tuple(np.round(q + o, 2))}
for v in nodes: SP.cyl(v[0], v[1], .11, .11, v[2] - .11, v[2] + .11, steel, 6)
SP.build(cLib)
# roof sign
font = bpy.data.fonts.load(r'C:\Windows\Fonts\STXINGKA.TTF')
def text(ch, size, mat, coll, ext=.08, off=0.):
    cu = bpy.data.curves.new('Sign_' + ch, 'FONT'); cu.body = ch; cu.font = font; cu.size = size; cu.extrude = ext; cu.bevel_depth = .015; cu.offset = off; cu.align_x = 'CENTER'; cu.align_y = 'BOTTOM'; cu.materials.append(mat)
    o = bpy.data.objects.new('Sign_' + ch, cu); coll.objects.link(o); return o
F = MB('SignFrame')
for ch, x in zip('中国石油大学', (-5.2, -2.75, -.2, 2.65, 5.45, 7.9)):
    a = math.asin(x / (R - .7)); o = text(ch, 2.75, red, cLib, .1, .045); o.location = ((R - .7) * math.sin(a), cy - (R - .7) * math.cos(a), Ha + .45); o.rotation_euler = (math.radians(90), 0, a)
    for dx in (-.7, .7): p = A((R) * a + dx, Ha, -.95); F.tube(p, (p[0], p[1], Ha + 2.9), .03, alug, 4)
a = math.asin(-8.2 / (R - .7)); X = lambda u, v, w: (lambda q: (q[0], q[1], v))(A(R * a + u, 0, -.7 + w)); 
def disc(r, w, mat, zc_): n = 48; F.face([X(r * math.cos(2 * math.pi * k / n), zc_ + r * math.sin(2 * math.pi * k / n), w) for k in range(n)], mat)
zc_ = Ha + 1.75; disc(1.36, .10, white, zc_); disc(1.31, .12, red, zc_); disc(1.25, .14, white, zc_); disc(.90, .16, red, zc_); disc(.875, .18, white, zc_)
for sx in (-1, 1):   # simplified emblem strokes
    def ribbon(pts, w0, w1, z=.21):
        p = np.array(pts, float) * sx; d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; q = np.c_[-d[:, 1], d[:, 0]] * (np.linspace(w0, w1, len(p)) / 2)[:, None]
        for i in range(len(p) - 1): F.face([X(u, zc_ + v, z) for u, v in (p[i] - q[i], p[i + 1] - q[i + 1], p[i + 1] + q[i + 1], p[i] + q[i])], red)
    th = np.radians(np.linspace(100, 262, 20)); ribbon(np.c_[-.09 + .40 * np.cos(th), .02 + .36 * np.sin(th)], .16, .07)      # outer C
    ribbon([(-.16, .30), (-.15, .62)], .14, .14); th = np.radians(np.linspace(168, 0, 14)); ribbon(np.r_[[(-.15, -.62), (-.15, -.32), (-.14, -.08)], np.c_[.02 + .16 * np.cos(th), .06 + .19 * np.sin(th)]], .14, .10)
def ringtext(ch, ang, rad, size, fnt, flip=False):
    cu = bpy.data.curves.new('Emblem_' + ch, 'FONT'); cu.body = ch; cu.font = fnt; cu.size = size; cu.extrude = .004; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.materials.append(emt); o = bpy.data.objects.new('Emblem_' + ch, cu); cLib.objects.link(o); q = math.radians(ang)
    from mathutils import Matrix
    c_ = X(rad * math.cos(q), zc_ + rad * math.sin(q), .15); o.matrix_world = Matrix.Translation(c_) @ Matrix(((math.cos(a), 0, math.sin(a)), (math.sin(a), 0, -math.cos(a)), (0, 1, 0))).to_4x4() @ Matrix.Rotation(q + (math.pi / 2 if flip else -math.pi / 2), 4, 'Z')
emt = mat_plain('EmblemText', (.26, .03, .03), .5); latin = bpy.data.fonts.load(r'C:\Windows\Fonts\times.ttf')
for i, ch in enumerate('CHINA UNIVERSITY OF PETROLEUM'):
    if ch != ' ': ringtext(ch, 197 - 214 * i / 28, 1.075, .235, latin)
for i, ch in enumerate('中国石油大学·北京'): ringtext(ch, 218 + 104 * i / 8, 1.075, .25, font, True)
ringtext('1953', 270, .73, .15, latin, True)
for u, v in zip(np.linspace(-lim, lim, 40), np.linspace(-lim, lim, 40)[1:]): F.tube(A(u, Ha + .62, -.25), A(v, Ha + .62, -.25), .022, railr, 6); F.tube(A(u, Ha + .38, -.25), A(v, Ha + .38, -.25), .014, railr, 5); F.tube(A(u, Ha + .15, -.25), A(u, Ha + .62, -.25), .018, railr, 5)
for t in (-lim + 1.1, lim - 1.1):      # white downpipes with hopper head and clips
    F.tube(A(t, zP + .25, .12), A(t, Ha - 3, .12), .062, alu, 14); F.tube(A(t, zP + .27, .12), A(t, zP + .10, .30), .062, alu, 14); x, y, _ = A(t, 0, .12); F.cyl(x, y, .07, .13, Ha - 3, Ha - 2.72, alu, 14)
    for z in np.arange(zP + 1.2, Ha - 3.2, 2.45): F.cyl(x, y, .080, .080, z, z + .05, alu, 14); pbox(F, A, t - .02, t + .02, z, z + .05, 0, .08, alu)
F.build(cLib)

# ---------------------------------------------------------------- 02 main teaching building
fh, hb, Hw, Ht, Hf, Hm = (H[k] for k in ('fh', 'hb', 'Hw', 'Ht', 'Hf', 'Hm')); yw, yt = H['yw'], H['yt']; dw = H['dw']; yb = yw + dw
M = MB('MainBuilding'); W3 = [hb + (k - .5) * fh for k in range(1, 8)]; zcor = hb + 7 * fh; RM = Rooms('MainInterior', IM, CLEAR, cur=.56, lit=.34, kind='office', tied=.2, open_=.045)
FR = dict(rooms=RM, dirt=stM)      # fronts get rooms and rain marks, hidden backs do not
def sash(t, z, w=2.35, h=2.1, g=wing_g, **k): return dict(t=t, z=z, w=w, h=h, glass=g, style='T3', deep=.24, reveal=panel, sill=k.pop('sill', alu), **k)
def base2(P, cols, a, b, w=1.9, fr=FR):    # two-storey dark plinth
    facade(M, P, a, b, 0, hb, base, [dict(t=t, z=z, w=w, h=h, glass=wing_t, style='T3', deep=.32, room=dict(sill=sl, head=.45), stain=False) for t in cols for z, h, sl in ((2.05, 2.6, .74), (6.0, 2.7, .75))], sfr, **fr); band(M, P, a, b, hb - .22, hb + .22, 0, .32, white); band(M, P, a, b, hb - .30, hb - .22, 0, .22, white)
    for t in cols: band(M, P, t - w / 2, t + w / 2, 3.5, 4.5, -.1, .02, white); stain(M, P, t - w / 2, t + w / 2, 4.5, .95, stM, d=.026)
    stain(M, P, a, b, hb - .30, 2.2, stM); stain(M, P, a, b, .62, .62, spl)
# centre bay
cols = [-17.42 + 3.87 * i for i in range(10)]; P, _ = line((0, 0), (1, 0))
facade(M, P, -19, 19, hb, zcor, panel, [sash(t, z) for t in cols for z in W3], sfr, **FR); facade(M, P, -19, 19, zcor, Hm, dark, [dict(sash(t, zcor + 2.2, 2.35, 2.6, stain=False), style=None, mull=(2, 2)) for t in cols], sfr, **FR)
for t in [-19.2 + 3.87 * i for i in range(11)]:
    if abs(t) < 18.8:
        band(M, P, t - .46, t + .46, hb + .2, zcor - .1, 0, .30, pil)
        for q in (-.52, .46): band(M, P, t + q, t + q + .06, hb + .2, zcor - .1, 0, .33, white)
        stain(M, P, t - .46, t + .46, zcor - .15, RG.uniform(3, 7), stM, d=.304); stain(M, P, t - .46, t + .46, hb + 1.4, 1.2, spl, d=.304)
for t in cols:
    for u, v, a, b in ((-1.52, -1.17, .3, 4.9), (1.17, 1.52, .3, 4.9), (-1.17, 1.17, 3.5, 4.9), (-1.17, 1.17, .3, .9)): band(M, P, t + u, t + v, zcor + a, zcor + b, 0, .30, pil)
band(M, P, -19, 19, zcor - .15, zcor + .3, 0, .42, white); band(M, P, -19, 19, zcor - .27, zcor - .15, 0, .30, white); band(M, P, -19, 19, Hm - .25, Hm + .1, -.3, .42, dark)
# entrance: two glazed bays and a bay of three double doors between stone piers (bay widths back-projected from photo p02_10)
zG = 4.95
facade(M, P, -19, 19, 0, hb, base, [dict(t=t, z=z, w=1.9, h=h, glass=wing_t, style='T3', deep=.32, room=dict(sill=sl, head=.45), stain=False) for t in cols if abs(t) > 12 for z, h, sl in ((2.05, 2.6, .74), (6.0, 2.7, .75))]
       + [dict(frame=brf, t=sg * 7.95, z=(zG + .12) / 2, w=5.6, h=zG - .12, glass=wing_g, mull=(7, 3), zs=[0, .215, .80, 1], deep=.42, fw=.06, fd=.09, room='none', stain=False) for sg in (-1, 1)] + [dict(t=0, z=zG / 2 + .001, w=6.3, h=zG, hole=True, deep=.42, reveal=granite, glass=wing_g)], sfr, **FR)
for t in cols:
    if abs(t) > 12: band(M, P, t - .95, t + .95, 3.5, 4.5, -.1, .02, white)
gl_ = CLEAR['WindowGlass']; doors(M, P, -3.1, 3.1, .0, 2.42, -.36, 3, brf, gl_, silver)
for i in range(6):
    a = -3.1 + 6.2 * i / 6; b = a + 6.2 / 6
    for z0, z1 in ((2.50, 3.95), (3.95, zG)): M.face([P(a, z0, -.36), P(b, z0, -.36), P(b, z1, -.36), P(a, z1, -.36)], gl_); pbox(M, P, a, b, z1 - .03, z1 + .03, -.40, -.32, brf)
    pbox(M, P, a - .03, a + .03, 2.5, zG, -.40, -.32, brf)
for t in (-3.1 / 3, 3.1 / 3): pbox(M, P, t - .08, t + .08, 0, zG, -.44, -.28, brf)
for t in (-6.2 / 3, 0, 6.2 / 3): band(M, P, t - .92, t + .92, .001, .018, .10, 1.35, mat_red)
band(M, P, -19, 19, hb - .22, hb + .22, 0, .32, white); band(M, P, -19, 19, hb - .30, hb - .22, 0, .22, white); stain(M, P, -19, 19, .5, .5, spl)
RM.hall(P, -11.4, 11.4, .004, 5.25, -.46, 11., wall=IM['wall'][0], lit=True)      # lobby
for t in (-7.6, -3.4, 3.4, 7.6): pbox(RM.b, P, t - .4, t + .4, 0, 5.2, -6.2, -5.4, IM['cream'])
pbox(RM.b, P, -2.3, 2.3, 0, 1.12, -9.2, -8.5, IM['desk']); pbox(RM.b, P, -2.4, 2.4, 1.12, 1.17, -9.25, -8.4, IM['cream']); pbox(RM.b, P, -5.2, 5.2, 1.9, 4.2, -11.4, -11.3, IM['blue'])
for t in (-10.2, 10.2):
    for z in (0.,): x, y, _ = P(t, 0, -1.6); RM.b.cyl(x, y, .22, .28, 0, .55, IM['cream'], 20); [RM.c.face([(x, y, .5), (x + .5 * math.cos(q) - .05, y + .5 * math.sin(q), 1.1 + .4 * (i % 3)), (x + .75 * math.cos(q), y + .75 * math.sin(q), 1.0 + .5 * (i % 3)), (x + .5 * math.cos(q + .16), y + .5 * math.sin(q + .16), 1.1 + .4 * (i % 3))], IM['plant']) for i, q in enumerate(np.linspace(0, 12.56, 34))]
# towers, wings (mirrored). The west end and the rear are drawn after the drone orbit BV16G4y1Z7oD 00:23-00:26 in teach5_rear(); their first version only keeps the random stream
OLD = MB('_')
def crown_on(P, n, k, w0=0., z=None):      # row of blank white panels round the head of the wings
    band(M, P, -.2, n + .2, zcor + .5, zcor + 1.0, 0, .32, dark); facade(M, P, 0, n, zcor + .9, Hw, dark, [], sfr); w = n / k
    for i in range(k): band(M, P, i * w + .4 if i else 0, (i + 1) * w - .4 if i < k - 1 else n, zcor + 1.0, Hw + .1, 0, .22, white)
def teach5_rear():
    import kit2; st = kit2.RG.bit_generator.state
    # west end: blank wall, five crown panels, one door in the plinth
    Q, m = line((-50.7, yb), (-50.7, yw)); facade(M, Q, 0, m, hb, zcor + .9, gpan, [], sfr); crown_on(Q, m, 5)
    facade(M, Q, 0, m, 0, hb, base, [dict(t=m / 2 + .4, z=2.6, w=1.7, h=3.4, glass=wing_g, mull=(2, 2), deep=.3, stain=False)], sfr); band(M, Q, 0, m, hb - .22, hb + .22, 0, .32, white)
    for sg in (-1, 1):
        a, b = sorted((sg * 35.8, sg * 50.7)); Q, m = line((b, yb), (a, yb)); tc = [m / 2 + 3.6 * (i - 1.5) for i in range(4)]
        facade(M, Q, 0, m, hb, zcor + .9, panel, [sash(t, z, 2.0) for t in tc for z in W3], sfr); crown_on(Q, m, 4)
        for i in range(5): t = m / 2 + 3.6 * (i - 2); u, v = max(0, t - .45), min(m, t + .45); band(M, Q, u, v, hb + .2, zcor + .55, 0, .26, pil)
        facade(M, Q, 0, m, 0, hb, base, [sash(t, z, 1.9) for t in tc for z in (2.1, 6.)], sfr); band(M, Q, 0, m, hb - .22, hb + .22, 0, .32, white)
        # dark stair block standing out behind the joint, one column of small windows near the centre
        a, b = sorted((sg * 28.4, sg * 35.8)); y1 = yb + 4.8; h = Hw - .9
        for A_, B_, k in (((b, 19.9), (b, y1), 0), ((b, y1), (a, y1), 1), ((a, y1), (a, 19.9), 0)):
            Q, m = line(A_, B_); t = 2.8 if sg < 0 else m - 2.8      # window column nearer the centre bay
            facade(M, Q, 0, m, 0, h, dark, [dict(t=t, z=z + 1.9, w=1.2, h=1.35, glass=wing_g, style='T3', deep=.2) for z in [6.] + W3[:-1]] if k else [], sfr); band(M, Q, 0, m, hb - .12, hb + .12, 0, .10, white); band(M, Q, -.12, m + .12, h - .25, h + .12, -.3, .14, dark)
        M.face([(a, 19.9, h - .2), (b, 19.9, h - .2), (b, y1, h - .2), (a, y1, h - .2)], roof)
    # centre: grey pilasters between the windows, two broad piers, string courses, framed windows in the dark top storey
    Q, m = line((28.4, 20), (-28.4, 20)); n = 15; w = m / n; tc = [w * (i + .5) for i in range(n)]
    facade(M, Q, 0, m, hb, zcor, panel, [sash(t, z, 1.95) for t in tc for z in W3], sfr); facade(M, Q, 0, m, 0, hb, base, [sash(t, z, 1.8) for t in tc for z in (2.1, 6.)], sfr)
    facade(M, Q, 0, m, zcor, Hm, dark, [dict(sash(t, zcor + 2.3, 1.95, 2.9), style=None, mull=(2, 2)) for t in tc], sfr)
    for i in range(n + 1): t = w * i; q = .85 if i in (5, 10) else .48; u, v = max(0, t - q), min(m, t + q); band(M, Q, u, v, hb + .2, zcor - .1, 0, .28, pil); i in (5, 10) and band(M, Q, u, v, zcor, Hm, 0, .34, dark)
    for t in tc:
        for u, v, a, b in ((-1.42, -1.05, .35, 4.7), (1.05, 1.42, .35, 4.7), (-1.05, 1.05, 4.0, 4.7), (-1.05, 1.05, .35, .8)): band(M, Q, t + u, t + v, zcor + a, zcor + b, 0, .22, white)
    for z in (hb - .22, zcor - .15): band(M, Q, 0, m, z, z + .42, 0, .40, white)
    band(M, Q, 0, m, Hm - .25, Hm + .1, -.3, .42, dark); kit2.RG.bit_generator.state = st
for sg in (-1, 1):
    X_ = lambda a: sg * a
    def seg(a, b, y): return line((min(X_(a), X_(b)), y), (max(X_(a), X_(b)), y))
    P, n = seg(19, 32.8, yt); tc = [n / 2 + 2.95 * (i - 1.5) for i in range(4)]
    facade(M, P, 0, n, hb, zcor, dark, [dict(t=t, z=(hb + zcor) / 2 + .1, w=1.75, h=zcor - hb - .7, glass=wing_t, mull=(2, 14), deep=.35, reveal=dark, fw=.08, room='none', stain=False) for t in tc], alug, **FR)
    for t in tc:
        for k in range(1, 8): band(M, P, t - .87, t + .87, hb + (k - 1) * fh - .25 if k > 1 else hb + .2, hb + (k - 1) * fh + 1.0, -.33, -.2, dark); RM.window(P, dict(), t - .87, t + .87, hb + (k - 1) * fh + 1.0, hb + k * fh - .3, -.36)
    for t in [n / 2 + 2.95 * (i - 2) for i in range(5)]:
        for q in ((-.50, .50) if abs(t - n / 2) < 5 else (0,)): band(M, P, t + q - .085, t + q + .085, hb + .2, zcor - .15, 0, .30, white)
    band(M, P, -.35, n + .35, zcor - .15, zcor + .32, 0, .45, white); band(M, P, -.25, n + .25, zcor - .27, zcor - .15, 0, .33, white)
    facade(M, P, 0, n, zcor, Ht, dark, [dict(t=t, z=zcor + 2.35, w=1.75, h=2.9, glass=wing_g, mull=(2, 2), deep=.2, fw=.10, stain=False) for t in tc], sfr, **FR)
    for t in tc:
        for u, v, a, b in ((-1.12, -.87, .75, 4.0), (.87, 1.12, .75, 4.0), (-1.12, 1.12, 3.8, 4.05), (-1.12, 1.12, .7, .92)): band(M, P, t + u, t + v, zcor + a, zcor + b, 0, .13, white)
    base2(P, tc, 0, n, 1.75)
    x0, x1 = sorted((X_(19), X_(32.8)))
    for A_, B_ in (((x1, yt), (x1, 14)), ((x0, 14), (x0, yt))): Q, m = line(A_, B_); facade(M, Q, 0, m, hb, Ht, dark, [], sfr); facade(M, Q, 0, m, 0, hb, base, [], sfr); band(M, Q, 0, m, zcor - .15, zcor + .32, 0, .45, white); band(M, Q, 0, m, hb - .22, hb + .22, 0, .32, white)
    M.face([(x0, yt, Ht), (x1, yt, Ht), (x1, 14, Ht), (x0, 14, Ht)], roof); M.face([(x1, 14, 20), (x0, 14, 20), (x0, 14, Ht), (x1, 14, Ht)], dark)
    # crown: louvred white box inside a dark portal frame
    M.box(x0 + 1, x1 - 1, yt + .5, 11, Ht, 49.6, white, roof)
    Pc, nc = line((x0 + 1, yt + .5), (x1 - 1, yt + .5))
    for z in (46.4, 47.9): band(M, Pc, 0, nc, z, z + .09, 0, .06, alug)
    stain(M, Pc, 0, nc, 49.6, 2.6, stM)
    for bx in (x0 + 4.1, x1 - 5.1): 
        M.box(bx, bx + 1.0, yt - .1, yt + .75, Ht - 1.2, Hf, dark); M.box(bx, bx + 1.0, 10.6, 11.4, Ht, Hf, dark); M.box(bx, bx + 1.0, yt - .1, 11.4, Hf - 1.1, Hf, dark, bottom=True)
    for by in (1.6, 8.0): M.box(x0 + .6, x1 - .6, by, by + .9, 49.7, 50.9, dark, bottom=True)
    for bx in (x0 + .6, x1 - 1.4): 
        for by in (1.6, 8.0): M.box(bx, bx + .8, by, by + .9, Ht, 49.8, dark)
    # recess + wing
    r0, r1 = sorted((X_(32.8), X_(35.8))); Q, m = line((r0, 6), (r1, 6)); facade(M, Q, 0, m, 0, Hw, dark, [], sfr)
    P, n = seg(35.8, 50.7, yw); tc = [n / 2 + 3.6 * (i - 1.5) for i in range(4)]
    facade(M, P, 0, n, hb, zcor + .9, panel, [sash(t, z, 2.0) for t in tc for z in W3], sfr, **FR)
    for i in range(5): t = n / 2 + 3.6 * (i - 2); a, b = max(0, t - .45), min(n, t + .45); band(M, P, a, b, hb + .2, zcor + .55, 0, .26, pil); band(M, P, max(0, t - .51), max(0, t - .45), hb + .2, zcor + .55, 0, .29, white); stain(M, P, a, b, zcor + .5, RG.uniform(3, 7), stM, d=.264)
    base2(P, tc, 0, n, 1.75)
    def crownband(P, n, step):
        band(M, P, -.2, n + .2, zcor + .5, zcor + 1.0, 0, .32, dark); facade(M, P, 0, n, zcor + .9, Hw, dark, [], sfr); m_ = int(round(n / step)); w = n / m_
        for i in range(m_): a, b = i * w + .4 if i else 0, (i + 1) * w - .4 if i < m_ - 1 else n; band(M, P, a, b, zcor + 1.0, Hw + .1, 0, .22, white); stain(M, P, a, b, Hw + .1, 2.4, stM, d=.224)
    crownband(P, n, 3.7); w0, w1 = sorted((X_(35.8), X_(50.7)))
    end = ((w1, yw), (w1, yb)) if sg > 0 else ((w0, yb), (w0, yw)); Q, m = line(*end); wt = [7.2, 10.6] if sg > 0 else [m - 10.6, m - 7.2]
    M0 = M; M = M0 if sg > 0 else OLD
    facade(M, Q, 0, m, hb, zcor + .9, gpan, [sash(t, z, 1.75) for t in wt for z in W3], sfr, **FR)
    for t in wt: 
        for z0, z1 in zip([hb + .2] + [z + 1.08 for z in W3], [z - 1.08 for z in W3] + [zcor + .5]): band(M, Q, t - .88, t + .88, z0, z1, 0, .03, white)
    base2(Q, wt, 0, m, 1.75); crownband(Q, m, 3.9); M = M0
    inn = ((w0, yb), (w0, yw)) if sg > 0 else ((w1, yw), (w1, yb)); Q, m = line(*inn); facade(M, Q, 0, m, 0, Hw, dark, [], sfr)
    M.face([(w0, yw, Hw - .7), (w1, yw, Hw - .7), (w1, yb, Hw - .7), (w0, yb, Hw - .7)], roof); M.box(w0 + 5, w0 + 8, yb - 9, yb - 4, Hw - .7, Hw + 2, white, roof)
    Q, m = line((w1, yb), (w0, yb)); facade(OLD, Q, 0, m, 0, Hw, gpan, [sash(t, z, 1.75) for t in (2.5, 6, 9.5, 13) for z in [2, 6] + W3], sfr)
# centre rear, roof plant
Q, m = line((35.8, 20), (-35.8, 20)); facade(OLD, Q, 0, m, 0, Hm, gpan, [sash(t, z) for t in np.arange(3, m - 2, 3.87) for z in [2, 6] + W3], sfr); teach5_rear()
for sg in (-1, 1): Q, m = line((max(sg * 28.4, sg * 35.8), 20), (min(sg * 28.4, sg * 35.8), 20)); facade(M, Q, 0, m, Hw - 1.2, Hm, dark, [], sfr)
M.face([(-35.8, 0, Hm - 1.2), (35.8, 0, Hm - 1.2), (35.8, 20, Hm - 1.2), (-35.8, 20, Hm - 1.2)], roof); M.box(-9, 11, 11, 18.5, Hm - 1.2, 47.2, white, roof); M.box(-15, -13.6, 4, 5.4, Hm - 1.2, 47.4, alug)
for x in (-6, 1, 8): M.box(x, x + 1.8, 3, 4.6, Hm - 1.2, Hm + .8, alu)
# canopy: beige panel between two grey stone ends, white string courses, lit soffit
cw, cy0 = 13.3, -8.35; M.box(-cw, cw, cy0, .1, 5.72, 7.25, gstone, granite, bottom=True); Pf, _ = line((0, cy0), (1, cy0)); band(M, Pf, -9.9, 9.9, 5.86, 6.98, 0, .035, canop)
for z0, z1, q in ((5.60, 5.86, .14), (6.98, 7.12, .10), (7.22, 7.42, .20)): M.box(-cw - q, cw + q, cy0 - q, .1, z0, z1, white, granite, bottom=True)
M.face([(-cw + .1, cy0 + .1, 5.595), (-cw + .1, -.05, 5.595), (cw - .1, -.05, 5.595), (cw - .1, cy0 + .1, 5.595)], soffm)
for x in np.linspace(-11.2, 11.2, 9):
    for y in (-6.6, -4.2, -1.8): M.cyl(x, y, .15, .15, 5.565, 5.60, alu, 20, cap=False); M.face([(x + .135 * math.cos(q), y + .135 * math.sin(q), 5.572) for q in np.linspace(0, -2 * math.pi, 18, endpoint=False)], IM['on'])
for ch, x in zip('东教学楼', (-5.7, -1.9, 1.9, 5.7)): o = text(ch, 2.3, red, cMain, .09, .03); o.data.font = bpy.data.fonts.load(r'C:\Windows\Fonts\simhei.ttf', check_existing=True); o.location = (MO[0] + x, MO[1] + cy0 + .5, MG + 7.45); o.rotation_euler = (math.radians(90), 0, 0)      # red letters on the canopy: user photo of the south gate
stain(M, Pf, -cw, cw, 6.98, 1.1, stM, d=.038); stain(M, Pf, -cw - .2, cw + .2, 7.40, .18, stM, d=.205)
for x in (-12.2, 12.2): M.box(x - .62, x + .62, -7.55, -6.31, 0, 5.62, colst); M.box(x - .70, x + .70, -7.63, -6.23, 0, .22, gstone); M.box(x - .68, x + .68, -7.61, -6.25, 5.40, 5.62, white)
for x, w in ((-11.75, 1.15), (-4.15, 1.0), (4.15, 1.0), (11.75, 1.15)): M.box(x - w / 2, x + w / 2, -.55, .02, 0, 5.62, colst); M.box(x - w / 2 - .05, x + w / 2 + .05, -.60, .02, 0, .22, gstone)
M.box(-4.38, -3.92, -.575, -.55, 1.5, 1.82, gold)
# podium 2.55 m above the plaza: 17 risers, stepped stone planters, block plinth under a white parapet
B0 = -MG; Id = lambda x, y, z: (x, y, z)
M.box(-14, 14, -15, 3.2, B0, -.004, blockd, terr); M.box(-50.6, 50.6, 3.1, 22.6, B0, .0, base, paveg); stairs(M, Id, -10.3, 10.3, 17, .15, .40, 0., -15., granite, riserm)
for sg in (-1, 1):
    a, b = sorted((sg * 14, sg * 35)); M.box(a, b, -19.3, 3.2, B0, -.004, blockd, terr); a, b = sorted((sg * 35, sg * 47)); M.box(a, b, -18, 3.2, B0, -.004, blockd, terr)
    pth = [(14, -19.3), (35, -19.3), (35, -18.), (47, -18.), (47, -10.2)]; pth = pth if sg > 0 else [(-x, y) for x, y in pth[::-1]]; p2 = [(47, -8.2), (47, 3.2)] if sg > 0 else [(-47, 3.2), (-47, -8.2)]
    for pp in (pth, p2):
        for u, v in zip(pp, pp[1:]):
            P, n = line(u, v); pbox(M, P, -.02, n + .02, B0, -.28, -.1, .02, blockd); pbox(M, P, -.05, n + .05, -.28, 1.02, -.24, .05, white); pbox(M, P, -.08, n + .08, 1.02, 1.09, -.29, .10, granite); stain(M, P, 0, n, 1.02, 1.25, stM, d=.054); stain(M, P, 0, n, B0 + .5, .5, spl, d=.024)
            for t in np.arange(.2, n, .42): pbox(M, P, t - .05, t + .05, 1.09, 1.21, -.16, -.03, alug)
            M.tube(P(0, 1.235, -.095), P(n, 1.235, -.095), .028, alug, 8)
    for i, zt in enumerate((.95, .17, -.62, -1.42)):      # planters stepping down beside the stairs
        y1 = -14.55 - 1.87 * i; y0 = y1 - 1.87; a, b = sorted((sg * 10.32, sg * 14.1)); M.box(a, b, y0, y1, B0, zt, blockd, granite); M.box(a + .22, b - .22, y0 + .2, y1 - .2, zt - .1, zt + .02, soil, soil)
    # small flight at the end of the terrace
    X = lambda x, y, z: (sg * (47 - y), x, z); stairs(M, X, -10.2, -8.2, 17, .15, .30, 0., 0., granite, riserm)
    for y0, y1 in ((-11.3, -10.2), (-8.2, -7.1)):
        for i, zt in enumerate((.55, -.35, -1.25)): a, b = sorted((sg * (47 + 1.75 * i), sg * (48.75 + 1.75 * i))); M.box(a, b, y0, y1, B0, zt, blockd, granite); M.box(a + .16, b - .16, y0 + .16, y1 - .16, zt - .1, zt + .02, soil, soil)
    for y in (-10.1, -8.3): handrail(M, [(sg * 47.1, y, 0), (sg * 52.1, y, B0 + .05)], alu, .95, .026)
for x, y in ((38.2, -33.1), (43.7, -38.3), (-9.5, -36.0), (14.0, -47.0)): M.cyl(x, y, .37, .37, B0, B0 + .008, grate, 28); M.cyl(x, y, .31, .31, B0, B0 + .014, alug, 28)
M.box(-10.3, 10.3, -22.35, -21.98, B0 - .02, B0 + .006, grate)
main = M.build(cMain, (*MO, MG)); RM.build(cMain, (*MO, MG))

# gate (south)
g = MB('SouthGate'); gy = -141.; gx = .25; g.box(gx - 7.45, gx + 7.45, gy, gy + .9, .25, 3.35, blackst); g.box(gx - 7.4, gx + 7.4, gy - .35, gy + 1.2, 0, .27, granite); g.box(gx - 7.7, gx + 7.7, gy - .05, gy + .95, 3.35, 3.45, granite)
# booths, piers, folding gates, lions and stone balls: campus_g5.py
g.build(cMain, (*MO, 0))
for ch, x in zip('中国石油大学', np.linspace(-5.65, 5.65, 6)): o = text(ch, 2.2, gold, cMain, .07); o.location = (MO[0] + gx + x, MO[1] + gy - .08, .75); o.rotation_euler = (math.radians(90), 0, 0)
FX, FY = .3, -61.5; f = MB('Flag'); f.cyl(FX, FY, .10, .05, 0, 21, silver, 12); f.box(FX - .65, FX + .65, FY - .65, FY + .65, 0, .75, white); f.box(FX - 1.35, FX + 1.35, FY - 1.35, FY + 1.35, 0, .28, white)      # south of the monument (user photo and satellite image)
fl = [[(FX + .05 + .85 * i / 14 * (1 - .35 * j / 2), FY + .16 * math.sin(i * 1.5) * (i / 14), 20.7 - 2.4 * j / 2 - 1.1 * i / 14) for i in range(15)] for j in range(3)]
for j in range(2):
    for i in range(14): f.face([fl[j + 1][i], fl[j + 1][i + 1], fl[j][i + 1], fl[j][i]], red)
f.build(cMain, (*MO, 0))

# ---------------------------------------------------------------- 03 site: ground, roads, plazas
g = MB('Ground')
def rect(x0, x1, y0, y1, z, mat, o=(0, 0)): g.face([(x0 + o[0], y0 + o[1], z), (x1 + o[0], y0 + o[1], z), (x1 + o[0], y1 + o[1], z), (x0 + o[0], y1 + o[1], z)], mat, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
# main precinct
O = MO; nv0 = len(g.v)
for r in ((-68, 66, -58, 60, .0, plazac), (-25, 25, -140, -58, .004, pave), (-128, 205, -58, -48, -.01, paveg), (-126, -116, -140, 125, -.01, paveg), (-126, 200, 122, 140, -.01, asphalt), (-700, 700, -200, -172, -.02, asphalt), (-60, 70, -178, -140, .0, pave), (-126, 210, -170, -142, -.03, paveg), (-290, -245, -600, 268, -.025, asphalt)): rect(*r[:4], r[4] + .0, r[5], (O[0] + 4. / SF, O[1] + 4.5 / SF) if r[:2] in ((-68, 66), (-25, 25), (-60, 70)) else O)  # the three paved areas on the axis of building 5 follow campus_t5.SH; DustNet replaced by campus_e.py west sports courts
for x in (-248, -267.6, -287): 
    for y in range(-590, 262, 12): rect(x, x + .16, y, y + 6, -.018, paint, O)
for y in range(-690, 690, 12): rect(y, y + 6, -186.1, -185.9, -.012, paint, O)
pd = [(118 + 24 * c * (1 + .15 * math.sin(3 * t)) + O[0], -14 + 30 * s + O[1], .0) for t in np.linspace(0, 6.28, 72) for c, s in ((math.cos(t), math.sin(t)),)]
water = mat_plain('Water', (.02, .035, .03), .03, var=.1); g.face(pd, water)
PHI = .019; turn = lambda x, y: (O[0] + (x - O[0]) * math.cos(PHI) - (y - O[1]) * math.sin(PHI), O[1] + (x - O[0]) * math.sin(PHI) + (y - O[1]) * math.cos(PHI))
g.v[nv0:] = [(*turn(x, y_), z) for x, y_, z in g.v[nv0:]]
g.build(cSite)
# benches, lamps
def bench(m, x, y, L_=5.4, face=1):
    m.box(x - .35, x + .35, y - L_ / 2 - .5, y + L_ / 2 + .5, 0, .34, white)
    for i in range(3): c = y + (i - 1) * L_ / 3; m.box(x - .33, x + .33, c - .84, c + .84, .36, .44, wood); b_ = x - face * .36; m.box(min(b_, b_ - face * .08), max(b_, b_ - face * .08), c - .84, c + .84, .45, .95, wood)
def lamp(m, x, y, h=4.2): m.cyl(x, y, .07, .05, 0, h, alug, 10); m.cyl(x, y, .10, .24, h, h + .42, white, 12); m.cyl(x, y, .36, .08, h + .42, h + .62, alug, 14)
f = MB('Furniture')
for y in range(-135, -50, 16): lamp(f, O[0] - 22, O[1] + y); lamp(f, O[0] + 22, O[1] + y)
f.build(cSite)
# parked cars (simple three-box bodies, only for scale)
paints = [mat_plain('Car%d' % i, c, .25, .2, var=.03, coat=1.) for i, c in enumerate(((.7, .7, .7), (.02, .02, .025), (.25, .26, .28), (.05, .09, .2), (.35, .02, .02)))]
def car(x, y, rz, mat, z=0.):
    m = MB('Car'); c, s = math.cos(rz), math.sin(rz); X = lambda a, b, d: (x + (a * c - b * s) / SF, y + (a * s + b * c) / SF, z + d / SF); pr = [(-2.25, .35), (-2.3, .75), (-2.1, .98), (-1.5, 1.05), (-.95, 1.44), (.55, 1.46), (1.25, 1.0), (2.1, .85), (2.28, .6), (2.25, .32)]
    for q in (-.88, .88): w = pr if q < 0 else pr[::-1]; m.face([X(a, q * (1 if d < 1.02 else .86), d) for a, d in w], mat)
    for (a, d), (a2, d2) in zip(pr, pr[1:]): w1, w2 = (.88 if d < 1.02 else .757), (.88 if d2 < 1.02 else .757); gl = d > .98 and d2 > .98 and abs(d - d2) > .2; m.face([X(a, -w1, d), X(a, w1, d), X(a2, w2, d2), X(a2, -w2, d2)], carg if gl else mat)
    for q in (-1, 1): m.face([X(-1.35, q * .845, 1.07), X(1.0, q * .845, 1.07), X(.5, q * .785, 1.38), X(-.9, q * .785, 1.38)][::q], carg)
    for a in (-1.38, 1.4):
        for q in (-.8, .8):
            for i in range(14): t, t2 = 2 * math.pi * i / 14, 2 * math.pi * (i + 1) / 14; r_ = .33; p = [(a + r_ * math.cos(t), .33 + r_ * math.sin(t)), (a + r_ * math.cos(t2), .33 + r_ * math.sin(t2))]; m.face([X(p[0][0], q - .1, p[0][1]), X(p[0][0], q + .1, p[0][1]), X(p[1][0], q + .1, p[1][1]), X(p[1][0], q - .1, p[1][1])], alug); m.face([X(a, q * 1.13, .33), X(p[0][0], q * 1.13, p[0][1]), X(p[1][0], q * 1.13, p[1][1])], alug)
    return m.build(cSite)
# Legacy block-box cars on the MainBuilding pedestrian plaza removed; campus_e.py places Auto* cars in marked asphalt bays

# "Dongfeng" monument on the plaza
MT = dict(beige=mat_plain('MonBeige', (.455, .335, .180), .42, var=.13, scale=1.1), maroon=mat_plain('MonMaroon', (.16, .02, .02), .5), bronze=mat_bronze('MonBronze'), redc=mat_plain('MonRed', (.46, .012, .016), .42, var=.10), green=mat_plain('MonGreen', (.150, .176, .056), .5, var=.20, scale=1.6), dgreen=mat_plain('MonDkGreen', (.16, .27, .12), .5), black=mat_plain('MonBlack', (.018, .018, .02), .55), gold=mat_plain('MonGold', (.72, .44, .12), .25, .9), wheat=mat_plain('MonWheat', (.66, .45, .10), .5), rope=mat_plain('MonRope', (.50, .33, .22), .8), white=white, turf=mat_plain('MonTurf', (.03, .11, .025), .95, var=.2, scale=6, bump=.8, bscale=80), skirt=mat_tile('MonSkirt', (.22, .18, .14), (.17, .14, .11), (.06, .05, .04), .10, 3., .012, .8, bump=1.), brown=mat_plain('MonBrown', (.17, .085, .05), .45), rust=mat_plain('MonRust', (.42, .23, .12), .55), cglass=mat_plain('MonGlass', (.10, .14, .16), .06, coat=.6), chrome=mat_plain('MonChrome', (.7, .7, .7), .15, .9), latin=bpy.data.fonts.load(r'C:\Windows\Fonts\arialbd.ttf'), yellow=mat_plain('MonYellow', (.72, .43, .012), .55, var=.12), orange=mat_plain('MonOrange', (.50, .13, .025), .5, var=.2), ladle=mat_plain('MonLadle', (.22, .075, .045), .5, var=.25, scale=2.), molten=mat_plain('MonMolten', (.82, .60, .12), .4, var=.12))
monument.build_monument(cMain, (O[0] - .47, O[1] - 43.8, 0), MT, font)      # bow to the east, 37 m in front of the facade

# ---------------------------------------------------------------- 04 context buildings traced from imagery
def blk(mb, x0, x1, y0, y1, h, wall, glass=wing_g, fl=3.8, pitch=3.9, rot=0., o=(0, 0), z0=0., ww=1.9, wh=1.8, top=roof, par=.7, raw=False):
    cx, cy_ = (x0 + x1) / 2, (y0 + y1) / 2; cx, cy_ = (cx + o[0], cy_ + o[1]) if raw else (cx + TH * cy_ + o[0], cy_ - TH * cx + o[1]); a, b = (x1 - x0) / 2, (y1 - y0) / 2; c, s = math.cos(rot), math.sin(rot); R_ = lambda x, y: (cx + x * c - y * s, cy_ + x * s + y * c)
    q = [R_(-a, -b), R_(a, -b), R_(a, b), R_(-a, b)]; nf = max(1, int((h - par) / fl))
    for i in range(4):
        P, n = line(q[i], q[(i + 1) % 4]); m = int((n - 1.2) / pitch); of = (n - (m - 1) * pitch) / 2
        ops = [dict(t=of + j * pitch, z=z0 + (k_ + .55) * fl, w=ww, h=wh, glass=glass, mull=(1, 1), deep=.18, lite=True) for j in range(m) for k_ in range(nf)] if m > 0 else []
        facade(mb, P, 0, n, z0, z0 + h, wall, ops, wall)
    mb.face([(*p, z0 + h - par) for p in q], top); return R_
b = MB('ContextMain')
blk(b, 37, 60, 24, 82, 8, brickr, o=O, top=alug); blk(b, -112, -68, 18, 42, 13, pink, o=O); blk(b, -112, -64, -36, -6, 13, pink, o=O); blk(b, -79, -27, -92, -73, 18.5, pink, o=O, fl=4.2); blk(b, -110, -72, -118, -98, 9, lgrey, o=O)
for a in ((-52, -4, 160, 214, 20, lgrey), (-122, -72, 152, 278, 19, lgrey), (-200, -130, 188, 200, 15, lgrey), (-185, -165, 205, 262, 15, lgrey), (38, 125, 200, 226, 21, pink), (135, 250, 203, 228, 21, pink), (38, 125, 146, 168, 21, pink), (135, 250, 148, 170, 21, pink), (38, 125, 264, 288, 21, pink), (135, 250, 268, 292, 21, pink), (165, 220, 20, 46, 12, lgrey)): blk(b, *a[:4], a[4], a[5], o=O, fl=3.4)
b.build(cBg)
bpy.data.objects['ContextMain'].hide_render = True; bpy.data.objects['ContextMain'].hide_viewport = True  # replaced in true world coords by campus_e.py
# generic filler blocks further out (NOT surveyed) – instanced
proto = []
for i, (w, d, h, mt) in enumerate(((60, 13, 18, lgrey), (72, 13, 18, beige), (46, 14, 24, lgrey), (30, 20, 36, beige), (40, 24, 14, lgrey), (26, 18, 60, beige), (64, 12, 15, pink))): m = MB('Filler%d' % i); blk(m, -w / 2, w / 2, -d / 2, d / 2, h, mt, fl=3.1); o = m.build(cBg, (0, 0, -500)); proto.append(o.data); o.hide_render = True
def traced(x, y): return (-318 < x < 338 and -545 < y < 246) or (-255 < x - O[0] < 270 and -205 < y - O[1] < 310)
FAR = []
for ix in range(-34, 40):
    for iy in range(-52, 60):
        x, y_ = ix * 84 + RNG.normal(0, 4), iy * 38 + RNG.normal(0, 2); d = min(math.hypot(x, y_), math.hypot(x - O[0], y_ - O[1]))
        if traced(x, y_) or traced(x - 40, y_) or traced(x + 40, y_) or abs(y_ - 218) < 34 or abs(x + 300) < 30 or abs(x - 305) < 36 or (abs(x - O[0] + 267) < 58 and y_ < -330) or abs(y_ - O[1] + 186) < 26 or d > 2100: continue
        FAR.append((x, y_))
        if RNG.random() < .22: continue
        i = RNG.choice(7, p=(.27, .22, .14, .07, .12, .05, .13)); inst(proto[i], cBg, x, y_, 0, 1, rz=RNG.normal(0, .01), sc=(1, 1, RNG.uniform(.85, 1.2)))
# hills to the north and west (Mangshan / Yanshan foothills, schematic)
hm = MB('Hills'); hmat = mat_plain('HillGreen', (.055, .075, .045), .95, var=.4, scale=.012)
nx, ny = 150, 26; th = np.linspace(math.radians(20), math.radians(205), nx); rr = np.linspace(3300, 7200, ny); ph = RNG.uniform(0, 6.28, 14)
Z = lambda i, j: max(0., (math.sin(math.pi * j / (ny - 1)) ** .8) * (120 + 75 * math.sin(th[i] * 3.1 + ph[0]) + 60 * math.sin(th[i] * 7.7 + ph[1] + j * .15) + 30 * math.sin(th[i] * 19 + ph[2] + j * .5) + 16 * math.sin(th[i] * 41 + ph[3] + j * .9)) * min(1, i / 12, (nx - 1 - i) / 12))
vp = [[(rr[j] * math.cos(th[i]), rr[j] * math.sin(th[i]), Z(i, j) - 4) for j in range(ny)] for i in range(nx)]
for i in range(nx - 1):
    for j in range(ny - 1): hm.face([vp[i][j], vp[i][j + 1], vp[i + 1][j + 1], vp[i + 1][j]], hmat)
hm.build(cBg, smooth=True)

# ---------------------------------------------------------------- 05 vegetation
q = float(os.environ.get('VEG', '1')); n = lambda v: int(v * q)
GK = [make_tree('Ginkgo%d' % i, 'ginkgo', 11 + i, h, r, 1.9, n(75000), .125, bark, Lg, cVeg) for i, (h, r) in enumerate(((11, 3.1), (12.5, 3.4), (9.5, 2.8)))]
GG = [make_tree('GinkgoGreen%d' % i, 'ginkgo', 31 + i, h, r, 2.1, n(85000), .13, bark, Lgn, cVeg) for i, (h, r) in enumerate(((13, 3.6), (15, 3.9)))]
BR = [make_tree('Broad%d' % i, 'broad', 51 + i, h, r, 2.8, n(70000), .17, bark, Lb, cVeg) for i, (h, r) in enumerate(((14, 5.2), (16, 5.6), (12, 4.8)))]
RU = [make_tree('Rust%d' % i, 'broad', 71 + i, h, r, 3.0, n(48000), .15, bark, Lr, cVeg) for i, (h, r) in enumerate(((12, 2.9), (14, 3.1)))]
CO = [make_tree('Conifer%d' % i, 'cone', 91 + i, h, r, .7, n(48000), .17, bark, Lc, cVeg) for i, (h, r) in enumerate(((9, 3.0), (11, 3.3), (7, 2.6)))]
SH = [make_tree('Shrub%d' % i, 'broad', 171 + i, 1.55, .72, .10, n(9000), .052, bark, Lbx, cVeg) for i in range(3)]
BU = [make_bush('Bush%d' % i, 7 + i, n(22000), .032, Lbx) for i in range(2)]; HE = make_bush('HedgeUnit', 17, n(16000), .05, Lbx, True); FL = make_bush('FlowerUnit', 18, n(4500), .09, Lfl, True)
GP = [make_grass('GrassPatch%d' % i, 3 + i, n(9000), 2.0, .075, gr) for i in range(3)]
pick = lambda a: a[int(RNG.integers(len(a)))]
def tree(kind, x, y_, s=1.): inst(pick(kind), cVeg, x, y_, -.05, s * RNG.uniform(.86, 1.12))
def hedge(x0, x1, y0, y1, h, o=(0, 0), me=None):
    nx_, ny_ = max(1, round((x1 - x0) / 1.2)), max(1, round((y1 - y0) / 1.2)); a, b_ = (x1 - x0) / nx_, (y1 - y0) / ny_
    for i in range(nx_):
        for j in range(ny_): inst(me or HE, cVeg, x0 + a * (i + .5) + o[0], y0 + b_ * (j + .5) + o[1], 0, 1, rz=0, sc=(a, b_, h * RNG.uniform(.95, 1.05)))
occ = []
def scatter(x0, x1, y0, y1, dens, kinds, o=(0, 0), mind=4.6, occl=occ, roads=(), s=1.):
    pts = []; m = int((x1 - x0) * (y1 - y0) * dens)
    for _ in range(m * 6):
        if len(pts) >= m: break
        x, y_ = RNG.uniform(x0, x1), RNG.uniform(y0, y1)
        if any(a < x < b_ and c < y_ < d for a, b_, c, d in occl) or any((x - u) ** 2 + (y_ - v) ** 2 < mind ** 2 for u, v in pts): continue
        bad = False
        for (ax, ay), (bx, by) in roads: L2 = (bx - ax) ** 2 + (by - ay) ** 2; t_ = min(1, max(0, ((x - ax) * (bx - ax) + (y_ - ay) * (by - ay)) / L2)); bad |= math.hypot(x - ax - t_ * (bx - ax), y_ - ay - t_ * (by - ay)) < 5.5
        if bad: continue
        pts.append((x, y_)); tree(kinds[int(RNG.integers(len(kinds)))], x + o[0], y_ + o[1], s)
# main precinct planting
for y_ in np.arange(-136, -56, 6.4):
    for x in (-30, -36.5, 30, 36.5): tree(GK, O[0] + x + RNG.normal(0, .4), O[1] + y_ + RNG.normal(0, .5), 1. if abs(x) < 34 else 1.1)
for y0 in range(-134, -62, 24):
    for x in (-17, 15): hedge(x, x + 2.0, y0, y0 + 18, .8, O)
for sg in (-1, 1):
    for x, y_, s_c in ((16.6, -25.2, .74), (43.0, -24.6, .70)): inst(CO[2], cVeg, O[0] + sg * x, O[1] + y_, .08, s_c)
    for x, y_, s_c in ((22, -24.5, 1.1), (26.2, -25.5, 1.25), (30.2, -24.8, 1.2), (34.4, -25.6, 1.0), (38, -24.4, .95), (48, -25.4, 1.2), (53, -24.2, 1.1)): inst(pick(SH), cVeg, O[0] + sg * x, O[1] + y_, .05, s_c * 1.05)
    for i, zt in enumerate((.95, .17, -.62, -1.42)):
        for k in range(6): inst(pick(SH), cVeg, O[0] + sg * (10.9 + .52 * k), O[1] - 15.5 - 1.87 * i + RNG.uniform(-.3, .3), MG + zt - .02, RNG.uniform(.42, .74))
    for i, zt in enumerate((.55, -.35, -1.25)): [inst(pick(SH), cVeg, O[0] + sg * (47.6 + 1.75 * i + .55 * k), O[1] + y_, MG + zt - .02, RNG.uniform(.45, .65)) for y_ in (-10.75, -7.65) for k in range(2)]
    [inst(pick(GP), cVeg, O[0] + sg * x, O[1] + y_, .08, 1, rz=0, sc=(1, 1, .8)) for x in np.arange(15.1, 57.5, 2) for y_ in np.arange(-29, -20, 2)]
mo = [(-80, -25, -94, -70), (-114, -60, -40, 45), (-112, -70, -135, -96), (92, 146, -48, 20), (33, 64, 20, 85), (163, 222, 18, 48), (-60, 66, -20, 60), (58, 102, -60, 82)]
scatter(46, 205, -138, -68, .021, [GK, GK, GK, GK, CO, CO, RU], O, occl=mo, s=.8); [tree(GK, O[0] + x + RNG.normal(0, .6), O[1] + y_ + RNG.normal(0, .8), .95) for x in (83, 90, 97) for y_ in np.arange(-56, 16, 5.6)]; [inst(pick(CO), cVeg, O[0] + x, O[1] + y_, 0, z) for x, y_, z in ()]; scatter(68, 160, -46, 116, .013, [GK, RU, CO, GK], O, occl=mo); scatter(-114, -44, -136, -44, .012, [CO, GK, BR], O, occl=mo); scatter(-110, 160, 88, 120, .017, [RU, BR, GK], O, occl=mo)
scatter(-52, 66, -170, -146, .004, [GK], O, occl=[(-24, 30, -172, -140)])
for y_ in np.arange(-560, 262, 9):
    for x in (-243, -292): tree(BR, O[0] + x, O[1] + y_)
for x in np.arange(-400, 500, 9): tree(BR, O[0] + x - 60, O[1] - 170); tree(BR, O[0] + x - 60, O[1] - 203)
for x in np.arange(-120, 205, 7.5): tree(BR, O[0] + x, O[1] + 143, .85)
CR = [make_row('CityRow%d' % i, 131 + i, 8, 9., n(420), 1.15, bark, m_) for i, m_ in enumerate((Lb, Lb, Lr, Lgn, Lb))]
for x, y_ in FAR:
    if RNG.random() < .85: inst(CR[int(RNG.integers(5))], cVeg, x + RNG.normal(0, 6), y_ + 15, 0, 1, rz=0, sc=(1, 1, RNG.uniform(.8, 1.15)))
    if RNG.random() < .55: inst(CR[int(RNG.integers(5))], cVeg, x + RNG.normal(0, 6), y_ - 13, 0, 1, rz=0, sc=(1, 1, RNG.uniform(.7, 1.0)))
gs = lambda x0, x1, y0, y1, z=0., o=(0, 0): [inst(pick(GP), cVeg, x + o[0], y_ + o[1], z, 1, rz=int(RNG.integers(4)) * math.pi / 2, sc=(1, 1, RNG.uniform(.8, 1.2))) for x in np.arange(x0 + 1, x1, 2) for y_ in np.arange(y0 + 1, y1, 2)]
Llt = mat_leaf('LeafFallen', (.12, .065, .018), (.44, .275, .045), .1); LT = [make_litter('LitterPatch%d' % i, 23 + i, n(200), 2.0, .058, Llt) for i in range(3)]
def litter_area(x0, x1, y0, y1, z=0., o=(0, 0), d=1.):
    for x in np.arange(x0 + 1, x1, 2):
        for y_ in np.arange(y0 + 1, y1, 2):
            if RNG.random() < d: inst(pick(LT), cVeg, x + o[0], y_ + o[1], z, 1, rz=int(RNG.integers(4)) * math.pi / 2, sc=(1, 1, 1))
litter_area(-42, -26, -138, -56, .0, O, .9); litter_area(26, 42, -138, -56, .0, O, .9); litter_area(44, 90, -138, -60, -.04, O)
def hedge_line(a, b, w, h, me=None):
    a, b = np.array(a, float), np.array(b, float); L_ = np.linalg.norm(b - a); m = max(1, round(L_ / 1.2)); r_ = math.atan2(*(b - a)[::-1])
    for i in range(m): c = a + (b - a) * (i + .5) / m; inst(me or HE, cVeg, c[0], c[1], 0, 1, rz=r_, sc=(L_ / m, w, h * RNG.uniform(.92, 1.08)))
PW_ = MB('PlanterWalls'); concw = mat_tile('PlanterConcrete', (.255, .238, .212), (.232, .218, .195), (.08, .072, .062), 3.1, 2.3, .010, .8, streak=.22, blotch=.30, speck=.12, relief=.5)
for sg in (-1, 1):
    an = np.linspace(math.radians(15), math.radians(37), 8)
    for u, v in zip(an, an[1:]): hedge_line((sg * 53.2 * math.sin(u), cy - 53.2 * math.cos(u)), (sg * 53.2 * math.sin(v), cy - 53.2 * math.cos(v)), 1.3, 1.25)
    def planter(p, q_, dep, h_, hh):      # outer face runs p -> q_, outward on the right; h_ above the lawn
        p, q_ = [(sg * k_[0], k_[1]) for k_ in (p, q_)][::sg]; P, n_ = line(p, q_); pbox(PW_, P, 0, n_, -.2, h_, -dep, 0, concw); PW_.box(.14, n_ - .14, -dep + .14, -.14, h_ - .08, h_ + .01, soil, X=lambda x, y, z: P(x, z, y)); stain(PW_, P, 0, n_, h_, h_ * .95, stC, d=.004); stain(PW_, P, 0, n_, .35, .35, spl, d=.005)
        m = max(1, round((n_ - .3) / 1.2)); r_ = math.atan2(P(1, 0, 0)[1] - P(0, 0, 0)[1], P(1, 0, 0)[0] - P(0, 0, 0)[0])
        for i in range(m): c = P(.15 + (n_ - .3) * (i + .5) / m, h_ - .06, -dep / 2); inst(HE, cVeg, *c, 1, rz=r_, sc=((n_ - .3) / m, dep - .28, hh * RNG.uniform(.9, 1.1)))
    for dep, d1, h_, hh, spans in ((1.3, 3.3, 1.46, .72, ((8.0, 24.6), (24.7, 40.4), (40.5, 54.1))), (1.5, 4.8, .74, .60, ((10.2, 20.6), (24.6, 33.6), (36.4, 52.0))), (1.6, 9.4, .42, .55, ((11.5, 22.5), (26., 38.5), (42., 55.)))):
        for u, v in spans: planter(xy(u, d1), xy(v, d1), dep, h_, hh)
    planter(xy(54.1, 2.0), xy(54.1, -3.2), 1.3, 1.46, .72); planter(xy(54.1, -10.4), xy(54.1, -14.6), 1.3, 1.46, .72)
    for i in range(2, 9): t_ = i / 8; inst(pick(BU), cVeg, sg * (33 + 33 * t_) + RNG.normal(0, .6), -46 + 40 * t_ + RNG.normal(0, .8), 0, RNG.uniform(1.4, 2.3))
PW_.build(cSite)
LS = [make_litter('LeafSparse%d' % i, 43 + i, n(q), 2.0, .056, Llt) for i, q in enumerate((5, 9, 16, 34))]
def leaves(x0, x1, y0, y1, z, o=(0, 0), d=.5, ok=lambda x, y: True):
    for x in np.arange(x0 + 1, x1, 2):
        for y_ in np.arange(y0 + 1, y1, 2):
            if RNG.random() < d and ok(x, y_): inst(pick(LS), cVeg, x + o[0], y_ + o[1], z, 1, rz=RNG.uniform(0, 6.28), sc=(1, 1, 1))
leaves(-30, 30, -64, -30, 1.405, d=.75, ok=lambda x, y: R + 1.6 < math.hypot(x, y - cy) < 47.2 and abs(math.atan2(x, cy - y)) < .60); leaves(-34, 34, -14.6, -9, MG + .003, O, .55); leaves(-60, 60, -56, -31, .004, O, .5); leaves(-26, 26, -112, -70, .004, O, .45)
bl_, st_ = mat_plain('BikeBlack', (.015, .015, .016), .5), silver; BK = []
for i, c_ in enumerate(((.62, .40, .02), (.05, .22, .42), (.45, .46, .45), (.03, .03, .035))): m = MB('Bicycle%d' % i); bicycle(m, lambda a, b, c: (a, b, c), mat_plain('BikePaint%d' % i, c_, .3, .1, coat=.6), bl_, st_); o = m.build(cSite, (0, 0, -300)); BK.append(o.data); o.hide_render = True
def bikes(x, y, ang, n_, pitch=.62, z=0.):
    for i in range(n_):
        if RNG.random() < .12: continue
        px = i * pitch + RNG.normal(0, .05); o = inst(pick(BK), cSite, x + px * math.cos(ang), y + px * math.sin(ang), z, 1, rz=ang + math.pi / 2 + .25 + RNG.normal(0, .07), sc=(1 / SF,) * 3); o.rotation_euler[0] = .10 + RNG.normal(0, .02)
bikes(46.4, -42.1, .765, 11); bikes(-46.8, -39.2, -.905, 9)
gs(42, 80, -138, -60, -.05, O)

# ---------------------------------------------------------------- 07-09 library campus in true metres (own collections, not scaled)
from types import SimpleNamespace
def look(name, p, t, lens, size=(1600, 900), true=False):
    from mathutils import Vector
    cd = bpy.data.cameras.new(name); ob = bpy.data.objects.new(name, cd); cCam.objects.link(ob); cd.lens = lens; cd.clip_end = 20000; ob.location = p; ob.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); ob['size'] = list(size); return ob
cCam = C('06_Cameras'); cCB = C('07_CampusBuildings')
ENV = SimpleNamespace(**{k_: v for k_, v in globals().items() if not k_.startswith('__')}); CAMP = campus_b.build_all(ENV, cCB); print('campus buildings %.0fs' % (time.time() - T0)); NEW = campus_s.build_site(ENV, CAMP); print('campus site %.0fs' % (time.time() - T0))

# ---------------------------------------------------------------- light, camera, render settings
w = bpy.data.worlds.new('Sky'); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(x for x in nt.nodes if x.type == 'BACKGROUND')
sk = nt.nodes.new('ShaderNodeTexSky'); sk.sky_type = 'MULTIPLE_SCATTERING'; sk.sun_elevation = math.radians(33); sk.sun_rotation = math.radians(205); sk.sun_intensity = 1.; sk.sun_size = math.radians(.6); sk.altitude = 60
for a, v in (('air_density', 1.), ('aerosol_density', 3.5), ('ozone_density', 1.2)):
    if hasattr(sk, a): setattr(sk, a, v)
nt.links.new(sk.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .10
S.render.engine = 'CYCLES'; cy_ = S.cycles; cy_.device = 'GPU'; cy_.samples = 96; cy_.use_denoising = True; cy_.denoiser = 'OPENIMAGEDENOISE'; cy_.max_bounces = 8; cy_.diffuse_bounces = 4; cy_.glossy_bounces = 3; cy_.transparent_max_bounces = 14; cy_.sample_clamp_indirect = 6
S.render.resolution_x, S.render.resolution_y = 1600, 900; S.view_settings.view_transform = 'Khronos PBR Neutral'; S.view_settings.exposure = -.3; add_haze((.55, .66, .80), 8000., .62); S.render.use_persistent_data = False
def solved_cam(name, c, size, o=(0, 0, 0), zfix=None):
    """camera recovered from the reference photo (same model as solve_heights.py)"""
    from mathutils import Matrix
    x, y_, z, ya, pi_, ro, f = c; f *= 1000; cy2, sy, cp, sp, cr, sr = math.cos(ya), math.sin(ya), math.cos(pi_), math.sin(pi_), math.cos(ro), math.sin(ro)
    Fw = np.array([sy * cp, cy2 * cp, sp]); Rt = np.array([cy2, -sy, 0]); U = np.cross(Rt, Fw); Rt, U = cr * Rt + sr * U, -sr * Rt + cr * U
    cd = bpy.data.cameras.new(name); ob = bpy.data.objects.new(name, cd); cCam.objects.link(ob); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; cd.lens = f / size[0] * 36; cd.clip_end = 20000
    m = Matrix([[*(float(v) for v in (Rt[i], U[i], -Fw[i])), (x, y_, z)[i] + o[i]] for i in range(3)] + [[0, 0, 0, 1]]); ob.matrix_world = m; ob['size'] = list(size); return ob
for k_, v in D['lib']['cams'].items(): solved_cam('Match_' + k_, v['cam'], v['size'])
for k_, v in D['main']['cams'].items(): solved_cam('Match_' + k_, v['cam'], v['size'], (*MO, MG))
look('Aerial_Library', (-95, -215, 92), (6, -20, 12), 30); look('Hero_Library', (17.5, -112.5, 1.7), (.5, -30, 13.5), 24); look('Aerial_Main', (O[0] + 118, O[1] - 150, 62), (O[0] - 2, O[1] + 2, 17), 32); look('Overview', (60, -1090, 310), (345, -340, 0), 27); look('Hero_Main', (O[0] - 9, O[1] - 88, 1.7), (O[0] + 1.5, O[1], 20.5), 22)
ZL_ = 1.4 + 1.62; ZM = MG + 1.62
look('Close_LibEntrance', (8.6, -68.8, 1.62), (-1.4, -43, 6.6), 25); look('Close_LibDoor', (4.6, -55.0, ZL_), (-1.6, -43, 3.7), 25); look('Close_LibWall', (13.5, -57.5, ZL_), (18.6, -36, 9.6), 33); look('Close_LibWing', (43, -58, 1.7), (39.5, -20, 9.8), 30)
look('Close_MainEntrance', (O[0] + 8.5, O[1] - 35, 1.7), (O[0] - .6, O[1], 8.2), 25); look('Close_MainDoor', (O[0] + 4.2, O[1] - 12.6, ZM), (O[0] - 1.4, O[1], MG + 2.7), 24); look('Close_MainFacade', (O[0] + 27.5, O[1] - 16.5, ZM), (O[0] + 17.5, O[1], MG + 11), 26); look('Close_Monument', (O[0] - 15.6, O[1] - 110.5, 1.6), (O[0] - 4.2, O[1] - 94.4, 5.35), 36)
for k_, v in (('Close_MainDoor', .5), ('Close_LibDoor', .15), ('Close_MainFacade', -.1), ('Close_LibWing', -.15)): bpy.data.objects[k_]['ev'] = v      # exposure compensation, as a camera would meter it
from mathutils import Matrix
TM = Matrix.Translation((O[0], O[1], 0)) @ Matrix.Rotation(PHI, 4, 'Z') @ Matrix.Translation((-O[0], -O[1], 0)); bpy.context.view_layer.update()
near = lambda o: math.hypot(o.matrix_world.translation.x - O[0], o.matrix_world.translation.y - O[1]) < min(640, math.hypot(o.matrix_world.translation.x, o.matrix_world.translation.y))
for o in list(cMain.objects) + [o for o in cVeg.objects if near(o)] + [bpy.data.objects['ContextMain']] + [o for o in cSite.objects if o.name.startswith('Car') and o.data.vertices[0].co.y < -450] + [o for o in cCam.objects if near(o) and not o.name.startswith('Campus_')]: o.matrix_world = TM @ o.matrix_world
bpy.context.view_layer.update()
for c_ in (cLib, cMain, cSite, cBg, cVeg):      # old units -> true metres
    for o in c_.objects: o.matrix_world = Matrix.Scale(SF, 4) @ Matrix.Translation((0, 0, DZ if c_ is cLib else 0.)) @ o.matrix_world
for o in cCam.objects:
    if not o.name.startswith('Campus_'): o.location = o.location * SF
for o in list(cVeg.objects) + list(NEW['veg'].objects): o.display_type = 'BOUNDS'
for c_ in cCam.objects: c_.data.display_size = 4
n_ = campus_n.lower([cSite, cBg, cVeg, cCB, NEW['site'], NEW['veg']], rigid=(cCB.name,), skip=('Hills',)); print('north ground lowered: %d objects' % n_)
# post-transform cleanup of legacy 05_Vegetation / 03_Site items inside true-metre modules (zero RNG impact)
import campus_e as _ce
from campus_b import inside as _inside, rc as _rc, inset as _inset
_e_keep = [*[_inset(f, -1.6) for f in _ce.FOOT], _rc(_ce.WEST_LOT[0] - 2.0, _ce.WEST_LOT[1] + 2.0, _ce.WEST_LOT[2] - 2.0, _ce.WEST_LOT[3] + 2.0), _rc(413.0, 440.0, -643.0, -612.5), _rc(469.5, 480.5, -685.0, -668.0)]
_se_bad = ((221.4, -321.4), (221.5, -329.0), (222.0, -351.9), (29.1, 158.1))
_rm = 0
for _col in (cVeg, NEW['veg']):
    for _o in list(_col.objects):
        if _o.type == 'MESH':
            _p = _o.matrix_world.translation[:2]
            if (_col is cVeg and any(_inside(_p, _b) for _b in _e_keep)) or any(math.dist(_p, _q) < 1.0 for _q in _se_bad): bpy.data.objects.remove(_o); _rm += 1
for _o in list(cSite.objects):
    if _o.type == 'MESH' and _o.data.name.startswith('Bicycle') and any(_inside(_o.matrix_world.translation[:2], _f) for _f in _ce.FOOT): bpy.data.objects.remove(_o); _rm += 1
for _c in (cSite, NEW['site']):      # no bicycles or cars in the view of the Shen Kuo garden (user request)
    for _o in list(_c.objects):
        if _o.type == 'MESH' and _o.data.name.startswith(('Bicycle', 'Auto')) and not _o.hide_render and 36 < _o.matrix_world.translation.x < 58 and -46 < _o.matrix_world.translation.y < -28: bpy.data.objects.remove(_o); _rm += 1
import campus_g5; campus_g5.clear_east((cVeg, cSite, NEW['veg'], NEW['site']))
_ce.campus_e2.clear_east((cVeg, cBg, NEW['veg']))
import campus_ws; campus_ws.clear()
import campus_rd; campus_rd.clear((cVeg,)); import campus_gd; campus_gd.clear((cVeg,))
if _rm: print('post-transform legacy cleanup removed: %d objects' % _rm)
for o in cCam.objects:      # cameras solved against the library follow its datum, eye-level cameras follow the ground
    if o.name[6:] in D['lib']['cams']: o.matrix_world = Matrix.Translation((0, 0, DZ * SF)) @ o.matrix_world
    elif not o.name.startswith('Match_') and o.matrix_world.translation.z < 12: o.matrix_world = Matrix.Translation((0, 0, campus_n.dz(*o.matrix_world.translation[:2]))) @ o.matrix_world
o = bpy.data.objects['Close_Monument']; bpy.data.objects.remove(o); look('Close_Monument', (489.6, -583.2, 1.6), (476.8, -572.4, 4.9), 22)      # true metres: bow from the south-east, as in p00_11
look('Campus_Monument', (475.5, -625., 13.), (471.6, -572.7, 6.6), 44, (1500, 1000))      # whole length from the south, as in the user photo
import campus_x; campus_x.build(ENV, ENV.protos, look)      # off-campus dormitories: last, on finished ground
import campus_t5; O = campus_t5.shift(ENV, NEW, ['Match_' + k_ for k_ in D['main']['cams']] + ['Close_MainEntrance', 'Close_MainDoor', 'Close_MainFacade', 'Hero_Main', 'Aerial_Main', 'Campus_EastSouthGate', 'Campus_Teach5Rear', 'Campus_EastHuicai7E']); campus_t5.build(ENV, O, SF, (NEW['site'], NEW['veg']), look)      # planting beds in front of teaching building 5
import campus_d2; campus_d2.build(ENV, CAMP, (cVeg, cSite, NEW['veg'], NEW['site']))      # dormitory 2, trees on the fence
import campus_d3; campus_d3.build(ENV, CAMP, (cVeg, cSite, NEW['veg'], NEW['site']), NEW['site'])      # gymnasium, junction at the School of Science, shops in the north-west corner
import campus_d4; campus_d4.build(ENV, CAMP, (cVeg, cSite, NEW['veg'], NEW['site']), NEW['site'], NEW['veg'])      # west road and swimmer, 《青春》, monument crew, student centre glazing, training centre, hall A, roof sign of tower B
import campus_d5; campus_d5.build(ENV, CAMP, (cVeg, cSite, NEW['veg'], NEW['site']), NEW['site'], NEW['veg'])      # straight Kangshan road, housing area in the south-east, east campus ground, Huicai position, missing doors, aprons, plants off the roads
S.camera = bpy.data.objects['Hero_Library']
out = os.path.join(ROOT, 'cup_campus_sample.blend'); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print('BUILT %.0fs objects %d meshes %d faces(unique) %d' % (time.time() - T0, len(bpy.data.objects), len(bpy.data.meshes), sum(len(m.polygons) for m in bpy.data.meshes)))
