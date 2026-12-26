# -*- coding: utf-8 -*-
"""Chọn vị trí máy cho hình bù. Đi dọc đường máy (ngang và dọc), nhìn rộng hơn khung thật một chút, gom những điểm trên khối mà không mốc nào
của bộ đó thấy; rồi chọn dần các máy góc rộng 88 độ che được nhiều điểm nhất, ưu tiên nhìn gần và nhìn thẳng mặt.
  python chon_bu.py [thư-mục-out] [số hình]      ghi bu.json cạnh tệp này (chỉ cần numpy và Pillow)
  python chon_bu.py [thư-mục-out] --thay 3       giữ các tấm khác, chọn lại riêng tấm 3 và đòi nhìn thẳng hơn: mạch gạch lõm 3,6 mm mà khối
                                                 xuất là mặt phẳng, nên nhìn tường gạch xiên quá 60 độ thì viên gạch in lên khối bị lệch chỗ"""
import sys, os, json, itertools
import multiprocessing as mp
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
ra = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else os.path.join(D, '..', 'out'))
THAY = int(sys.argv[sys.argv.index('--thay') + 1]) if '--thay' in sys.argv else None
SO = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 12
sys.path[:0] = [ra, D]
import check
import duong_may as DM

check.O = ra
V, T, K, N = check.doc_khoi()
NT = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
NT /= np.maximum(np.linalg.norm(NT, axis=1), 1e-15)[:, None]
BO = np.array([d['name'] in ('vuon', 'den-vuon', 'man-hinh') for d in N])      # vườn ở xa và mặt màn hình không cần bù


GACH = np.array([d['name'] == 'tuong-gach' for d in N])


def nhin(may, P, Nn=None, iz=None, xien=.12):
    """Điểm nào máy thấy; có pháp tuyến thì bỏ góc nhìn quá xiên (cos góc so với pháp tuyến dưới 'xien', một số hoặc từng điểm một số)."""
    iz = check.to_sau(V, T, may)[0] if iz is None else iz
    x, y, z = may.chieu(P)
    q = np.zeros(len(P), np.float32)
    I = np.nonzero((z > .05) & (x > 1) & (x < may.w - 1) & (y > 1) & (y < may.h - 1))[0]
    m = z[I] < 1 / np.maximum(iz[y[I].astype(int), x[I].astype(int)], 1e-6) * 1.003 + .005
    g = np.ones(len(I), np.float32)
    if Nn is not None:
        d = may.e - P[I]
        L = np.linalg.norm(d, axis=1)
        c = np.abs((d * Nn[I]).sum(1)) / L
        m &= c > (xien[I] if np.ndim(xien) else xien)
        g = np.clip(c * 2.2, .3, 1) * np.clip(1.6 / L, .35, 1)      # nét hơn khi đứng gần và nhìn thẳng
    q[I[m]] = g[m]
    return q


MAY = {}                                                             # bộ đệm sâu của mọi mốc, tính một lần rồi các tiến trình con dùng chung


def sau_moc(viec):
    bo, i = viec
    e, l, f = DM.goc_may(bo, i)
    m = check.May(e, l, f, *((720, 450) if bo == 'd' else (450, 800)))
    return viec, m, check.to_sau(V, T, m)[0].astype(np.float32)


def doc_duong(bo):
    """Các chỗ đứng giữa hai mốc liền nhau."""
    M = DM.MOC[bo]
    for (p0, e0, l0, _), (p1, e1, l1, _) in zip(M, M[1:]):
        for t in (.2, .4, .6, .8):
            yield np.array(e0) * (1 - t) + np.array(e1) * t, np.array(l0) * (1 - t) + np.array(l1) * t


def ho(viec):
    """Điểm hở nhìn thấy từ một chỗ trên đường máy."""
    bo, eye, look = viec
    fov, w, h = (70, 420, 250) if bo == 'd' else (58, 230, 420)
    m = check.May(eye, look, fov, w, h)
    yy, xx, P, tri = check.diem_nhin(V, T, m)
    t = tri[yy, xx]
    ok = ~BO[K[t]]
    P, t = P[ok], t[ok]
    thay = np.zeros(len(P), bool)
    for (b, i), (m, iz) in MAY.items():
        if b == bo:
            thay |= nhin(m, P, None, iz) > 0
    return P[~thay], NT[t[~thay]], GACH[K[t[~thay]]]


def ung_vien():
    U = []
    # chúc xuống mặt bàn
    for x in (-1.15, -.75, -.35, .05, .45, .85, 1.20):
        U += [((x, y, 1.45), (x + dx, .45, .74)) for y in (-.10, .25) for dx in (-.12, .12)]
    # sau loa, sau màn hình, sát tường nhìn ra
    for x in (-1.35, -.90, -.30, .22, .74, 1.20, 1.45):
        for y in (.62, 1.08):
            for z in (.92, 1.20, 1.65):
                for lx, ly, lz in ((x, .30, .80), (x - .5, .85, .85), (x + .5, .85, .85), (x + (.4 if x < .2 else -.4), 1.3, 1.1)):
                    U.append(((x, y, z), (lx, ly, lz)))
    # gầm bàn, sàn
    for x in (-1.6, -.8, 0, .8, 1.6):
        for y in (-.8, .4):
            for lx, ly, lz in ((x + .3, 1.2, .35), (x - .3, 1.2, .35), (x, .5, .72), (x + .4, .2, 0.)):
                U.append(((x, y, .42), (lx, ly, lz)))
    # ghế, tường trái, tường phải, trần, sàn phía sau
    U += [((-2.6, -.3, 1.3), (-1.7, -.7, .5)), ((-1.2, .0, 1.35), (-1.9, -.7, .5)), ((-1.0, -1.5, .7), (-1.9, -.6, .55)), ((-2.7, -1.5, .9), (-1.8, -.5, .55)), ((-2.6, .4, 1.0), (-1.9, -.6, .4)),
          ((-1.6, .6, 1.9), (-3.2, .3, 1.2)), ((-1.2, -2.8, 1.6), (-3.2, -1.2, 1.4)), ((1.4, -1.2, 1.7), (3.2, .3, 1.3)), ((1.2, -2.6, 1.7), (3.2, -1.2, 1.2)),
          ((.2, -1.6, 1.4), (.2, -.2, 3.1)), ((0, -2.6, 1.3), (0, -1.6, 0)), ((1.6, -1.2, 1.5), (2.2, .4, 0)), ((-2.2, -2.2, 1.6), (-1.6, -.8, 0)), ((2.4, .2, 1.4), (1.6, 1.3, 1.6)), ((2.6, -.2, 1.9), (1.0, 1.2, 1.6))]
    # kệ
    U += [((x, y, z), (x + dx, 1.25, 1.95)) for x in (-1.1, -.3, .5, 1.3) for y in (.70,) for z in (1.62, 2.25) for dx in (-.35, .35)]
    return U


EP = [((-.95, -.02, 1.42), (-1.02, .42, .74)),                       # ba tấm luôn có: hai tấm chúc xuống mặt bàn,
      ((5.0, 1.75, 1.80), (6.0, 6.3, 1.9)),                          # một tấm đứng ngoài cửa nhìn trọn vườn: nan cửa che những dải vườn hẹp mà không mốc nào nhìn qua được
      ((.95, .0, 1.42), (1.02, .46, .74))]


def trong_troi(e):
    """Chỗ đứng phải thoáng: không điểm khối nào gần dưới 9 cm."""
    return np.min(np.linalg.norm(TAM - np.array(e), axis=1)) > .09


rs = np.random.RandomState(0)
_A = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1)
_i = rs.choice(len(T), 60000, p=_A / _A.sum())
_i = np.concatenate([_i, np.nonzero(_A < 1e-3)[0]])
_u, _v = rs.rand(2, len(_i))
_m = _u + _v > 1
_u[_m], _v[_m] = 1 - _u[_m], 1 - _v[_m]
TAM = V[T[_i, 0]] + _u[:, None] * (V[T[_i, 1]] - V[T[_i, 0]]) + _v[:, None] * (V[T[_i, 2]] - V[T[_i, 0]])


def cham(viec):
    (e, l), P, Nn, xien = viec
    return nhin(check.May(e, l, 88, 320, 240), P, Nn, None, xien)


def ghi(L):
    t = os.path.join(D, 'bu.json')
    json.dump([dict(eye=[round(float(v), 3) for v in e], look=[round(float(v), 3) for v in l]) for e, l in L], open(t + '.tam', 'w'), indent=0)
    os.replace(t + '.tam', t)


if __name__ == '__main__':
    with mp.Pool(4) as p:
        MAY.update({v: (m, iz) for v, m, iz in p.imap_unordered(sau_moc, [(bo, i) for bo in 'dm' for i in range(DM.so_goc(bo))])})
    with mp.Pool(4) as p:                                           # tách tiến trình mới để có sẵn bộ đệm vừa tính
        viec = [(bo, e, l) for bo in 'dm' for e, l in doc_duong(bo)]
        kq = p.map(ho, viec, 2)
        P, Nn, G = np.vstack([k[0] for k in kq]), np.vstack([k[1] for k in kq]), np.concatenate([k[2] for k in kq])
        tl = sum(len(k[0]) for k in kq) / sum(420 * 250 if v[0] == 'd' else 230 * 420 for v in viec)
        print(f'{len(viec)} chỗ giữa mốc, trung bình {100 * tl:.2f}% khung hình không mốc nào thấy', flush=True)
        c = np.unique(np.round(P / .012).astype(int), axis=0, return_index=True, return_counts=True)      # gom ô 12 mm, nhớ số lần thấy
        P, Nn, w = P[c[1]], Nn[c[1]], np.sqrt(c[2].astype(float))
        xien = np.where(G[c[1]], .5, .25) if THAY is not None else .12
        U = EP + ung_vien()
        if THAY is not None:                                        # thêm những chỗ nhìn vào tường sau màn hình, sau loa
            U += [((x, y, z), (x + dx, 1.3, lz)) for x in (-.95, -.6, -.1, .3, .7, .95, 1.2, 1.45, 1.7) for y in (.35, .55, .75, .95) for z in (.85, 1.05, 1.3, 1.6, 1.85)
                  for dx, lz in ((0, 1.1), (-.35, 1.1), (.35, 1.1), (0, .85), (-.5, .9), (.5, .9))]
        U = U[:len(EP)] + [u for u in U[len(EP):] if trong_troi(u[0])]
        print(len(P), 'điểm hở,', len(U), 'chỗ đặt máy thử', flush=True)
        if THAY is not None:
            cu = [(tuple(b['eye']), tuple(b['look'])) for b in DM.bu()]
            da = np.array(p.map(cham, [(u, P, Nn, xien) for i, u in enumerate(cu) if i != THAY], 1)).max(0)
            con = da == 0
            print(f'không tính tấm {THAY}: còn hở {100 * w[con].sum() / w.sum():.1f}%', flush=True)
            R = np.array(p.map(cham, [(u, P[con], Nn[con], xien[con]) for u in U], 4), np.float32)
            diem = (R > 0) @ w[con] + .3 * (R @ w[con])
            j = int(diem.argmax())
            cu[THAY] = U[j]
            print(f'tấm {THAY}:', U[j], f'lấp thêm {100 * ((R[j] > 0) * w[con]).sum() / w.sum():.1f}%', flush=True)
            ghi(cu)
            sys.exit(0)
        R = np.array(p.map(cham, [(u, P, Nn, xien) for u in U], 4), np.float32)
    da, chon = np.zeros(len(P), np.float32), []
    for i in range(SO):
        them = (np.maximum(R, da[None]) - da[None]) @ w
        them[chon] = -1
        j = i if i < len(EP) else int(them.argmax())
        chon.append(j)
        da = np.maximum(da, R[j])
        print(i, [round(x, 2) for x in U[j][0]], '->', [round(x, 2) for x in U[j][1]], f'thêm {100 * them[j] / w.sum():.1f}%, tổng thấy {100 * ((da > 0) * w).sum() / w.sum():.1f}%', flush=True)
    ghi([U[j] for j in chon])
