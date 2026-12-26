# -*- coding: utf-8 -*-
"""Công thức từng đoạn (đi giữa hai mốc thì dùng những hình nào, lớp nào) -> va.json. Chạy sau khi đã dựng đủ 36 hình và có bản đồ độ tin.
    python chon_doan.py <thư-mục-npz>[,<thư-mục-npz>] <out>
Mỗi đoạn lấy 11 chỗ đứng, mỗi chỗ rải một lưới điểm, rồi chọn tối đa 10 hình (hai mốc hai bên, hình cùng khung, hình bù) cho tổng phạt nhỏ nhất:
  - hình học: điểm nào không hình nào thấy thì phạt 5, có hình thì phạt theo độ nét và góc lệch của hình tốt nhất; đồ vật lướt sát máy nặng gấp 2,5;
  - màu, chỉ trên phông, tường, trần (mặt mờ, phẳng, nhìn từ đâu cũng gần cùng màu): trộn bằng đúng phép trộn của out/check.py rồi so với màu khi
    trộn mọi hình nhìn thấy nó từ góc gần. Thiếu điều này thì tấm nhìn phông rất xiên vẫn được chọn, mang vệt bóng của góc khác thành mảng nhạt.
Đã thử chấm mọi thứ bằng màu: so với tám hình dựng thật thì kém hơn, vì sàn bóng và kim loại đổi vệt sáng theo góc nên "màu trộn đủ hình" không phải đáp số đúng.
Mốc nào không có sẵn lớp cho trạng thái đèn ấy thì cộng thêm từ sáu nhóm đèn (them.py), ghi ở "them"."""
import os, sys, json, time, multiprocessing as mp
import numpy as np, cv2
DAY = os.path.dirname(os.path.abspath(__file__))
O = os.path.abspath(sys.argv[2])
sys.path[:0] = [O, DAY]
import check, dung, duong_may as DM, kiem_duong                                           # noqa: E402

CHO = (.04, .1, .2, .3, .4, .5, .6, .7, .8, .9, .96)                                      # chỗ đứng trong mỗi đoạn; thưa hơn thì sót khoảnh khắc máy lướt sát máy quay phim
LUOI = {'d': (144, 90), 'm': (90, 160)}                                                   # lưới điểm ở mỗi chỗ đứng
TRAN, DAT_CU, DAT_MOI = 10, .1, .2                                                        # số hình tối đa; đáng thêm khi bớt được chừng này điểm (hình có sẵn, hình phải cộng thêm)
CO_VA = {'d': (1120, 700), 'm': (720, 1280)}                                              # cỡ hình cộng thêm, như them.py; hình bù giữ nguyên cỡ
MAT_MO = ('tuong', 'tran', 'phong-giay')
BONG = {'may-quay': (.85, 35.), 'man-nho-hinh': (.85, 35.), 'san': (.85, 35.)}            # mặt bóng: lệch hướng nhìn là sai vệt sáng, trừ nặng hơn
G = {}


def doc(a):
    """Một góc: sáu nhóm đèn thu nhỏ còn 600 điểm ngang, bộ đệm sâu, bản đồ độ tin."""
    v, f = a
    L, w = dung.doc_nhom(f), 600
    h = round(w * v['size'][1] / v['size'][0])
    A = np.stack([cv2.resize(np.asarray(dung.cong(L, [g]), np.float32), (w, h), interpolation=cv2.INTER_AREA) for g in DM.DU]).astype(np.float16)
    check.G['kho'][v['name'], ('x',)] = None                                              # chỉ cần bộ đệm sâu, không mở tệp webp
    _, xa, Z, W = check.nguon(v, ('x',))
    return v['name'], A, xa.astype(np.float32), Z.astype(np.float32), W


def lop(v, den):
    """Lớp của góc v cộng lại đúng trạng thái đèn này; không có thì phải cộng thêm hình s<k>."""
    return check.dung_den(v, den) or [f's{len(den) - 1}']


def mot_trang_thai(viec):
    bo, den, doan = viec
    V, T, K, N = check.G['khoi']
    J, t0 = check.G['J'], time.time()
    tat = [dict(v, extraSize=CO_VA.get(v['set'], v['size'])) for v in J['views']]
    ung = [k for k, v in enumerate(tat) if v['set'] in (bo, 'fill')]                      # hình trang được dùng cho khung này
    lp = [lop(v, den) if v['set'] in (bo, 'fill') else ['a'] for v in tat]
    ten = [tat[i]['name'] for i in ung]
    chi = [DM.DU.index(g) for g in den]
    anh = {v['name']: G['hinh'][v['name']][0][chi].astype(np.float32).sum(0) for v in tat}
    nguon = lambda v, l: (anh[v['name']], *G['hinh'][v['name']][1:])
    lot = check.ma_hoa(check.mau_lot(den))
    lu = [lp[i] for i in ung]
    PA, PB = (np.array([BONG.get(d['name'], (.45, 60.))[j] for d in N]) for j in (0, 1))
    MO, NEN = (np.array([d['name'].startswith(x) for d in N]) for x in (MAT_MO, MAT_MO + ('san',)))
    ra, da = [], set()
    for k in doan:
        kho = []
        for a in CHO:
            p = DM.P[k] + (DM.P[k + 1] - DM.P[k]) * a
            e, l = (kiem_duong.don_dieu(DM.P, [c[j] for c in {'d': DM.D, 'm': DM.M}[bo]], np.array([p]))[0] for j in (0, 1))
            m = check.May(e, l, DM.FOV[bo], *LUOI[bo])
            yy, xx, P, tri = check.diem_nhin(V, T, m)
            tri = tri[yy, xx]
            q = V[T[tri]]
            n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
            n /= np.linalg.norm(n, axis=1)[:, None] + 1e-15
            ghi, vat, tot = {}, K[tri], np.zeros((len(tat), len(P)), np.float32)
            w, mau = check.cham(P, n, check.May(e, l, DM.FOV[bo], check.MAN[bo], 100), list(zip(tat, lp)), nguon, ghi)
            gan = np.zeros((len(tat), len(P)), bool)
            for i, (con, net, goc) in ghi.items():
                s = np.clip((net - .2) / .5, 0, 1)
                tot[i, con] = np.where(net < .05, 0, np.maximum(s * s * (3 - 2 * s), np.minimum(.08, net))) * (1 - PA[vat[con]] * np.minimum(1, goc / PB[vat[con]]))
                gan[i, con] = goc < 40
            dich, co, _ = check.tron(np.where(gan, w, 0), mau)                            # màu nên có của mặt mờ
            mo_ = MO[vat] & co & (tot.max(0) > .35)
            sat = np.where((np.linalg.norm(P - m.e, axis=1) < 1.1) & ~NEN[vat], 2.5, 1.)
            kho.append((tot[ung], sat, w[ung][:, mo_], mau[ung][:, mo_], lot[vat[mo_]], check.ma_hoa(dich[mo_])))
        tot, sat = np.concatenate([x[0] for x in kho], 1), np.concatenate([x[1] for x in kho])
        w, mau = (np.concatenate([x[j] for x in kho], 1) for j in (2, 3))
        lo, dich = (np.concatenate([x[j] for x in kho]).astype(np.float32) for j in (4, 5))
        cham_ = np.where(tot > 0, 1 - np.minimum(tot, .7) / .7, 5.).astype(np.float32) * sat
        so, nguong = 100 / (len(CHO) * LUOI[bo][0] * LUOI[bo][1]), 8 + .25 * dich.mean(1)

        def loi(S):
            hh = cham_[S].min(0).sum() * so
            c, co, _ = check.tron(w[S], mau[S])
            d = np.abs(np.where(co[:, None], check.ma_hoa(c), lo) - dich).mean(1)
            d = d / nguong                                                                # chỗ tối thì lệch ít cũng lộ, chỗ sáng thì lệch nhiều mới lộ
            return hh + 3 * np.clip(d - .25, 0, 1).sum() * so, (d > .5).sum() * so, (tot[S].max(0) == 0).sum() * so
        S = [ten.index(f'{bo}-{k:02d}'), ten.index(f'{bo}-{k + 1:02d}')]
        dau, con = loi(S), [i for i in range(len(ung)) if i not in S]
        nay = dau[0]
        gia = lambda i: DAT_MOI if lu[i][0][0] == 's' and ten[i] not in da else DAT_CU
        while con and len(S) < TRAN:
            l, i = min((loi(S + [i])[0] + gia(i), i) for i in con)
            if l >= nay:
                break
            S.append(i)
            con.remove(i)
            nay = loi(S)[0]
        while con:                                                                        # thử tráo từng cặp, vì lấy lần lượt chưa chắc ra bộ tốt nhất
            l, x, i = min((loi([j for j in S if j != x] + [i])[0] + gia(i) - gia(x), x, i) for x in S[2:] for i in con)
            if l >= nay - .05:
                break
            con[con.index(i)] = x
            S = [j for j in S if j != x] + [i]
            nay = loi(S)[0]
        for x in S[2:]:                                                                   # hình thành thừa sau khi tráo thì bỏ
            if len(S) > 2 and loi([j for j in S if j != x])[0] < nay + gia(x) * .5:
                S.remove(x)
                nay = loi(S)[0]
        con, S = S[2:], S[:2]                                                             # xếp theo mức đáng dùng: máy yếu có thể chỉ đọc mấy hình đầu
        bon = None
        while con:
            i = min(con, key=lambda i: loi(S + [i])[0])
            S.append(i)
            con.remove(i)
            bon = loi(S) if len(S) == 4 else bon
        da |= {ten[i] for i in S if lu[i][0][0] == 's'}
        c = loi(S)
        print(f"   {bo} đoạn {k:02d}-{k + 1:02d}: hai mốc phạt {dau[0]:.1f} (mặt mờ lệch {dau[1]:.2f}%, trống {dau[2]:.2f}%) -> {c[0]:.1f} (lệch {c[1]:.2f}%, trống {c[2]:.2f}%){f', chỉ bốn hình đầu {bon[0]:.1f} (trống {bon[2]:.2f}%)' if bon else ''}: "
              + ', '.join(f"{ten[i]}({'+'.join(lu[i])})" for i in S) + f'  {time.time() - t0:.0f}s', flush=True)
        ra.append((k, [[ten[i], lu[i]] for i in S], c))
    return bo, ra


if __name__ == '__main__':
    t0 = time.time()
    check.nap()
    kho, V = sys.argv[1].split(','), check.G['J']['views']
    with mp.Pool(4) as p:
        G['hinh'] = {n: x for n, *x in p.imap_unordered(doc, [(v, next(f for f in (os.path.join(k, v['name'] + '.npz') for k in kho) if os.path.exists(f))) for v in V], 1)}
    print(f'đọc xong {len(G["hinh"])} góc, {time.time() - t0:.0f}s', flush=True)
    den = [tuple(DM.LOP[i + 1][0]) for i in range(11)]
    viec = [(bo, d, [k for k in range(11) if den[k] == d]) for d in sorted(set(den), key=len) for bo in 'dm']
    doan = {'d': [None] * 11, 'm': [None] * 11}
    with mp.Pool(int(os.environ.get('NHAN', 3))) as p:
        for bo, ra in p.imap_unordered(mot_trang_thai, viec, 1):
            for k, s, _ in ra:
                doan[bo][k] = s
    them = sorted({(n, int(l[0][1])) for ds in doan.values() for d in ds for n, l in d if l[0][0] == 's'})
    f = os.path.join(DAY, 'va.json')
    json.dump(dict(doan=doan, them=[list(x) for x in them]), open(f + '.tam', 'w'), ensure_ascii=False)
    os.replace(f + '.tam', f)
    print(f'xong {time.time() - t0:.0f}s, {len(them)} hình cộng thêm', flush=True)
