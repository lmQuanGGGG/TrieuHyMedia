# -*- coding: utf-8 -*-
"""Rà lỗi dựng khối mà mắt dễ bỏ qua. Chạy sau mỗi lần sửa khối, trước khi dựng hình.   python soat_khoi.py [<khối thô từ xuat.py>]
1. Mặt ngược: pháp tuyến đỉnh ngược chiều tam giác thì Cycles tính mặt đó đen kịt (hộp cửa cuốn trong quán từng bị).
2. Cây ngoài sân lọt vào trong phòng (một tàu lá chuối từng đâm xuyên tường trước). Cần thư mục khối thô.
3. Mặt trùng: hai mặt song song nằm cùng chỗ, cách nhau dưới 0,3 mm, trong những gì các hình nhìn thấy; Cycles dựng ra ô đen. Cần thư mục khối thô.
In ra món, chỗ và hình nhìn thấy; không in gì thêm là sạch."""
import sys, os, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nha, duong
PHONG = {'quán': ((-8.95, -1.43, .02), (.95, 4.70, 3.15)), 'văn phòng': ((1.12, .02, .02), (8.95, 7.10, 3.00)), 'tầng trên': ((1.10, .05, 3.42), (9.00, 7.10, 6.30))}
NGOAI = ('vuon', 'chuoi', 'trau', 'thien', 'co-la', 'cay-', 'leo-', 'truc', 'rang', 'chan-vit', 'da-cuoi')


def mat_nguoc():
    for m in nha.dung_canh(False).mon:
        for p in m['phan']:
            if not len(p.T): continue
            a, b, c = (p.V[p.T[:, k]] for k in range(3)); g = np.cross(b - a, c - a); n = p.N[p.T].sum(1); dt = np.linalg.norm(g, axis=1); x = (g * n).sum(1) < -.05 * dt * np.linalg.norm(n, axis=1)
            if .5 * dt[x].sum() > 2e-4: print('mặt ngược: %s (%s) %d trên %d tam giác, %.3f m2' % (m['ten'], p.m, x.sum(), len(p.T), .5 * dt[x].sum()))


def khoi(tho):
    import importlib.util
    sp = importlib.util.spec_from_file_location('chk', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out', 'check.py')); K = importlib.util.module_from_spec(sp); sys.modules['chk'] = K; sp.loader.exec_module(K); K.O = tho; return (K, *K.doc_khoi())


def lot_nha(K, V, T, NT, ND):
    c = V[T].mean(1); ten = np.array([n['name'] for n in ND])[NT]; ngoai = np.array([t.startswith(NGOAI) for t in ten])
    for k, (a, b) in PHONG.items():
        q = ngoai & (c > np.array(a)).all(1) & (c < np.array(b)).all(1)
        for t in np.unique(ten[q]): z = q & (ten == t); print('cây lọt vào %s: %s, %d tam giác, từ %s tới %s' % (k, t, z.sum(), np.round(c[z].min(0), 2), np.round(c[z].max(0), 2)))


def mat_trung(K, V, T, NT, ND):
    from mathutils.bvhtree import BVHTree
    B = BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True); G = K.phap_tuyen(V, T, np.arange(len(T))); dem = collections.Counter(); cho = {}
    for bo, (n, w, h) in dict(d=(16, 400, 250), m=(16, 220, 390), fill=(20, 340, 255)).items():
        for i in range(n):
            e, l, f = duong.hinh(bo, i); m = K.May(e, l, f, w, h); y, x, P, tri = K.diem_nhin(V, T, m); t = tri[y, x]
            for k in range(len(P)):
                a = int(t[k])
                for _, _, b, _ in B.find_nearest_range(P[k], 3e-4):
                    if b != a and abs(float(G[a] @ G[b])) > .98 and not set(T[a]) & set(T[b]):
                        c = (ND[NT[a]]['name'], ND[NT[b]]['name'], tuple(np.round(P[k] / .25).astype(int))); dem[c] += 1; cho.setdefault(c, '%s-%02d ở (%.2f, %.2f), điểm %s' % (bo, i, x[k] / w, y[k] / h, np.round(P[k], 2))); break
    for (a, b, c), n in dem.most_common(60): print('mặt trùng: %s | %s, %d điểm, %s' % (a, b, n, cho[(a, b, c)]))


if __name__ == '__main__':
    mat_nguoc()
    if len(sys.argv) > 1: Q = khoi(os.path.abspath(sys.argv[1])); lot_nha(*Q); mat_trung(*Q)
    print('soát xong')
