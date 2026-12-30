# Placement check for a rectangle of the plan: plants, cars, lamps ... that float or are buried, stand inside a building, have the crown
# in a wall, or are too close together. Run it after every change of ground heights, footprints or planting.
# blender -b cup_campus_sample.blend -P scripts/tools/check_placement.py -- <x0> <x1> <y0> <y1>      e.g. 30 175 -182 -40 (canteens), 30 235 -245 -145 (tower court)
import bpy, sys, os, collections, numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import campus_t, campus_c, campus_t3, campus_z1, campus_z2, campus_e, campus_x, campus_ws, campus_d2, campus_d3, campus_d4, campus_d5, campus_e2, campus_an; from campus_b import inside
X0, X1, Y0, Y1 = map(float, sys.argv[sys.argv.index('--') + 1:][:4]); near = lambda p: X0 < p.x < X1 and Y0 < p.y < Y1
def bvh(o): w = o.matrix_world; return BVHTree.FromPolygons([w @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
def hits(o):      # bounding box touches the rectangle
    b = [o.matrix_world @ Vector(c) for c in o.bound_box]; return max(v.x for v in b) > X0 and min(v.x for v in b) < X1 and max(v.y for v in b) > Y0 and min(v.y for v in b) < Y1
names = ['CampusGround', 'ScienceJunction', 'WestRoad_New', 'E2_Roads', 'NatatoriumBed', 'IntlDorm_Apron', 'ShopYard', 'LawnKerb', 'KeySurround', 'PoolSteps', 'PoolBasin', 'LibraryCourts', 'PlanGardens', 'Z2_SouthNorthGate', 'LibraryNorthPorch', 'NorthLawn', 'PlanterWalls', 'Library', 'CampusRoads', 'Courts', 'KeySculpture', 'SloganBase', 'Ground', 'Terraces', 'TowerCourt', 'PodiumA_Front', 'PodiumC_Loggia', 'PodiumB_Arcade', 'StudentCentre', 'CampusSite', 'CanteenGround', 'Canteen1', 'Canteen2', 'Teaching3Ground', 'Z2_Ground', 'E_Ground', 'E_Courts', 'E_HealthTrack', 'E_Parking', 'Z1_PergolaWalk', 'RD_BackYard', 'Teach5Beds', 'E_SouthGate5']
mesh = [o for o in bpy.data.objects if o.type == 'MESH']; single = [o for o in mesh if o.data.users == 1 and len(o.data.polygons) and not o.hide_render]
G = [(o.name, bvh(o)) for o in single if o.name != 'Hills' and (o.name in names or any(k in o.name for k in ('Ground', 'Plaza', 'Terrace', 'Planter', 'Main', 'Walk', 'Courts', 'Track', 'Parking', 'Paths', 'Aprons', 'CityRoads', 'EastGround')))]; print('GROUND', [g[0] for g in G])
B = [bvh(o) for o in single if o.name in bpy.data.collections['07_CampusBuildings'].objects and hits(o)]; print('BUILDINGS', len(B)); F = campus_t.FOOT[:1] + campus_t.FOOT[2:] + campus_c.FOOT + campus_t3.FOOT + campus_z1.FOOT + [f for f in campus_z2.FOOT if not any(f is b[1] for b in campus_z2.SE_BLOCKS)] + [f for f in campus_e.FOOT if f is not campus_e2.ANNEX and f is not campus_e2.ANNEX_S and not (min(q[0] for q in f) > 500 and max(q[1] for q in f) < -285 and min(q[1] for q in f) > -420)] + campus_d5.FOOT + campus_d5.hcfoot() + campus_x.FOOT + campus_ws.FOOT + campus_d2.FOOT + campus_d3.FOOT + campus_d4.FOOT + [campus_an.HALL, campus_an.TERR]      # campus_t.FOOT[1] is the superseded outline of canteen 1
I = [o for o in mesh if o.data.users > 1 and not o.hide_render and not o.name.startswith('Grass') and near(o.matrix_world.translation)]; R = collections.defaultdict(list); T = []; print('INSTANCES', len(I))
for o in I:
    p = o.matrix_world.translation; best = None
    for n, b in G:
        h = b.ray_cast(p + Vector((0, 0, .9)), Vector((0, 0, -1)), 6)
        if h[0] is not None and (best is None or h[0].z > best[0]): best = (h[0].z, n)
    R[o.data.name].append((None if best is None else p.z - best[0], round(p.x, 1), round(p.y, 1), best and best[1]))
    if any(inside((p.x, p.y), f) for f in F): print('INSIDE', o.name, round(p.x, 1), round(p.y, 1))
    if o.data.name[:2] in ('CG', 'CB', 'CP', 'CC', 'CM') and B:
        h = o.dimensions.z; r = max(o.dimensions.x, o.dimensions.y) / 2; d = min((b.find_nearest(p + Vector((0, 0, h * .55)))[3] or 99) for b in B)
        if d < r * .45: T.append((o.data.name, round(p.x, 1), round(p.y, 1), 'crown r %.1f wall %.1f' % (r, d)))
for k, v in sorted(R.items()):
    d = [a[0] for a in v if a[0] is not None]; bad = [a for a in v if a[0] is None or a[0] > .10 or a[0] < -.55]
    if bad: print('GAP %-18s n %4d min %.2f med %.2f max %.2f | bad %d %s' % (k[:18], len(v), min(d, default=0), np.median(d) if d else 0, max(d, default=0), len(bad), [(None if a[0] is None else round(a[0], 2), *a[1:]) for a in bad[:5]]))
print('CROWN IN WALL', len(T)); [print(' ', v) for v in T]
C = [(o.data.name, o.matrix_world.translation) for o in I if o.data.name[:4] in ('Auto', 'Lamp', 'CGin', 'CBro', 'CPla', 'CMap', 'CCed', 'CBar')]
for i, (a, p) in enumerate(C):
    for b, q in C[i + 1:]:
        d = (p - q).length
        if d < (3. if a[:4] == b[:4] == 'Auto' else 2. if 'Auto' in (a[:4], b[:4]) else .9): print('CLOSE', a, b, round(d, 1), round(p.x, 1), round(p.y, 1))
print('CHECK DONE')
