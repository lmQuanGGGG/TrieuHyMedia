# -*- coding: utf-8 -*-
"""Nối 16 mốc bằng đường cong trơn, bắn tia và đo khoảng cách tới mọi vật.  python kiem_duong.py [d|m] [--tim]
Máy không được có vật nào trong bán kính 12 cm, trừ kính quanh mốc 04 và sàn tầng trên giữa mốc 12 và 13."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import nha, duong
R = .12


def cay_vat(C, bo_qua=lambda ten: False):
    """Mỗi món một cây BVH trong toạ độ nhà (mọi bản), dùng lưới dựng hình."""
    L = []
    for m in C.mon:
        if m['loai'] == 'troi' or bo_qua(m['ten']) or not m['ve']: continue
        V = np.concatenate([p.V for p in m['phan']]); o = np.cumsum([0] + [len(p.V) for p in m['phan']]); T = np.concatenate([p.T + o[i] for i, p in enumerate(m['phan'])]); mat = np.concatenate([np.full(len(p.T), i) for i, p in enumerate(m['phan'])])
        for k, M in enumerate(m['M']):
            W = V @ M[:3, :3].T + M[:3, 3]; L.append((m['ten'] + ('-%02d' % k if len(m['M']) > 1 else ''), W.min(0), W.max(0), BVHTree.FromPolygons(W.tolist(), T.tolist()), [p.m for p in m['phan']], mat))
    return L
def gan_nhat(L, p, r):
    """Các vật trong bán kính r quanh p: (khoảng cách, tên, vật liệu)."""
    p = np.asarray(p, float); K = []
    for ten, a, b, t, ms, mat in L:
        if (p < a - r).any() or (p > b + r).any(): continue
        q = t.find_nearest(Vector(p), r)
        if q[0] is not None: K.append((q[3], ten, ms[mat[q[2]]], tuple(round(x, 3) for x in q[0])))
    return sorted(K)


if __name__ == '__main__':
    bo = sys.argv[1] if len(sys.argv) > 1 else 'd'; C = nha.dung_canh(False); L = cay_vat(C); S = np.linspace(0, 1, 601); X = np.array([duong.tai(bo, s)[0] for s in S]); hong = {}; xa = 9.
    for s, p in zip(S, X):
        for d, ten, m, q in gan_nhat(L, p, R):
            if m.startswith('kinh') and .24 < s < .33: continue
            if .67 < s < .81 and ten.startswith(('tran', 'san-tren', 'tren-san', 'vp-tran', 'san-tang')): continue
            k = hong.setdefault((ten, m), [9., 0, 0, s, s]); k[4] = s
            if d < k[0]: k[0], k[1], k[2] = d, s, q
    v = np.linalg.norm(np.diff(X, axis=0), axis=1); a = np.degrees(np.arccos(np.clip([np.dot(X[i + 1] - X[i], X[i] - X[i - 1]) / max(v[i] * v[i - 1], 1e-12) for i in range(1, len(X) - 1)], -1, 1))); print('đường', bo, 'dài %.1f m' % v.sum(), 'gãy lớn nhất %.2f độ' % a.max())
    print('chạm:' if hong else 'KHÔNG chạm vật nào trong bán kính 12 cm')
    for (ten, m), k in sorted(hong.items(), key=lambda t: t[1][3]): print('  %-26s %-14s gần nhất %.3f m ở p=%.3f tại %s, từ p=%.3f tới %.3f' % (ten, m, k[0], k[1], k[2], k[3], k[4]))
