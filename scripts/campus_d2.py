# Late corrections, TRUE metres, called last in build.py (after campus_t5), so nothing before it sees other random numbers.
# 1. dorm2(): 青年园 2 号楼 stands in line with dormitory 3. Three Esri images (2024-01, 2025-04, 2026-08), each corrected for its own offset (flat pitch lines) and for the lean of the roofs
#    (edges of tower A), put its north wall at y = -252.7 +-0.7: 1.9 m south of the old model. (A first correction of -5 m on 2026-12-29 had ignored the offset of the single images.)
#    The east corner is rebuilt in two parts with the pale blue roof; the link of dormitory 1 ends at its north wall.
# 2. fence_trees(): trees that ended up on the inner fence of the east campus when the axis of building 5 was moved.
import bpy, math, numpy as np
from mathutils import Matrix, Vector
import kit2
from kit2 import *
from kit import line
from campus_b import rc, inset, inside
DY = -1.9
D2 = rc(21., 92., -265.7, -252.7); D2C = rc(92.5, 106., -266.2, -258.6); D2N = rc(92.5, 106., -258.6, -252.7)
YT = -270.5      # trees south of the block: clear of the ledge at -266.8
FOOT = [D2, D2C, D2N]
TREE = ('CG', 'CB', 'CP', 'CC', 'CM')


def cut_south(o, y):
    """drop everything of a single mesh south of y, close the cut"""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); iv = o.matrix_world.inverted(); bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-5, plane_co=iv @ Vector((0, y, 0)), plane_no=iv.to_3x3() @ Vector((0, 1, 0)), clear_inner=True)
    bm.to_mesh(o.data); bm.free(); o.data.update()


def dorm2(c, cols):
    M, coll = c.M, c.coll; D = bpy.data.objects
    for k in ('Dorm2', 'Dorm2_Deck', 'Dorm2_Top'): D[k].matrix_world = Matrix.Translation((0, DY, 0)) @ D[k].matrix_world
    for k, y in (('Dorm1_Link', -252.68), ('Dorm1_LinkSolar', -249.96)): cut_south(D[k], y)
    bpy.data.objects.remove(D['Dorm2_Corner'])
    w = c.punch('white', 3.6, 3, 3.4, 2.0, 1.8, z=2.); c.bld('Dorm2_Corner', D2C, 14.6, w, top='rfd', lean=False, stuff=0, reg=False); c.bld('Dorm2_CornerN', D2N, 13.2, w, lean=False, stuff=0, par=.05, reg=False)
    m = MB('Dorm2_BlueRoof'); (x0, y0), (x1, y1) = D2N[0], D2N[2]; a, b = 14.1, 13.3; y0 += .05; x0 -= .15; x1 += .15; y1 += .15      # single slope, falls to the north
    m.face([(x0, y0, a), (x1, y0, a), (x1, y1, b), (x0, y1, b)], M['lbm'], [(0, 0), (x1 - x0, 0), (x1 - x0, y1 - y0), (0, y1 - y0)])
    m.face([(x0, y1, 13.15), (x0, y0, 13.15), (x0, y0, a), (x0, y1, b)], M['cop']); m.face([(x1, y0, 13.15), (x1, y1, 13.15), (x1, y1, b), (x1, y0, a)], M['cop']); m.face([(x1, y1, 13.15), (x0, y1, 13.15), (x0, y1, b), (x1, y1, b)], M['cop']); m.build(coll)
    # ---- planting, bicycles and lamp keep their distance to the walls
    obs = [o for col in cols for o in col.objects if o.type == 'MESH' and o.data.users > 1 and not o.hide_render]; tr = [o for o in obs if o.data.name[:2] in TREE]; n = [0, 0]
    F = [inset(f, -.25) for f in (D2, D2C, D2N)]
    for o in obs:
        x, y, z = o.matrix_world.translation; k = o.data.name; g = k.startswith('Grass')
        if not (20.5 < x < 107.2 and -273.6 < y < -247.4): continue
        if o in tr:
            if y > -264. or y < YT: continue
            if any(q is not o and math.dist((x, YT), q.matrix_world.translation[:2]) < 2.3 for q in tr): bpy.data.objects.remove(o); tr.remove(o); n[1] += 1
            else: o.matrix_world = Matrix.Translation((0, YT - y, 0)) @ o.matrix_world; bpy.context.view_layer.update(); n[0] += 1
            continue
        if g: t = 14.2 if -267. < y < -263.7 else 0.
        else: t = DY if (-268.9 < y < -264. or (y > -251. and x < 92.)) else 0.
        if t: y += t; o.matrix_world = Matrix.Translation((0, t, 0)) @ o.matrix_world; n[0] += 1
        if any(inside((x, y), f) for f in F): bpy.data.objects.remove(o); n[1] += 1
    return n


def fence_trees(cols):
    n = 0
    for col in cols:
        for o in col.objects:
            if o.type != 'MESH' or o.data.users < 2 or not o.data.name.startswith(('Ginkgo', 'Conifer', 'Broad', *TREE)): continue
            x, y = o.matrix_world.translation[:2]
            if 415 < x < 540 and abs(y + 650.4) < .7: o.matrix_world = Matrix.Translation((0, -649.1 - y, 0)) @ o.matrix_world; n += 1
    return n


def build(E, c, cols):
    old = set(bpy.data.materials); bpy.context.view_layer.update(); cols = list(dict.fromkeys(cols)); n = dorm2(c, cols); k = fence_trees(cols)
    new = [x for x in bpy.data.materials if x not in old]; new and E.add_haze((.55, .66, .80), 8000., .62, only=new)
    for f in cols:
        for o in f.objects: o.display_type = 'BOUNDS' if o.type == 'MESH' and o.data.users > 1 and o.data.name[:2] in TREE else o.display_type
    print('campus_d2: dormitory 2 moved by %.1f m (%d instances with it, %d removed), %d trees off the fence, %d new materials' % (DY, *n, k, len(new)), flush=True)
