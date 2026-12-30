# One continuous camera move through the east, north and south campus. The same file runs on this PC and on Google Colab, no other script needed.
# blender -b <file.blend> -P scripts/film_onetake.py -- render <outdir> [scale samples step part/parts first-last]
#   Writes <outdir>/00001.jpg ...; finished frames are skipped, so a stopped run can be resumed. part/parts splits the frames over several machines.
# python scripts/film_onetake.py path <file.npz>      camera path without Blender, for scripts/tools/check_path.py
# blender -b <file.blend> -P scripts/film_onetake.py -- slow <outdir> [scale samples step part/parts first-last]
#   Renders only the extra frames of the slowed turns (SLOW), named by their number in the retimed film; all other frames come from the normal render.
# WAY: x, y, z of the camera | x, y, z looked at | lens mm | speed m/s | caption | extra exposure (stops, for places in the shade). The spline runs through the points; the time follows from the speeds.
# The sun moves slowly from morning to evening (LIGHT), because one take cannot change the light between shots.
import sys, os, math, time
import numpy as np
FPS = 30
PACE, WIDE = 1.22, .82      # tempo and lens factor of the flights; the slow close-ups (below 5 m/s) keep their own speed and lens
WAY = []      # filled in below
LIGHT = [(0., 128, 20, .45, .40, 7000), (.12, 142, 27, .20, .15, 6700), (.3, 165, 33, 0., 0., 6500), (.62, 200, 34, 0., 0., 6500), (.8, 222, 26, .20, .25, 6900), (1., 240, 13, .80, .9, 8000)]      # share of the film, azimuth, elevation, exposure, warm haze, white balance


def way(*rows): WAY.extend(rows)


def pchip(x, y, q):      # monotone cubic: no overshoot
    x, y, q = np.asarray(x, float), np.asarray(y, float), np.asarray(q, float); y = y.reshape(len(x), -1); h = np.diff(x)[:, None]; d = np.diff(y, axis=0) / h; m = np.zeros_like(y); m[0], m[-1] = d[0], d[-1]
    a, b = d[:-1], d[1:]; w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; ok = a * b > 0; s = np.where(ok, 1., 1.); m[1:-1] = np.where(ok, (w1 + w2) / (w1 / np.where(ok, a, s) + w2 / np.where(ok, b, s)), 0.)
    i = np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2); H = h[i]; u = (q - x[i])[:, None] / H
    return (2 * u ** 3 - 3 * u ** 2 + 1) * y[i] + (u ** 3 - 2 * u ** 2 + u) * H * m[i] + (-2 * u ** 3 + 3 * u ** 2) * y[i + 1] + (u ** 3 - u ** 2) * H * m[i + 1]


def spline(t, P, q):      # C2 cubic with free ends
    t, P, q = np.asarray(t, float), np.asarray(P, float), np.asarray(q, float); n = len(t); h = np.diff(t); A = np.eye(n); b = np.zeros_like(P); d = np.diff(P, axis=0) / h[:, None]
    for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; b[i] = 6 * (d[i] - d[i - 1])
    M = np.linalg.solve(A, b); i = np.clip(np.searchsorted(t, q, 'right') - 1, 0, n - 2); u = (q - t[i])[:, None]; H = h[i][:, None]
    return P[i] + u * (d[i] - H * (2 * M[i] + M[i + 1]) / 6) + u ** 2 * M[i] / 2 + u ** 3 * (M[i + 1] - M[i]) / (6 * H)


def gauss(A, s):      # s in frames; the ends are held by reflection
    k = int(4 * s); w = np.exp(-.5 * (np.arange(-k, k + 1) / s) ** 2); w /= w.sum(); E = np.vstack([2 * A[0] - A[k:0:-1], A, 2 * A[-1] - A[-2:-k - 2:-1]]); return np.stack([np.convolve(E[:, j], w, 'valid') for j in range(A.shape[1])], 1)


def path():
    """position, unit view direction, lens for frames 0 .. n+1 (one extra at each end for motion blur; column 2 of the lens array is the extra exposure), captions as (frame, text)"""
    W = [w for w in WAY]; P = np.array([w[0:3] for w in W], float); T = np.array([w[3:6] for w in W], float); L = np.array([w[6] * (WIDE if w[7] >= 5 else 1) for w in W], float); X = np.array([w[9] if len(w) > 9 else 0 for w in W], float); V = np.array([w[7] * (PACE if w[7] >= 5 else 1) for w in W], float)
    u = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(P, axis=0), axis=1), .5) ** .7)]; q = np.linspace(0, u[-1], 60001); C = spline(u, P, q); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    v = np.exp(pchip(u, np.log(V), q)[:, 0]); t = np.r_[0, np.cumsum(np.diff(s) * .5 * (1 / v[1:] + 1 / v[:-1]))]; n = int(round(t[-1] * FPS)); f = np.arange(n + 2) / (n + 1) * t[-1]; uf = np.interp(f, t, q)
    pos = gauss(spline(u, P, uf), 9.); D = pchip(u, T, uf) - spline(u, P, uf); az = np.unwrap(np.arctan2(D[:, 0], D[:, 1])); el = np.arctan2(D[:, 2], np.hypot(D[:, 0], D[:, 1])); A = gauss(np.c_[az, el], 22.)
    d = np.c_[np.sin(A[:, 0]) * np.cos(A[:, 1]), np.cos(A[:, 0]) * np.cos(A[:, 1]), np.sin(A[:, 1])]; caps = [(int(np.interp(u[i], q, t) * FPS), w[8]) for i, w in enumerate(W) if len(w) > 8 and w[8]]
    return pos, d, gauss(np.c_[pchip(u, L, uf), pchip(u, X, uf)], 20.), caps


# The fast turns are slowed down so that the picture moves about 20 px a frame at most (at 30 fps faster turns look like shaking). Measured with optical flow in the first full render, 2026-12-29.
# (first frame, extra time per frame every 10 frames: 1 = half speed). Zero at both ends, so the film slides in and out of the slow part.
SLOW = [(375, [0.04, 0.11, 0.26, 0.51, 0.88, 1.34, 1.79, 2.16, 2.39, 2.48, 2.42, 2.22, 1.88, 1.45, 1.01, 0.65, 0.41, 0.29, 0.24, 0.22, 0.21, 0.19, 0.14, 0.1, 0.05]),
    (1105, [0.03, 0.08, 0.17, 0.3, 0.45, 0.59, 0.7, 0.76, 0.78, 0.76, 0.7, 0.6, 0.49, 0.37, 0.26, 0.18, 0.11, 0.07, 0.03]),
    (4625, [0.04, 0.08, 0.14, 0.22, 0.3, 0.38, 0.44, 0.48, 0.5, 0.52, 0.52, 0.5, 0.47, 0.41, 0.32, 0.22, 0.13, 0.07]),
    (5185, [0.04, 0.1, 0.21, 0.35, 0.52, 0.68, 0.8, 0.88, 0.91, 0.9, 0.86, 0.79, 0.69, 0.58, 0.46, 0.34, 0.22, 0.12, 0.06]),
    (5895, [0.04, 0.08, 0.13, 0.19, 0.25, 0.29, 0.32, 0.35, 0.37, 0.38, 0.38, 0.37, 0.34, 0.28, 0.21, 0.13, 0.07, 0.03]),
    (6645, [0.05, 0.12, 0.23, 0.38, 0.58, 0.79, 0.98, 1.13, 1.23, 1.3, 1.33, 1.34, 1.35, 1.35, 1.35, 1.35, 1.34, 1.31, 1.25, 1.15, 1.01, 0.84, 0.68, 0.53, 0.41, 0.33, 0.27, 0.26, 0.3, 0.4, 0.54, 0.72, 0.93, 1.12, 1.29, 1.42, 1.5, 1.54, 1.53, 1.47, 1.35, 1.16, 0.93, 0.67, 0.43, 0.25, 0.12, 0.05]),
    (7235, [0.07, 0.13, 0.2, 0.27, 0.33, 0.36, 0.36, 0.35, 0.31, 0.25, 0.19, 0.12, 0.07, 0.03])]


def retime():
    """position in the original frames (1 .. n) of every frame of the retimed film, and the time step there. Outside the slow parts the positions are whole numbers, so those frames are the ones already rendered."""
    n = len(path()[0]) - 2; pos, d = [], []; f = 1
    for a, w in SLOW:
        pos += range(f, a); d += [1.] * (a - f); b = a + 10 * (len(w) + 1); q = np.linspace(a, b, (b - a) * 20 + 1); v = np.maximum(pchip(a + 10 * np.arange(len(w) + 2), [0] + w + [0], q)[:, 0], 0); T = lambda c: np.r_[0, np.cumsum(np.diff(q) * (1 + c * (v[1:] + v[:-1]) / 2))]
        m = round(T(1)[-1]); c = (m - (b - a)) / (T(1)[-1] - (b - a)); t = T(c); x = np.interp(np.arange(m), t, q); x[0] = a; pos += list(x); d += list(1 / (1 + c * np.interp(x, q, v))); f = b      # c: tiny correction, the part must last whole frames
    return np.array(pos + list(range(f, n + 1)), float), np.array(d + [1.] * (n + 1 - f))


def light(x): return pchip([l[0] for l in LIGHT], [l[1:] for l in LIGHT], [x])[0]


def gpu():
    import bpy; p = bpy.context.preferences.addons['cycles'].preferences
    for b in ('OPTIX', 'CUDA'):
        try: p.compute_device_type = b; p.get_devices()
        except Exception as e: print('DEVICE', b, 'not available:', e, flush=True); continue
        D = [d for d in p.devices if d.type == b]
        if D:
            for d in p.devices: d.use = d.type == b
            bpy.context.scene.cycles.device = 'GPU'; print('DEVICE', b, [d.name for d in D], flush=True); return
    raise RuntimeError('no NVIDIA GPU found; on Colab choose a GPU runtime')


def render(out, scale=1., samples=24, step=1, part=(0, 1), rng=None, slow=False):
    import bpy; from mathutils import Vector
    gpu(); S = bpy.context.scene; c = S.cycles; c.samples = samples; c.seed = 0; c.adaptive_threshold = .05 if samples >= 24 else .15; c.use_denoising = True; c.denoising_use_gpu = True; R = S.render; R.use_persistent_data = True; R.image_settings.file_format = 'JPEG'; R.image_settings.quality = 97; R.dither_intensity = 1.
    R.resolution_x, R.resolution_y, R.resolution_percentage = int(1920 * scale) // 2 * 2, int(1080 * scale) // 2 * 2, 100; R.use_motion_blur = samples >= 24; R.motion_blur_shutter = .5; R.fps = FPS; bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    for n in ('12_Dormitories', '12_DormitoryPlants'):      # off-campus flats: not part of this film
        if n in bpy.data.collections: bpy.data.collections[n].hide_render = True
    sky = next(n for n in S.world.node_tree.nodes if n.type == 'TEX_SKY'); base = S.view_settings.exposure; S.view_settings.use_white_balance = True
    hz = [n for m in bpy.data.materials if m.node_tree and any(x.type == 'LIGHT_PATH' for x in m.node_tree.nodes) for n in m.node_tree.nodes if n.type == 'EMISSION']; hc = [(np.array(n.inputs[0].default_value), n.inputs[1].default_value) for n in hz]
    cam = bpy.data.objects.new('FilmCam', bpy.data.cameras.new('FilmCam')); S.collection.objects.link(cam); S.camera = cam; cam.rotation_mode = 'QUATERNION'; cam.data.clip_end = 40000; cam.data.clip_start = .05
    P, D, L, _ = path(); L, EV = L.T; n = len(P) - 2; S.frame_end = n + 1; Q = []
    for i in range(n + 2):
        q = Vector(D[i]).to_track_quat('-Z', 'Y')
        if Q and q.dot(Q[-1]) < 0: q.negate()
        Q.append(q)
    def keys(idb, prop, V):      # one key per frame, written in one go: keyframe_insert takes minutes for thousands of frames
        idb.keyframe_insert(prop, frame=0); V = np.asarray(V, float).reshape(n + 2, -1)
        for fc in idb.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            if fc.data_path != prop: continue
            k = fc.keyframe_points; k.add(n + 1); k.foreach_set('co', np.c_[np.arange(n + 2), V[:, fc.array_index]].ravel()); k.foreach_set('interpolation', np.ones(n + 2, int)); fc.update()
    keys(cam, 'location', P); keys(cam, 'rotation_quaternion', Q); keys(cam.data, 'lens', L)
    os.makedirs(out, exist_ok=True); X, DX = retime() if slow else (np.arange(1., n + 1), np.ones(n)); N = [k + 1 for k in range(len(X)) if not slow or X[k] % 1]; a, b = rng or (1, len(X)); name = lambda f: f'{out}/{f:05d}.jpg'; todo = [f for i, f in enumerate(N[::step]) if i % part[1] == part[0] and a <= f <= b and not (os.path.exists(name(f)) and os.path.getsize(name(f)) > 2000)]
    print('FILM', n, 'frames, to do', len(todo), flush=True); t0 = time.time(); w0 = None
    for k, f in enumerate(todo):
        x = X[f - 1]; i = int(x); R.motion_blur_shutter = .5 * DX[f - 1]
        az, el, ev, warm, wb = light((x - 1) / (n - 1)); sky.sun_rotation, sky.sun_elevation = math.radians(az), math.radians(el); S.view_settings.exposure = base + ev + np.interp(x, np.arange(n + 2), EV); S.view_settings.white_balance_temperature = wb; warm = round(float(warm) * 50) / 50
        if warm != w0:      # touches every material, so only in small steps
            w0 = warm
            for e, (col, st) in zip(hz, hc): e.inputs[0].default_value = col * (1 - warm) + np.array([.95, .80, .60, 1]) * warm; e.inputs[1].default_value = st * (1 - warm) + .42 * warm
        S.frame_set(i, subframe=x - i); tmp = f'{out}/_{part[0]}_{f:05d}.jpg'; R.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, name(f))
        if k % 20 == 0 or k == len(todo) - 1: s = (time.time() - t0) / (k + 1); print(f'FRAME {f}  {k + 1}/{len(todo)}  {s:.1f} s/frame  {s * (len(todo) - k - 1) / 60:.0f} min left', flush=True)
    print('FILM DONE %.0f s' % (time.time() - t0), flush=True)


# WAYPOINTS
# ---- east campus, first round: south gate, monument, pond, canteen 3, lecture halls
way((477, -724, 2.4, 476, -650, 5.0, 28, 5., '中国石油大学（北京）'), (476, -698, 3.6, 475, -610, 7.5, 28, 7.), (474, -662, 9.5, 474, -575, 11, 27, 9., '东校区南门'), (476, -622, 13, 475, -560, 13, 26, 9.),
    (495, -600, 13.5, 474, -562, 10, 26, 7., '第五教学楼'), (515, -585, 13.5, 528, -558, 3, 26, 7.), (533, -577, 12.5, 552, -540, 1, 26, 8., '校歌石 · 荷花池'), (550, -574, 14.5, 570, -530, 1, 26, 9.), (594, -548, 18, 566, -515, 1, 26, 11.), (588, -490, 19, 540, -455, 6, 26, 13.),
    (545, -444, 19, 470, -402, 7, 26, 11., '第三食堂'), (500, -426, 10.5, 452, -400, 8, 26, 8.), (456, -426, 14, 425, -470, 8, 26, 10., '', .3), (408, -462, 30, 420, -530, 8, 25, 12., '', .6), (366, -490, 36, 425, -535, 6, 25, 13., '阶梯教室楼群', .4), (364, -556, 36, 415, -535, 8, 25, 13.),
    (398, -600, 33, 470, -555, 16, 26, 14.), (468, -613, 31, 520, -545, 10, 26, 16.))
# ---- second round, higher: teaching laboratories, Huicai flats
way((560, -616, 34, 625, -515, 8, 26, 19.), (642, -592, 38, 646, -500, 12, 26, 18., '教学实验中心'), (700, -520, 46, 650, -430, 8, 26, 20.), (716, -430, 56, 620, -375, 6, 26, 21., '汇才学生公寓'), (696, -312, 60, 580, -356, 4, 26, 23., '', .4), (610, -250, 56, 490, -350, 2, 27, 25., '', .4),
    (490, -238, 48, 360, -270, 6, 27, 27.), (372, -236, 46, 225, -185, 22, 27, 27.))
# ---- Kangshan road, looking into the north campus
way((316, -205, 50, 205, -178, 28, 26, 23., '主楼'), (292, -128, 46, 200, -90, 4, 26, 21.), (292, -50, 46, 200, -20, 2, 27, 20., '工程东楼'), (290, 30, 46, 190, 70, 2, 27, 20., '化工楼群'), (272, 118, 46, 170, 90, 2, 27, 20., '', .2), (216, 184, 44, 140, 96, 2, 27, 20., '', .3), (130, 210, 40, 60, 100, 4, 27, 20., '', .3), (62, 216, 28, 4, 120, 6, 27, 17., '', .3))
# ---- north gate, library
way((17, 206, 20, 0, 130, 6, 27, 12., '北门', .4), (4, 186, 12, 0, 100, 7, 26, 9., '', .6), (-2, 160, 6, 0, 70, 9, 25, 9., '', .8), (-4, 140, 5.5, 0, 60, 10, 25, 9., '', .9), (-9, 116, 5.5, 0, 40, 13, 24, 9., '北广场', .9), (-26, 90, 15, 0, 26, 16, 24, 9., '', .9), (-58, 68, 28, 0, 8, 15, 25, 11., '', .7), (-84, 16, 34, 0, 0, 13, 26, 13., '图书馆', .2), (-84, -34, 33, 0, -4, 13, 26, 13.), (-57, -78, 28, 0, -14, 15, 25, 12.), (-36, -101, 22, 0, -18, 15, 24, 10.),
    (-12, -112, 15, 0, -20, 16, 24, 8.), (12, -111, 15, 14, -26, 14, 24, 8.))
# ---- canteens
way((32, -100, 20, 50, -50, 5, 25, 9.), (52, -78, 18.5, 78, -72, 6, 26, 8.), (63.5, -67.5, 9, 83, -72, 5, 26, 5., '', 1.), (70, -62.6, 3.4, 83.4, -73, 4.0, 25, 3., '', 1.6), (73.4, -62.4, 2.2, 83.6, -74, 3.8, 26, 1.3, '第二食堂', 1.8), (75.6, -63, 2.0, 83.8, -75, 3.7, 27, .8, '', 1.8), (82, -60.6, 2.2, 84, -73, 4.0, 25, 3., '', 1.7), (89, -61, 4.5, 88, -76, 5, 26, 5., '', 1.4),
    (95, -64, 13, 108, -90, 7, 26, 6., '', 1.), (102, -70, 21, 128, -112, 8, 25, 9., '', .6), (118, -83, 22, 140, -122, 8, 25, 10., '', .8), (138, -100, 19.5, 146, -138, 8, 25, 11., '', .9), (153, -122, 16, 147, -158, 6, 25, 9., '', .8), (157, -148, 13, 143, -166, 5, 25, 8., '', .6), (156.8, -167, 12, 139, -166, 5, 25, 6., '', .8),
    (155.4, -176.6, 9.2, 138, -164.5, 5.4, 25, 4.5, '', 1.), (153.2, -177.3, 5.6, 138, -164.3, 5.3, 25, 3., '', 1.1), (151.4, -177.2, 3.0, 137.9, -164.1, 5.3, 26, 1.4, '第一食堂', 1.1), (149.2, -176.4, 2.8, 137.8, -164, 5.3, 27, .8, '', 1.1), (149.5, -182, 6, 126, -174, 9, 25, 4., '', .8), (144, -189, 13, 108, -180, 11, 26, 6., '', .4))
# ---- student centre, south plaza, south gate
way((133, -197, 23, 90, -188, 12, 26, 8.), (102, -200, 33, 30, -184, 6, 26, 12., '学生活动中心 · 青年园'), (60, -201, 31, 2, -145, 4, 26, 12.), (26, -200, 21, 0, -120, 6, 25, 7.),
    (9, -216, 17.5, 0, -100, 9, 25, 7., '南广场 · 观赏池'), (1, -242, 16, 0, -90, 10, 25, 9.), (-2, -266, 15.5, 1, -90, 10, 25, 9., '北校区南门'))
# ---- south campus: flies out backwards over the gate, then turns right all the way round
way((-4, -290, 17, 40, -190, 8, 25, 5.5), (-8, -306, 20, 60, -300, 8, 24, 5.), (-14, -320, 22, 44, -362, 14, 24, 5.5, '第四教学楼', .2), (-22, -334, 24, 12, -396, 20, 24, 5.5, '地质楼', .6), (-34, -346, 25, -30, -400, 12, 24, 5.5, '', .7), (-46, -356, 26, -100, -390, 10, 25, 9., '第三教学楼', .7), (-78, -378, 34, -150, -368, 18, 25, 11., '', .5), (-122, -372, 50, -195, -350, 36, 25, 12., '中油大厦'))
# ---- end: up over the corner of Yanping road, looking back across the campus
way((-156, -318, 66, -194, -230, 14, 25, 13.), (-196, -292, 80, -140, -150, 4, 26, 12., '田径场 · 体育馆'), (-232, -322, 104, -60, -110, 4, 26, 11.), (-264, -372, 138, 20, -40, 10, 26, 8.), (-280, -398, 152, 40, -10, 14, 26, 2.))


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    if a[0] == 'path': P, D, L, caps = path(); np.savez(a[1], P=P, D=D, L=L, caps=np.array(caps, object)); print('frames', len(P) - 2, '= %.1f s' % ((len(P) - 2) / FPS))
    else: render(a[1], float(a[2]) if len(a) > 2 else 1., int(a[3]) if len(a) > 3 else 24, int(a[4]) if len(a) > 4 else 1, tuple(int(v) for v in a[5].split('/')) if len(a) > 5 else (0, 1), tuple(int(v) for v in a[6].split('-')) if len(a) > 6 else None, a[0] == 'slow')
