# North annexe of teaching building 5: red hall with a flat single-storey terrace between it and the building. TRUE metres, final position.
# Called by campus_t5.shift() at the end of build.py; the first version (two _slab calls in campus_e2) only keeps the random stream.
# Evidence: Esri images 2022-06 / 2024-01 / 2025-04 / 2026-08 (hall x 501-524, y -500.5..-473.5; low roof running round to the east end of building 5);
# p02_10 through its solved camera: roof corners meet the image plan at z = 11.0, red wall starts at 6.2 above the terrace, curved fascia, door, windows.
# 推测: north and west fronts, everything below the terrace level (behind trees in the photo), west edge of the terrace (in shadow on all images).
import bpy, numpy as np
from kit2 import *
from kit import line
from campus_b import rc, inside
HALL = rc(502., 524.8, -500., -474.); H, ZT = 11.0, 6.05
# clear of the grey stair block of the building (x 500.0-507.2, y up to -507.35)
TERR = [(507.35, -511.95), (519.1, -511.95), (519.1, -517.6), (525.2, -517.6), (525.2, -500.), (507.35, -500.)]
WIN = ((2.14, 3.66), (5.24, 6.60), (7.04, 8.41), (10.99, 12.12), (12.38, 13.50), (16.62, 18.12), (18.43, 19.93))      # east front, metres from the south corner
arc = lambda t: 8.70 + .0155 * (t - 11.6) ** 2      # lower edge of the fascia, five points measured


def build(E, cB, cols):
    from campus_e2 import mats, _roof; import campus_e as ce
    st = kit2_state(); X = mats(); mt = bpy.data.materials; red = mt['E2_AnnexRed']; wh = X['line']; lt = X['light']; gl = mt['E_GlassShop']; fr = mt['E_FrameDark']; felt = mt['E_RoofFelt']; pl = mt['E_PlinthDark']
    tan = mat_plain('AN_Tan', (.235, .17, .13), .7, var=.12); pale = mat_plain('AN_Fascia', (.50, .50, .48), .5, var=.10); deck = mat_plain('AN_Deck', (.25, .245, .235), .85, var=.25, scale=.3)
    for k in ('E2_Annex', 'E2_AnnexS'): bpy.data.objects.remove(bpy.data.objects[k])
    W = lambda a, b, z0, z1: dict(t=(a + b) / 2, z=(z0 + z1) / 2, w=b - a, h=z1 - z0, glass=gl, frame=fr, mull=(2, 2), zs=[0, .68, 1], deep=.16, sill=wh)
    m = MB('Teach5Annex')
    for i in range(4):
        P, L = line(HALL[i], HALL[(i + 1) % 4])
        if i == 0: ops = [W(1.6, 3.4, 1.6, 3.6)]
        elif i == 1: ops = [W(a, b, z, z + 1.8) for a, b in WIN for z in (1.8, 7.2)]
        else: n = 5 if i == 2 else 6; ops = [W(L * (k + .5) / n - .8, L * (k + .5) / n + .8, z, z + 1.8) for k in range(n) for z in (1.8, 7.2)]
        facade(m, P, 0, L, 0, H, red, ops, fr)
        for o in ops: pbox(m, P, o['t'] - o['w'] / 2 - .1, o['t'] + o['w'] / 2 + .1, o['z'] + o['h'] / 2, o['z'] + o['h'] / 2 + .16, 0, .09, wh)
        if i: pbox(m, P, 0, L, H - .42, H + .03, 0, .14, wh); pbox(m, P, .05, .19, 0, H - .42, 0, .12, wh)
        pbox(m, P, 0, L if i else 5.3, -.1, .45, 0, .05, pl, skip='B')
    _roof(m, HALL, H, .65, felt, wh, red)
    P, L = line(HALL[0], HALL[1]); T = np.linspace(-.14, L + .14, 41); d = .34; top = H + .12
    for a, b in zip(T, T[1:]):      # curved fascia
        p, q = arc(a), arc(b); m.face([P(a, p, d), P(b, q, d), P(b, top, d), P(a, top, d)], pale); m.face([P(a, p, 0), P(b, q, 0), P(b, q, d), P(a, p, d)], pale); m.face([P(a, top, d), P(b, top, d), P(b, top, -.1), P(a, top, -.1)], pale); m.face([P(b, H - .1, -.1), P(a, H - .1, -.1), P(a, top, -.1), P(b, top, -.1)], pale)
    for t, s in ((T[0], 1), (T[-1], -1)): m.face([P(t, arc(t), 0), P(t, arc(t), d), P(t, top, d), P(t, top, 0)][::s], pale)
    for t in (8.97, 14.47): pbox(m, P, t - .55, t + .55, arc(t) - .08, H + .62, -.3, .62, pale)
    pbox(m, P, 11.32, 13.67, ZT, arc(12.5) + .1, 0, .05, tan)
    pbox(m, P, 19.72, 21.32, ZT, 8.86, 0, .06, wh); pbox(m, P, 19.84, 21.20, ZT + .02, 8.70, .06, .09, pale); pbox(m, P, 19.6, 21.44, 8.86, 9.0, 0, .14, wh)      # door to the terrace
    # terrace: single storey, low parapet on the free edges
    m.face([(*p, ZT) for p in TERR], deck); k = len(TERR)
    for i in range(k):
        P, L = line(TERR[i], TERR[(i + 1) % k]); free = i in (2, 3, 5)
        if i == 5: L = 7.35      # line runs south from the hall: only the part north of the stair block shows
        if i == 0 or i == 1 or i == 4: continue
        n = {2: 0, 3: 4, 5: 2}[i]; ops = [W(L * (j + .5) / n - 1.1, L * (j + .5) / n + 1.1, 1.6, 3.6) for j in range(n)] if n else [dict(t=2.2, z=1.6, w=2.8, h=3.2, glass=gl, frame=fr, mull=(4, 1), deep=1.2)]
        facade(m, P, 0, L, 0, ZT + .42, lt, ops, fr); pbox(m, P, 0, L, ZT + .42, ZT + .5, -.24, .05, wh); pbox(m, P, 0, L, ZT - .02, ZT + .42, -.2, -.19, lt, skip='F'); pbox(m, P, 0, L, -.1, .45, 0, .05, pl, skip='B')
    m.build(cB)
    g = MB('Teach5AnnexYard')
    for q in (rc(499., 502., -509.9, -469.), rc(502., 507.35, -509.9, -500.)): g.face([(*p, .0125) for p in q], E.asphalt)
    g.build(cols[0]); n = 0
    grow = [rc(501., 525.8, -501., -473.), rc(506.6, 526.2, -518.4, -500.), rc(499., 507.35, -509.9, -500.)]
    for c in {E.cVeg, E.cSite, *cols}:
        for o in list(c.objects):
            if o.type == 'MESH' and o.data.users > 1 and any(inside(tuple(o.matrix_world.translation[:2]), q) for q in grow): bpy.data.objects.remove(o); n += 1
    kit2_state(st); print('campus_an: annexe rebuilt, %d things cleared' % n)


def kit2_state(s=None):
    import kit2
    if s is not None: kit2.RG.bit_generator.state = s
    return kit2.RG.bit_generator.state
