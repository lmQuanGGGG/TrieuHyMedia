# -*- coding: utf-8 -*-
"""Phép thử khối và hình có khớp nhau không. Chỉ cần numpy và Pillow:

    python check.py                 # mọi góc giữa mốc trong check/goc.json, chừng một phút
    python check.py --hinh          # ghi thêm ảnh so sánh check/so-*.webp (thật | chiếu lên khối | sai khác x4)
    python check.py --goc           # thử thêm: đứng đúng mốc, chiếu hình của hai mốc bên cạnh

Cách thử: đứng ở góc nằm GIỮA hai mốc máy, nơi không có hình nào dựng sẵn. Lấy khối trong mesh.bin làm hình học (bỏ kính),
mỗi điểm ảnh lấy màu từ hai hình cùng bộ gần nhất (theo tiến độ p) nhìn thấy điểm đó, chỗ không hình nào thấy thì lấy từ hình bù
gần nhất (thứ tự đầy đủ ở hàm lay_tu_hinh, chép nguyên sang mã tô bóng của trang được), rồi so với hình Cycles dựng thật ở đúng góc ấy (check/that-xx.webp). Khối lệch, ma trận sai, ảnh lật hay máy quay sai
đều hiện ra ở đây dưới dạng xê dịch; khác biệt còn lại là ánh phản chiếu trên sàn bóng, kính và mặt sơn, vốn đổi theo góc nhìn."""
import sys, os, json, time
import numpy as np
from PIL import Image
from multiprocessing import Pool

O = os.path.dirname(os.path.abspath(__file__))


def doc_khoi():
    S = json.load(open(os.path.join(O, 'scene.json')))
    B = np.fromfile(os.path.join(O, 'mesh.bin'), np.uint8)
    V, T, K, n = [], [], [], 0
    kho = {}
    for i, m in enumerate(S['meshes']):
        q = B[m['position']:m['position'] + m['vertices'] * 6].view('<u2').reshape(-1, 3).astype(np.float64)
        lo, hi = np.array(m['min']), np.array(m['max'])
        c = 2 if m['indexType'] == 'u16' else 4
        t = B[m['index']:m['index'] + m['triangles'] * 3 * c].view('<u%d' % c).reshape(-1, 3).astype(np.int64)
        assert t.max() < m['vertices'], m['name']
        kho[i] = (lo + q / 65535. * (hi - lo), t)
    for k, d in enumerate(S['nodes']):
        v, t = kho[d['mesh']]
        M = np.array(d['matrix']).reshape(4, 4).T          # xếp theo cột
        V.append(v @ M[:3, :3].T + M[:3, 3])
        T.append(t + n)
        K.append(np.full(len(t), k))
        n += len(v)
    V, T, K = np.vstack(V), np.vstack(T), np.concatenate(K)
    trong = np.array([d['kind'] == 'glass' for d in S['nodes']])[K]          # kính trong: trang không vẽ, bỏ khỏi phép thử khuất
    return V, T[~trong], K[~trong], S['nodes']


class May:
    """Máy quay lỗ kim: mắt, điểm nhìn, góc ngang, cỡ ảnh."""
    def __init__(s, eye, look, fovx, w, h):
        s.e = np.array(eye, float)
        s.f = np.array(look, float) - s.e
        s.f /= np.linalg.norm(s.f)
        r = np.cross(s.f, [0, 0, 1.])
        s.r = r / np.linalg.norm(r) if np.linalg.norm(r) > 1e-6 else np.array([1., 0, 0])
        s.u = np.cross(s.r, s.f)
        s.w, s.h, s.F = w, h, w / 2 / np.tan(np.radians(fovx) / 2)

    def chieu(s, P):
        d = P - s.e
        x, y, z = d @ s.r, d @ s.u, d @ s.f
        zz = np.where(np.abs(z) < 1e-9, 1e-9, z)
        return s.w / 2 + s.F * x / zz, s.h / 2 - s.F * y / zz, z


def to_sau(V, T, may, gan=.02):
    """Bộ đệm sâu: trả 1/z và số tam giác gần nhất ở từng điểm ảnh."""
    d = V - may.e
    C = np.stack([d @ may.r, d @ may.u, d @ may.f], 1)
    z = C[:, 2][T]
    ok = (z > gan).all(1)
    cat = ~ok & (z > gan).any(1)
    P = [C[T[ok]]]
    I = [np.nonzero(ok)[0]]
    for i in np.nonzero(cat)[0]:                            # cắt mặt phẳng gần cho tường, sàn chạy ra sau máy
        q, a = [], C[T[i]]
        for j in range(3):
            p0, p1 = a[j], a[(j + 1) % 3]
            if p0[2] > gan:
                q.append(p0)
            if (p0[2] > gan) != (p1[2] > gan):
                q.append(p0 + (p1 - p0) * (gan - p0[2]) / (p1[2] - p0[2]))
        for j in range(1, len(q) - 1):
            P.append(np.array([[q[0], q[j], q[j + 1]]]))
            I.append(np.array([i]))
    P, I = np.concatenate(P), np.concatenate(I)
    W, H = may.w, may.h
    iz = 1 / P[:, :, 2]
    X, Y = W / 2 + may.F * P[:, :, 0] * iz, H / 2 - may.F * P[:, :, 1] * iz
    x0, x1 = np.ceil(X.min(1) - .5), np.floor(X.max(1) - .5)
    y0, y1 = np.ceil(Y.min(1) - .5), np.floor(Y.max(1) - .5)
    x0, y0, x1, y1 = np.maximum(x0, 0), np.maximum(y0, 0), np.minimum(x1, W - 1), np.minimum(y1, H - 1)
    dt = (X[:, 1] - X[:, 0]) * (Y[:, 2] - Y[:, 0]) - (X[:, 2] - X[:, 0]) * (Y[:, 1] - Y[:, 0])
    k = (x1 >= x0) & (y1 >= y0) & (np.abs(dt) > 1e-12)
    X, Y, iz, I, dt, x0, x1, y0, y1 = X[k], Y[k], iz[k], I[k], dt[k], x0[k].astype(int), x1[k].astype(int), y0[k].astype(int), y1[k].astype(int)
    zb, tb = np.zeros(W * H), np.full(W * H, -1, np.int64)
    w, h = x1 - x0 + 1, y1 - y0 + 1

    def ghi(n, px, py):
        """n: chỉ số tam giác, px py: điểm ảnh ứng viên cùng cỡ."""
        cx, cy = px + .5, py + .5
        a, b = X[n], Y[n]
        l1 = ((cx - a[:, :1]) * (b[:, 2:] - b[:, :1]) - (a[:, 2:] - a[:, :1]) * (cy - b[:, :1])) / dt[n, None]
        l2 = ((a[:, 1:2] - a[:, :1]) * (cy - b[:, :1]) - (cx - a[:, :1]) * (b[:, 1:2] - b[:, :1])) / dt[n, None]
        e = 1e-9
        m = (l1 >= -e) & (l2 >= -e) & (l1 + l2 <= 1 + e) & (px <= x1[n, None]) & (py <= y1[n, None])
        q = iz[n]
        v = (q[:, :1] + l1 * (q[:, 1:2] - q[:, :1]) + l2 * (q[:, 2:] - q[:, :1]))[m]
        o = (py * W + px)[m]
        t = np.broadcast_to(I[n, None], m.shape)[m]
        s = np.argsort(v, kind='stable')
        o, v, t = o[s], v[s], t[s]
        zn, tn = np.zeros(W * H), np.full(W * H, -1, np.int64)
        zn[o], tn[o] = v, t                                # trùng chỗ thì giá trị sau (gần hơn) thắng
        c = zn > zb
        zb[c], tb[c] = zn[c], tn[c]

    lw = np.ceil(np.log2(np.maximum(w, 1))).astype(int)
    lh = np.ceil(np.log2(np.maximum(h, 1))).astype(int)
    for a in range(lw.max() + 1):
        for b in range(lh.max() + 1):
            n = np.nonzero((lw == a) & (lh == b))[0]
            if not len(n):
                continue
            gx, gy = np.meshgrid(np.arange(1 << a), np.arange(1 << b))
            gx, gy = gx.ravel(), gy.ravel()
            nh = max(1, 3000000 // len(gx))
            for i in range(0, len(n), nh):
                m = n[i:i + nh]
                ghi(m, x0[m, None] + gx, y0[m, None] + gy)
    return zb.reshape(H, W), tb.reshape(H, W)


def lay_mau(A, x, y):
    """Nội suy song tuyến, x y tính từ mép trái trên của ảnh."""
    h, w = A.shape[:2]
    x, y = np.clip(x - .5, 0, w - 1.001), np.clip(y - .5, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    u, v = (x - i)[:, None], (y - j)[:, None]
    return (A[j, i] * (1 - u) + A[j, i + 1] * u) * (1 - v) + (A[j + 1, i] * (1 - u) + A[j + 1, i + 1] * u) * v


def lech_pha(a, b):
    """Độ xê dịch (điểm ảnh) giữa hai ô xám bằng tương quan pha."""
    g = lambda q: np.hypot(*np.gradient(q))
    a, b = g(a), g(b)
    w = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))
    F = np.fft.fft2((a - a.mean()) * w) * np.conj(np.fft.fft2((b - b.mean()) * w))
    r = np.fft.fftshift(np.real(np.fft.ifft2(F / (np.abs(F) + 1e-3 * np.abs(F).max()))))
    j, i = np.unravel_index(r.argmax(), r.shape)
    if 0 < i < r.shape[1] - 1 and 0 < j < r.shape[0] - 1:
        s = lambda m, c, p: 0 if abs(m - 2 * c + p) < 1e-12 else .5 * (m - p) / (m - 2 * c + p)
        return i + s(r[j, i - 1], r[j, i], r[j, i + 1]) - r.shape[1] // 2, j + s(r[j - 1, i], r[j, i], r[j + 1, i]) - r.shape[0] // 2
    return 99., 99.


def diem_nhin(V, T, m):
    """Điểm 3D ở từng điểm ảnh của máy m: hàng, cột, toạ độ, số tam giác."""
    iz, tri = to_sau(V, T, m)
    j, i = np.nonzero(iz > 0)
    z = 1 / iz[j, i]
    return j, i, m.e + z[:, None] * m.f + ((i + .5 - m.w / 2) / m.F * z)[:, None] * m.r - ((j + .5 - m.h / 2) / m.F * z)[:, None] * m.u, tri


def lay_tu_hinh(P, p, D, F, nguon, xa=.30, e=None, N=None):
    """Màu của các điểm P (pháp tuyến N) khi mắt ở e, tiến độ p. Trả màu, cờ có màu, cờ lấy từ hình bù.

    Một hình dùng được cho điểm khi điểm nằm trong khung, không bị vật khác che, và:
      cùng mặt:  mắt của hình ở cùng phía mặt phẳng với mắt người xem (nắp máy tính, chụp đèn, mặt bàn mỏng vài mm);
      sạch:      quanh điểm ảnh đó (ô 3x3) không có vật nào gần hơn, nên màu không lẫn mép vật đứng trước.
    Thứ tự: hai hình cùng bộ gần nhất theo p, cùng mặt và sạch; không có thì một hình cùng mặt nhưng sát mép;
    rồi hình bù gần nhất cùng mặt; cuối cùng mới chịu lấy màu của mặt bên kia (lá cây)."""
    gom, tong, dem = np.zeros((len(P), 3)), np.zeros(len(P)), np.zeros(len(P), int)
    phia = np.sign(((e - P) * N).sum(1)) if N is not None else None

    def them(v, g, tran, cung, sach):
        c0 = np.nonzero(dem < tran)[0]
        if not len(c0):
            return
        A, m, zs = nguon(v)
        if cung and N is not None:
            c0 = c0[((m.e - P[c0]) * N[c0]).sum(1) * phia[c0] > 0]
        sx, sy, sz = m.chieu(P[c0])
        tr = (sz > .05) & (sx > .5) & (sx < m.w - .5) & (sy > .5) & (sy < m.h - .5)
        c0, sx, sy, sz = c0[tr], sx[tr], sy[tr], sz[tr]
        i, j = sx.astype(int), sy.astype(int)
        gan, sau = np.full(len(c0), 1e9), np.zeros(len(c0))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                z = 1 / np.maximum(zs[np.clip(j + a, 0, m.h - 1), np.clip(i + b, 0, m.w - 1)], 1e-6)
                gan, sau = np.minimum(gan, z), np.maximum(sau, z)
        c = sz < sau + .006 + .002 * sz                     # so với chỗ xa nhất trong ô 3x3 để mép không bị coi là khuất
        if sach:
            nghieng = .01 * sz
            if N is not None:                               # mặt càng xiên thì độ sâu hai điểm ảnh cạnh nhau càng khác
                n = N[c0]
                nghieng = sz ** 2 / m.F * (np.abs(n @ m.r) + np.abs(n @ m.u)) / np.maximum(np.abs(((P[c0] - m.e) * n).sum(1)), 1e-6)
            c &= sz < gan + .012 + .002 * sz + 1.5 * nghieng
        c0, sx, sy = c0[c], sx[c], sy[c]
        gom[c0] += g * lay_mau(A, sx, sy)
        tong[c0] += g
        dem[c0] += 1

    gan_p = [v for v in sorted(D, key=lambda v: abs(v['p'] - p)) if abs(v['p'] - p) <= xa]
    gan_e = sorted(F, key=lambda v: np.linalg.norm(np.array(v['eye']) - e))[:8] if e is not None else []
    for v in gan_p:
        them(v, 1 / (abs(v['p'] - p) + .004), 2, True, True)
    for v in gan_p:
        them(v, 1., 1, True, False)
    chinh = tong > 0
    for v in gan_e:
        them(v, 1., 1, True, False)
    bu = (tong > 0) & ~chinh
    for v in gan_p + gan_e:
        them(v, 1., 1, False, False)
    co = tong > 0
    return gom / np.maximum(tong, 1e-9)[:, None], co, bu


def phap_tuyen(V, T, t):
    """Pháp tuyến mặt của các tam giác t."""
    n = np.cross(V[T[t, 1]] - V[T[t, 0]], V[T[t, 2]] - V[T[t, 0]])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def noi(a, r):
    """Nới vùng đúng/sai ra r điểm ảnh."""
    for truc in (0, 1):
        p = np.swapaxes(a, 0, truc)
        q = p.copy()
        for k in range(1, r + 1):
            q[k:] |= p[:-k]
            q[:-k] |= p[k:]
        a = np.swapaxes(q, 0, truc)
    return a


def xe_dich(that, chieu, mat, vat, du=.97, o=96):
    """Độ xê dịch (điểm ảnh) ở các ô có nhiều nét trong vùng đồ vật."""
    a = that.mean(2)
    b = np.where(mat, chieu.mean(2), a)
    gr = np.hypot(*np.gradient(a)) * vat
    d = [np.hypot(*lech_pha(a[j:j + o, i:i + o], b[j:j + o, i:i + o])) for j in range(0, a.shape[0] - o + 1, o // 2) for i in range(0, a.shape[1] - o + 1, o // 2)
         if gr[j:j + o, i:i + o].mean() > 2.2 and mat[j:j + o, i:i + o].mean() > du]
    return np.array(d) if d else np.array([0.])


def ghi_so(ten, that, chieu, mat, lech):
    """Ba ảnh cạnh nhau: hình thật, hình chiếu lên khối (hồng: không hình nào thấy), sai khác x4."""
    c = chieu.copy()
    c[~mat] = (255, 0, 255)
    C = np.concatenate([that, c, 255 - np.clip(lech[..., None] * 4, 0, 255).repeat(3, 2)], 1).round().astype(np.uint8)
    d = os.path.join(O, 'check', ten)
    Image.fromarray(C).save(d + '.tam', 'WEBP', quality=80)
    os.replace(d + '.tam', d)


_G = {}


def nap():
    if 'V' not in _G:
        J = json.load(open(os.path.join(O, 'views.json')))
        V, T, K, N = doc_khoi()
        _G.update(J=J, V=V, T=T, K=K, N=N)
    return _G


def mot(q):
    """Thử một góc: trả dòng kết quả."""
    g, hinh = q
    G = nap()
    V, T = G['V'], G['T']
    bo = g.get('set', 'd')
    D = [v for v in G['J']['views'] if v['set'] == bo and v['ready'] and v['file'] != g.get('bo')]
    F = [v for v in G['J']['views'] if v['set'] == 'fill' and v['ready']]
    kho = {}

    def nguon(v):
        if v['file'] not in kho:
            im = Image.open(os.path.join(O, v['file'])).convert('RGB')
            w = 1280 if im.width > im.height else 800
            h = round(w * im.height / im.width)
            A = np.asarray(im.resize((w, h), Image.LANCZOS) if im.width != w else im, np.float32)
            m = May(v['eye'], v['look'], v['fovX'], w, h)
            kho[v['file']] = (A, m, to_sau(V, T, m)[0])
        return kho[v['file']]

    im = Image.open(os.path.join(O, g['file'])).convert('RGB')
    if max(im.size) > 1000:
        im = im.resize((round(im.width * 960 / max(im.size)), round(im.height * 960 / max(im.size))), Image.LANCZOS)
    that = np.asarray(im, np.float32)
    h, w = that.shape[:2]
    e = np.array(g['eye'], float)
    yy, xx, P, tri = diem_nhin(V, T, May(e, g['look'], g['fovX'], w, h))
    mau, co, bu = lay_tu_hinh(P, g['p'], D, F, nguon, e=e, N=phap_tuyen(V, T, tri[yy, xx]))
    chieu, mat, cb = np.zeros_like(that), np.zeros((h, w), bool), np.zeros((h, w), bool)
    chieu[yy[co], xx[co]], mat[yy[co], xx[co]], cb[yy[bu], xx[bu]] = mau[co], True, True
    lech = np.abs(chieu - that).mean(2)
    d = xe_dich(that, chieu, mat, np.ones((h, w)), .90, 80)
    kq = dict(ten=g['ten'], set=bo, p=g['p'], phu=round(100 * float(mat.mean()), 2), tu_hinh_bu=round(100 * float(cb.mean()), 2), lech_giua=round(float(np.median(lech[mat])), 2), lech=round(float(lech[mat].mean()), 2),
              hon24=round(100 * float((lech[mat] > 24).mean()), 2), xe=round(float(np.median(d)), 2), xe90=round(float(np.percentile(d, 90)), 2), so_o=len(d), rong=w)
    if hinh:
        ghi_so('so-%s.webp' % g['ten'], that, chieu, mat, lech)
    return kq


def main():
    t0 = time.time()
    G = nap()
    print(f"khối: {len(G['V'])} đỉnh, {len(G['T'])} tam giác (không kể kính), {len(G['N'])} vật; hình đã có: {sum(v['ready'] for v in G['J']['views'])}/{len(G['J']['views'])}", flush=True)
    L = json.load(open(os.path.join(O, 'check', 'goc.json')))
    if '--goc' in sys.argv:                                 # đứng đúng mốc, giấu hình của chính mốc đó
        L += [dict(ten=v['file'][6:-5], file=v['file'], bo=v['file'], set=v['set'], eye=v['eye'], look=v['look'], fovX=v['fovX'], p=v['p']) for v in G['J']['views'] if v['set'] == 'd' and v['ready'] and 0 < v['p'] < 1]
    L = [g for g in L if os.path.exists(os.path.join(O, g['file'])) and any(v['set'] == g.get('set', 'd') and v['ready'] for v in G['J']['views'])]
    if not L:
        print('chưa có hình thật trong check/')
        return 1
    ra, xau = [], 0
    with Pool(min(4, len(L))) as pool:
        for k in pool.imap(mot, [(g, '--hinh' in sys.argv) for g in L]):
            ra.append(k)
            dat = k['phu'] > 97 and k['xe'] < .7 and k['lech_giua'] < 5
            xau += not dat
            print(f"{k['ten']:<10} p={k['p']:.3f} {k['set']}  phủ {k['phu']:6.2f}% (từ hình bù {k['tu_hinh_bu']:5.2f}%)  lệch màu giữa {k['lech_giua']:5.2f} tb {k['lech']:5.2f} /255  điểm lệch hơn 24: {k['hon24']:5.2f}%  "
                  f"xê dịch {k['xe']:.2f} px (90%: {k['xe90']:.2f}, {k['so_o']} ô, ảnh rộng {k['rong']})  {'KHỚP' if dat else 'XEM LẠI'}  {time.time() - t0:.0f}s", flush=True)
    t = os.path.join(O, 'check', 'ket-qua.json')
    json.dump(ra, open(t + '.tam', 'w'), indent=0)
    os.replace(t + '.tam', t)
    print(f"TỔNG: {len(ra) - xau}/{len(ra)} góc khớp, xê dịch giữa {np.median([k['xe'] for k in ra]):.2f} px, {time.time() - t0:.0f}s")
    return int(xau > 0)


if __name__ == '__main__':
    sys.exit(main())
