# -*- coding: utf-8 -*-
"""Chọn chỗ đặt hình bù: những mặt người xem thấy khi máy đi giữa hai mốc mà không hình chính nào chụp được.
python chon_bu.py <out> [số tấm]   ->  nguon/bu.json   (cần out/mesh.bin, scene.json; góc ngang 88, 1280x960)
python chon_bu.py <out> <số tấm> --them     giữ các tấm đã có trong bu.json, chọn thêm; in phần còn hở dọc đường
python chon_bu.py <out> 20 --thay 2 11 14   bỏ các tấm số 2, 11, 14, chọn tấm khác đặt vào đúng các số đó
1. đứng ở 61 chỗ dọc đường (khung ngang và khung dọc), dựng bộ đệm sâu, ghi các điểm không hình nào cùng bộ thấy;
2. thử vài nghìn chỗ đặt máy trong khoảng trống, bắn tia tới các điểm ấy, chọn dần tấm gỡ được nhiều điểm nhất."""
import sys, os, json, time, math
import numpy as np
from multiprocessing import Pool
D_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D_)
import importlib.util
import duong
THEM = '--them' in sys.argv
THAY = [int(x) for x in sys.argv[sys.argv.index('--thay') + 1:]] if '--thay' in sys.argv else []
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(D_, '..', 'out')
sp = importlib.util.spec_from_file_location('chk', os.path.join(D_, '..', 'out', 'check.py')); K = importlib.util.module_from_spec(sp); sys.modules['chk'] = K; sp.loader.exec_module(K); K.O = OUT
V, T, NT, ND = K.doc_khoi()
CO = {'d': (560, 420, 78.), 'm': (350, 778, 52.)}          # cao hơn hình: máy tính bảng 4:3, điện thoại 9:20
TRONG = {'d': 350, 'm': 622}                               # phần khung của chính hình; dải trên dưới ngoài phần này tính trọng số 0,35
XA = np.array([ND[k]['name'] in ('troi', 'nha-xa') for k in range(len(ND))])


def sau_hinh(q):
    bo, i = q; e, l, f = duong.hinh(bo, i); w, h = dict(d=(900, 562), m=(562, 1000), fill=(960, 720))[bo]; m = K.May(e, l, f, w, h); return bo, i, m, K.to_sau(V, T, m)[0].astype(np.float32)
def thay(P, m, zs, bien=.003):
    x, y, z = m.chieu(P); ok = (z > .05) & (x > 1) & (x < m.w - 1) & (y > 1) & (y < m.h - 1); i, j = np.clip(x.astype(int), 1, m.w - 2), np.clip(y.astype(int), 1, m.h - 2); s = np.max([1 / np.maximum(zs[j + a, i + b], 1e-6) for a in (-1, 0, 1) for b in (-1, 0, 1)], 0); return ok & (z < s + bien + .003 * z)
_H = {}
def ho(q):
    """Điểm hở ở tiến độ s, khung bo: toạ độ, trọng số, pháp tuyến."""
    s, bo = q; e, l = duong.tai(bo, s); w, h, f = CO[bo]; m = K.May(e, l, f, w, h); j, i, P, tri = K.diem_nhin(V, T, m); t = tri[j, i]; kx = ~XA[NT[t]]; P, t, g_ = P[kx], t[kx], np.where(np.abs(j[kx] + .5 - h / 2) < TRONG[bo] / 2, 1., .35); c = np.zeros(len(P), bool)
    n = K.phap_tuyen(V, T, t); g = np.sign(((np.asarray(e) - P) * n).sum(1)); n = n * np.where(g == 0, 1, g)[:, None]
    for (b, k), (mm, zs) in _H.items():
        if b == 'fill' or (b == bo and abs(duong.P_[k] - s) < .30): c |= thay(P, mm, zs) & (((mm.e - P) * n).sum(1) > 0)          # chỉ tính hình thấy đúng mặt này
    return s, bo, float((~c & (g_ == 1)).sum()) / (w * TRONG[bo]), P[~c], n[~c], w * TRONG[bo], g_[~c]
def nap_h(H): _H.update(H)


def main():
    t0 = time.time(); n_bu = int(sys.argv[2]) if len(sys.argv) > 2 else 18; cu = json.load(open(duong.BU)) if THEM or THAY else []; cho = sorted(THAY); goc = list(cu); cu = [c for k, c in enumerate(cu) if k not in cho]
    with Pool(4) as p: H = {(b, i): (m, z) for b, i, m, z in p.imap_unordered(sau_hinh, [(b, i) for b in 'dm' for i in range(16)] + [('fill', i) for i in range(len(goc)) if i not in cho])}
    print('bộ đệm sâu %d hình %.0fs' % (len(H), time.time() - t0), flush=True)
    with Pool(4, nap_h, (H,)) as p: R = p.map(ho, [(s, b) for b in 'dm' for s in np.linspace(0, 1, 61)], chunksize=4)
    for b in 'dm': q = [r[2] * 100 for r in R if r[1] == b]; print('khung', b, 'phần hở giữa đường: tb %.2f%%, lớn nhất %.2f%% ở p=%.2f' % (np.mean(q), max(q), [r[0] for r in R if r[1] == b][int(np.argmax(q))]), ' | '.join('%.2f:%.1f' % (r[0], r[2] * 100) for r in R if r[1] == b and r[2] > .01), flush=True)
    # gom điểm hở vào ô 6 cm, trọng số = tổng phần khung hình
    P, N, W = np.concatenate([r[3] for r in R]), np.concatenate([r[4] for r in R]), np.concatenate([r[6] * 1e4 / r[5] for r in R]); k = np.concatenate([np.floor(P / .06).astype(int), np.round(N).astype(int)], 1); u, i0, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); w = np.bincount(inv.reshape(-1), W); P, N = P[i0], N[i0]; o = np.argsort(-w)[:14000]; P, N, w = P[o], N[o], w[o]; print('điểm hở', len(u), '-> giữ', len(o), 'chiếm %.0f%%' % (100 * w.sum() / W.sum()), '%.0fs' % (time.time() - t0), flush=True)
    np.savez(os.path.join(os.environ.get('T', '/tmp'), 'ho.npz'), P=P, N=N, w=w)
    if n_bu <= len(cu): return
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    B = BVHTree.FromPolygons(V.tolist(), T.tolist()); r = np.random.default_rng(5)
    # chỗ đặt máy: quanh đường và trong các phòng, cách vật ít nhất 18 cm, nhìn thấy đường máy (không nằm trong tường)
    duongm = np.array([duong.tai(b, s)[0] for b in 'dm' for s in np.linspace(0, 1, 61)]); C = list(duongm) + [duongm[r.integers(len(duongm))] + r.normal(0, [.5, .5, .35]) for _ in range(500)] + [duongm[r.integers(len(duongm))] + r.normal(0, [.9, .9, .55]) for _ in range(900)]
    for x0, x1, y0, y1, z0, z1, n in ((-5.6, 4.6, -12.5, -1.8, .25, 3.1, 500), (-8.6, .8, -1.3, 4.5, .25, 2.7, 600), (1.4, 3.2, .2, 6.8, .3, 3.0, 160), (3.6, 8.8, .3, 7.2, .25, 3.0, 420), (1.4, 8.8, 0., 7.2, 3.6, 6.2, 600)): C += list(np.stack([r.uniform(x0, x1, n), r.uniform(y0, y1, n), r.uniform(z0, z1, n)], 1))
    C = [c for c in C if c[2] > .2 and B.find_nearest(Vector(c))[3] > .115]; print('chỗ thử', len(C), flush=True); con = w.copy(); chon = []
    def nhin(c, idx):
        """Điểm nào trong idx thấy được từ c, trong 5,5 m, góc tới mặt không quá xiên."""
        d = P[idx] - c; L = np.linalg.norm(d, axis=1); d = d / L[:, None]; co = -(d * N[idx]).sum(1); ok = (L < 6.5) & (co > .18) & (L > .15); ra = np.zeros(len(idx), bool)
        for q in np.nonzero(ok)[0]:
            h = B.ray_cast(Vector(c), Vector(d[q]), L[q] + .1)
            ra[q] = h[0] is not None and h[3] > L[q] - .012
        return ra, d, co / np.maximum(L, 1.) ** .5
    F = math.tan(math.radians(44)); FY = F * .75
    def huong_tot(d, g):
        """Hướng nhìn gom được nhiều trọng số nhất."""
        best = (0, None, None)
        for yaw in range(0, 360, 20):
            for pit in (-62, -40, -20, 0, 20, 40, 60):
                a, b = math.radians(yaw), math.radians(pit); f = np.array([math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)]); r_ = np.array([math.sin(a), -math.cos(a), 0]); u_ = np.cross(r_, f); z = d @ f; k = (z > .05) & (np.abs(d @ r_) < F * z * .94) & (np.abs(d @ u_) < FY * z * .94); s = g[k].sum()
                if s > best[0]: best = (s, f, k)
        return best
    mau = r.permutation(len(P))[:2600]
    diem = []
    for c in C: ra, d, q = nhin(c, mau); diem.append((ra, d, q))
    print('bắn tia xong %.0fs' % (time.time() - t0), flush=True)
    for _ in range(n_bu - len(cu)):
        g = con[mau]; thu = sorted(((g[ra] * np.minimum(1, q[ra] * 1.6)).sum(), i) for i, (ra, d, q) in enumerate(diem))[::-1][:60]; best = (0,)
        for tr, i in thu:
            if tr < best[0]: break
            ra, d, q = diem[i]; s, f, k = huong_tot(d[ra], g[ra] * np.minimum(1, q[ra] * 1.6))
            if s > best[0]: best = (s, i, f)
        if best[0] <= 0: break
        c, f = C[best[1]], best[2]; m = K.May(c, c + f, 88., 1280, 960); zs = K.to_sau(V, T, m)[0]; t = thay(P, m, zs) & (((c - P) * N).sum(1) > .15 * np.linalg.norm(c - P, axis=1)); g0 = con.sum(); con[t] *= .12; chon.append(dict(eye=[round(float(x), 3) for x in c], look=[round(float(x), 3) for x in c + f * 2]))
        print('%2d  %s nhìn %s  gỡ %.1f%%, còn %.1f%%  %.0fs' % (len(chon), np.round(c, 2), np.round(f, 2), 100 * (g0 - con.sum()) / w.sum(), 100 * con.sum() / w.sum(), time.time() - t0), flush=True)
    if cho:
        for k, c in zip(cho, chon): goc[k] = c
    json.dump(goc if cho else cu + chon, open(duong.BU + '.tam', 'w'), indent=0); os.replace(duong.BU + '.tam', duong.BU)
if __name__ == '__main__': main()
