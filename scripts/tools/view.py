# blender -b f.blend -P view.py -- outdir samples name:x,y,z,az,pitch,lens35w,W,H ...   (az clockwise from north; lens for 36 mm sensor on the larger side)
import bpy, sys, math, time
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; out, sp = a[0], int(a[1]); S = bpy.context.scene
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type == 'OPTIX'
S.cycles.samples = sp; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 92
for s in a[2:]:
    n, v = s.split(':'); x, y, z, az, pi, f, W, H = map(float, v.split(',')); c = bpy.data.cameras.new(n); c.lens = f; c.clip_end = 5000; o = bpy.data.objects.new(n, c); S.collection.objects.link(o); az, pi = math.radians(az), math.radians(pi)
    o.location = (x, y, z); o.rotation_euler = Vector((math.sin(az) * math.cos(pi), math.cos(az) * math.cos(pi), math.sin(pi))).to_track_quat('-Z', 'Y').to_euler(); S.camera = o; S.render.resolution_x, S.render.resolution_y = int(W), int(H); t = time.time(); S.render.filepath = f'{out}/{n}.jpg'; bpy.ops.render.render(write_still=True); print('RENDERED', n, '%.0fs' % (time.time() - t), flush=True)
