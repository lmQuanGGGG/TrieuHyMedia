# -*- coding: utf-8 -*-
"""Chọn vị trí máy cho hình bù, rồi chọn dần máy che được nhiều nhất. Có hai loại chỗ cần che:
  - lỗ hiện ra ngay trên đường máy: điểm máy đứng giữa hai mốc nhìn thấy mà ba mốc gần nhất không thấy (quan trọng nhất);
  - mặt khối không mốc nào thấy, chỉ lộ ra khi máy lệch khỏi đường vài chục phân.
Máy bù chỉ được tính là thấy khi nhìn không quá xiên và đứng không quá xa, để màu lấy về còn nét.
Riêng mặt dưới kệ thì đặt tám máy cách đều cho kín cả chiều dài.
  python chon_bu.py [thư-mục-out] [số hình]      ghi bu.json cạnh tệp này (khoảng hai phút, chỉ cần numpy và Pillow)"""
import sys, os, json
import multiprocessing as mp
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
ra = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, '..', 'out')
SO = int(sys.argv[2]) if len(sys.argv) > 2 else 22
sys.path.insert(0, ra)
import check

MOC = [-1.6, -.7] + [float(x) for x in range(16)] + [15.8]
# Chỗ đặt tay, thêm vào sau các chỗ máy chọn.
# Lòng loa ở trạm 1: tôn mỏng hơn dung sai độ sâu nên phép chọn ở dưới tưởng hình chỉ thấy mặt ngoài là đã thấy mặt trong.
# Từ đây thấy trọn lòng loa, hướng nhìn chỉ lệch 5 độ so với máy đi giữa trạm 0 và 1 nên men không đổi màu.
# Trạm 3 và trạm 7, đứng ngay trên đường máy ở chỗ điện thoại dừng (x = 2k + 0,44): cột màn hình che một mẩu mặt kệ, kẽ lá che lá phía sau.
# Hình chụp bên hông cũng thấy hai chỗ này nhưng gỗ và lá bóng phản chiếu khác hẳn, lấp vào thành vết sẫm.
TREN = (6.44, 14.44)
# Bốn chỗ tiếp theo cũng đứng trên đường máy, cho lúc món đồ còn ở rìa khung: tường sát mép trái khung bảng lịch, tường cuối kệ (khung ngang rộng hơn
# 46 độ mới thấy), mặt kệ ngay dưới loa, bên phải chồng kịch bản cùng mặt trước kệ sau chân kẹp trạm 3. Tìm bằng cách quét chỗ hở cả đường, bước 0,1 m, góc 46 và 60 độ.
# Chỗ cuối cùng chụp từ dưới kệ như tám hình trên, cho phần tường dưới kệ ở đầu phải.
THEM = [((1.6, -1.2, 1.28), (2.3, -.18, 1.08))] + [((x, -2.3, 1.45), (x, 0., 1.1)) for x in TREN] + [
    ((8.7, -2.3, 1.45), (9.7, 0., 1.2)), ((15.8, -2.3, 1.45), (16.35, 0., 1.2)), ((3.6, -2.3, 1.45), (2.6, 0., 1.2)), ((5.5, -2.3, 1.45), (5.5, 0., 1.15)),
    ((15.9, -2.5, .34), (17., -.05, .7))]


def nhuong(e, l):
    """Hình bên hông ở trạm đã có hình trên đường máy: kéo điểm nhìn về gần mắt, hướng nhìn giữ nguyên. Trang xếp hình bù theo look.x
    nên hình này thành xa hơn và nhường trọng số cho hình trên đường máy."""
    return [a + .3 * (b - a) for a, b in zip(e, l)] if min(abs(l[0] - x) for x in TREN) < .01 else l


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


def nhin(V, T, may, P, Nn=None, iz=None):
    """Điểm nào máy thấy; có pháp tuyến thì bỏ góc nhìn quá xiên và chỗ xa hơn 3 m."""
    iz = check.to_sau(V, T, may)[0] if iz is None else iz
    x, y, z = may.chieu(P)
    q = np.zeros(len(P), bool)
    I = np.nonzero((z > .05) & (x > .5) & (x < may.w - .5) & (y > .5) & (y < may.h - .5))[0]
    m = z[I] < 1 / np.maximum(iz[y[I].astype(int), x[I].astype(int)], 1e-6) * 1.0025 + .004
    if Nn is not None:
        d = may.e - P[I]
        x = np.linalg.norm(d, axis=1)
        m &= (np.abs((d * Nn[I]).sum(1)) / x > .10) & (x < 3)
    q[I[m]] = True
    return q


def ung_vien():
    """Tám máy thấp nhìn lên mặt dưới kệ, rồi máy trên cao, máy sát tường nhìn lưng đồ vật."""
    U = [((x, -2.5, .34), (x, -.05, .70)) for x in np.linspace(-.4, 15.4, 8)]
    for s in range(8):
        c = 2 * s + .44
        U += [((c + d, -.62, 1.92), (c + d * .4, -.15, 1.)) for d in (-.25, 0, .25)]
        U += [((c, -1.5, 1.95), (c, -.12, 1.05)), ((c, -1.5, .98), (c, -.05, 1.12))]
        U += [((c + d, y, z), (c, -.17, 1.06)) for d in (-.95, -.70, .70, .95) for y, z in ((-.05, 1.25), (-.24, 1.30), (-.05, 1.50))]
    return U


KHOI = {}


def nap():
    KHOI['k'] = check.doc_khoi()
    V, T = KHOI['k'][:2]
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    KHOI['n'] = n / np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-15)


def lo_tren_duong(x):
    """Những điểm ảnh máy ở x thấy mà ba mốc gần nhất không thấy: toạ độ, pháp tuyến."""
    V, T = KHOI['k'][:2]
    _, _, P, tri = check.diem_nhin(V, T, check.May((x, -2.3, 1.45), (x, 0, 1.45), 46, 384, 432))
    n = KHOI['n'][tri[tri >= 0]]
    for m in sorted(MOC, key=lambda m: abs(m - x))[:3]:
        may = check.May((m, -2.3, 1.45), (m, 0, 1.45), 46, 1024, 1152)
        if m not in KHOI:                                   # những chỗ gần nhau dùng chung bản đồ sâu của mốc
            KHOI[m] = check.to_sau(V, T, may)[0]
        k = ~nhin(V, T, may, P, iz=KHOI[m])
        P, n = P[k], n[k]
    return P, n


def xet(a):
    """Một máy ứng viên thấy được những điểm nào."""
    e, l, P, n = a
    return nhin(*KHOI['k'][:2], check.May(e, l, 60, 480, 480), P, n)


if __name__ == '__main__':
    nap()
    V, T, K, N = KHOI['k']
    with mp.Pool(min(4, os.cpu_count() or 1)) as p:
        H = p.map(lo_tren_duong, np.arange(-1.55, 15.8, .15), 29)
        Pd, Nd = np.concatenate([a for a, _ in H]), np.concatenate([b for _, b in H])
        print('điểm lỗ trên đường máy:', len(Pd), flush=True)
        P, Nn, g, st = lay_mau(V, T, K, N, np.random.RandomState(0))
        thay = np.any(p.starmap(nhin, [(V, T, check.May((x, -2.3, 1.45), (x, 0, 1.45), 46, 1024, 1152), P) for x in MOC], 2), 0)
        P, Nn, g, st = P[~thay], Nn[~thay], g[~thay], st[~thay]
        lech = np.any(p.starmap(nhin, [(V, T, check.May((x + .4, y, z), (x + .4, 0, l), 60, 384, 384), P, Nn) for x in np.arange(-1., 15.6, 1.)
                                       for y, z, l in ((-2.3, 1.15, 1.35), (-2.3, 1.75, 1.45), (-1.7, 1.30, 1.30), (-1.7, 1.70, 1.35))], 4), 0)
        k = lech | (g < 2)
        P, Nn, g, st, lech = P[k], Nn[k], g[k], st[k], lech[k]
        U = ung_vien()
        n = len(Pd)
        R = np.array(p.map(xet, [(e, l, np.concatenate([Pd, P]), np.concatenate([Nd, Nn])) for e, l in U], 4))
    duoc = R.any(0)
    w = np.zeros(R.shape[1])
    w[:n][duoc[:n]] = 2.5 / max(1, duoc[:n].sum())
    for m, h in [(lech & (g > 0), .8)] + [(st == q, .12) for q in range(8)] + [(lech & (st == q), .15) for q in range(8)] + [(g == 1, .4)]:
        m = m & duoc[n:]
        w[n:][m] += h / max(1, m.sum())
    print('lỗ trên đường có máy che được: %.1f%%' % (100 * duoc[:n].mean()), flush=True)
    da, chon = R[:8].any(0), []
    for i in range(SO - 8):
        j = 8 + int(((R[8:] & ~da) @ w).argmax())
        chon.append(j)
        da |= R[j]
        print(i, tuple(tuple(round(float(v), 2) for v in q) for q in U[j]), 'lỗ trên đường %.1f%%, chung %.0f%%' % (100 * da[:n][duoc[:n]].mean(), 100 * (da * w).sum() / w.sum()), flush=True)
    chon += range(8)
    t = os.path.join(D, 'bu.json')
    json.dump([dict(eye=[round(float(v), 3) for v in U[j][0]], look=[round(float(v), 3) for v in nhuong(*U[j])]) for j in chon] + [dict(eye=list(e), look=list(l)) for e, l in THEM], open(t + '.tam', 'w'), indent=0)
    os.replace(t + '.tam', t)
