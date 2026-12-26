# -*- coding: utf-8 -*-
"""Chữ nổi và logo dựng thành khối mỏng (nổi dưới 4 mm nên chỉ nằm trong hình, không xuất khối).
Hệ toạ độ dán tường: a ngang, b đứng, c nhô ra."""
import math
import numpy as np
from luoi import *
PHONG = '/usr/share/fonts/opentype/inter/'


def _tron(V, T, goc=32):
    """Pháp tuyến êm trong góc `goc`, gãy ở cạnh sắc. Trả (V, N, T) đã tách đỉnh."""
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; g = np.cross(B - A, C - A); s = np.linalg.norm(g, axis=1); k = s > 1e-14; T = T[k]; g = g[k]; n = g / np.linalg.norm(g, axis=1, keepdims=True); _, i = np.unique(np.round(V, 7), axis=0, return_inverse=True); i = i.ravel(); ke = {}
    for f, t in enumerate(T):
        for v in t: ke.setdefault(i[v], []).append(f)
    c = math.cos(math.radians(goc)); W = []; N = []
    for f, t in enumerate(T):
        for v in t: q = [h for h in ke[i[v]] if n[h] @ n[f] > c]; m = g[q].sum(0); W.append(V[v]); N.append(m / max(np.linalg.norm(m), 1e-15))
    return np.array(W), np.array(N), np.arange(len(W)).reshape(-1, 3)
def chu3d(chu, cao, m, day=.0035, font='Inter-Black.otf', gian=1., nen=1., vat=.0007, res=5, canh='giua', a=0., b=0., c=0.):
    """Chữ nổi: cao = chiều cao chữ hoa (mét), gian = giãn chữ, nen = nén ngang. Gốc: mép dưới dòng chữ. Trả (list Phan, bề rộng)."""
    import bpy
    f = bpy.data.fonts.load(PHONG + font, check_existing=True); k = bpy.data.curves.new('chu', 'FONT'); k.font = f; k.size = 1.; k.body = 'H'; k.resolution_u = res; o = bpy.data.objects.new('chu', k); bpy.context.scene.collection.objects.link(o)
    def do(): dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.calc_loop_triangles(); V = np.array([v.co for v in me.vertices]); T = np.array([t.vertices for t in me.loop_triangles]); bpy.data.meshes.remove(me); return V, T
    H = do()[0][:, 1].max(); s = cao / H; k.body = chu; k.space_character = gian; k.extrude = max(day / 2 - vat, 1e-5) / s; k.bevel_depth = vat / s; k.bevel_resolution = 2; k.offset = -vat / s; V, T = do(); bpy.data.objects.remove(o); bpy.data.curves.remove(k)
    V = V * s; V[:, 0] *= nen; lo, hi = V[:, 0].min(), V[:, 0].max(); V[:, 0] -= {'giua': (lo + hi) / 2, 'trai': lo, 'phai': hi}[canh]; V[:, 2] += day / 2; W, N, T = _tron(V, T); W = W + np.array([a, b, c])
    return [Phan(W, N, W[:, :2] / .5, sua_chieu(W, N, T), m, None, 'y')], float(hi - lo)
def mieng(P, day, m, vat=.0006, trong=None, c=0., uv=.5):
    """Miếng phẳng cắt theo đường viền kín P (lồi hay lõm đều được), có thể khoét lỗ `trong`, mép vát."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    def lui(Q, e):
        t0 = Q - np.roll(Q, 1, 0); t1 = np.roll(Q, -1, 0) - Q; t0 /= np.linalg.norm(t0, axis=1, keepdims=True); t1 /= np.linalg.norm(t1, axis=1, keepdims=True); n0 = np.stack([-t0[:, 1], t0[:, 0]], 1); n1 = np.stack([-t1[:, 1], t1[:, 0]], 1); n = n0 + n1; n /= np.maximum((n * n).sum(1, keepdims=True), .8) / 2; return Q + n * e
    dt = lambda Q: (Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1]).sum(); L = []; Rs = [np.asarray(P, float)] + ([np.asarray(trong, float)] if trong is not None else [])
    for i, Q in enumerate(Rs):
        if (dt(Q) > 0) != (i == 0): Rs[i] = Q[::-1]
    V = []; T = []; o = 0; tren = [lui(Q, vat) for Q in Rs]; F = tessellate_polygon([[Vector((x, y, 0)) for x, y in Q] for Q in tren]); X = np.concatenate(tren); V.append(np.c_[X, np.full(len(X), day)]); T.append(np.array([tuple(t) for t in F])); o = len(X)
    for Q, R in zip(Rs, tren):
        n = len(Q); i = np.arange(n); j = (i + 1) % n
        for (a_, za), (b_, zb) in (((R, day), (Q, day - vat)), ((Q, day - vat), (Q, 0.))): V.append(np.concatenate([np.c_[a_, np.full(n, za)], np.c_[b_, np.full(n, zb)]])); T.append(np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)]) + o); o += 2 * n
    V = np.concatenate(V); T = np.concatenate(T); g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); k0 = len(F)
    if g[:k0, 2].sum() < 0: T[:k0] = T[:k0, ::-1]
    # mặt bên quay ra ngoài: pháp tuyến ngang hướng khỏi vật liệu
    for f in range(k0, len(T)):
        a_, b_, c_ = V[T[f]]; n = np.cross(b_ - a_, c_ - a_)
        if n[2] < -1e-12: T[f] = T[f, ::-1]
    W, N, T2 = _tron(V, T, 40); W[:, 2] += c; return Phan(W, N, W[:, :2] / uv, T2, m, None, 'y')
def bo(x0, x1, y0, y1, r, n=6):
    r = min(r, (x1 - x0) / 2 * .999, (y1 - y0) / 2 * .999); return np.array([(cx + r * math.cos(t), cy + r * math.sin(t)) for cx, cy, a in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)) for t in np.radians(np.linspace(a, a + 90, n + 1))])
def logo_hy(R, day=.0036):
    """Logo Hỷ Garden đo theo public/company-logo.png: vành chuyển màu, chữ 喜, hai trái tim, hai lá. R: bán kính ngoài vành."""
    k = R / 260.; X = lambda P: (np.asarray(P, float) - [347, 308]) * [k, -k]; L = []; cam = 'logo-cam'
    a = np.radians(np.linspace(-77, 198, 96)); r0, r1 = 225 * k, 260 * k; P = np.concatenate([np.stack([np.cos(a), np.sin(a)], 1) * r1, np.stack([np.cos(a), np.sin(a)], 1)[::-1] * r0]); v = mieng(P, day, 'logo-vanh'); v.U = np.stack([v.V[:, 0], v.V[:, 1]], 1) / R; L.append(v)
    b = lambda x0, x1, y0, y1, r, tr=None: L.append(mieng(X([(x, y) for x, y in bo(x0, x1, y0, y1, r)]), day, cam, trong=None if tr is None else X(bo(*tr))))
    b(359, 389, 204, 236, 15); b(268, 494, 222, 246, 11); b(274, 490, 259, 282, 11); b(281, 480, 294, 346, 24, (307, 452, 311, 328, 8)); b(257, 500, 362, 386, 11); b(272, 486, 396, 452, 27, (302, 450, 415, 432, 8)); b(302, 328, 345, 364, 3); b(424, 450, 345, 364, 3)
    def tim(cx, cy, s, g):
        t = np.linspace(0, 2 * math.pi, 40, endpoint=False); x = 16 * np.sin(t) ** 3; y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t); q = np.stack([x, y], 1) / 34. * s; c, s_ = math.cos(g), math.sin(g); return X([(cx, cy)])[0] + (q @ np.array([[c, s_], [-s_, c]])) * k
    L += [mieng(tim(297, 153, 74, -.05), day, cam), mieng(tim(227, 205, 58, .18), day, cam)]
    def la(p, q, w, m='logo-la'):
        p, q = X([p])[0], X([q])[0]; d = q - p; l = np.linalg.norm(d); d /= l; n = np.array([-d[1], d[0]]); t = np.linspace(0, 1, 18); f = np.sin(np.pi * t ** .9) ** .85 * w * k / 2; A = [p + d * l * s + n * h for s, h in zip(t, f)]; B = [p + d * l * s - n * h for s, h in zip(t, f)][1:-1][::-1]; R_ = [mieng(np.array(A + B), day, m)]
        for s in np.linspace(.22, .78, 5):
            for v in (-1, 1): e = float(np.interp(s, t, f)) * .72; o = p + d * l * s; u = d * .75 + n * v; u /= np.linalg.norm(u); c = np.array([-u[1], u[0]]) * .9 * k; R_.append(mieng(np.array([o - c, o + u * e, o + c]), .0004, 'logo-gan', vat=.0001, c=day))
        c = n * 2. * k; R_.append(mieng(np.array([p + d * l * .10 - c, p + d * l * .92, p + d * l * .10 + c]), .0005, 'logo-gan', vat=.0001, c=day)); return R_
    L += la((66, 390), (233, 532), 78) + la((222, 452), (411, 594), 84); return L
def bien_hy_garden(rong=1.47):
    """Cả dòng logo + HỶ GARDEN + COFFEE & WORK SPACE, tâm ở giữa. Tỉ lệ theo ảnh thật."""
    s = rong / 1.47; L = bien(logo_hy(.155 * s), dich(-.575 * s, 0, 0)); a = -.385 * s; t, w = chu3d('HỶ', .125 * s, 'logo-cam', gian=1.02, canh='trai', a=a, b=-.022 * s); L += t; t, w2 = chu3d('GARDEN', .125 * s, 'logo-xanh', gian=1.02, canh='trai', a=a + w + .045 * s, b=-.022 * s); L += t; W = w + .045 * s + w2; t, w3 = chu3d('COFFEE & WORK SPACE', .036 * s, 'logo-chu', font='Inter-Bold.otf', gian=1.10, vat=.0004, a=a + W / 2, b=-.105 * s); L += t; e = (W - w3) / 2 - .03 * s
    return L + [mieng(bo(a + x, a + x + e, -.0895 * s, -.0835 * s, .003 * s, 3), .0030, 'logo-chu', vat=.0004) for x in (0, W - e)]
