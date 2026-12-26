# -*- coding: utf-8 -*-
"""Bỏ khỏi khối giao những tam giác không bao giờ lọt vào mắt người xem (lưng đồ, mặt đáy, tán cây trên mái).
python tia_khuat.py <khối thô> <out>
Mắt thử: mọi hình d, m, bù (đúng chỗ) và 101 chỗ dọc mỗi đường máy, xê dịch tới 15 cm, khung rộng hơn hình thật.
Giữ thêm mọi tam giác chung đỉnh với tam giác thấy được. Toạ độ từng đỉnh giữ nguyên tới từng bit."""
import sys, os, json, time
import numpy as np
from multiprocessing import Pool
D_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D_)
import importlib.util
import duong
def chk(o):
    sp = importlib.util.spec_from_file_location('chk', os.path.join(D_, '..', 'out', 'check.py')); k = importlib.util.module_from_spec(sp); sys.modules['chk'] = k; sp.loader.exec_module(k); k.O = o; return k
VAO, RA = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); K = chk(VAO); V, T, NT, ND = K.doc_khoi()
def mat_thu(thua=1):
    L = []
    for bo, (w, h) in dict(d=(1440, 900), m=(810, 1440)).items():
        for i in range(16): e, l, f = duong.hinh(bo, i); L.append((e, l, f + 1, w, h))
    if os.path.exists(duong.BU):
        for i in range(len(json.load(open(duong.BU)))): e, l, f = duong.hinh('fill', i); L.append((e, l, f + .5, 1100, 825))
    r = np.random.default_rng(3)
    for bo, f, w, h in (('d', 84., 1000, 700), ('m', 58., 560, 1160)):     # rộng hơn hình: màn 4:3, điện thoại 9:20, máy nhích theo chuột
        for s in np.linspace(0, 1, 101): e, l = duong.tai(bo, s); q = r.uniform(-.15, .15, 3) * [1, 1, .7]; L.append((e + q, l + q, f, w, h))
    return L
def mot(a):
    e, l, f, w, h = a; tri = K.to_sau(V, T, K.May(e, l, f, w, h))[1]; return np.unique(tri[tri >= 0])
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
def lech(a):
    """Phần khung hình có độ sâu khác nhau giữa khối thô và khối đã tỉa."""
    e, l, f, w, h = a; m = K.May(e, l, f, w, h); z0 = K.to_sau(V, T, m)[0]; z1 = K.to_sau(V2, T2, m)[0]; return float((np.abs(z0 - z1) > 1e-6 + .004 * z0).mean())


if __name__ == '__main__':
    t0 = time.time(); L = mat_thu(); thay = np.zeros(len(T), bool)
    with Pool(4) as p:
        for r in p.imap_unordered(mot, L, chunksize=3): thay[r] = True
    print('thử %d mắt, thấy %d / %d tam giác, %.0fs' % (len(L), thay.sum(), len(T), time.time() - t0), flush=True)
    S = json.load(open(os.path.join(VAO, 'scene.json'))); B = np.fromfile(os.path.join(VAO, 'mesh.bin'), np.uint8); buf = bytearray(); giu = {}
    dau = np.flatnonzero(np.diff(np.concatenate([[-1], NT]))) if len(NT) else []
    for k0 in np.unique(NT):
        q = thay[NT == k0]; i = ND[k0]['mesh']; giu[i] = giu[i] | q if i in giu else q.copy()
    for i, m in enumerate(S['meshes']):
        c = 2 if m['indexType'] == 'u16' else 4; q = B[m['position']:m['position'] + m['vertices'] * 6].view('<u2').reshape(-1, 3); t = B[m['index']:m['index'] + m['triangles'] * 3 * c].view('<u%d' % c).reshape(-1, 3).astype(np.int64)
        if i in giu and m['triangles'] > 200: v = np.zeros(len(q), bool); v[t[giu[i]].ravel()] = True; t = t[v[t].any(1)]
        if not len(t): t = np.zeros((0, 3), np.int64)
        u, inv = np.unique(t, return_inverse=True); q, t = q[u], inv.reshape(-1, 3)
        if m['name'].startswith('den-chao'): q, t = tach_gap(q, t, np.array(m['min']), np.array(m['max']))
        while len(buf) % 4: buf.append(0)
        a = len(buf); buf.extend(q.astype('<u2').tobytes())
        while len(buf) % 4: buf.append(0)
        b = len(buf); kieu = 'u16' if len(q) <= 65535 else 'u32'; buf.extend(t.astype('<u2' if kieu == 'u16' else '<u4').tobytes()); m.update(vertices=len(q), triangles=len(t), position=a, index=b, indexType=kieu)
    # bỏ lưới rỗng cùng các nút của nó
    con = [i for i, m in enumerate(S['meshes']) if m['triangles']]; moi = {i: k for k, i in enumerate(con)}; S['nodes'] = [dict(n, mesh=moi[n['mesh']]) for n in S['nodes'] if n['mesh'] in moi]; S['meshes'] = [S['meshes'][i] for i in con]
    os.makedirs(RA, exist_ok=True)
    for ten, b in (('mesh.bin', bytes(buf)), ('scene.json', json.dumps(S, ensure_ascii=False, separators=(',', ':')).encode())):
        with open(os.path.join(RA, ten + '.tam'), 'wb') as f: f.write(b)
        os.replace(os.path.join(RA, ten + '.tam'), os.path.join(RA, ten))
    tong = sum(S['meshes'][n['mesh']]['triangles'] for n in S['nodes']); print('sau khi tỉa: tam giác vẽ ra', tong, '| lưu', sum(m['triangles'] for m in S['meshes']), '| lưới', len(S['meshes']), '| nút', len(S['nodes']), '| mesh.bin %.2f MB' % (len(buf) / 1e6), '' if tong < 260000 and len(buf) < 2.5e6 else '  QUÁ NGÂN SÁCH', flush=True)
    K2 = chk(RA); V2, T2, _, _ = K2.doc_khoi(); r = np.random.default_rng(8); J = []
    for _ in range(12):
        for bo, f, w, h in (('d', 76., 720, 450), ('m', 50., 450, 800)): e, l = duong.tai(bo, r.uniform()); q = r.uniform(-.10, .10, 3); J.append((e + q, l + q, f, w, h))
    with Pool(4) as p: x = p.map(lech, J, chunksize=2)
    print('so độ sâu thô và tỉa ở %d chỗ ngẫu nhiên: lệch tb %.4f%%, lớn nhất %.4f%% khung hình  %.0fs' % (len(J), 100 * np.mean(x), 100 * max(x), time.time() - t0))
