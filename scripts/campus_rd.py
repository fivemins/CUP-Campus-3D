# Roads corrected against the Esri images (2024-01-18, 2025-04-24; ground = image + (1.5, 2)) and the plan view of the official map (which roads meet where). TRUE metres.
# campus_s.ROADS keeps the old lines because the planting draws its random numbers along them; only the surfaces and kerbs use the lines below.
# 推测: exact widths under the trees, the curve of the outer road between the substation and teaching building 2, the paths south of the international centre.
import bpy, math, numpy as np
from kit2 import *
from campus_b import inside, inset
GEO = dict(
    west=[[(-42.4, -246), (-42.4, -120), (-44.2, -109), (-50.5, -99.5), (-60.5, -84.5), (-73.5, -70), (-84, -59.5)]],      # along the north-east side of the gymnasium; it used to cut through the trees and through dormitory 3
    gymroad=[[(-112.6, -283), (-112.6, -140), (-124.5, -120), (-126, -98), (-117, -83), (-98, -69), (-84, -59.5)], [(-73.5, -70), (-64, -60), (-47, -44.5), (-41, -39.5)]],      # the lane beside the lawn runs straight on to the road along the gymnasium
    scienceB=[[(-80, 3.5), (-92, 13), (-104, 18.7), (-244, 18.7)]],
    # round the library: straight roads parallel to its south sides, meeting the others in crossings at the west and east corners (four images and the official plan); it used to be a smooth curve
    ringW=[[(-13, -65), (-24, -60.5), (-32, -52.5), (-40.5, -42), (-47, -33), (-67, -11.5), (-80, 3.5)], [(-73, -4.5), (-65.5, 9), (-59.5, 23), (-53, 46), (-42, 64), (-27, 76)]],
    ringE=[[(13, -65), (24, -60.5), (32, -52.5), (40.5, -42), (47, -33), (67, -11.5), (77, 0), (86.5, 4.5)], [(73, -4.5), (58.6, 20), (49, 30.5), (31, 51), (27.5, 62), (27, 76)]],
    eastlink=[[(43.5, -38), (57, -53), (70.5, -66)]],
    staff=[[(86.5, 4.5), (140, 4.5), (180, 2), (234, 1)]],
    chem=[[(121.5, 4.5), (114.5, 18), (104.5, 33), (88, 50), (85, 57), (104, 76), (110, 85.75)]],
    east=[[(38.2, -246), (38.2, -113), (42, -97), (60, -77), (80, -57), (104, -44), (128, -35), (160, -33), (201, -33)]])
# side roads of the south plaza as drawn: symmetric to the axis in all four images. GEO keeps the older lines because the planting along them draws random numbers
SURF = {**GEO, 'west': [[(-34.2, -246), (-34.2, -210), (-42.4, -178), *GEO['west'][0][1:]]], 'east': [[(34.2, -246), (34.2, -210), (38.2, -180), *GEO['east'][0][1:]]]}
NEW = [      # name, line, width
    ('outer', [(88, -53), (86.5, -28), (86.5, -3), (80, 12), (69, 27), (59.5, 40), (57, 48)], 5.6), ('intl', [(-86.5, 8), (-86.5, -50), (-84, -59.5)], 4.4), ('plazaSW', [(-17.5, -74), (-20, -83), (-34.5, -97.5), (-44, -109)], 4.6), ('plazaSE', [(17.5, -74), (20, -83), (34.5, -97.5), (39.5, -105)], 4.6),
    ('intlS', [(-190, -57.6), (-150, -58.8), (-128, -62.3), (-88, -62.3)], 4.2), ('gymNW', [(-125.6, -98), (-136, -84), (-142, -70), (-143, -59.5)], 4.0), ('shops', [(-199, 21), (-199, 145)], 4.6)]
rc = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]
# 中石路: straight, 9 m wide, turned 1.35 deg against the campus axes; kerbs and walls read where the sun falls between the trees (images 2022-06-29, 2024-01-18, 2025-04-24, 2026-08-05 at x = -170, 0, 65, 140)
SY = lambda x: -290.3 + .0235 * x      # centre line
WN = lambda x: float(np.interp(x, (-240, 22, 101, 110, 199, 204.5, 236), (-281.5, -281.5, -278.3, -278., -275.5, -275.4, -274.7)))      # wall on the north side
WS = lambda x: SY(x) - 9.8      # wall on the south side
SGATES = ((-205.5, -188.5), (-64., -54.), (64.6, 74.4))      # vehicle entrances on the south side
PLANT = ('CG', 'CB', 'CP', 'CC', 'CM')


def lines():
    import campus_s as cs
    W = {n: w for n, p, w, m, k in cs.ROADS}; return [(cs.resample(cs.fillet(q, 11.), 1.5)[0], W[k]) for k, qs in GEO.items() for q in qs] + [(cs.resample(cs.fillet(q, 11.), 1.5)[0], w) for n, q, w in NEW]


def finish(E, cS, cV, foot, inopen):
    """clear the new carriageways, plant the strips of the old ones, move the lamps"""
    import campus_s as cs, campus_ne, campus_t, campus_pe; r = np.random.default_rng(5150); L = lines(); G = {**campus_t.GEO, **campus_ne.GEO, **campus_pe.GEO, **GEO}
    A = L + [(cs.resample(cs.fillet(q, 11.), 1.5)[0], w) for n, p, w, m, k in cs.ROADS if m == 'a' for q in G.get(n, [p]) if n not in GEO]; old = [(cs.resample(cs.fillet(p, 11.), 1.5)[0], w) for n, p, w, m, k in cs.ROADS if n in GEO]
    gap = lambda p, S: min(cs.dist(np.array(p), Q) - w / 2 for Q, w in S); lamp = bpy.data.meshes['LampStreet']; n = m = 0; ob = [o for c in (cS, cV) for o in c.objects if o.type == 'MESH' and o.data.users > 1]
    for o in ob:
        p, k = o.location[:2], o.data.name; g = gap(p, L)
        if o.name in cV.objects and -194 < p[0] < -116 and 21 < p[1] < 27.2: g = -1.      # manoeuvring strip of the car park
        if g < (1.3 if k[:2] in PLANT else .95 if k.startswith('Hedge') else .35 if o.name in cV.objects or k.startswith(('Lamp', 'Bin', 'Bench', 'Bicycle')) else -9.) and not k.startswith('Litter'): bpy.data.objects.remove(o); n += 1
        elif o.data is lamp and gap(p, old) < 2.6 and gap(p, A) > 3.2: bpy.data.objects.remove(o); m += 1
    tr = [o.location[:2] for o in cV.objects if o.type == 'MESH' and o.data.name[:2] in PLANT]; free = lambda p, d: gap(p, A) > d and not inopen(p) and not any(inside(p, inset(f, -2.4)) for f in foot); add = 0
    for Q, w in old:      # abandoned strips
        for i in range(0, len(Q) - 1):
            N = np.array([Q[i + 1][1] - Q[i][1], Q[i][0] - Q[i + 1][0]]); N /= np.linalg.norm(N) + 1e-9
            for s in np.arange(-w / 2, w / 2 + .1, 1.5):
                p = Q[i] + N * s
                if free(p, .9): inst(E.GP[int(r.integers(len(E.GP)))], cV, *p, -.06, 1, rz=int(r.integers(4)) * math.pi / 2, sc=(.8, .8, float(r.uniform(.75, 1.15))))
            p = Q[i] + N * r.uniform(-1.6, 1.6)
            if i % 3 == 0 and free(p, 2.3) and not inside(p, [(-50, -56), (-92, -72), (-72, -104)]) and all(math.dist(p, q) > 4.8 for q in tr): K = E.protos[('PL', 'GG', 'BR', 'GK')[int(r.integers(4))]]; inst(K[int(r.integers(len(K)))], cV, *p, -.05, float(r.uniform(.8, 1.05)), rz=float(r.uniform(0, 6.28))); tr.append(tuple(p)); add += 1
            elif i % 3 == 1 and free(p, 1.2): inst(E.BU[int(r.integers(len(E.BU)))], cV, *p, 0, float(r.uniform(.8, 1.4)), rz=float(r.uniform(0, 6.28)))
    lp = [o.location[:2] for o in cS.objects if o.type == 'MESH' and o.data is lamp]
    for Q, w in L:
        N, T = cs.normals(Q)
        for i in range(8, len(Q) - 4, 18):
            for sg in (1, -1):
                p = Q[i] + N[i] * sg * (w / 2 + .9)
                if gap(p, A) > .6 and not inopen(p) and not any(inside(p, inset(f, -1.)) for f in foot) and all(math.dist(p, q) > 20 for q in lp) and all(math.dist(p, q) > 1.7 for q in tr): d = -N[i] * sg; inst(lamp, cS, *p, -.05, 1, rz=math.atan2(d[1], d[0]), sc=(1, 1, 1)); lp.append(tuple(p)); break
    south(cS, cV); e = east(E, cS, cV)
    print('campus_rd: %d trees planted, %d plants taken off the courts in the east campus' % e)
    print('campus_rd: %d things cleared from new roads, %d lamps of old roads, %d trees on old strips' % (n, m, add), flush=True)


def south(cS, cV):
    """street trees of 中石路 were drawn along the old line (random stream): move them to the new kerb and wall, clear the carriageway and the walls"""
    k = n = 0; tr = {o: tuple(o.location[:2]) for o in cV.objects if o.type == 'MESH' and o.data.name[:2] in PLANT and -248 < o.location.x < 242 and -312 < o.location.y < -262}
    for o in [o for c in (cS, cV) for o in c.objects if o.type == 'MESH' and o.data.users > 1]:
        x, y = o.location[:2]; y0 = y; t = o.data.name[:2] in PLANT
        if not (-246 < x < 240 and -307 < y < -270): continue
        if t and abs(y + 299.5) < 1.3: y = SY(x) - 5.6 + .3 * (y + 299.5); o.location.y = y; k += 1
        elif t and x > 22 and abs(y + 280) < 1.2: y += WN(x) + 281.5; o.location.y = y; k += 1
        close = y != y0 and any(q is not o and math.dist((x, y), p) < 1.6 for q, p in tr.items()); tr[o] = (x, y) if t else (0, 0)
        gate = y < SY(x) and any(a - 1.2 < x < b + 1.2 for a, b in SGATES)
        if abs(y - SY(x)) < 5. or gate or close or min(abs(y - WN(x)), abs(y - WS(x))) < (.7 if t else .45): tr.pop(o); bpy.data.objects.remove(o); n += 1
    print('campus_rd: %d street trees of the south road moved, %d things cleared' % (k, n))


# trees of the east campus seen on the image of 2025-04-24 (ground = image - 2.5 both ways): offices, both sides of canteen 3, ends of the dormitory rows, west wall
EAST = [(299.5, -307), (298, -321), (297, -334), (299, -347), (341, -338), (346, -335), (350, -341), (344, -349), (370, -337), (371, -350), (328, -397), (337, -398), (347, -396), (356, -388), (311, -399), (316, -340), (313, -334)] + [(x, y) for x in (484.5, 491.5) for y in range(-410, -341, 11)] + [(425.8 + 3.6, y) for y in range(-392, -300, 13)] + [(672.8, y) for y in range(-408, -290, 14)] + [(583.4, y) for y in (-398, -385, -350, -340, -304, -297)] + [(x, -326.) for x in (512, 528, 545, 598, 615, 632, 660)] + [(x, -377.) for x in (512, 530, 548, 595, 612, 630, 658)] + [(280.8, y) for y in range(-405, -290, 9)] + [(541 + 5 * (i % 2), -486. - 9 * i) for i in range(9)] + [(588 + 3.4 * (i % 2), -489. - 9.5 * i) for i in range(8)]


def back_yard(E, cS, cV):
    """behind the Fifth Teaching Building (images of 2022-06 and 2026-08, drone film 00:24.5): lawn, lane beside the hall, car park with two planted strips"""
    import kit2; r = np.random.default_rng(5151); st = kit2.RG.bit_generator.state; box = rc(417.8, 499., -509.9, -469.)
    for c in (cS, cV):
        for o in list(c.objects):
            if o.type == 'MESH' and o.data.users > 1 and inside(o.location[:2], box) and (c is cV or o.data.name[:2] in PLANT): bpy.data.objects.remove(o)
    g = kit2.MB('RD_BackYard'); W = E.paint; K = bpy.data.materials['Kerb']; beds = [(431.9, 453.7, -505.5, -475.5), (463.7, 466.7, -500., -477.), (485.9, 488.5, -500., -477.), (403.4, 420.5, -497.2, -477.)]      # 3.3 m further east than first drawn (image of 2022-06)
    g.face([(*p, .013) for p in box], E.asphalt)
    for x0, x1, y0, y1 in beds:
        g.box(x0, x1, y0, y1, -.05, .11, K, K); g.face([(*p, .125) for p in rc(x0 + .14, x1 - .14, y0 + .14, y1 - .14)], E.lawn)
    for x0, x1 in ((453.9, 458.9), (466.9, 471.9), (480.7, 485.7), (488.7, 493.7)):
        for y in np.arange(-500., -476.9, 2.55): g.face([(*p, .018) for p in rc(x0, x1, y - .05, y + .05)], W)
    g.build(cS); kit2.RG.bit_generator.state = st; n = 0
    for x, ys in ((465.2, (-497, -491, -485.5, -479.5)), (487.2, (-496, -489.5, -483)), (435.3, (-501, -492, -483)), (443.3, (-497, -480)), (450.3, (-502, -489, -479)), (407, (-492, -481)), (414, (-487,))):
        for y in ys: K_ = E.protos[('GK', 'BR', 'PL', 'GG')[int(r.integers(4))]]; inst(K_[int(r.integers(len(K_)))], cV, x + float(r.normal(0, .3)), y + float(r.normal(0, .5)), .1, float(r.uniform(.6, .85)), rz=float(r.uniform(0, 6.28))); n += 1
    A = [bpy.data.meshes['Auto%d' % i] for i in range(8) if 'Auto%d' % i in bpy.data.meshes]; Y0 = -500. + 1.275
    for x, a, ks in ((456.4, math.pi, (1, 4, 6, 8)), (469.4, math.pi, (0, 2, 3, 7)), (483.2, 0., (1, 5, 6, 8)), (491.2, math.pi, (3,))):
        for k in ks: inst(A[int(r.integers(len(A)))], cS, x, Y0 + 2.55 * k, .01, 1, rz=a, sc=(1, 1, 1))
    return n


def east(E, cS, cV):
    from campus_e2 import FOOT as F2, ROADS as R2, COURTS as C2, POND; back_yard(E, cS, cV); r = np.random.default_rng(6262); k = n = 0
    for o in list(cV.objects):
        x, y = o.location[:2]
        if C2[0] < x < C2[1] and C2[2] < y < C2[3]: bpy.data.objects.remove(o); k += 1
    tr = [tuple(o.location[:2]) for c in (cS, cV) for o in c.objects if o.type == 'MESH' and o.location.x > 270 and (o.data.name[:2] in PLANT or o.data.name.startswith(('Lamp', 'Auto', 'Bicycle')))]
    for x, y in EAST:
        x, y = x + float(r.normal(0, .6)), y + float(r.normal(0, .6))
        if any(inside((x, y), inset(f, -2.9)) for f in F2) or any(inside((x, y), inset(f, -1.)) for f in [*R2, POND]) or any(math.dist((x, y), q) < 2.4 for q in tr): continue
        K = E.protos[('PL', 'BR', 'GG', 'BR', 'GK')[int(r.integers(5))]]; inst(K[int(r.integers(len(K)))], cV, x, y, -.05, float(r.uniform(.72, .95)), rz=float(r.uniform(0, 6.28))); tr.append((x, y)); n += 1
    return n, k


def clear(cols):
    """same for the first-version vegetation, after the final scaling"""
    import campus_s as cs; L = lines(); n = 0
    for c in cols:
        for o in list(c.objects):
            if o.type == 'MESH' and o.data.users > 1 and min(cs.dist(np.array(o.matrix_world.translation[:2]), Q) - w / 2 for Q, w in L) < .3: bpy.data.objects.remove(o); n += 1
    print('campus_rd: %d first-version plants cleared' % n)
