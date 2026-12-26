# -*- coding: utf-8 -*-
"""Phép thử khối và hình có khớp nhau không. Chỉ cần numpy và Pillow:

    python check.py                 # cả bộ, khoảng một phút
    python check.py 0.5 5.5         # vài chỗ
    python check.py --hinh          # ghi thêm ảnh so sánh vào check/so-*.webp
    python check.py --bu            # thử các hình bù fill-xx: so với hình d ở những chỗ cả hai cùng thấy

Cách thử: đứng ở chỗ nằm giữa hai mốc máy (nơi không có hình nào dựng sẵn), lấy khối trong mesh.bin làm hình học,
mỗi điểm ảnh lấy màu từ hai hình d-xx gần nhất nhìn thấy điểm đó, rồi so với hình Cycles dựng thật ở đúng chỗ ấy
(check/that-<x>.webp). Khối lệch, ma trận sai, ảnh lật hay máy quay sai đều hiện ra ở đây."""
import sys, os, json, time
import numpy as np
from PIL import Image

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
    return np.vstack(V), np.vstack(T), np.concatenate(K), S['nodes']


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


def lay_tu_hinh(P, x, D, nguon, xa=2.6):
    """Màu của các điểm P: mỗi điểm lấy từ hai hình gần x nhất nhìn thấy nó. Trả màu và cờ có màu."""
    gom, tong, dem = np.zeros((len(P), 3)), np.zeros(len(P)), np.zeros(len(P), int)
    for v in sorted(D, key=lambda v: abs(v['eye'][0] - x)):
        if not (dem < 2).any() or abs(v['eye'][0] - x) > xa:
            break
        A, m, zs = nguon(v)
        sx, sy, sz = m.chieu(P)
        tr = (sz > .05) & (sx > .5) & (sx < m.w - .5) & (sy > .5) & (sy < m.h - .5) & (dem < 2)
        i, j = np.clip(sx.astype(int), 0, m.w - 1), np.clip(sy.astype(int), 0, m.h - 1)
        sau = np.zeros(len(P))                              # so với chỗ xa nhất trong ô 3x3 để mép không bị coi là khuất
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                sau = np.maximum(sau, 1 / np.maximum(zs[np.clip(j + a, 0, m.h - 1), np.clip(i + b, 0, m.w - 1)], 1e-6))
        c = tr & (sz < sau + .004 + .0015 * sz)
        g = 1 / (abs(v['eye'][0] - x) + .02)
        gom[c] += g * lay_mau(A, sx[c], sy[c])
        tong[c] += g
        dem[c] += 1
    co = tong > 0
    return gom / np.maximum(tong, 1e-9)[:, None], co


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


def main():
    t0 = time.time()
    J = json.load(open(os.path.join(O, 'views.json')))
    D = [v for v in J['views'] if v['set'] == 'd' and v['ready']]
    V, T, K, N = doc_khoi()
    st = np.array([('station' in d) for d in N])
    print(f'khối: {len(V)} đỉnh, {len(T)} tam giác, {len(N)} vật; hình: {len(D)}', flush=True)
    kho = {}

    def nguon(v):
        if v['file'] not in kho:
            while len(kho) > 7:
                del kho[next(iter(kho))]
            im = Image.open(os.path.join(O, v['file'])).convert('RGB')
            w = 1024
            h = round(w * im.height / im.width)
            A = np.asarray(im.resize((w, h), Image.LANCZOS) if im.width != w else im, np.float32)
            m = May(v['eye'], v['look'], v['fovX'], w, h)
            kho[v['file']] = (A, m, to_sau(V, T, m)[0])
        return kho[v['file']]

    if '--bu' in sys.argv:
        return hinh_bu(J, D, V, T, K, st, nguon, t0)
    xs = [float(a) for a in sys.argv[1:] if not a.startswith('--')]
    if not xs:
        xs = sorted(float(f[5:-5]) for f in os.listdir(os.path.join(O, 'check')) if f.startswith('that-') and f.endswith('.webp'))
    ra, xau = [], 0
    for x in xs:
        that = np.asarray(Image.open(os.path.join(O, 'check', f'that-{x:g}.webp')).convert('RGB'), np.float32)
        h, w = that.shape[:2]
        yy, xx, P, tri = diem_nhin(V, T, May((x, -2.3, 1.45), (x, 0, 1.45), 46, w, h))
        mau, co = lay_tu_hinh(P, x, D, nguon)
        chieu, mat = np.zeros_like(that), np.zeros((h, w), bool)
        chieu[yy[co], xx[co]], mat[yy[co], xx[co]] = mau[co], True
        lech = np.abs(chieu - that).mean(2)
        vat = noi((tri >= 0) & st[K[np.maximum(tri, 0)]], 6)
        d = xe_dich(that, chieu, mat, vat)
        kq = dict(x=x, che=round(100 * float(mat.mean()), 2), lech=round(float(lech[mat].mean()), 2), lech_vat=round(float(lech[mat & vat].mean()), 2) if (mat & vat).any() else 0,
                  xau=round(100 * float((lech[mat] > 24).mean()), 2), xe=round(float(np.median(d)), 2), xe90=round(float(np.percentile(d, 90)), 2))
        ra.append(kq)
        dat = kq['che'] > 98.5 and kq['lech'] < 4 and kq['xe'] < .6 and kq['xau'] < 3
        xau += not dat
        print(f"x={x:5.2f}  phủ {kq['che']:6.2f}%  lệch màu tb {kq['lech']:5.2f}/255 (vùng đồ vật {kq['lech_vat']:5.2f})  điểm lệch hơn 24: {kq['xau']:5.2f}%  xê dịch {kq['xe']:.2f} px (90%: {kq['xe90']:.2f})  {'KHỚP' if dat else 'XEM LẠI'}  {time.time() - t0:.0f}s", flush=True)
        if '--hinh' in sys.argv:
            ghi_so(f'so-{x:g}.webp', that, chieu, mat, lech)
    if not ra:
        print('chưa có hình check/that-*.webp')
        return 1
    t = os.path.join(O, 'check', 'ket-qua.json')
    json.dump(ra, open(t + '.tam', 'w'), indent=0)
    os.replace(t + '.tam', t)
    print(f"TỔNG: {len(ra) - xau}/{len(ra)} chỗ khớp, lệch màu tb {np.mean([k['lech'] for k in ra]):.2f}/255, xê dịch giữa {np.median([k['xe'] for k in ra]):.2f} px trên ảnh rộng {w}, {time.time() - t0:.0f}s")
    return int(xau > 0)


def hinh_bu(J, D, V, T, K, st, nguon, t0):
    """Hình bù nhìn từ góc khác hẳn nên mặt gỗ, men bóng đổi màu theo góc; ở đây chỉ xét nét có nằm đúng chỗ không.
    Máy bù đứng sát đồ vật nên một điểm ảnh của hình d phủ hơn một điểm ở đây: lệch dưới 2 điểm trên ảnh rộng 512 là khớp."""
    xau, n = 0, 0
    for v in [v for v in J['views'] if v['set'] == 'fill' and v['ready']]:
        w = h = 512
        that = np.asarray(Image.open(os.path.join(O, v['file'])).convert('RGB').resize((w, h), Image.LANCZOS), np.float32)
        yy, xx, P, tri = diem_nhin(V, T, May(v['eye'], v['look'], v['fovX'], w, h))
        chieu, mat = np.zeros_like(that), np.zeros((h, w), bool)
        gan = np.abs(P[:, 0] - v['look'][0]) < 2.2
        for x in np.unique(np.round(P[gan, 0])):
            q = np.nonzero(gan & (np.round(P[:, 0]) == x))[0]
            mau, co = lay_tu_hinh(P[q], x, D, nguon, 1.8)
            q = q[co]
            chieu[yy[q], xx[q]], mat[yy[q], xx[q]] = mau[co], True
        lech = np.abs(chieu - that).mean(2)
        d = xe_dich(that, chieu, mat, noi(mat, 1), .80)
        dat = np.median(d) < 2
        xau, n = xau + (not dat), n + 1
        print(f"{v['file'][6:-5]}  cùng thấy {100 * mat.mean():5.1f}% khung hình  lệch màu giữa {np.median(lech[mat]) if mat.any() else 0:5.1f}/255  xê dịch {np.median(d):.2f} px ({len(d)} ô)  {'KHỚP' if dat else 'XEM LẠI'}  {time.time() - t0:.0f}s", flush=True)
        if '--hinh' in sys.argv:
            ghi_so(f"so-{v['file'][6:-5]}.webp", that, chieu, mat, lech)
    print(f'TỔNG: {n - xau}/{n} hình bù khớp, {time.time() - t0:.0f}s')
    return int(xau > 0 or n == 0)


if __name__ == '__main__':
    sys.exit(main())
