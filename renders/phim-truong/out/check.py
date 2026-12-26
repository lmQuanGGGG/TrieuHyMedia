# -*- coding: utf-8 -*-
"""Phép thử khối và hình có khớp nhau không. Chỉ cần numpy và Pillow:

    python check.py                 # mọi hình thật trong check/that.json
    python check.py d-0.500         # riêng vài chỗ (với --goc thì ghi tên mốc: python check.py --goc d-04 m-02)
    python check.py --hinh          # ghi thêm ảnh so sánh vào check/so-*.webp (hình thật | hình chiếu lên khối | sai khác x4)
    python check.py --goc           # đứng đúng từng mốc: khối trong mesh.bin có nằm đúng chỗ trong hình của mốc đó không

Máy đứng ở chỗ nằm GIỮA hai mốc, nơi không có hình nào dựng sẵn, rồi so với hình Cycles dựng thật ở đúng chỗ ấy (check/that-xx.webp).
  1. Màu: lấy khối trong mesh.bin làm hình học, mỗi điểm ảnh lấy màu từ những hình ghi ở "segments" của views.json cho đoạn đó (hai mốc hai
     bên trước, rồi tới hình vá chỗ hai mốc không thấy; các lớp cộng trong không gian tuyến tính). Bắt được máy quay sai, ảnh lật, lớp đèn sai,
     chỗ không hình nào thấy. Thêm --chi-moc để thử khi chỉ dùng lớp a và b của các mốc đúng trạng thái đèn.
  2. Xê dịch: từng ô ảnh của hình chiếu nằm lệch hình thật bao nhiêu điểm ảnh.
  3. Viền: đường bao từng vật trong khối phải nằm đúng chỗ hình thật đổi màu mạnh nhất.
Mặt bóng (sàn mài, kim loại) đổi vệt sáng theo góc nhìn nên màu không bao giờ trùng tuyệt đối; hai phép đo hình học mới là chỗ phải khớp."""
import sys, os, json, time
import multiprocessing as mp
import numpy as np
from PIL import Image

O = os.path.dirname(os.path.abspath(__file__))
MAN = {'d': 1920, 'm': 1080}                                 # bề rộng màn hình đang xem, để biết chỗ nào hình không đủ nét


def giai_ma(y):
    """8 bit của trang -> tuyến tính (đã nhân exposure)."""
    v = np.minimum((np.asarray(y, np.float32) / 255) ** 2.2, .9999)
    a, b, c = 2.51 - 2.43 * v, .03 - .59 * v, -.14 * v
    return (-b + np.sqrt(np.maximum(b * b - 4 * a * c, 0))) / (2 * a)


def ma_hoa(c):
    c = np.maximum(c, 0)
    return np.clip((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0, 1) ** (1 / 2.2) * 255


def doc_khoi():
    """Toàn bộ khối trang sẽ vẽ (bỏ kính), theo toạ độ thế giới."""
    S = json.load(open(os.path.join(O, 'scene.json')))
    B = np.fromfile(os.path.join(O, 'mesh.bin'), np.uint8)
    V, T, K, n, kho = [], [], [], 0, {}
    for i, m in enumerate(S['meshes']):
        q = B[m['position']:m['position'] + m['vertices'] * 6].view('<u2').reshape(-1, 3).astype(np.float64)
        lo, hi = np.array(m['min']), np.array(m['max'])
        c = 2 if m['indexType'] == 'u16' else 4
        t = B[m['index']:m['index'] + m['triangles'] * 3 * c].view('<u%d' % c).reshape(-1, 3).astype(np.int64)
        assert t.max() < m['vertices'], m['name']
        kho[i] = (lo + q / 65535. * (hi - lo), t)
    N = [d for d in S['nodes'] if d['kind'] != 'glass']
    for k, d in enumerate(N):
        v, t = kho[d['mesh']]
        M = np.array(d['matrix']).reshape(4, 4).T          # xếp theo cột
        V.append(v @ M[:3, :3].T + M[:3, 3])
        T.append(t + n)
        K.append(np.full(len(t), k))
        n += len(v)
    return np.vstack(V), np.vstack(T), np.concatenate(K), N


class May:
    """Máy quay lỗ kim: mắt, điểm nhìn, góc ngang, cỡ ảnh."""
    def __init__(s, eye, look, fovx, w, h):
        s.e = np.array(eye, float)
        s.f = np.array(look, float) - s.e
        s.f /= np.linalg.norm(s.f)
        s.r = np.cross(s.f, [0, 0, 1.])
        s.r /= np.linalg.norm(s.r)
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
    P, I = [C[T[ok]]], [np.nonzero(ok)[0]]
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


def diem_nhin(V, T, m):
    """Điểm 3D ở từng điểm ảnh của máy m: hàng, cột, toạ độ, số tam giác."""
    iz, tri = to_sau(V, T, m)
    j, i = np.nonzero(iz > 0)
    z = 1 / iz[j, i]
    return j, i, m.e + z[:, None] * m.f + ((i + .5 - m.w / 2) / m.F * z)[:, None] * m.r - ((j + .5 - m.h / 2) / m.F * z)[:, None] * m.u, tri


def dung_den(v, den):
    """Những lớp của góc v cộng lại đúng bằng trạng thái đèn cần có; không có thì None."""
    a, b, d = set(v['lamps']['a']), set(v['lamps'].get('b', [])), set(den)
    return ['a'] if a == d else ['a', 'b'] if b and a | b == d else None


def cong_thuc(J, c):
    """Những hình được dùng ở đoạn chứa c, theo thứ tự ghi trong views.json (segments); hai hình đầu là hai mốc hai bên."""
    V = {v['name']: v for v in J['views'] if v['ready']}
    ds = J.get('segments', {}).get(c['set'])
    if ds and '--chi-moc' not in sys.argv:
        return [(V[n], lop) for n, lop in ds[int(c['giua'][:2])]['use']]
    return sorted([(v, l) for v in V.values() if v['set'] == c['set'] for l in [dung_den(v, c['lamps'])] if l], key=lambda t: abs(t[0]['p'] - c['p']))


GOP = .02                                                                                  # hình nhẹ hơn chừng này lần hình nặng nhất thì không góp


def cham(P, NP, may, ds, nguon, ghi=None):
    """Độ nặng và màu tuyến tính mà từng hình trong ds = [(góc, lớp), ...] cho các điểm P (pháp tuyến NP) khi máy đứng ở may; tron() gộp lại.
    Mỗi điểm trộn những hình tốt nhất nhìn thấy nó, thường là một tới ba hình. Hình tốt là hình đủ nét ở điểm đó (một điểm màn hình ứng với ít nhất .7 điểm hình),
    nhìn từ hướng gần với hướng đang nhìn, và đáng tin ở chỗ đó (bản đồ <góc>-w.webp, t = 0 ở mép khung và mép vật che):
        nặng = tin * (net * (1 - .45 * goc/60))^2 / (goc + .3), goc tính bằng độ, tin = max(exp(-9 * (1 - t)) * min(1, 8 * t), 1e-6, 1 - goc/.7).
    Đứng đúng mốc thì goc = 0 và tin = 1 nên hình của mốc đó thắng hẳn.
    Sát mép một vật che phía trước thì màu vật đó lem sang, nên chỗ lấy màu lùi ra xa mép ấy tới 3 điểm hình (tính trên hình rộng 1200)."""
    n = len(P)
    w, mau = np.zeros((len(ds), n), np.float32), np.zeros((len(ds), n, 3), np.float32)
    h0 = P - may.e
    r0 = np.linalg.norm(h0, axis=1)
    h0 /= r0[:, None]
    phia = (h0 * NP).sum(1)                                                               # đang nhìn mặt nào của tấm mỏng
    c0 = np.maximum(np.abs(phia), .02)
    for k, (v, lop) in enumerate(ds):
        m = may_hinh(v)
        x, y, z = m.chieu(P)
        con = np.nonzero((z > .05) & (x > .5) & (x < m.w - .5) & (y > .5) & (y < m.h - .5))[0]
        if not len(con):
            continue
        A, xa, Z, W = nguon(v, tuple(lop))
        x, y, z = x[con], y[con], z[con]
        c = z < xa[y.astype(int), x.astype(int)] + .004 + .0015 * z                       # chỗ xa nhất trong ô 3x3: mép vật không bị coi là khuất
        c &= ((P[con] - m.e) * NP[con]).sum(1) * phia[con] > 0                            # cùng phía mặt: hình chụp lưng phông không tô lên mặt trước phông
        con, x, y, z = con[c], x[c], y[c], z[c]
        d = P[con] - m.e
        r = np.linalg.norm(d, axis=1)
        net = m.F * (v['extraSize'] if lop[0][0] == 's' else v['size'])[0] / m.w / may.F * r0[con] / r * np.minimum(1, np.abs((d * NP[con]).sum(1)) / r / c0[con])      # theo chiều bị kéo giãn nhất
        goc = np.degrees(np.arccos(np.clip((d * h0[con]).sum(1) / r, -1, 1)))
        if ghi is not None:
            ghi[k] = con, net, goc                                                        # cho bộ chọn công thức (ma/chon_doan.py)
        s = np.clip((net - .2) / .5, 0, 1)
        t = lay_mau(W, x * W.shape[1] / m.w, y * W.shape[0] / m.h)[:, 0]
        tin = np.maximum(np.exp(-9 * (1 - t)) * np.minimum(1, 8 * t), 1e-6)               # sát mép thì về gần 0 hẳn, chỉ góp khi không còn hình nào khác
        tin = np.maximum(tin, 1 - goc / .7)
        g = tin * (np.maximum(s * s * (3 - 2 * s), .12) * (1 - .45 * np.minimum(1, goc / 60))) ** 2 / (goc + .3)
        lui, dem = np.zeros((2, len(con))), np.zeros(len(con))                             # tám điểm quanh chỗ lấy màu: tránh phía có vật gần máy hơn
        for a in np.arange(8) * np.pi / 4:
            a = 3 * m.w / 1200 * np.array([np.cos(a), np.sin(a)])
            thoang = Z[np.clip(y + a[1], 0, m.h - 1).astype(int), np.clip(x + a[0], 0, m.w - 1).astype(int)] > z - .02 - .004 * z * z
            lui += a[:, None] * thoang
            dem += thoang
        lui *= 1.5 / np.maximum(dem, 1)
        w[k, con], mau[k, con] = np.where(net < .05, 0, g), lay_mau(A, (x + lui[0]) * A.shape[1] / m.w, (y + lui[1]) * A.shape[0] / m.h)       # kéo giãn quá 20 lần thì coi như không thấy
    return w, mau


def tron(w, mau):
    """Gộp các hình: w0 là độ nặng lớn nhất ở điểm đó, mỗi hình góp phần vượt quá GOP * w0. Hình nào nhẹ dần tới ngưỡng thì cũng góp dần về 0,
    nên màu không nhảy bậc dù mấy hình nặng ngang nhau. Trả màu, chỗ có màu, số thứ tự hình góp nhiều nhất."""
    w0 = w.max(0)
    a = np.maximum(w - GOP * w0, 0)
    return np.einsum('ij,ijk->jk', a, mau) / np.maximum(a.sum(0), 1e-12)[:, None], w0 > 0, np.where(w0 > 0, w.argmax(0), -1)


def lay_tu_hinh(P, NP, may, ds, nguon):
    return tron(*cham(P, NP, may, ds, nguon))


def mau_lot(den):
    """Màu lót tuyến tính của từng vật (theo thứ tự trong khối) khi những đèn này đang sáng."""
    L = G['J'].get('fallback')
    return np.array([sum(np.array(L['nodes'][d['name']][L['order'].index(g)]) for g in den) for d in G['khoi'][3]], float) if L else None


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


def xe_dich(that, chieu, mat, r=4, o=96, tin=.5):
    """Hình chiếu nằm lệch hình thật bao nhiêu điểm ảnh, đo ở từng ô o x o có nét theo cả hai chiều: dời hình chiếu đi -r..r điểm,
    lấy chỗ giống nhất theo tương quan chuẩn hoá, chỉ tính những điểm có màu. Mảng rỗng nghĩa là không đo được, không phải là khớp."""
    a, m, q = that.mean(2), mat.astype(float), o // 2
    b = chieu.mean(2) * m
    H, W = a.shape[0] // q * q, a.shape[1] // q * q

    def cong(v):                                            # tổng trong từng ô, các ô chồng nhau một nửa
        c = v[:H, :W].reshape(H // q, q, W // q, q).sum((1, 3))
        return c[:-1, :-1] + c[1:, :-1] + c[:-1, 1:] + c[1:, 1:]

    gy, gx = np.gradient(a)
    A, B, C = cong(gx * gx * m), cong(gy * gy * m), cong(gx * gy * m)
    net = (A + B) / 2 - np.sqrt(((A - B) / 2) ** 2 + C ** 2)       # sức nét theo chiều yếu hơn

    def doi(v, j, i):
        n = np.zeros_like(v)
        h, w = v.shape
        n[max(j, 0):h + min(j, 0), max(i, 0):w + min(i, 0)] = v[max(-j, 0):h + min(-j, 0), max(-i, 0):w + min(-i, 0)]
        return n

    R = np.empty((2 * r + 1, 2 * r + 1) + net.shape)
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            p, c = doi(b, j, i), doi(m, j, i)
            n = np.maximum(cong(c), 1)
            sa, sb = cong(a * c), cong(p)
            R[j + r, i + r] = (cong(a * p) - sa * sb / n) / np.sqrt(np.maximum((cong(a * a * c) - sa * sa / n) * (cong(p * p) - sb * sb / n), 1e-6))
    d = []
    for y, x in zip(*np.nonzero((net > 12000) & (cong(m) > .5 * o * o) & (R.max((0, 1)) > tin))):
        j, i = np.unravel_index(R[:, :, y, x].argmax(), R.shape[:2])
        if j in (0, 2 * r) or i in (0, 2 * r):
            d.append(float(r))
            continue
        dinh = lambda t, g, s: .5 * (t - s) / min(t - 2 * g + s, -1e-9)
        d.append(np.hypot(j - r + dinh(R[j - 1, i, y, x], R[j, i, y, x], R[j + 1, i, y, x]), i - r + dinh(R[j, i - 1, y, x], R[j, i, y, x], R[j, i + 1, y, x])))
    return np.array(d)


def vien(that, V, T, K, N, c, r=4):
    """Đường bao từng vật (từ khối) lệch nét đổi màu trong hình bao nhiêu điểm ảnh. c: (eye, look, fovX). Trả {tên vật: (dx, dy, số điểm)}.
    Vật tối trên nền tối không có nét rõ, hoặc chỗ khớp nhất rơi vào biên vùng dò, thì bỏ vì không kết luận được (check --goc in số vật bỏ)."""
    h, w = that.shape[:2]
    iz, tri = to_sau(V, T, May(*c, 2 * w, 2 * h))
    vat = np.where(tri >= 0, K[np.maximum(tri, 0)], -1)
    G = [np.gradient(that[..., k]) for k in range(3)]
    ra = {}
    for k in np.unique(vat[vat >= 0]):
        m = (vat == k).astype(float)
        a = (m[::2, ::2] + m[1::2, ::2] + m[::2, 1::2] + m[1::2, 1::2]) / 4
        ay, ax = np.gradient(a)
        g = np.hypot(ay, ax) > .05
        g[:r + 1] = g[-r - 1:] = False
        g[:, :r + 1] = g[:, -r - 1:] = False
        j, i = np.nonzero(g)
        if len(j) < 250:
            continue
        ay, ax = ay[j, i], ax[j, i]
        R = np.array([[sum(np.abs(ax * gx[j + v, i + u] + ay * gy[j + v, i + u]).sum() for gy, gx in G) for u in range(-r, r + 1)] for v in range(-r, r + 1)])
        if R.max() < 1.35 * np.median(R) or R.max() < 3. * len(j):       # không có nét nào nổi rõ
            BO.append(N[k]['name'])
            continue
        v, u = np.unravel_index(R.argmax(), R.shape)
        if not (0 < u < 2 * r and 0 < v < 2 * r):
            BO.append(N[k]['name'])
            continue
        dinh = lambda t, g, s: .5 * (t - s) / min(t - 2 * g + s, -1e-9)
        dx = u - r + dinh(R[v, u - 1], R[v, u], R[v, u + 1])
        dy = v - r + dinh(R[v - 1, u], R[v, u], R[v + 1, u])
        if np.hypot(dx, dy) > 1 and R[r - 1:r + 2, r - 1:r + 2].max() > .8 * R.max():      # đứng yên cũng gần khớp bằng: nét hai bên na ná nhau, không kết luận được
            BO.append(N[k]['name'])
            continue
        ten = N[k]['name']
        ra[ten if ten not in ra else f'{ten}#{k}'] = (round(float(dx), 2), round(float(dy), 2), len(j))
    return ra


BO = []                                                     # vật không đo được viền, để in ra cho biết


def so(v):
    return '--' if v is None or v != v else f'{v:.2f}'


G = {}                                                      # khối, danh sách hình và kho hình đã đọc của từng tiến trình


def nap():
    J = json.load(open(os.path.join(O, 'views.json')))
    G['J'] = J
    G['khoi'] = doc_khoi()
    G['kho'], G['zs'] = {}, {}


def mo(v, k, w, h):
    im = Image.open(os.path.join(O, v['files'][k])).convert('RGB')
    return np.asarray(im.resize((w, h), Image.LANCZOS) if im.width != w else im, np.float32)


def may_hinh(v, w=1200):
    return May(v['eye'], v['look'], v['fovX'], w, round(w * v['size'][1] / v['size'][0]))


def nguon(v, lop):
    """Hình của mốc v (tuyến tính, đã cộng lớp), chỗ xa nhất trong ô 3x3 của bộ đệm sâu, bộ đệm sâu, bản đồ độ tin."""
    n, m = v['name'], may_hinh(v)
    w, h = m.w, m.h
    if n not in G['zs']:
        z = 1 / np.maximum(to_sau(*G['khoi'][:2], m)[0], 1e-6)
        q = np.pad(z, 1, mode='edge')
        f = os.path.join(O, 'views', n + '-w.webp')
        W = np.asarray(Image.open(f).convert('L'), np.float32)[..., None] / 255 if os.path.exists(f) else np.ones((4, 4, 1), np.float32)
        G['zs'][n] = (np.max([q[1 + a:1 + a + h, 1 + b:1 + b + w] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0), z, W)
    if (n, lop) not in G['kho']:
        while len(G['kho']) > 7:
            del G['kho'][next(iter(G['kho']))]
        G['kho'][n, lop] = sum(giai_ma(mo(v, k, w, h)) for k in lop)
    return (G['kho'][n, lop], *G['zs'][n])


def giua(c):
    """Một chỗ nằm giữa hai mốc."""
    V, T, K, N = G['khoi']
    that = np.asarray(Image.open(os.path.join(O, 'check', c['file'])).convert('RGB'), np.float32)
    h, w = that.shape[:2]
    m = May(c['eye'], c['look'], c['fovX'], w, h)
    yy, xx, P, tri = diem_nhin(V, T, m)
    q = V[T[tri[yy, xx]]]
    NP = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    NP /= np.linalg.norm(NP, axis=1)[:, None] + 1e-15
    ds = cong_thuc(G['J'], c)
    lot = mau_lot(c['lamps'])                               # chỗ không hình nào thấy: màu lót của vật, như trang làm
    lot = lot[K[tri[yy, xx]]] if lot is not None else None
    mau, co, tu = lay_tu_hinh(P, NP, May(c['eye'], c['look'], c['fovX'], MAN[c['set']], 100), ds, nguon)
    va = tu >= 2
    chieu, mat = np.zeros_like(that), np.zeros((h, w), bool)
    chieu[yy[co], xx[co]], mat[yy[co], xx[co]] = ma_hoa(mau[co]), True
    lech = np.abs(chieu - that).mean(2)
    mva = np.zeros((h, w), bool)
    mva[yy[co & va], xx[co & va]] = True
    san = np.isin(K[np.maximum(tri, 0)], [k for k, d in enumerate(N) if d['name'] == 'san']) & (tri >= 0)
    d = xe_dich(that, chieu, mat & ~noi(san, 1))
    b = vien(that, V, T, K, N, (c['eye'], c['look'], c['fovX']))
    q = [np.hypot(*v[:2]) for v in b.values()]
    if '--hinh' in sys.argv:
        s, u, sai = chieu.copy(), ~co, 255 - np.clip(lech[..., None] * 4, 0, 255).repeat(3, 2)      # ô thứ ba: chỗ không hình nào thấy để tím
        s[yy[u], xx[u]] = (255, 0, 255) if lot is None else ma_hoa(lot[u])
        sai[yy[u], xx[u]] = (255, 0, 255)
        C = np.concatenate([that, s, sai], 1).round().clip(0, 255).astype(np.uint8)
        t = os.path.join(O, 'check', 'so-' + c['file'].split('-', 1)[1])
        Image.fromarray(C).save(t + '.tam', 'WEBP', quality=82)
        os.replace(t + '.tam', t)
    kq = dict(ten=c['name'], p=c['p'], giua=c['giua'], rong=w, phu=round(100 * float(mat.mean()), 2), va=round(100 * float(mva.mean()), 2), lech_va=round(float(lech[mva].mean()), 2) if mva.any() else None, dung=[v['name'] + '-' + '+'.join(l) for v, l in ds], lech=round(float(lech[mat].mean()), 2), lech_do=round(float(lech[mat & ~san].mean()), 2),
              xau=round(100 * float((lech[mat] > 24).mean()), 2), so_o=len(d), xe=round(float(np.median(d)), 2) if len(d) else None, xe90=round(float(np.percentile(d, 90)), 2) if len(d) else None,
              vien=round(float(np.median(q)), 2) if q else None, vien_max=round(float(max(q)), 2) if q else None, vat={k: v for k, v in b.items()})
    kq['khop'] = bool(kq['phu'] > 95 and kq['lech'] < 5 and kq['xau'] < 5 and len(d) and kq['xe'] < .6 and kq['xe90'] < 1.5 and q and kq['vien'] < .6 and kq['vien_max'] < 1.6)
    return kq


def goc(v):
    """Đứng đúng mốc: đường bao của khối phải trùng nét trong hình của chính mốc đó."""
    V, T, K, N = G['khoi']
    w = 960 if v['set'] != 'm' else 720
    h = round(w * v['size'][1] / v['size'][0])
    A = ma_hoa(sum(giai_ma(mo(v, k, w, h)) for k in v['layers']))
    b = vien(A, V, T, K, N, (v['eye'], v['look'], v['fovX']))
    q = [np.hypot(*t[:2]) for t in b.values()]
    b['_bo'] = (0, 0, sorted(set(BO)))
    BO.clear()
    return v['name'], (float(np.median(q)) if q else None), (float(max(q)) if q else None), b


def chay(ham, viec, k=1):
    n = max(1, min(os.cpu_count() or 1, 4, len(viec)))
    with mp.Pool(n, nap) as p:
        yield from p.imap(ham, viec, k)


def main():
    t0 = time.time()
    ten = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--goc' in sys.argv:
        J = json.load(open(os.path.join(O, 'views.json')))
        xau = 0
        for n, a, m, b in chay(goc, [v for v in J['views'] if v['ready'] and (not ten or v['name'] in ten)]):
            bo = b.pop('_bo')[2]
            xa = max(b.items(), key=lambda t: np.hypot(*t[1][:2])) if b else ('', (0, 0, 0))
            ok = a is not None and a < .6 and m < 1.6
            xau += not ok
            print(f"{n}: viền {len(b)} vật, giữa {so(a)} px, xa nhất {so(m)} px ({xa[0]}) {'KHỚP' if ok else 'XEM LẠI' if b else 'KHÔNG CÓ MÉP ĐỂ ĐO'}" + (f"; tối quá không đo được: {', '.join(bo)}" if bo else ''), flush=True)
        print(f'{time.time() - t0:.0f}s')
        return int(xau > 0)
    C = json.load(open(os.path.join(O, 'check', 'that.json')))
    C = [c for c in C if not ten or c['name'] in ten]
    ra = []
    for k in chay(giua, C):
        ra.append(k)
        print(f"{k['ten']} p={k['p']:.3f} (giữa {k['giua']}): phủ {k['phu']:6.2f}% (ngoài hai mốc {k['va']:.2f}%, chỗ đó lệch {so(k['lech_va'])})  lệch màu {k['lech']:4.2f}/255 (trừ sàn bóng {so(k['lech_do'])})  điểm lệch hơn 24: {k['xau']:4.2f}%  "
              f"xê dịch {so(k['xe'])} px ({k['so_o']} ô, 90% dưới {so(k['xe90'])})  viền {so(k['vien'])} px (xa nhất {so(k['vien_max'])}, {len(k['vat'])} vật)  {'KHỚP' if k['khop'] else 'XEM LẠI'}  {time.time() - t0:.0f}s", flush=True)
    n = sum(k['khop'] for k in ra)
    print(f"TỔNG: {n}/{len(ra)} chỗ khớp; lệch màu tb {np.mean([k['lech'] for k in ra]):.2f}/255; xê dịch giữa {so(float(np.median([k['xe'] for k in ra if k['xe'] is not None])))} px trên ảnh rộng {ra[0]['rong']}; {time.time() - t0:.0f}s")
    t = os.path.join(O, 'check', 'ket-qua.json')
    if ten and os.path.exists(t):                           # chạy riêng vài chỗ thì giữ kết quả các chỗ khác
        ra = sorted([k for k in json.load(open(t)) if k['ten'] not in ten] + ra, key=lambda k: (k['ten'][0], k['p']))
    json.dump(ra, open(t + '.tam', 'w'), indent=0, ensure_ascii=False)
    os.replace(t + '.tam', t)
    return int(not all(k['khop'] for k in ra))


if __name__ == '__main__':
    sys.exit(main())
