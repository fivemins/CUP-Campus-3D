# blender -b file.blend -P render.py -- outdir scale samples cam[@golden|@cloudy|@s<azimuth>[e<elevation>]],...
import bpy, sys, time, math, os
out, sc, sp, cams = sys.argv[sys.argv.index('--') + 1:]
S = bpy.context.scene; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
for d in p.devices: d.use = d.type == 'OPTIX'
S.cycles.samples = int(sp); S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 93
wt = S.world.node_tree; bg = next(n for n in wt.nodes if n.type == 'BACKGROUND'); bs = bg.inputs[1].default_value
sky = next(n for n in S.world.node_tree.nodes if n.type == 'TEX_SKY'); day = (sky.sun_elevation, sky.sun_rotation, S.view_settings.exposure)
if os.environ.get('VT'): S.view_settings.view_transform, S.view_settings.look, e_ = os.environ['VT'].split('|'); S.view_settings.exposure = float(e_); day = (*day[:2], float(e_))
haze = [n for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type == 'EMISSION']; hc = [(tuple(n.inputs[0].default_value), n.inputs[1].default_value) for n in haze]
for c in cams.split(','):
    c, _, mode = c.partition('@'); t = time.time(); o = bpy.data.objects[c]; S.camera = o; w, h = o['size']; f = float(sc) * 1600 / max(w, h); S.render.resolution_x, S.render.resolution_y = int(w * f) // 2 * 2, int(h * f) // 2 * 2
    if mode == 'golden':     # low, warm afternoon sun from the south-west
        sky.sun_elevation, sky.sun_rotation, S.view_settings.exposure = math.radians(11), math.radians(204), day[2] + 1.3; S.view_settings.use_white_balance = True; S.view_settings.white_balance_temperature = 8200
        for n in haze: n.inputs[0].default_value = (.95, .80, .60, 1); n.inputs[1].default_value = .42
    else:
        S.view_settings.use_white_balance = False; sky.sun_elevation, sky.sun_rotation, S.view_settings.exposure = day
        for n, v in zip(haze, hc): n.inputs[0].default_value = v[0]; n.inputs[1].default_value = v[1]
    if mode[:1] == 's' and mode[1:2].isdigit(): v = mode[1:].split('e'); sky.sun_rotation = math.radians(int(v[0])); sky.sun_elevation = math.radians(int(v[1])) if len(v) > 1 else day[0]      # @s250 or @s265e24
    if mode == 'cloudy': bg.inputs[0].links and wt.links.remove(bg.inputs[0].links[0]); bg.inputs[0].default_value = (.80, .87, .95, 1); bg.inputs[1].default_value = 1.; S.view_settings.exposure = .1      # even white sky
    elif not bg.inputs[0].links: wt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = bs
    S.view_settings.exposure += o.get('ev', 0.)
    S.render.filepath = f'{out}/{c}.jpg'; bpy.ops.render.render(write_still=True); print('RENDERED', c, '%.0fs' % (time.time() - t), flush=True)
