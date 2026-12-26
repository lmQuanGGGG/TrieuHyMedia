# -*- coding: utf-8 -*-
"""Nối các mốc bằng đường cong trơn rồi kiểm tra máy đi không chạm vật nào trong bán kính 12 cm.
  TEX=... python kiem_duong.py            (in khoảng cách gần nhất dọc đường máy của khung ngang và khung dọc)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import duong_may as DM


def pchip_catmull(P, Q, t):
    """Catmull-Rom không đều theo tiến độ P qua các điểm Q; hai đầu kéo dài thẳng."""
    P, Q = np.asarray(P, float), np.asarray(Q, float)
    n = len(P)
    m = np.zeros_like(Q)
    for i in range(n):
        if i == 0:
            m[i] = (Q[1] - Q[0]) / (P[1] - P[0])
        elif i == n - 1:
            m[i] = (Q[-1] - Q[-2]) / (P[-1] - P[-2])
        else:
            a, b = P[i] - P[i - 1], P[i + 1] - P[i]
            m[i] = ((Q[i] - Q[i - 1]) / a * b + (Q[i + 1] - Q[i]) / b * a) / (a + b)
    k = np.clip(np.searchsorted(P, t, 'right') - 1, 0, n - 2)
    h = P[k + 1] - P[k]
    s = ((t - P[k]) / h)[:, None]
    h = h[:, None]
    return (2 * s ** 3 - 3 * s ** 2 + 1) * Q[k] + (s ** 3 - 2 * s ** 2 + s) * h * m[k] + (-2 * s ** 3 + 3 * s ** 2) * Q[k + 1] + (s ** 3 - s ** 2) * h * m[k + 1]


def cay_bvh():
    import bpy
    from mathutils.bvhtree import BVHTree
    V, F, T = [], [], []
    g = 0
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        me = o.data
        n = len(me.vertices)
        co = np.empty(n * 3, np.float32)
        me.vertices.foreach_get('co', co)
        M = np.array(o.matrix_world)
        co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        V.append(co)
        me.calc_loop_triangles()
        tr = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get('vertices', tr)
        F.append(tr.reshape(-1, 3) + g)
        T += [o.name] * (len(tr) // 3)
        g += n
    V, F = np.concatenate(V), np.concatenate(F)
    return BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True), T


if __name__ == '__main__':
    import canh
    canh.dung_canh()
    B, T = cay_bvh()
    xau = 0
    for ten, moc in (('d', DM.D), ('m', DM.M)):
        t = np.linspace(0, 1, 1201)
        duong = pchip_catmull(DM.P, [m[0] for m in moc], t)
        gan = []
        for tt, p in zip(t, duong):
            q = B.find_nearest(p.tolist())
            gan.append((q[3], tt, T[q[2]], p.round(2).tolist()))
        print(f'== {ten}: gần nhất', min(gan))
        for i, p in enumerate(DM.P):
            e = [g for g in gan if abs(g[1] - p) < .04]
            print(f'  mốc {i:02d} p={p:.2f}', 'gần nhất quanh mốc: %.2f m ở p=%.3f, %s, máy ở %s' % min(e))
        x = [g for g in gan if g[0] < .12]
        xau += len(x)
        for g in x[::12]:
            print('  CHẠM', g)
        # nhảy góc nhìn: tốc độ quay lớn nhất
        nhin = pchip_catmull(DM.P, [m[1] for m in moc], t) - duong
        a = np.unwrap(np.arctan2(nhin[:, 0], nhin[:, 1]))
        print('  quay nhanh nhất %.0f độ cho mỗi 1%% cuộn' % np.degrees(np.abs(np.diff(a)).max() / (t[1] - t[0]) * .01), ', quãng đường %.1f m' % np.linalg.norm(np.diff(duong, axis=0), axis=1).sum())
    print('SẠCH' if not xau else f'CÒN {xau} điểm chạm')
