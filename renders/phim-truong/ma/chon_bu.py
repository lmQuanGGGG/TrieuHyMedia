# -*- coding: utf-8 -*-
"""Chọn chỗ đặt máy cho 12 hình bù (fill) -> bu.json. Dựng chúng xong thì chạy chon_doan.py để tính công thức từng đoạn.
  python chon_bu.py [thư-mục-out]               # chọn cả 12 tấm
  python chon_bu.py [thư-mục-out] --giu-bu=11   # giữ 11 tấm đầu trong bu.json, chọn lại tấm cuối
Cách chọn: đi dọc đường máy của khung ngang và khung dọc, mỗi điểm trên màn hình chấm xem hình tốt nhất đang có cho nó tốt tới đâu:
  - có hình nào thấy nó không;
  - hình đó có đủ nét không (một điểm màn hình ứng với mấy điểm hình): máy lướt sát đồ vật mà chỉ có hình chụp từ xa thì bị nhoè;
  - hình đó nhìn từ hướng có gần hướng đang nhìn không (mặt bóng đổi vệt sáng theo hướng nhìn).
Rồi thử vài trăm chỗ đặt máy góc ngang 88 độ, mỗi lượt lấy chỗ làm màn hình tốt lên nhiều nhất."""
import sys, os, json, time
import multiprocessing as mp
import numpy as np
DAY = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DAY)
GIU = next((int(a.partition('=')[2]) for a in sys.argv if a.startswith('--giu-bu=')), 0)
RA = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(DAY, '..', 'out'))
sys.path.insert(0, os.path.join(DAY, '..', 'out'))
import check
import duong_may as DM
from kiem_duong import don_dieu

SO = 12
BUOC = (.1, .2, .3, .4, .5, .6, .7, .8, .9)                             # chỗ xét trong mỗi đoạn; thưa hơn thì sót khoảnh khắc máy lướt sát máy quay phim
CO = {'d': (2240, 1.6), 'm': (1080, 9 / 16), 'fill': (1280, 4 / 3)}      # bề rộng hình thật, tỉ lệ khung
MAN = {'d': 1920, 'm': 1080}                                            # bề rộng màn hình đang xem
SAU = {'moc': 1200, 'fill': 260}                                        # bề rộng ảnh sâu dùng để xét che khuất; chỗ thử thì xét ở cỡ nhỏ cho nhanh
t0 = time.time()
rs = np.random.RandomState(11)
V, T, K, N = check.doc_khoi()
NO = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
NO /= np.linalg.norm(NO, axis=1)[:, None] + 1e-15
BONG = {'may-quay': (.85, 35.), 'man-nho-hinh': (.85, 35.), 'san': (.85, 35.)}               # mặt bóng: lệch hướng nhìn là sai vệt sáng, trừ nặng hơn
PA, PB = (np.array([BONG.get(n['name'], (.45, 60.))[k] for n in N]) for k in (0, 1))
NEN = [k for k, n in enumerate(N) if n['name'].startswith(('tuong', 'san', 'tran', 'phong-giay'))]
tieu = lambda w, fov: w / 2 / np.tan(np.radians(fov) / 2)


def duong(bo):
    """Đường máy: các mốc, thêm điểm giữa đường nếu có (duong_may.GIUA)."""
    moc = {'d': DM.D, 'm': DM.M}[bo]
    q = sorted([(p, e, l) for p, (e, l) in zip(DM.P, moc)] + [tuple(g) for g in getattr(DM, 'GIUA', {}).get(bo, [])], key=lambda x: x[0])
    return [x[0] for x in q], [x[1] for x in q], [x[2] for x in q]


def dung_o(bo, p):
    P, E, L = duong(bo)
    return don_dieu(P, E, np.array([p]))[0], don_dieu(P, L, np.array([p]))[0]


def mau_duong():
    ra = []
    for bo, w in (('d', 112), ('m', 63)):
        for i in range(11):
            for a in BUOC:
                p = DM.P[i] + (DM.P[i + 1] - DM.P[i]) * a
                e, l = dung_o(bo, p)
                m = check.May(e, l, DM.FOV[bo], w, round(w / CO[bo][1]))
                iz, tri = check.to_sau(V, T, m)
                j, c = np.nonzero(iz > 0)
                z = 1 / iz[j, c]
                P = m.e + z[:, None] * m.f + ((c + .5 - m.w / 2) / m.F * z)[:, None] * m.r - ((j + .5 - m.h / 2) / m.F * z)[:, None] * m.u
                d = P - m.e
                r = np.linalg.norm(d, axis=1)
                n = NO[tri[j, c]]
                ra.append(dict(bo=bo, doan=i, p=p, P=P, n=n, h=d / r[:, None], r=r, c=np.maximum(np.abs((d * n).sum(1)) / r, .02), vat=K[tri[j, c]], to=m.w * m.h))
    return ra


def chat(e, l, bo, S, wz=520, co=None):
    """Hình chụp từ (e, l) tốt tới đâu cho từng điểm màn hình trong S: 0 là không thấy, 1 là nét và cùng hướng."""
    rong, ti = co or CO[bo][0], CO[bo][1]
    m = check.May(e, l, DM.FOV[bo], wz, round(wz / ti))
    z = 1 / np.maximum(check.to_sau(V, T, m)[0], 1e-6)
    q = np.pad(z, 1, mode='edge')
    xa = np.max([q[1 + a:1 + a + m.h, 1 + b:1 + b + m.w] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0)
    x, y, z = m.chieu(S['P'])
    i = np.nonzero((z > .05) & (x > 1) & (x < m.w - 1) & (y > 1) & (y < m.h - 1))[0]
    i = i[z[i] < xa[y[i].astype(int), x[i].astype(int)] + .004 + .0015 * z[i]]
    d = S['P'][i] - m.e
    k = (d * S['n'][i]).sum(1) * (S['h'][i] * S['n'][i]).sum(1) > 0                        # cùng phía mặt với máy đang nhìn, như out/check.py
    i, d = i[k], d[k]
    r = np.linalg.norm(d, axis=1)
    c = np.abs((d * S['n'][i]).sum(1)) / r
    net = tieu(rong, DM.FOV[bo]) / S['F'][i] * S['r'][i] / r * np.minimum(1, c / S['c'][i])  # theo chiều bị kéo giãn nhất
    goc = np.degrees(np.arccos(np.clip((d * S['h'][i]).sum(1) / r, -1, 1)))
    s = np.clip((net - .2) / .5, 0, 1)
    ra = np.zeros(len(S['P']), np.float32)
    ra[i] = np.where(net < .05, 0, np.maximum(s * s * (3 - 2 * s), np.minimum(.08, net))) * (1 - PA[S['vat'][i]] * np.minimum(1, goc / PB[S['vat'][i]]))     # có hình mà nhoè vẫn hơn trống
    return ra


def gop(ds):
    S = {k: np.concatenate([s[k] for s in ds]) for k in ('P', 'n', 'h', 'r', 'c', 'vat')}
    S['F'] = np.concatenate([np.full(len(s['r']), tieu(MAN[s['bo']], DM.FOV[s['bo']])) for s in ds])
    S['w'] = np.concatenate([np.full(len(s['r']), 1 / s['to']) for s in ds])                # mỗi chỗ đứng nặng bằng nhau
    S['w'] = S['w'] * np.where((S['r'] < 1.1) & ~np.isin(S['vat'], NEN), 2.5, 1.)           # đồ vật lướt sát máy thì ai cũng để ý
    S['doan'] = np.concatenate([np.full(len(s['r']), s['doan']) for s in ds])
    S['bo'] = np.concatenate([np.full(len(s['r']), s['bo'] == 'm') for s in ds])
    return S


def viec(a):
    return chat(*a[:3], G['S'], SAU['fill' if a[2] == 'fill' else 'moc'], *a[3:])


G = {}
ich = lambda q: np.where(q > 0, np.minimum(q, .7) / .7, -4.)                               # tốt quá .7 thì khỏi cần hơn; khe trống lộ hơn vệt sáng lệch nhiều nên trừ nặng


def main():
    ds = mau_duong()
    S = gop(ds)
    print(f'{len(ds)} chỗ đứng, {len(S["r"]) / 1e6:.2f} triệu điểm, {time.time() - t0:.0f}s', flush=True)
    G['S'] = S
    so_cho = len(ds) / 2
    with mp.Pool(3) as pool:
        Q = {}
        ten = [(bo, i) for bo in 'dm' for i in range(12)]
        for (bo, i), q in zip(ten, pool.imap(viec, [({'d': DM.D, 'm': DM.M}[bo][i][0], {'d': DM.D, 'm': DM.M}[bo][i][1], bo) for bo, i in ten])):
            q[S['bo'] != (bo == 'm')] = 0                                                 # khung nào dùng hình khung nấy
            Q[f'{bo}-{i:02d}'] = q.astype(np.float16)
    den = [frozenset(DM.LOP[i + 1][0]) for i in range(11)]
    co = {f'{bo}-{i:02d}': [frozenset(DM.LOP[i][0])] + ([frozenset(DM.LOP[i][0]) | frozenset(DM.LOP[i][1])] if DM.LOP[i][1] else []) for bo in 'dm' for i in range(12)}
    cung = np.zeros(len(S['r']), np.float16)                                              # tốt nhất với hình đúng trạng thái đèn
    moi = np.zeros(len(S['r']), np.float16)                                               # tốt nhất với mọi hình của khung đó
    for n, q in Q.items():
        moi = np.maximum(moi, q)
        cung = np.maximum(cung, np.where(np.isin(S['doan'], [k for k in range(11) if den[k] in co[n]]), q, 0))
    for bo in (0, 1):
        k = S['bo'] == bool(bo)
        tb = lambda v: 100 * (S['w'][k] * v[k]).sum() / so_cho
        print(f"{'dm'[bo]}: chỉ hình đúng đèn: trống {tb(cung == 0):.2f}%, kém {tb((cung < .35) & (cung > 0)):.2f}%, điểm {tb(ich(cung)):.2f} | mọi mốc cộng lại đúng đèn: trống {tb(moi == 0):.2f}%, kém {tb((moi < .35) & (moi > 0)):.2f}%, điểm {tb(ich(moi)):.2f}", flush=True)
        for d in range(11):
            j = k & (S['doan'] == d)
            v = S['w'][j] * (1 - ich(moi[j]))
            top = np.bincount(S['vat'][j], v, len(N))
            print(f"   đoạn {d:02d}-{d + 1:02d}: đúng đèn {100 * (S['w'][j] * ich(cung[j])).sum() / len(BUOC):.1f}, mọi mốc {100 * (S['w'][j] * ich(moi[j])).sum() / len(BUOC):.1f} | còn kém ở " + ', '.join(f'{N[q]["name"]} {100 * top[q] / len(BUOC):.1f}' for q in np.argsort(-top)[:5]), flush=True)
    # chỉ giữ những điểm còn kém để thử chỗ đặt máy cho nhanh
    kem = np.nonzero(ich(moi) < .93)[0]
    S2 = {k: v[kem] for k, v in S.items()}
    G['S'] = S2
    tot = moi[kem].astype(np.float32)
    nang = S2['w'] * (1 - ich(tot))
    THU = [((-3.1, 3.1, 2.1), (-2.1, 2.98, 2.)), ((4.45, -.55, 1.25), (2.9, 1.2, .35)), ((2.45, 2.0, .42), (4.3, 3.0, .35)),          # sau phông, sau xe, gầm bàn
           ((2.3, 3.62, 1.35), (.2, 3.5, .5)), ((4.55, 1.45, .55), (3.2, 3.1, .45)), ((-3.0, -.2, 1.9), (-2.7, 2.2, 0.)), ((.4, -2.6, 2.1), (.6, -.6, 0.)),
           ((2.3, -1.6, 2.0), (3.0, .3, 0.)), ((.2, .2, 1.9), (.25, 2.0, .1)), ((1.9, 2.6, 1.9), (2.6, 1.2, 0.)), ((1.83, -3.97, 1.05), (1.3, -1.88, .45)), ((2.06, -.19, .95), (1.53, .81, .22))]
    for bo in 'dm':                                                                       # ngay trên đường máy, nhìn theo hướng máy
        for i in range(11):
            for a in (.25, .35, .45, .55, .65, .75) if bo == 'd' else (.3, .5, .7):
                e, l = dung_o(bo, DM.P[i] + (DM.P[i + 1] - DM.P[i]) * a)
                THU.append((tuple(e.round(3)), tuple(l.round(3))))
    for x in (.8, 1., 1.15, 1.25, 1.35, 1.5):                                             # quanh lưng máy quay phim, chỗ đường máy lướt qua sát nhất
        for y in (-2.25, -2.0, -1.75):
            for z in (1.45, 1.55, 1.7):
                THU += [((x, y, z), (.95 + (x - .95) * .2, -1.35, 1.36)), ((x, y, z), (1.0, -1.65, 1.3))]
    chon = rs.choice(len(kem), 330, p=nang / nang.sum())
    for i in chon:                                                                        # quanh chỗ còn kém, đứng về phía máy đang đứng
        L = min(S2['r'][i], 2.4) * rs.uniform(.45, 1.)
        h = -S2['h'][i] + rs.normal(size=3) * .28
        e = S2['P'][i] + h / np.linalg.norm(h) * L
        if -4.7 < e[0] < 4.7 and -7.6 < e[1] < 3.8 and .25 < e[2] < 2.7:
            THU.append((tuple(e.round(3)), tuple((S2['P'][i] + rs.normal(size=3) * .15).round(3))))
    from scipy.spatial import cKDTree
    A = V[T]                                                                              # khoảng cách tới đồ vật: rải điểm dày trên mọi mặt
    s = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1)
    do = ~np.isin(K, [k for k, n in enumerate(N) if n['name'].startswith(('tuong', 'san', 'tran'))])
    rai = []
    for q in (do, ~do):
        i = np.nonzero(q)[0]
        j, u, w = rs.choice(i, 400000, p=s[i] / s[i].sum()), np.sqrt(rs.rand(400000, 1)), rs.rand(400000, 1)
        rai.append(A[j, 0] * (1 - u) + A[j, 1] * u * (1 - w) + A[j, 2] * u * w)
    cay = cKDTree(np.concatenate(rai))
    dau = 3
    if GIU:                                                                               # những tấm đã dựng rồi: giữ nguyên chỗ đặt máy
        dau, THU = GIU, [(tuple(c['eye']), tuple(c['look'])) for c in json.load(open(os.path.join(DAY, 'bu.json')))[:GIU]] + THU
    THU = [q for k, q in enumerate(THU) if k < dau or (cay.query(q[0])[0] > .18 and np.hypot(q[1][0] - q[0][0], q[1][1] - q[0][1]) > .05)]
    print(f'{len(THU)} chỗ thử, {len(kem) / 1e6:.2f} triệu điểm còn kém, {time.time() - t0:.0f}s', flush=True)
    with mp.Pool(3) as pool:
        U = [q.astype(np.float16) for q in pool.imap(viec, [(e, l, 'fill') for e, l in THU], 4)]
    print(f'chấm xong, {time.time() - t0:.0f}s', flush=True)
    bu = []
    for lan in range(SO):
        loi = np.array([(S2['w'] * np.maximum(ich(np.maximum(u, tot)) - ich(tot), 0)).sum() if u is not None else -1 for u in U]) / so_cho / 2 * 100
        j = lan if lan < dau else int(np.argmax(loi))
        e, l = THU[j]
        truoc = ich(tot)
        tot = np.maximum(tot, U[j])
        them = S2['w'] * (ich(tot) - truoc)
        Q[f'fill-{lan:02d}'] = U[j]
        U[j] = None
        bu.append(dict(eye=[float(x) for x in e], look=[float(x) for x in l]))
        vat, dn = np.bincount(S2['vat'], them, len(N)), np.bincount(S2['doan'] + 11 * S2['bo'], them, 22)
        print(f'fill-{lan:02d} mắt {e} nhìn {l}: thêm {loi[j]:.3f} | ' + ', '.join(N[k]['name'] for k in np.argsort(-vat)[:4]) + ' | đoạn ' + ', '.join(f"{'dm'[k // 11]}{k % 11:02d} {100 * dn[k] / len(BUOC):.1f}" for k in np.argsort(-dn)[:4]), flush=True)
    f = os.path.join(DAY, 'bu.json')
    json.dump(bu, open(f + '.tam', 'w'), indent=0, ensure_ascii=False)
    os.replace(f + '.tam', f)
    print(f'xong {time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()
