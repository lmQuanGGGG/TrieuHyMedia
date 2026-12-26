# -*- coding: utf-8 -*-
"""Chọn vị trí máy cho hình bù: lấy mẫu mặt khối, tìm chỗ không mốc d nào thấy, rồi chọn dần máy che được nhiều nhất.
  python chon_bu.py [thư-mục-out] [số hình]      ghi bu.json cạnh tệp này (khoảng ba phút, chỉ cần numpy và Pillow)"""
import sys, os, json
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
ra = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, '..', 'out')
SO = int(sys.argv[2]) if len(sys.argv) > 2 else 20
sys.path.insert(0, ra)
import check

MOC = [-1.6, -.7] + [float(x) for x in range(16)] + [15.8]


def lay_mau(V, T, K, N, rs):
    """60 nghìn điểm trên đồ vật, 40 nghìn trên kệ, 40 nghìn trên tường sàn, rải theo diện tích."""
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    n = np.cross(b - a, c - a)
    A = np.linalg.norm(n, axis=1) / 2
    n /= np.maximum(2 * A[:, None], 1e-15)
    g = np.array([0 if 'station' in d else 1 if d['name'].startswith('ke') else 2 for d in N])
    i = np.concatenate([rs.choice(np.nonzero(g[K] == q)[0], so, p=A[g[K] == q] / A[g[K] == q].sum()) for q, so in ((0, 60000), (1, 40000), (2, 40000))])
    u, v = rs.rand(2, len(i))
    m = u + v > 1
    u[m], v[m] = 1 - u[m], 1 - v[m]
    return a[i] + u[:, None] * (b[i] - a[i]) + v[:, None] * (c[i] - a[i]), n[i], g[K[i]], np.array([d.get('station', -1) for d in N])[K[i]]


def nhin(V, T, may, P, Nn=None):
    """Điểm nào máy thấy; có pháp tuyến thì bỏ góc nhìn quá xiên."""
    iz, _ = check.to_sau(V, T, may)
    x, y, z = may.chieu(P)
    q = np.zeros(len(P), bool)
    I = np.nonzero((z > .05) & (x > .5) & (x < may.w - .5) & (y > .5) & (y < may.h - .5))[0]
    m = z[I] < 1 / np.maximum(iz[y[I].astype(int), x[I].astype(int)], 1e-6) * 1.0025 + .004
    if Nn is not None:
        d = may.e - P[I]
        m &= np.abs((d * Nn[I]).sum(1)) / np.linalg.norm(d, axis=1) > .10
    q[I[m]] = True
    return q


def ung_vien():
    """Máy thấp nhìn lên mặt dưới kệ, máy trên cao, máy sát tường nhìn lưng đồ vật."""
    U = [((x, -2.5, .34), (x, -.05, .70)) for x in np.arange(-1., 16.6, .5)]
    for s in range(8):
        c = 2 * s + .44
        U += [((c + d, -.62, 1.92), (c + d * .4, -.15, 1.)) for d in (-.25, 0, .25)]
        U += [((c, -1.5, 1.95), (c, -.12, 1.05)), ((c, -1.5, .98), (c, -.05, 1.12))]
        U += [((c + d, y, z), (c, -.17, 1.06)) for d in (-.95, -.70, .70, .95) for y, z in ((-.05, 1.25), (-.24, 1.30), (-.05, 1.50))]
    return U


if __name__ == '__main__':
    V, T, K, N = check.doc_khoi()
    P, Nn, g, st = lay_mau(V, T, K, N, np.random.RandomState(0))
    thay = np.zeros(len(P), bool)
    for x in MOC:
        thay |= nhin(V, T, check.May((x, -2.3, 1.45), (x, 0, 1.45), 46, 1024, 1152), P)
    P, Nn, g, st = P[~thay], Nn[~thay], g[~thay], st[~thay]
    print('điểm mẫu không mốc nào thấy:', len(P), flush=True)
    lech = np.zeros(len(P), bool)                          # chỗ lộ ra khi máy lệch khỏi đường vài chục phân
    for x in np.arange(-1., 15.6, 1.):
        for y, z, l in ((-2.3, 1.15, 1.35), (-2.3, 1.75, 1.45), (-1.7, 1.30, 1.30), (-1.7, 1.70, 1.35)):
            lech |= nhin(V, T, check.May((x + .4, y, z), (x + .4, 0, l), 60, 512, 512), P, Nn)
    U = ung_vien()
    R = np.array([nhin(V, T, check.May(e, l, 60, 360, 360), P, Nn) for e, l in U])
    duoc = R.any(0)
    w = np.zeros(len(P))
    for m, h in [(lech & (g > 0), 1.6)] + [(st == q, .32) for q in range(8)] + [(lech & (st == q), .28) for q in range(8)] + [(g == 1, 1.), (g == 2, .35)]:
        m = m & duoc
        w[m] += h / max(1, m.sum())
    da, chon = np.zeros(len(P), bool), []
    for i in range(SO):
        j = int(((R & ~da) @ w).argmax())
        chon.append(j)
        da |= R[j]
        print(i, U[j], 'che được %.0f%%' % (100 * (da * w).sum() / w.sum()), flush=True)
    t = os.path.join(D, 'bu.json')
    json.dump([dict(eye=[round(float(v), 3) for v in U[j][0]], look=[round(float(v), 3) for v in U[j][1]]) for j in chon], open(t + '.tam', 'w'), indent=0)
    os.replace(t + '.tam', t)
