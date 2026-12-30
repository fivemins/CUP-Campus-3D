# Which cameras have an object in frame (no occlusion test): use it to decide what must be rendered again after a change.
# blender -b cup_campus_sample.blend -P scripts/tools/cams_seeing.py -- <object name prefix>[,<prefix>...]
import bpy, sys
from bpy_extras.object_utils import world_to_camera_view as w
pre = tuple(sys.argv[sys.argv.index('--') + 1].split(',')); S = bpy.context.scene; P = []
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith(pre): v = o.data.vertices; P += [o.matrix_world @ v[i].co for i in range(0, len(v), max(1, len(v) // 400))]
if not P: raise SystemExit('no object starts with %s' % (pre,))
for c in sorted((o for o in bpy.data.objects if o.type == 'CAMERA' and 'size' in o), key=lambda o: o.name):
    S.render.resolution_x, S.render.resolution_y = map(int, c['size']); n = [a for a in (w(S, c, p) for p in P) if 0 < a.x < 1 and 0 < a.y < 1 and a.z > 0]
    if n: print('IN %-24s %5.1f%% of the points, nearest %4.0f m' % (c.name, 100 * len(n) / len(P), min(a.z for a in n)))
