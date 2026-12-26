# -*- coding: utf-8 -*-
"""Phép thử khối và hình có khớp nhau không. Chỉ cần numpy và Pillow:

    python check.py                 # mọi góc giữa mốc trong check/goc.json, vài phút
    python check.py --hinh          # ghi thêm ảnh so sánh check/so-*.webp (thật | chiếu lên khối | sai khác x4)
    python check.py --goc           # thử thêm: đứng đúng mốc, chiếu hình của hai mốc bên cạnh

Cách thử: đứng ở góc nằm GIỮA hai mốc máy, nơi không có hình nào dựng sẵn. Lấy khối trong mesh.bin làm hình học (bỏ kính),
mỗi điểm ảnh lấy màu từ bốn hình cùng bộ gần nhất (theo tiến độ p) nhìn thấy điểm đó, chỗ không hình nào thấy thì lấy từ hình bù,
hình bù cũng không thấy thì lấy màu dự phòng của đỉnh (thứ tự đầy đủ ở hàm lay_tu_hinh, chép nguyên sang mã tô bóng của trang được),
rồi so với hình Cycles dựng thật ở đúng góc ấy (check/that-xx.webp). Khối lệch, ma trận sai, ảnh lật hay máy quay sai đều hiện ra ở đây dưới dạng xê dịch; khác biệt còn lại là ánh phản chiếu trên sàn bóng, kính và mặt sơn, vốn đổi theo góc nhìn."""
import sys, os, json, time
import numpy as np
from PIL import Image
from multiprocessing import Pool

O = os.path.dirname(os.path.abspath(__file__))
NEN = 1e-4              # trọng số nền của màu dự phòng; nút nào có trường `nen` trong scene.json thì theo số đó
MEP = 1e-5              # trọng số của điểm thấy được nhưng sát mép vật đứng trước
QUANG = .3              # mắt người xem cách mắt của hình từ chừng này mét trở đi thì mép khung và mép khuất mềm đủ mức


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


def doc_mau():
    """Màu dự phòng của từng đỉnh (cùng thứ tự đỉnh với doc_khoi) và trọng số nền của từng nút; khối chưa có trường `color` thì trả None."""
    S = json.load(open(os.path.join(O, 'scene.json')))
    M = S['meshes']
    if any('color' not in m for m in M):
        return None
    B = np.fromfile(os.path.join(O, 'mesh.bin'), np.uint8)
    C = np.concatenate([B[M[d['mesh']]['color']:][:M[d['mesh']]['vertices'] * 3].reshape(-1, 3) for d in S['nodes']]).astype(np.float32)
    return C, np.array([d.get('nen', NEN) for d in S['nodes']])


def mau_dinh(V, T, C, P, t):
    """Màu đỉnh nội suy tới điểm P nằm trên tam giác t."""
    a, b, c = (V[T[t, k]] for k in range(3))
    n = np.cross(b - a, c - a)
    d = (n * n).sum(1) + 1e-30
    u, v = (np.cross(c - b, P - b) * n).sum(1) / d, (np.cross(a - c, P - c) * n).sum(1) / d
    q = np.clip(np.stack([u, v, 1 - u - v], 1), 0, 1)
    q /= q.sum(1, keepdims=True)
    return sum(q[:, k:k + 1] * C[T[t, k]] for k in range(3))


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


def muot(t):
    return t * t * (3 - 2 * t)


def mep_khuat(P, N, m, zs, x, y, z):
    """Điểm P (pháp tuyến N, rơi vào điểm ảnh x y, độ sâu z) hiện ra trong hình tới đâu: 0 là bị che; MEP là thấy nhưng màu lẫn mép vật đứng trước;
    còn lại mềm dần từ mép vật ra xa tới 1. zs là bản đồ 1/độ sâu của máy m.

    Chỉ tuỳ hình và mặt hiện ra ở điểm ảnh đó, không tuỳ người xem. Trang nên tính sẵn một lần cho mỗi hình lúc nạp thành ảnh một kênh, lúc vẽ
    chỉ đọc một điểm (GHI-CHU.md, mục Tính sẵn mép khuất)."""
    i, j = x.astype(int), y.astype(int)
    d = ((P - m.e) * N).sum(1)
    d = np.where(np.abs(d) < 1e-4, 1e-4, d)
    gx, gy = (N @ m.r) / (m.F * d), -(N @ m.u) / (m.F * d)     # trên mặt phẳng, 1/độ sâu đổi đều theo điểm ảnh
    gan, sau = np.full(len(P), 1e9), np.zeros(len(P))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            q = 1 / np.maximum(zs[np.clip(j + a, 0, m.h - 1), np.clip(i + b, 0, m.w - 1)], 1e-6)
            gan, sau = np.minimum(gan, q), np.maximum(sau, q)
    thay = z < sau + .006 + .002 * z                        # so với chỗ xa nhất trong ô 3x3 để mép không bị coi là khuất
    nghieng = z ** 2 * (np.abs(gx) + np.abs(gy))            # mặt càng xiên thì độ sâu hai điểm ảnh cạnh nhau càng khác
    sach = z < gan + .012 + .002 * z + 1.5 * nghieng        # quanh điểm ảnh không có vật nào gần hơn: màu không lẫn mép vật
    ho = np.zeros(len(P))
    for r in (.007 * m.w, .015 * m.w):                      # 16 điểm quanh đó: bao nhiêu điểm không bị vật đứng trước chắn
        for t in range(8):
            dx, dy = r * np.cos((t + r % 1) * np.pi / 4), r * np.sin((t + r % 1) * np.pi / 4)
            u, v = np.clip((x + dx).astype(int), 0, m.w - 1), np.clip((y + dy).astype(int), 0, m.h - 1)
            ho += zs[v, u] < (1 / z + gx * (u + .5 - x) + gy * (v + .5 - y)) * 1.012 + .004 / z ** 2
    return thay * np.where(sach, np.maximum(muot(np.clip(ho / 16 * 2 - 1, 0, 1)), .02), MEP)


def mep_khung(x, y, m, r):
    """Mềm dần từ mép khung vào trong tới 1. r = 0: 3% bề ngang, không xuống dưới 0,02. r = 1: 15% bề ngang, xuống gần 0."""
    k = muot(np.clip(np.minimum(np.minimum(x, m.w - x), np.minimum(y, m.h - y)) / ((.03 + .12 * r) * m.w), 0, 1))
    return np.maximum(k ** (1 + r), .02 * .001 ** r)


def nhin_thay(P, N, m, zs, cach=1e9, r_khung=None):
    """Trọng số của hình (máy m) ở từng điểm P, chưa kể tiến độ: mep_khung x mep_khuat ^ r. Trả thêm toạ độ điểm ảnh.

    cach = quãng cách, mét, từ mắt của hình tới mắt người xem; r đi từ 0 (đứng đúng chỗ) tới 1 (cách QUANG trở lên).
    Đứng đúng chỗ đặt máy thì điểm nào hình thấy cũng đúng, kể cả sát mép vật, nên không bớt gì và hình của mốc phủ trọn khung.
    Rời ra thì chỗ hết khung hay chỗ khuất chuyển êm sang hình khác, không lộ đường ranh. r_khung: đặt r riêng cho mép khung."""
    sx, sy, sz = m.chieu(P)
    w = np.zeros(len(P))
    k = np.nonzero((sz > .05) & (sx > .5) & (sx < m.w - .5) & (sy > .5) & (sy < m.h - .5))[0]
    r = min(cach / QUANG, 1.)
    khuat = mep_khuat(P[k], N[k], m, zs, sx[k], sy[k], sz[k])
    w[k] = (khuat > 0) * khuat ** r * mep_khung(sx[k], sy[k], m, r if r_khung is None else r_khung)
    return w, sx, sy


def do_ro(q, n):
    """Một mẩu mặt quanh điểm chiếm bao nhiêu điểm ảnh (cùng tiêu cự): q là véc tơ từ điểm tới mắt, n là pháp tuyến."""
    return np.abs((q * n).sum(1)) / np.maximum((q * q).sum(1), 1e-9) ** 1.5 + 1e-12


def bang_ro(q, n, ro_mat, bu):
    """Hệ số độ rõ: 1 khi hình thấy mẩu mặt đó rõ cỡ người xem trở lên, kém thì giảm theo bình phương.

    Hình bù nhìn thẳng vào mặt (góc với pháp tuyến dưới 37 độ) giữ ít nhất 0,1: máy vừa lên khỏi sàn tầng trên thì mắt cách sàn vài cm, không hình nào
    rõ bằng, để vân gỗ mờ đi còn hơn để màu dự phòng thành mảng trơn. Hình nhìn xiên thì không được nới, vì nó ra vệt nhoè kéo dài."""
    h = np.minimum(do_ro(q, n) / (.7 * ro_mat), 1) ** 2
    if not bu:
        return h
    cos = np.abs((q * n).sum(1)) / np.maximum(np.linalg.norm(q, axis=1), 1e-9)
    return np.maximum(h, .1 * muot(np.clip((cos - .5) / .3, 0, 1)))


def lay_tu_hinh(P, p, D, F, nguon, xa=.30, e=None, N=None, so=4, nen=None):
    """Màu của các điểm P (pháp tuyến N) khi mắt ở e, tiến độ p. Trả màu, cờ có màu, cờ lấy chủ yếu từ hình bù.

    Trọng số của một hình = nhin_thay x ((gần nhất + 0,004) / (|p hình - p| + 0,004)) ^ 3, lấy `so` hình cùng bộ gần nhất theo p,
    từ hình thứ ba trở đi nhân thêm 0,3; rồi nhân min(độ rõ của hình / (0,7 x độ rõ của mắt), 1) ^ 2 (`bang_ro`): hình nào nhìn mặt đó xiên hơn
    hay xa hơn người xem quá nhiều thì nhường, không thì khung cửa, cánh cửa sát máy ra mảng nhoè kéo dài.
    Hình bù góp với hệ số 0,4 chia bình phương thứ tự gần, chỉ ở chỗ hình chính không thấy hoặc thấy yếu; lấy 8 hình bù gần nhất theo p (gần nhất
    theo đường chim bay thì đứng ở văn phòng lại vớ phải hình bù của tầng trên), chỗ nào vẫn trống mới hỏi tới các hình bù còn lại.
    Cùng mặt: mắt của hình phải ở cùng phía mặt phẳng với mắt người xem (nắp máy tính, chụp đèn, mặt bàn mỏng vài mm);
    chỗ nào vẫn chưa có màu thì mới dùng các hình xa hơn, rồi chịu lấy màu của mặt bên kia (lá cây).

    nen = (màu, trọng số): màu dự phòng của từng điểm luôn góp với một trọng số rất nhỏ. Điểm thấy rõ thì không đổi; điểm chỉ thấy sát mép
    vật khác thì hết vệt viền; điểm không hình nào thấy thì lấy trọn màu này."""
    gom, tong, phu = np.zeros((len(P), 3)), np.zeros(len(P)), np.zeros(len(P))
    phia = np.sign(((e - P) * N).sum(1))
    ro_mat = do_ro(e - P, N)

    def them(v, g, cung, chi=None, bu=False):
        A, m, zs = nguon(v)
        c = np.arange(len(P)) if chi is None else np.nonzero(chi)[0]
        if cung:
            c = c[((m.e - P[c]) * N[c]).sum(1) * phia[c] > 0]
        if not len(c):
            return
        w, sx, sy = nhin_thay(P[c], N[c], m, zs, np.linalg.norm(m.e - e))
        w = w * bang_ro(m.e - P[c], N[c], ro_mat[c], bu)
        k = np.nonzero(w)[0]
        c, w = c[k], w[k] * g
        gom[c] += w[:, None] * lay_mau(A, sx[k], sy[k])
        tong[c] += w
        if bu:
            phu[c] += w

    gan_p = [v for v in sorted(D, key=lambda v: abs(v['p'] - p)) if abs(v['p'] - p) <= xa]
    theo_p = sorted(F, key=lambda v: abs(v['p'] - p))
    bu_gan, bu_xa = theo_p[:8], theo_p[8:]
    g0 = abs(gan_p[0]['p'] - p) + .004 if gan_p else 1.
    for k, v in enumerate(gan_p[:so]):                       # hai hình hai bên là chính, hình thứ ba và tư chỉ đỡ phía sau
        them(v, (g0 / (abs(v['p'] - p) + .004)) ** 3 * (1 if k < 2 else .3), True)
    for k, v in enumerate(bu_gan):                           # chỉ những điểm hình chính còn yếu
        them(v, .4 / (1 + k) ** 2, True, tong < .5, True)
    for v in gan_p[so:]:
        them(v, 1e-3, True, tong == 0)
    for v in bu_xa:
        them(v, 1e-4, True, tong == 0, True)
    for v in gan_p + bu_gan:
        them(v, 1e-5, False, tong == 0)
    co, bu = tong > 0, phu > .5 * np.maximum(tong, 1e-12)
    if nen is not None:
        gom, tong = gom + nen[1][:, None] * nen[0], tong + nen[1]
    return gom / np.maximum(tong, 1e-12)[:, None], co, bu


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
        _G.update(J=J, V=V, T=T, K=K, N=N, M=doc_mau())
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
    t = tri[yy, xx]
    nen = None if G['M'] is None else (mau_dinh(V, T, G['M'][0], P, t), G['M'][1][G['K'][t]])
    mau, co, bu = lay_tu_hinh(P, g['p'], D, F, nguon, e=e, N=phap_tuyen(V, T, t), nen=nen)
    phu = 100 * float(co.sum()) / (w * h)                   # phần khung có hình thấy; các số lệch dưới đây tính cả chỗ dùng màu dự phòng
    ve = co if nen is None else np.ones(len(P), bool)
    chieu, mat, cb = np.zeros_like(that), np.zeros((h, w), bool), np.zeros((h, w), bool)
    chieu[yy[ve], xx[ve]], mat[yy[ve], xx[ve]], cb[yy[bu], xx[bu]] = mau[ve], True, True
    lech = np.abs(chieu - that).mean(2)
    d = xe_dich(that, chieu, mat, np.ones((h, w)), .90, 80)
    kq = dict(ten=g['ten'], set=bo, p=g['p'], phu=round(phu, 2), tu_hinh_bu=round(100 * float(cb.mean()), 2), lech_giua=round(float(np.median(lech[mat])), 2), lech=round(float(lech[mat].mean()), 2),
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
