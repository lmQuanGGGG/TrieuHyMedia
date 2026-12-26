# -*- coding: utf-8 -*-
"""Phép thử khối và hình có khớp nhau không. Chỉ cần numpy và Pillow:

    python check.py            # ba góc nằm giữa hai mốc, chừng ba phút trên máy bốn nhân
    python check.py --hinh     # ghi thêm ảnh so sánh check/so-*.webp: hình thật | hình chiếu lên khối | sai khác x4
    python check.py --bu       # thử hình bù: chỗ hình bù và hình d cùng thấy có trùng nhau không

Đứng ở chỗ nằm giữa hai mốc máy, nơi trang không có hình dựng sẵn, rồi so với hình Cycles dựng thật ở đúng chỗ ấy
(check/that-*-a.webp và -b.webp, vị trí trong check/that.json). Hai phép đo:
  1. Màu: lấy khối trong mesh.bin làm hình học, mỗi điểm ảnh lấy màu từ hai mốc kề hai bên, làm y như trang (cùng luật với shader trong ../xem/index.html):
     giải mã từng lớp về tuyến tính, chia mức phơi, cộng a + phim * b, rồi mã hoá lại để so. Chỗ không hình d nào thấy thì lấy hình bù. Đo ba lần: lớp a, lớp b, và tổng với phim xám 0,35.
  2. Viền: đường bao của từng món đồ trong khối phải nằm đúng chỗ hình thật đổi màu mạnh nhất. Bắt được vật đặt lệch từ khoảng 1 điểm ảnh,
     là thứ phép đo màu hầu như không thấy.
Mặt màn hình (kind tv) không tính màu vì trang tự vẽ phim ở đó. Kính cửa (kind glass) không vẽ, đúng như trang."""
import sys, os, json, time
import multiprocessing as mp
import numpy as np
from PIL import Image

O = os.path.dirname(os.path.abspath(__file__))
PHIM = .35                                                  # màu phim thử, tuyến tính
NEN = ('tuong-nan', 'tuong-gach', 'san', 'tran', 'tham', 'cua', 'vuon', 'den-vuon', 'ban', 'day-dien', 'ke', 'man-hinh', 'cay')   # không đo viền


def cong(c):
    """Tuyến tính -> 0..1, đường cong ghi trong hình."""
    c = np.maximum(c, 0)
    return np.clip((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0, 1) ** (1 / 2.2)


def giai(y):
    """0..1 -> tuyến tính: nghiệm dương của phương trình bậc hai, đúng như trang cần làm trong shader."""
    q = np.clip(y, 0, .9999) ** 2.2
    a, b, c = 2.51 - 2.43 * q, .03 - .59 * q, -.14 * q
    return (-b + np.sqrt(np.maximum(b * b - 4 * a * c, 0))) / (2 * a)


def doc_khoi(bo_kinh=True):
    """Đọc mesh.bin và scene.json: đỉnh, tam giác, số nút của từng tam giác, danh sách nút. Kính cửa bỏ qua như trang."""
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
        if bo_kinh and d['kind'] == 'glass':
            continue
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
        c = v > zb[o]
        zb[o[c]], tb[o[c]] = v[c], t[c]                    # trùng chỗ thì giá trị sau (gần hơn) thắng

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


QUANH = ((0, 0), (1, 1), (-1, 1), (1, -1), (-1, -1))


def phap(V, T):
    """Pháp tuyến của từng tam giác."""
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def xet(P, n, m, zs):
    """Hình của máy m (bản đồ 1/z là zs) thấy những điểm nào trong P (pháp tuyến n), và lấy màu ở đâu. Cùng một luật với hàm xet() trong ../xem/index.html.
    So độ sâu với đúng mặt phẳng của P ở điểm giữa và bốn điểm chéo quanh đó, nới 3 mm cộng 0,5 mm mỗi mét. Sát đường bao thì dời chỗ lấy màu vào phía cùng mặt,
    vì màu ngay ở đường bao đã lẫn hai vật: nền nằm cạnh vật gần hơn dời nhiều, mép của chính vật dời ít.
    Trả: chỉ số điểm, x, y, hệ số (1 thấy, 0,05 chỉ thấy chỗ sát bên; nhân thêm phần giảm dần về 0 ở dải 10% sát mép khung hình nguồn)."""
    sx, sy, sz = m.chieu(P)
    k = np.nonzero((sz > .05) & (sx > .5) & (sx < m.w - .5) & (sy > .5) & (sy < m.h - .5))[0]
    x, y, z, n = sx[k], sy[k], sz[k], n[k]
    c = ((P[k] - m.e) * n).sum(1)
    c = np.where(np.abs(c) < 1e-5, 1e-5, c)
    gx, gy, iz = n @ m.r / (m.F * c), -(n @ m.u) / (m.F * c), 1 / z      # 1/z đổi bao nhiêu mỗi điểm ảnh trên mặt phẳng của P
    nho = (.003 + .0005 * z) * iz * iz + .15 * (np.abs(gx) + np.abs(gy))
    i, j = x.astype(int), y.astype(int)
    lx, ly = i + .5 - x, j + .5 - y
    so, dx, dy, giua, che = np.zeros(len(k)), np.zeros(len(k)), np.zeros(len(k)), None, np.zeros(len(k), bool)
    for a, b in QUANH:
        h = zs[np.clip(j + b, 0, m.h - 1), np.clip(i + a, 0, m.w - 1)] - iz - gx * (lx + a) - gy * (ly + b)
        cung = np.abs(h) < nho
        giua = cung if giua is None else giua
        so += cung
        dx += cung * (lx + a)
        dy += cung * (ly + b)
        che |= h >= nho
    q = np.where(so < len(QUANH), np.where(che, 2., 1.2), 0) / np.maximum(so, 1)
    dx, dy = dx * q, dy * q
    q = np.minimum(1, np.where(che, 2.5, 1.2) / np.maximum(np.hypot(dx, dy), 1e-4))
    r = np.clip(np.minimum(np.minimum(x, m.w - x) / m.w, np.minimum(y, m.h - y) / m.h) / .1, 0, 1)
    he = np.where(giua, 1., .05) * np.maximum(r * r * (3 - 2 * r), .001)
    t = so > 0
    return k[t], np.clip(x + dx * q, 0, m.w)[t], np.clip(y + dy * q, 0, m.h)[t], he[t]


def lay_tu_hinh(P, n, eye, D, nguon, so=2):
    """Màu tuyến tính hai lớp của các điểm P (pháp tuyến n): trộn 'so' hình có mắt gần 'eye' nhất; điểm nào chúng đều không thấy thì mới tới hình kế tiếp.
    Trả (n, 6) và cờ có màu."""
    gom, tong = np.zeros((len(P), 6)), np.zeros(len(P))
    xa = lambda v: float(np.linalg.norm(np.array(v['eye']) - eye))
    for i, v in enumerate(sorted(D, key=xa)):
        con = np.arange(len(P)) if i < so else np.nonzero(tong <= 0)[0]
        if not len(con):
            break
        A, m, zs = nguon(v, i < so)
        k, x, y, g = xet(P[con], n[con], m, zs)
        g = g / (xa(v) + .02)
        gom[con[k]] += g[:, None] * lay_mau(A, x, y)
        tong[con[k]] += g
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


def xe_dich(that, chieu, mat, vat, r=4, o=96, tin=-2.):
    """Hình chiếu nằm lệch hình thật bao nhiêu điểm ảnh, đo ở từng ô o x o có nét theo cả hai chiều.
    Dời hình chiếu đi -r..r điểm, lấy chỗ giống nhất theo tương quan chuẩn hoá, chỉ tính những điểm có màu (chỗ khuất không tham gia).
    Ô nào giống nhất vẫn dưới tin thì bỏ. Trả hai mảng: các ô có đồ vật, mọi ô. Mảng rỗng nghĩa là không đo được, không phải là khớp."""
    a, m, q = that.mean(2), mat.astype(float), o // 2
    b = chieu.mean(2) * m
    H, W = a.shape[0] // q * q, a.shape[1] // q * q

    def cong(v):                                            # tổng trong từng ô, các ô chồng nhau một nửa
        c = v[:H, :W].reshape(H // q, q, W // q, q).sum((1, 3))
        return c[:-1, :-1] + c[1:, :-1] + c[:-1, 1:] + c[1:, 1:]

    gy, gx = np.gradient(a)

    def net(c):                                             # sức nét theo chiều yếu hơn (trị riêng nhỏ của ma trận cấu trúc)
        A, B, C = cong(gx * gx * c), cong(gy * gy * c), cong(gx * gy * c)
        return (A + B) / 2 - np.sqrt(((A - B) / 2) ** 2 + C ** 2)

    def doi(v, j, i):
        n = np.zeros_like(v)
        h, w = v.shape
        n[max(j, 0):h + min(j, 0), max(i, 0):w + min(i, 0)] = v[max(-j, 0):h + min(-j, 0), max(-i, 0):w + min(-i, 0)]
        return n

    R = np.empty((2 * r + 1, 2 * r + 1) + net(m).shape)
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            p, c = doi(b, j, i), doi(m, j, i)
            n = np.maximum(cong(c), 1)
            sa, sb = cong(a * c), cong(p)
            R[j + r, i + r] = (cong(a * p) - sa * sb / n) / np.sqrt(np.maximum((cong(a * a * c) - sa * sa / n) * (cong(p * p) - sb * sb / n), 1e-6))
    ra = []
    for chon in (net(m * vat) > 30000, net(m) > 30000):
        d = []
        for y, x in zip(*np.nonzero(chon & (cong(m) > .5 * o * o) & (R.max((0, 1)) > tin))):
            j, i = np.unravel_index(R[:, :, y, x].argmax(), R.shape[:2])
            if j in (0, 2 * r) or i in (0, 2 * r):
                d.append(float(r))
                continue
            dinh = lambda t, g, s: .5 * (t - s) / min(t - 2 * g + s, -1e-9)
            d.append(np.hypot(j - r + dinh(R[j - 1, i, y, x], R[j, i, y, x], R[j + 1, i, y, x]), i - r + dinh(R[j, i - 1, y, x], R[j, i, y, x], R[j, i + 1, y, x])))
        ra.append(np.array(d))
    return ra


def vien(that, V, T, K, N, may2, r=4):
    """Đường bao từng món đồ (từ khối) lệch viền trong hình thật bao nhiêu điểm ảnh: dời đường bao đi -r..r điểm, chỗ nào nằm
    trên nét đổi màu mạnh nhất thì đó là vị trí trong hình. Trả {số nút: (dx, dy)}; vật nhỏ quá hay chạm mép khung thì bỏ."""
    h, w = that.shape[:2]
    _, tri = to_sau(V, T, may2)
    vat = np.where(tri >= 0, K[np.maximum(tri, 0)], -1)
    G = [np.gradient(that[..., c]) for c in range(3)]
    ra = {}
    for k in np.unique(vat[vat >= 0]):
        if N[k]['name'] in NEN:
            continue
        m = (vat == k).astype(float)
        a = (m[::2, ::2] + m[1::2, ::2] + m[::2, 1::2] + m[1::2, 1::2]) / 4
        y, z = np.nonzero(a)
        if a.sum() < 250 or y.min() < r + 2 or z.min() < r + 2 or y.max() > h - r - 3 or z.max() > w - r - 3:
            continue
        ay, ax = np.gradient(a)
        j, i = np.nonzero(np.hypot(ay, ax) > .05)
        ay, ax = ay[j, i], ax[j, i]
        R = np.array([[sum(np.abs(ax * gx[j + v, i + u] + ay * gy[j + v, i + u]).sum() for gy, gx in G) for u in range(-r, r + 1)] for v in range(-r, r + 1)])
        v, u = np.unravel_index(R.argmax(), R.shape)
        dinh = lambda t, g, s: .5 * (t - s) / min(t - 2 * g + s, -1e-9)
        dx = u - r + (dinh(R[v, u - 1], R[v, u], R[v, u + 1]) if 0 < u < 2 * r else 0)
        dy = v - r + (dinh(R[v - 1, u], R[v, u], R[v + 1, u]) if 0 < v < 2 * r else 0)
        ra[N[k]['name']] = (round(float(dx), 2), round(float(dy), 2))
    return ra


def so(v):
    return '--' if v is None or v != v else f'{v:.2f}'


def ghi_so(ten, that, chieu, mat, lech):
    """Ba ảnh cạnh nhau: hình thật, hình chiếu lên khối (hồng: không hình nào thấy), sai khác x4."""
    c = chieu.copy()
    c[~mat] = (255, 0, 255)
    C = np.concatenate([that, c, 255 - np.clip(lech[..., None] * 4, 0, 255).repeat(3, 2)], 1).round().astype(np.uint8)
    d = os.path.join(O, 'check', ten)
    Image.fromarray(C).save(d + '.tam', 'WEBP', quality=82)
    os.replace(d + '.tam', d)


G = {}                                                      # khối, danh sách hình và kho hình đã đọc của từng tiến trình


def nap():
    J = json.load(open(os.path.join(O, 'views.json')))
    G['E'] = J['exposure']
    G['D'] = [v for v in J['views'] if v['set'] == 'd' and v['ready']]
    G['bu'] = [v for v in J['views'] if v['set'] == 'fill' and v['ready']]
    G['khoi'] = doc_khoi()
    G['kho'] = {}


def doc_lop(ds, w=None):
    """Đọc hai lớp, giải mã về tuyến tính và chia mức phơi: ảnh (h, w, 6)."""
    ra = []
    for f, e in zip(ds, G['E']):
        im = Image.open(os.path.join(O, f)).convert('RGB')
        if w and im.width != w:
            im = im.resize((w, round(w * im.height / im.width)), Image.LANCZOS)
        ra.append(giai(np.asarray(im, np.float32) / 255) / e)
    return np.concatenate(ra, 2)


def nguon(v, net=False, w=1120):
    """Hai lớp, máy và bản đồ sâu của một hình; net: nguyên cỡ, không thì thu về bề ngang w cho nhanh (chỉ để lấp chỗ khuất)."""
    kho, k = G['kho'], (v['name'], net)
    if k not in kho:
        while len(kho) > 5:
            del kho[next(iter(kho))]
        A = doc_lop(v['layers'], None if net else w)
        m = May(v['eye'], v['look'], v['fovX'], A.shape[1], A.shape[0])
        kho[k] = (A, m, to_sau(*G['khoi'][:2], m)[0])
    return kho[k]


def hien(L, phim=PHIM):
    """Từ hai lớp tuyến tính ra ba ảnh 0..255: lớp a, lớp b, tổng a + phim * b."""
    a, b = L[..., :3], L[..., 3:]
    return [255 * cong(x) for x in (a, b, a + phim * b)]


def giua(q):
    """Một chỗ nằm giữa hai mốc. Chiếu ở cỡ gấp đôi rồi gộp bốn điểm làm một, như màn hình nét gấp đôi."""
    V, T, K, N = G['khoi']
    L = doc_lop([f'check/{q["name"]}-{c}.webp' for c in 'ab'])
    h, w = L.shape[:2]
    may = lambda t: May(q['eye'], q['look'], q['fovX'], t * w, t * h)
    yy, xx, P, tri2 = diem_nhin(V, T, may(2))
    n, eye = phap(V, T)[tri2[yy, xx]], np.array(q['eye'])
    mau, co = lay_tu_hinh(P, n, eye, G['D'], nguon)
    phu_d = 100 * float(co.sum()) / (4 * h * w)
    if G['bu'] and not co.all():                            # chỗ không mốc d nào thấy thì lấy hình bù, đúng như trang
        t = np.nonzero(~co)[0]
        mau[t], co[t] = lay_tu_hinh(P[t], n[t], eye, G['bu'], lambda v, net: nguon(v, False, 640))
    C, mat = np.zeros((2 * h, 2 * w, 6)), np.zeros((2 * h, 2 * w), bool)
    C[yy[co], xx[co]], mat[yy[co], xx[co]] = mau[co], True
    phu = 100 * float(mat.mean())
    gop = lambda a: (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
    tri, mat = to_sau(V, T, may(1))[1], gop(mat.astype(float)) > .99
    loai = np.array([d['kind'] == 'tv' for d in N])
    man = noi((tri >= 0) & loai[K[np.maximum(tri, 0)]], 2)
    do = mat & ~man
    kq = dict(name=q['name'], giua=q['giua'], phu_d=round(phu_d, 2), phu=round(phu, 2))
    TH, CH = hien(L), [gop(x) for x in hien(C)]
    for ten, t, c in zip(('a', 'b', 'tong'), TH, CH):
        e = np.abs(t - c).mean(2)
        kq[ten] = dict(lech=round(float(e[do].mean()), 2), xau=round(100 * float((e[do] > 24).mean()), 2))
    d = xe_dich(TH[2], CH[2], do, do, tin=.5)[1]
    b = vien(TH[0], V, T, K, N, may(2))      # đo trên lớp a: mép màn hình trắng ở lớp b lấn át khung
    r = [np.hypot(*v) for v in b.values()]
    kq.update(rong=w, so_o=len(d), xe=round(float(np.median(d)), 2) if len(d) else None, xe90=round(float(np.percentile(d, 90)), 2) if len(d) else None,
              vien=round(float(np.median(r)), 2) if r else None, vien_max=round(float(max(r)), 2) if r else None, vat=b)
    if '--hinh' in sys.argv:
        e = np.abs(TH[2] - CH[2]).mean(2)
        ghi_so(f'so-{q["name"][5:]}.webp', TH[2], CH[2], mat, np.where(man, 0, e))
    kq['khop'] = bool(kq['phu'] > 97 and kq['tong']['lech'] < 6 and kq['tong']['xau'] < 5 and len(d) and kq['xe'] < .6 and r and kq['vien'] < .6)
    return kq


def bu(v):
    """Một hình bù: chỗ cả hình bù và hình d cùng thấy thì nét có nằm đúng chỗ không (mặt bóng đổi màu theo góc nên không chấm màu)."""
    V, T = G['khoi'][:2]
    L = doc_lop(v['layers'], 640)
    h, w = L.shape[:2]
    yy, xx, P, tri = diem_nhin(V, T, May(v['eye'], v['look'], v['fovX'], w, h))
    mau, co = lay_tu_hinh(P, phap(V, T)[tri[yy, xx]], np.array(v['eye']), G['D'], lambda v, net: nguon(v), 1)
    C, mat = np.zeros_like(L), np.zeros((h, w), bool)
    C[yy[co], xx[co]], mat[yy[co], xx[co]] = mau[co], True
    t, c = hien(L)[2], hien(C)[2]
    e = np.abs(t - c).mean(2)
    d = xe_dich(t, c, mat, mat, 6, tin=.6)[1]
    if '--hinh' in sys.argv:
        ghi_so(f'so-{v["name"]}.webp', t, c, mat, e)
    return dict(name=v['name'], chung=round(100 * float(mat.mean()), 1), lech=round(float(np.median(e[mat])), 1) if mat.any() else None, so_o=len(d),
                xe=round(float(np.median(d)), 2) if len(d) else None, khop=bool(not len(d) or np.median(d) < 2))


def chay(ham, viec):
    n = max(1, min(os.cpu_count() or 1, 3, len(viec)))
    with mp.Pool(n, nap) as p:
        yield from p.imap(ham, viec, 1)


def main():
    t0 = time.time()
    nap()
    V, T, K, N = G['khoi']
    print(f"khối: {len(V)} đỉnh, {len(T)} tam giác, {len(N)} nút; hình: {len(G['D'])} d, {len(G['bu'])} bù", flush=True)
    if '--bu' in sys.argv:
        ra = []
        for k in chay(bu, G['bu']) if G['bu'] else ():
            ra.append(k)
            print(f"{k['name']}  cùng thấy {k['chung']:5.1f}% khung hình  lệch màu giữa {so(k['lech'])}/255  xê dịch {so(k['xe'])} px ({k['so_o']} ô)  {'KHỚP' if k['khop'] else 'XEM LẠI'}", flush=True)
        n = sum(k['khop'] for k in ra)
        print(f'TỔNG: {n}/{len(ra)} hình bù khớp, {time.time() - t0:.0f}s')
        return int(n < len(ra) or not ra)
    viec = json.load(open(os.path.join(O, 'check', 'that.json')))
    ra = []
    for k in chay(giua, viec):
        ra.append(k)
        print(f"giữa {k['giua']}: phủ {k['phu']:.2f}% khung hình (riêng hình d {k['phu_d']:.2f}%); lệch màu a {k['a']['lech']:.2f}, b {k['b']['lech']:.2f}, tổng {k['tong']['lech']:.2f} trên 255 (điểm lệch hơn 24: {k['tong']['xau']:.2f}%); "
              f"xê dịch {so(k['xe'])} px ({k['so_o']} ô, 90% dưới {so(k['xe90'])}); viền {so(k['vien'])} px (xa nhất {so(k['vien_max'])}, {len(k['vat'])} món)  {'KHỚP' if k['khop'] else 'XEM LẠI'}", flush=True)
    n = sum(k['khop'] for k in ra)
    print(f"TỔNG: {n}/{len(ra)} góc giữa mốc khớp, ảnh thử rộng {ra[0]['rong']} điểm, {time.time() - t0:.0f}s")
    t = os.path.join(O, 'check', 'ket-qua.json')
    json.dump(ra, open(t + '.tam', 'w'), indent=1, ensure_ascii=False)
    os.replace(t + '.tam', t)
    return int(n < len(ra))


if __name__ == '__main__':
    sys.exit(main())
