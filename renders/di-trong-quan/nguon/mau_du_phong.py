# -*- coding: utf-8 -*-
"""Màu dự phòng cho từng đỉnh: điểm nào không hình nào thấy thì trang tô bằng màu này, khỏi lộ vệt đen.   python mau_du_phong.py <out>
Đọc mesh.bin, scene.json, views.json và các hình đã có. Rải điểm trên mọi tam giác, lấy màu trung bình từ các hình thấy điểm đó, dồn về đỉnh; đỉnh không ai thấy
lấy màu loang từ đỉnh kề, tối đi một chút. Nối 3 byte (đỏ, lục, lam, mã hoá y như hình) cho mỗi đỉnh vào cuối mesh.bin, ghi chỗ bắt đầu vào trường `color`
của từng lưới trong scene.json. Vòm trời (nút `troi`) thì khớp một hàm mượt từ những điểm trời sạch. Chạy lại được: phần màu cũ bị thay. Vị trí và chỉ số không đổi một byte nào."""
import sys, os, json, time, importlib.util
import numpy as np
from multiprocessing import Pool
from PIL import Image
D_ = os.path.dirname(os.path.abspath(__file__)); O = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(D_, '..', 'out')
sp = importlib.util.spec_from_file_location('chk', os.path.join(D_, '..', 'out', 'check.py')); K = importlib.util.module_from_spec(sp); sys.modules['chk'] = K; sp.loader.exec_module(K); K.O = O
TOI = .80          # đỉnh khuất hẳn thường nằm trong bóng: nhân màu loang với số này
# trọng số nền ghi vào nút có màu đỉnh đáng tin hơn hình nhìn xiên: vòm trời (dải màu trơn), chụp đèn (trơn một màu, thành dày 1 mm nên hình hay nhìn nhầm mặt)
tin = lambda ten: .02 if ten == 'troi' else .2 if ten.startswith('den-chao') else 0


def rai(V, T):
    """Điểm mẫu trên từng tam giác: 3 điểm gần 3 đỉnh, mặt lớn thêm tới 150 điểm. Trả toạ độ, số tam giác, toạ độ trọng tâm, diện tích mỗi điểm đại diện."""
    a, b, c = (V[T[:, k]] for k in range(3)); S = .5 * np.linalg.norm(np.cross(b - a, c - a), axis=1); n = np.clip(np.ceil(S / .012), 0, 150).astype(int); n[n < 4] = 0
    B = [np.tile(np.array([[.7, .15, .15], [.15, .7, .15], [.15, .15, .7]]), (len(T), 1))]; I = [np.repeat(np.arange(len(T)), 3)]
    t = np.repeat(np.arange(len(T)), n); r = np.random.default_rng(3).random((len(t), 2)); q = r.sum(1) > 1; r[q] = 1 - r[q]; B.append(np.stack([1 - r.sum(1), r[:, 0], r[:, 1]], 1)); I.append(t)
    B, I = np.concatenate(B), np.concatenate(I); P = (V[T[I]] * B[:, :, None]).sum(1); return P, I, B, S[I] / (3 + n[I]) + 1e-9


def mot(q):
    """Một hình: màu và trọng số ở mọi điểm mẫu. Mặt hiện ra ở điểm ảnh đó phải cùng vật và cùng hướng với mặt đang xét, không thì lòng chụp đèn
    trắng dày 1 mm lại dính màu sơn đen ở mặt ngoài. Hình ở phía sau mặt chỉ tính khi thấy đúng tam giác đó (lá, vải một lớp) và nhẹ hơn hẳn."""
    v, V, T, P, N, I, NT, NG = q[0], *_G; im = Image.open(os.path.join(O, v['file'])).convert('RGB'); w = 960 if im.width > im.height else 640; h = round(w * im.height / im.width); m = K.May(v['eye'], v['look'], v['fovX'], w, h)
    zs, tg = K.to_sau(V, T, m); ws, x, y = K.nhin_thay(P, N, m, zs, r_khung=0); s = np.nonzero(ws)[0]; truoc = ((m.e - P[s]) * N[s]).sum(1) > 0; dung, cung = np.zeros(len(s), bool), np.zeros(len(s), bool)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): j = tg[np.clip(y[s].astype(int) + a, 0, h - 1), np.clip(x[s].astype(int) + b, 0, w - 1)]; dung |= j == I[s]; cung |= (j >= 0) & (NT[j] == NT[I[s]]) & ((NG[j] * N[s]).sum(1) > .5)
    ws[s] *= np.where(truoc, cung, .02 * dung); k = np.nonzero(ws)[0]; return k, ws[k].astype(np.float32), K.lay_mau(np.asarray(im.resize((w, h), Image.LANCZOS), np.float32), x[k], y[k]).astype(np.float32)


def dac(d):
    """Đa thức bậc ba của hướng nhìn, đủ cho dải màu trời."""
    x, y, z = d.T; return np.stack([x ** i * y ** j * z ** k for i in range(4) for j in range(4 - i) for k in range(4 - i - j)], 1)


def mau_troi(V, T, NT, k, L):
    """Màu vòm trời ở từng đỉnh. Lấy từng điểm thì dính màu gỗ và lá ở mép, nên gom điểm trời cách mọi mép 5 điểm ảnh trong các hình ngoài sân, khớp một hàm mượt;
    hướng nào không hình nào thấy thì lấy màu của hướng gần nhất đã thấy."""
    from scipy import ndimage
    from scipy.spatial import cKDTree
    v = np.unique(T[NT == k]); g = (V[v].min(0) + V[v].max(0)) / 2; g[2] = 0; H, C, r = [], [], np.random.default_rng(5)
    for q in L:
        if q['eye'][1] > -2: continue
        im = Image.open(os.path.join(O, q['file'])).convert('RGB'); w = 960 if im.width > im.height else 640; h = round(w * im.height / im.width); m = K.May(q['eye'], q['look'], q['fovX'], w, h); y, x, P, t = K.diem_nhin(V, T, m)
        a = np.zeros((h, w), bool); a[y, x] = NT[t[y, x]] == k; b = ndimage.binary_erosion(a, iterations=5)[y, x]; i = np.nonzero(b)[0]
        if len(i): i = r.choice(i, min(len(i), 3000), False); H.append(P[i] - g); C.append(np.asarray(im.resize((w, h), Image.LANCZOS), float)[y[i], x[i]])
    H, C = np.concatenate(H), np.concatenate(C); H /= np.linalg.norm(H, axis=1, keepdims=True); A = dac(H); giu = np.ones(len(H), bool)
    for _ in range(6):
        he = np.linalg.lstsq(np.concatenate([A[giu], .5 * np.eye(A.shape[1])]), np.concatenate([C[giu], np.zeros((A.shape[1], 3))]), rcond=None)[0]; l = np.abs(A @ he - C).max(1); giu = l < max(6., 2.5 * np.median(l[giu]))
    d = V[v] - g; d /= np.linalg.norm(d, axis=1, keepdims=True); c = dac(H[giu][cKDTree(H[giu]).query(d)[1]]) @ he; print('trời: %d điểm sạch, giữ %.0f%%, lệch giữa %.1f/255' % (len(H), 100 * giu.mean(), np.median(l[giu])), flush=True); return v, np.clip(c, 0, 255)


_G = ()
def nap(*a):
    global _G
    _G = a


def main():
    t0 = time.time(); S = json.load(open(os.path.join(O, 'scene.json'))); J = json.load(open(os.path.join(O, 'views.json'))); L = [v for v in J['views'] if v['ready']]; V, T, NT, ND = K.doc_khoi()
    dau = np.concatenate([[0], np.cumsum([S['meshes'][d['mesh']]['vertices'] for d in S['nodes']])]); P, I, B, dt = rai(V, T); N = K.phap_tuyen(V, T, I); gom, tong = np.zeros((len(P), 3)), np.zeros(len(P)); print('điểm mẫu', len(P), 'hình', len(L), flush=True)
    with Pool(4, nap, (V, T, P, N, I, NT, K.phap_tuyen(V, T, np.arange(len(T))))) as p:
        for k, w, c in p.imap_unordered(mot, [(v,) for v in L]): gom[k] += w[:, None] * c; tong[k] += w
    co = tong > 0; mau = gom[co] / tong[co, None]; print('điểm mẫu có hình thấy: %.1f%%, %.0fs' % (100 * co.mean(), time.time() - t0), flush=True)
    C, W = np.zeros((len(V), 3)), np.zeros(len(V))
    chac = tong[co] / (tong[co] + .05)                      # điểm chỉ thấy được ở mép vật thì dính màu vật bên cạnh: tính nhẹ đi
    for j in range(3): g = B[co, j] * dt[co] * chac; np.add.at(W, T[I[co], j], g); np.add.at(C, T[I[co], j], g[:, None] * mau)
    thay = W > 0; C[thay] /= W[thay, None]
    for k, d in enumerate(S['nodes']):
        if d['name'] == 'troi': v, c = mau_troi(V, T, NT, k, L); C[v] = c; W[v] = np.maximum(W[v], 1.); thay[v] = True
    # đỉnh trùng chỗ (cạnh gấp tách đỉnh) coi là kề nhau, rồi loang màu theo cạnh
    from scipy.sparse import coo_matrix
    from scipy.spatial import cKDTree
    node = np.repeat(np.arange(len(S['nodes'])), np.diff(dau)); den = np.array([d['name'].startswith('den-chao') for d in S['nodes']])[node]; u, g_ = np.unique(np.concatenate([np.round(V * 2000).astype(np.int64), node[:, None], np.where(den, np.arange(len(V)), 0)[:, None]], 1), axis=0, return_inverse=True); g_ = g_.reshape(-1); n = len(u)
    troi = [k for k, d in enumerate(S['nodes']) if d['name'] == 'troi'][0]
    cw = np.bincount(g_, np.where(thay, W, 0), n); cc = np.stack([np.bincount(g_, np.where(thay, W * C[:, k], 0), n) for k in range(3)], 1); biet = cw > 0; cc[biet] /= cw[biet, None]
    e = np.concatenate([g_[T[:, [0, 1]]], g_[T[:, [1, 2]]], g_[T[:, [2, 0]]]]); e = np.concatenate([e, e[:, ::-1]]); A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)).tocsr(); goc = biet.copy()
    for _ in range(400):
        so = A @ biet.astype(float); moi = ~biet & (so > 0)
        if not moi.any(): break
        cc[moi] = (A[moi] @ (cc * biet[:, None])) / so[moi, None]; biet = biet | moi
    con = np.nonzero(~biet)[0]                              # cả mảng rời không ai thấy: lấy màu của đỉnh gần nhất cùng vật, không có thì gần nhất trong nhà
    if len(con):
        X = u[:, :3] / 2000.; gx = np.full(len(con), -1)
        for k in np.unique(u[con, 3]):
            a, b = np.nonzero(u[con, 3] == k)[0], np.nonzero((u[:, 3] == k) & biet)[0]
            if len(b): gx[a] = b[cKDTree(X[b]).query(X[con[a]])[1]]
        a = gx < 0; b = np.nonzero(goc & (u[:, 3] != troi))[0]          # trừ vòm trời: khe sàn mà mượn màu trời thì thành vệt xanh
        if a.any(): gx[a] = b[cKDTree(X[b]).query(X[con[a]])[1]]
        cc[con] = cc[gx]
    cc[~goc & ~np.isin(u[:, 3], np.unique(node[den]))] *= TOI; D = np.where(thay[:, None], C, cc[g_]); print('đỉnh có hình thấy %.1f%%, loang %.1f%%, mượn %.1f%%  %.0fs' % (100 * thay.mean(), 100 * (~goc & biet).mean(), 100 * len(con) / n, time.time() - t0), flush=True)
    M = S['meshes']; F = [np.zeros((m['vertices'], 3)) for m in M]; Z = [np.zeros(m['vertices']) for m in M]
    for k, d in enumerate(S['nodes']): s = slice(dau[k], dau[k + 1]); g = np.where(thay[s], W[s] + 1e-6, 1e-9); F[d['mesh']] += D[s] * g[:, None]; Z[d['mesh']] += g          # lưới dùng chung: trung bình các chỗ đặt
    for d in S['nodes']:
        d.pop('nen', None)
        if tin(d['name']): d['nen'] = tin(d['name'])
    buf = bytearray(open(os.path.join(O, 'mesh.bin'), 'rb').read()); cu = [m['color'] for m in M if 'color' in m]
    if cu: del buf[min(cu):]
    for m, f, z in zip(M, F, Z):
        while len(buf) % 4: buf.append(0)
        m['color'] = len(buf); buf.extend(np.clip(np.round(f / z[:, None]), 0, 255).astype(np.uint8).tobytes())
    for ten, b in (('mesh.bin', bytes(buf)), ('scene.json', json.dumps(S, ensure_ascii=False, separators=(',', ':')).encode())):
        with open(os.path.join(O, ten + '.tam'), 'wb') as f: f.write(b)
        os.replace(os.path.join(O, ten + '.tam'), os.path.join(O, ten))
    print('mesh.bin %.2f MB, thêm %.0f KB màu, %.0fs' % (len(buf) / 1e6, sum(m['vertices'] * 3 for m in M) / 1e3, time.time() - t0))


if __name__ == '__main__': main()
