# Orthographic view from above, e.g. to compare the plan with the satellite image.
# blender -b cup_campus_sample.blend -P scripts/tools/topview.py -- <x> <y> <width m> <out prefix> [bare|full ...]      (bare = without vegetation)
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]; x, y, w = map(float, a[:3]); out = a[3]
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type == 'OPTIX'
S = bpy.context.scene; c = bpy.data.cameras.new('T'); o = bpy.data.objects.new('T', c); S.collection.objects.link(o); c.type = 'ORTHO'; c.ortho_scale = w; o.location = (x, y, 90); S.camera = o; c.clip_end = 200
S.render.resolution_x = S.render.resolution_y = 1300; S.render.resolution_percentage = 100; S.cycles.samples = 16; S.render.image_settings.file_format = 'JPEG'
for tag in a[4:] or ['full']:
    for col in ('09_CampusVegetation', '05_Vegetation'):
        if col in bpy.data.collections: bpy.data.collections[col].hide_render = (tag == 'bare')
    S.render.filepath = out + '_' + tag + '.jpg'; bpy.ops.render.render(write_still=True); print('RENDERED', tag)
