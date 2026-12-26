# -*- coding: utf-8 -*-
"""Chỉnh lưới của khối giao sau khi tỉa: tách đỉnh ở cạnh gấp gắt, chia nhỏ mặt phẳng lớn. Không đổi hình dạng, chỉ để màu đỉnh bám đúng chỗ."""
import numpy as np


def tach_gap(q, t, lo, hi, goc=50.):
    """Tách đỉnh ở cạnh gấp gắt. Chụp đèn trắng trong đen ngoài mà chung đỉnh ở vành thì màu dự phòng hai mặt pha vào nhau."""
    p = lo + q / 65535. * (hi - lo); n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); t = t.copy(); them = []; ke = [[] for _ in q]
    for i, (a, b, c) in enumerate(t.tolist()):
        for k in (a, b, c): ke[k].append(i)
    goc_t = t.copy()
    for v, L in enumerate(ke):
        nhom = {i: i for i in L}
        def goc_(i):
            while nhom[i] != i: i = nhom[i]
            return i
        for x, i in enumerate(L):
            for j in L[x + 1:]:
                if len(set(goc_t[i]) & set(goc_t[j])) > 1 and n[i] @ n[j] > np.cos(np.radians(goc)): nhom[goc_(j)] = goc_(i)
        for g in sorted({goc_(i) for i in L})[1:]:
            for i in L:
                if goc_(i) == g: t[i][goc_t[i] == v] = len(q) + len(them)
            them.append(v)
    return (np.concatenate([q, q[them]]) if them else q), t


def chia_mat(q, t, lo, hi, to):
    """Chia đôi ở cạnh dài nhất những tam giác rộng hơn `to` mét vuông. Hai mặt chung cạnh thì cùng chia ở một điểm nên không hở khe."""
    q = q.astype(np.int64); t = t.copy()
    while True:
        p = lo + q / 65535. * (hi - lo); a, b, c = (p[t[:, k]] for k in range(3)); S = .5 * np.linalg.norm(np.cross(b - a, c - a), axis=1); L = np.stack([np.linalg.norm(c - b, axis=1), np.linalg.norm(a - c, axis=1), np.linalg.norm(b - a, axis=1)], 1); dai = L.argmax(1)
        if not (S > to).any(): return q.astype(np.uint16), t
        r = np.arange(len(t)); e = np.sort(np.stack([t[:, [1, 2]], t[:, [2, 0]], t[:, [0, 1]]], 1), 2); khoa, ma = np.unique(e.reshape(-1, 2), axis=0, return_inverse=True); ma = ma.reshape(-1, 3); chia = np.zeros(len(khoa), bool); chia[ma[r, dai][S > to]] = True
        while True:                                          # tam giác nào có cạnh bị chia thì cạnh dài nhất của nó cũng phải chia
            k = chia[ma].any(1) & ~chia[ma[r, dai]]
            if not k.any(): break
            chia[ma[r, dai][k]] = True
        moi = np.full(len(khoa), -1); moi[chia] = len(q) + np.arange(chia.sum()); q = np.concatenate([q, (q[khoa[chia, 0]] + q[khoa[chia, 1]]) // 2])
        s = (dai[:, None] + np.arange(3)) % 3; v, m = t[r[:, None], s], moi[ma[r[:, None], s]]          # xoay cho cạnh dài nhất nằm đối diện đỉnh đầu
        nguyen = m[:, 0] < 0; R = [t[nguyen]]; v, m = v[~nguyen], m[~nguyen]; m0, m1, m2 = m.T; k = m2 < 0
        R += [np.stack([v[k, 0], v[k, 1], m0[k]], 1), np.stack([v[~k, 0], m2[~k], m0[~k]], 1), np.stack([m2[~k], v[~k, 1], m0[~k]], 1)]; k = m1 < 0
        R += [np.stack([v[k, 0], m0[k], v[k, 2]], 1), np.stack([v[~k, 0], m0[~k], m1[~k]], 1), np.stack([m1[~k], m0[~k], v[~k, 2]], 1)]; t = np.concatenate(R)


SAN = ('san-go-khoi', 'san-quan', 'san-van-phong', 'san-hanh-lang', 'san-tren', 'dat-vuon')
THAM = ('tham-quan', 'vp-tham', 'tren-tham')
def rong(ten):
    """Mặt rộng nhất cho phép (mét vuông) theo tên lưới. Thảm và sàn chia mau nhất vì bóng chân ghế và các ô màu của thảm nằm ở đó."""
    if ten in ('dat-xa', 'nha-xa', 'troi', 'kinh', 'kinh-tren', 'quan-ti-vi'): return None
    if ten == 'dat-vuon': return .07
    if ten in THAM: return .02
    return .034 if ten in SAN else .16 if ten.startswith(('tuong', 'rao')) else .3
