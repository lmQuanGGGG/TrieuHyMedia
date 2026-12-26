# -*- coding: utf-8 -*-
"""Phép thử khối và hình có khớp nhau không. Chỉ cần numpy và Pillow:

    python check.py                 # cả bộ, gần bốn phút trên máy bốn nhân
    python check.py 0.5 5.5         # vài chỗ
    python check.py --hinh          # ghi thêm ảnh so sánh vào check/so-*.webp
    python check.py --bu            # thử các hình bù fill-xx: so với hình d ở những chỗ cả hai cùng thấy

Đứng ở chỗ nằm giữa hai mốc máy, nơi không có hình d nào dựng sẵn, rồi so với hình Cycles dựng thật ở đúng chỗ ấy
(check/that-<x>.webp). Ba phép đo:
  1. Màu: lấy khối trong mesh.bin làm hình học, mỗi điểm ảnh lấy màu từ các hình d-xx hai bên nhìn thấy điểm đó.
     Bắt được máy quay sai, ảnh lật, hình dựng khác ánh sáng, chỗ không hình nào thấy.
  2. Xê dịch: từng mảng của hình chiếu phải nằm đúng chỗ của nó trong hình thật. Bắt được góc máy, ma trận sai.
  3. Viền: đường bao của từng vật trong khối phải nằm đúng chỗ hình thật đổi màu mạnh nhất.
     Bắt được vật đặt sai chỗ, thứ phép đo màu hầu như không thấy: cố tình dời mọi món đồ thì lệch 3 mm báo 16/20 lần,
     4 tới 5 mm báo 39/40 lần, khối đúng không báo nhầm lần nào."""
import sys, os, json, time
import multiprocessing as mp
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


def to_sau(V, T, may, gan=.02, lech=(0, 0)):
    """Bộ đệm sâu: trả 1/z và số tam giác gần nhất ở từng điểm ảnh. lech: dời cả khối trên ảnh bấy nhiêu điểm."""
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
    X, Y = W / 2 + lech[0] + may.F * P[:, :, 0] * iz, H / 2 + lech[1] - may.F * P[:, :, 1] * iz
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
    for a in range(lw.max(initial=-1) + 1):
        for b in range(lh.max(initial=-1) + 1):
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


def sau_hinh(V, T, K, N, m):
    """Bản đồ 1/độ sâu của một hình. Vật mảnh hơn một điểm ảnh (cuống lá, dây, mép giấy) có thể lọt giữa hai tâm điểm: bản đồ không thấy mà hình vẫn có
    màu, tường phía sau sẽ dính vệt. Nên vẽ thêm các vật trên kệ và ke sắt bốn lần, lệch nửa điểm, lùi ra sau chừng 8 mm (ở cách 2 m) để không đè lên chính mặt nó."""
    zs = to_sau(V, T, m)[0]
    T = T[np.array(['station' in d or d['name'].startswith('ke-sat') for d in N])[K]]
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    n = np.cross(b - a, c - a)
    lui = np.maximum(np.abs(n @ m.r), np.abs(n @ m.u)) / m.F / np.maximum(np.abs((n * (a - m.e)).sum(1)), 1e-15) + .00214     # như polygonOffset(1, 1800)
    for lech in ((-.5, -.5), (.5, -.5), (-.5, .5), (.5, .5)):
        z, t = to_sau(V, T, m, lech=lech)
        zs = np.maximum(zs, np.where(t >= 0, z - lui[np.maximum(t, 0)], 0))
    return zs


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


def phap(V, T, t, P, mat):
    """Pháp tuyến của tam giác t tại các điểm P, quay về phía mắt đang nhìn."""
    a, b, c = V[T[t, 0]], V[T[t, 1]], V[T[t, 2]]
    n = np.cross(b - a, c - a)
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-15)[:, None]
    return n * np.where(((mat - P) * n).sum(1) < 0, -1., 1.)[:, None]


CAP = [(int(round(r * np.cos(a))), int(round(r * np.sin(a)))) for j, r in enumerate((4, 9, 16, 26)) for a in (np.arange(6) + j / 4) * np.pi / 6]


def mat_na(zs):
    """Mặt nạ mép của một hình: 1 là thoáng, 0 là ngay mép vật che. Quanh mỗi điểm lấy 24 cặp đối nhau: trên một mặt phẳng thì trung bình 1/độ sâu
    của hai đầu bằng ở giữa, đầu nào nhô ra trước hơn 2 cm là gần mép vật che."""
    h, w = zs.shape
    Y, X, s = np.arange(h), np.arange(w), np.zeros_like(zs, np.float32)
    doi = lambda a, b: zs[np.clip(Y + b, 0, h - 1)][:, np.clip(X + a, 0, w - 1)]
    for a, b in CAP:
        s += doi(a, b) + doi(-a, -b) - 2 * zs > .02 * zs * zs
    return 1 - s / len(CAP)


def mau_canh(P, n3, L, nguon, bong):
    """Chỗ các hình L không thấy P (chỉ xét điểm có bong > 0): từ chỗ P chiếu tới dò ra tám hướng (tới 50 điểm ảnh), mỗi hướng dừng ở điểm đầu tiên nằm trên cùng mặt phẳng với P.
    Bốn điểm quanh đó cũng phải khớp: để không dính màu mép, và vì mặt phẳng của vật cong kéo dài ra sẽ cắt trúng tường, chỉ khớp theo một đường.
    Trả màu, trọng số theo 1/(r² + 64) và vị trí của tám điểm ấy cho mỗi hình."""
    M, W, C = np.zeros((len(P), 8 * len(L), 3), np.float32), np.zeros((len(P), 8 * len(L))), np.zeros((len(P), 8 * len(L), 3))
    for b, (v, nang) in enumerate(L):
        m = khung(v)
        sx, sy, sz = m.chieu(P)
        h = ((m.e - P) * n3).sum(1)
        k = np.nonzero((sz > .05) & (sx > 0) & (sx < m.w) & (sy > 0) & (sy < m.h) & (h > 0) & (bong > 0))[0]
        if not len(k):
            continue
        _, zs, mo, _ = nguon(v)
        sx, sy, iz = sx[k], sy[k], 1 / sz[k]
        gx, gy = -(n3[k] @ m.r) / m.F / h[k], (n3[k] @ m.u) / m.F / h[k]

        def bang(i, j):
            i, j = np.clip(i, 0, m.w - 1), np.clip(j, 0, m.h - 1)
            t = iz + (i + .5 - sx) * gx + (j + .5 - sy) * gy
            return np.abs(zs[j, i] - t) < .0025 * t * t + .0005 * t

        for a in range(8):
            cx, cy = np.cos(a * np.pi / 4), np.sin(a * np.pi / 4)

            def phang(r):
                i, j = np.floor(sx + r * cx).astype(int), np.floor(sy + r * cy).astype(int)
                return bang(i, j) & bang(i + 3, j) & bang(i - 3, j) & bang(i, j + 3) & bang(i, j - 3)

            r, r0, thay = np.zeros(len(k)), np.zeros(len(k)), np.zeros(len(k), bool)
            q, q0 = 2., 0.
            while q < 50:
                c = ~thay & phang(q)
                r[c], r0[c], thay[c] = q, q0, True
                q, q0 = q * 1.35, q
            for _ in range(4):                              # chia đôi cho sát mép, không thì trọng số nhảy bậc thành lấm tấm
                q = (r0 + r) / 2
                c = phang(q)
                r, r0 = np.where(c, q, r), np.where(c, r0, q)
            c = np.nonzero(thay)[0]
            x, y = sx[c] + r[c] * cx, sy[c] + r[c] * cy
            z = 1 / (iz[c] + r[c] * (cx * gx[c] + cy * gy[c]))
            M[k[c], 8 * b + a], W[k[c], 8 * b + a] = lay_mau(mo, x / 2, y / 2), nang / (r[c] ** 2 + 64)
            C[k[c], 8 * b + a] = m.e + z[:, None] * m.f + ((x - m.w / 2) / m.F * z)[:, None] * m.r - ((y - m.h / 2) / m.F * z)[:, None] * m.u
    return M, W, C


def lay_tu_hinh(P, n3, L, nguon, goc=.15, khop=3, che=5, mat=None, mep=None, can=None):
    """Màu của các điểm P (pháp tuyến n3) lấy từ các hình L = [(hình, trọng số)], đúng như mã tô bóng trong ma/xem/index.html. Trả tổng màu, tổng trọng số
    và tổng trọng số chưa tính phần nhạt mép (chỉ để xét có cần hình bù không).
    Một hình chỉ góp màu khi bề mặt quay về phía nó (cos góc nhìn trên goc) và độ sâu của nó quanh đó trùng với chính bề mặt ấy (từ khop điểm). So ở chín điểm ảnh với mặt phẳng tiếp xúc chứ không
    với một con số: 1/độ sâu của mặt phẳng là hàm bậc nhất trên ảnh, nên nhìn xiên tới đâu cũng so được với dung sai vài li.
    Điểm sát mép vật khác chỉ trùng một phần trong chín điểm: lấy màu lùi về phía trùng, và nhẹ cân đi. Không làm vậy thì viền vật phía trước in thành
    nét mảnh lên tường phía sau. Không xét mặt trước mặt sau thì lòng loa lấy nhầm màu mặt ngoài, vì tôn chỉ dày một li.
    Hơn che trong chín điểm là vật đứng trước trên 2 cm thì điểm này chỉ lộ qua một khe hẹp, màu ở đó đã lẫn màu vật kia, nên cũng không lấy.
    mat là chỗ máy đang đứng, chỉ đưa vào cho hình bù: hình chụp lệch hướng máy đang nhìn thì nhẹ đi, theo cos bình phương của góc lệch.
    mep cũng là chỗ máy đang đứng, chỉ đưa vào cho hình d: điểm nằm gần mép vật che trong hình nào thì hình đó nhạt dần, để chỗ hình này nhường hình kia
    không thành mép cứng; máy đứng ngay mốc của hình đó thì không nhạt.
    can chỉ đưa vào cho hình bù: kết quả của mau_canh, độ bóng và có phải kính không của từng điểm. Phản chiếu trên mặt gỗ và màu nhìn xuyên qua kính đổi theo
    góc nhìn, nên hình bù được cộng độ chênh màu giữa nó và hình d ở chỗ gần nhất cả hai cùng thấy. Trên gỗ thì màu hình bù ở chỗ ấy lấy trung bình năm điểm
    cắt ngang thớ, cách nhau 6 mm, bằng bề sâu mà một điểm của hình d phủ tới: lấy một điểm thì lúc trúng thớ sáng lúc trúng thớ tối, chỉnh ra thành sọc."""
    gom, tong, tho = np.zeros((len(P), 3)), np.zeros(len(P)), np.zeros(len(P))
    for v, nang in L:
        m = khung(v)
        sx, sy, sz = m.chieu(P)
        d = m.e - P
        h = (d * n3).sum(1)
        cos = h / np.linalg.norm(d, axis=1)
        k = np.nonzero((sz > .05) & (sx >= 0) & (sx <= m.w) & (sy >= 0) & (sy <= m.h) & (cos > goc))[0]
        if not len(k):
            continue
        A, zs, mo, na = nguon(v)
        n, sx, sy, iz, cos = n3[k], sx[k], sy[k], 1 / sz[k], cos[k]
        i, j = sx.astype(int), sy.astype(int)
        gx, gy = -(n @ m.r) / m.F / h[k], (n @ m.u) / m.F / h[k]    # 1/độ sâu của mặt phẳng tiếp xúc đổi bao nhiêu khi sang một điểm ảnh
        dem, dx, dy, truoc = np.zeros(len(k)), np.zeros(len(k)), np.zeros(len(k)), np.zeros(len(k))
        for b in (-1, 0, 1):
            for a in (-1, 0, 1):
                I, Y = np.clip(i + a, 0, m.w - 1), np.clip(j + b, 0, m.h - 1)
                t = iz + (I + .5 - sx) * gx + (Y + .5 - sy) * gy
                y = zs[Y, I] - t
                trung = np.abs(y) < .0025 * t * t + .0005 * t
                dem += trung
                truoc += y > .02 * t * t
                dx += a * trung
                dy += b * trung
        c = (dem >= khop) & (truoc <= che)
        k, sx, sy, cos, dem = k[c], sx[c], sy[c], cos[c], dem[c]
        t = np.clip(np.minimum(sx, m.w - sx) / (.2 * m.w), 0, 1)
        g = nang * (t * t * (3 - 2 * t) + .001) * (dem / 9) ** 4 * np.clip(cos * 5, .02, 1)                           # nhạt dần về hai mép hình
        if mat is not None:
            e = mat - P[k]
            g *= np.maximum((d[k] * e).sum(1) / np.linalg.norm(d[k], axis=1) / np.linalg.norm(e, axis=1), .1) ** 2
        tho[k] += g
        if mep is not None:
            g *= np.maximum(np.maximum(lay_mau(na[..., None], sx, sy)[:, 0], .1) ** 2, 1 - abs(m.e[0] - mep[0]) / .3)
        mau = lay_mau(A, sx + 1.25 * dx[c] / dem, sy + 1.25 * dy[c] / dem)
        if can is not None:
            M, W, C, bong, kinh = can
            le, nc = np.zeros((len(k), 3)), np.zeros(len(k))
            for a in range(W.shape[1]):
                q = np.nonzero(W[k, a] > 0)[0]
                tb, sd = np.zeros((len(q), 3)), np.zeros(len(q))
                for b in (-2, -1, 0, 1, 2):
                    x, y, z = m.chieu(C[k[q], a] + (0, b * .006, 0))
                    o = np.nonzero((z > .05) & (x >= 0) & (x < m.w) & (y >= 0) & (y < m.h) & ((b == 0) | ~kinh[k[q]]))[0]
                    x, y, t = x[o], y[o], 1 / z[o]
                    c = np.abs(zs[y.astype(int), x.astype(int)] - t) < .004 * t * t + .001 * t
                    o, x, y = o[c], x[c], y[c]
                    tb[o] += lay_mau(mo, x / 2, y / 2)
                    sd[o] += 1
                c = sd > 0
                q = q[c]
                le[q] += W[k[q], a, None] * (M[k[q], a] - tb[c] / sd[c, None])
                nc[q] += W[k[q], a]
            mau = mau + bong[k, None] * np.clip(le / (nc + 3e-5)[:, None], -89, 89)
        gom[k] += g[:, None] * mau
        tong[k] += g
    return gom, tong, tho


def hai_ben(D, x):
    """Bốn mốc quanh chỗ máy đang đứng: hai bên trái, hai bên phải."""
    k = sum(v['eye'][0] <= x + 1e-6 for v in D) - 2
    k = max(0, min(k, len(D) - 4))
    return D[k:k + 4]


def can_nang(L, x, n):
    """n hình đầu của L kèm trọng số theo khoảng cách từ máy. Trọng số nhạt dần về 0 trước khi hình rời bộ, để khung không nháy khi máy đi qua:
    hình d rời khi máy tới mốc thứ hai kế nó, hình bù rời khi hình xa hơn (L[n]) vào thay."""
    ra = []
    for v in L[:n]:
        d, f = abs(v['look'][0] - x), 1.
        if v['set'] == 'd':
            i = G['D'].index(v) + (2 if v['eye'][0] <= x + 1e-6 else -2)
            if 0 <= i < len(G['D']):
                f = 2 - 2 * d / abs(G['D'][i]['eye'][0] - v['eye'][0])
        elif len(L) > n:
            f = (abs(L[n]['look'][0] - x) - d) / .3
        f = min(max(f, 0), 1)
        ra.append((v, max(f * f * (3 - 2 * f), .001) / (d + .02)))
    return ra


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


def dinh(G, j, i, ay, ax, dj, di, r):
    """Dời các điểm viền (j, i) đi -r..r điểm theo hướng (dj, di): (chỗ khớp nhất, khớp hơn chỗ đang đứng bao nhiêu phần)."""
    if np.hypot(ay, ax).sum() < 25:
        return None, 0.
    R = np.array([sum(np.abs(ax * gx[j + u * dj, i + u * di] + ay * gy[j + u * dj, i + u * di]).sum() for gy, gx in G) for u in range(-r, r + 1)])
    L = [(abs(u - r), u) for u in range(1, 2 * r) if R[u] > .85 * R.max() and R[u] >= max(R[u - 1], R[u + 1])]
    t, g, s = R[min(L)[1] - 1:min(L)[1] + 2] if L else (0, 1, 0)
    return round(float(min(L)[1] - r + .5 * (t - s) / min(t - 2 * g + s, -1e-9) if L else r), 2), round(float(1 - R[r] / R.max()), 2)


def vien(that, V, T, K, N, x, r=5):
    """Đường bao từng đồ vật (từ khối) lệch viền trong hình thật bao nhiêu điểm ảnh.
    Dời đường bao đi -r..r điểm, cộng độ đổi màu của hình thật dọc theo nó; chỗ mạnh nhất là chỗ viền nằm trong hình. Viền đứng cho biết lệch ngang,
    viền ngang cho biết lệch dọc: đo riêng từng loại, trộn chung thì những cạnh ngang dài che mất chỗ lệch ngang. Có vật nhiều cạnh song song nên lấy
    đỉnh gần giữa nhất trong các đỉnh cao xấp xỉ nhau. Trả {số vật: ((lệch ngang, chắc), (lệch dọc, chắc))}; chắc là chỗ đó khớp hơn chỗ khối đang
    đứng bao nhiêu phần, None là không đủ viền để đo. Thẻ giấy mép trắng trên tường trắng cho đỉnh rất tù: lệch nhiều mà chắc ít thì coi như không đo được.
    Vật dời thật thì hai bên mép cùng dời một phía. Chỉ một bên lệch, bên kia đứng yên hay lệch ngược, mà lại không chắc lắm, là bắt nhầm mép phần in màu
    nằm lùi vào trong viền trắng của thẻ: chắc về 0.
    Bỏ vật nhỏ quá hay chạm mép khung, và mặt hình của hai thiết bị: nó nằm lọt trong khung đen, viền đổi theo ảnh đang chiếu; thân máy đã đo rồi."""
    h, w = that.shape[:2]
    _, tri = to_sau(V, T, May((x, -2.3, 1.45), (x, 0, 1.45), 46, 2 * w, 2 * h))
    vat = np.where(tri >= 0, K[np.maximum(tri, 0)], -1)
    G = [np.gradient(that[..., c]) for c in range(3)]
    ra = {}
    for k in np.unique(vat[vat >= 0]):
        if 'station' not in N[k] or N[k]['kind'] == 'tv':
            continue
        m = (vat == k).astype(float)
        a = (m[::2, ::2] + m[1::2, ::2] + m[::2, 1::2] + m[1::2, 1::2]) / 4
        y, z = np.nonzero(a)
        if a.sum() < 250 or y.min() < r + 2 or z.min() < r + 2 or y.max() > h - r - 3 or z.max() > w - r - 3:
            continue
        ay, ax = np.gradient(a)
        j, i = np.nonzero(np.hypot(ay, ax) > .05)
        ay, ax = ay[j, i], ax[j, i]
        dung, d = np.abs(ax) > np.abs(ay), []
        for q, dj, di, huong in ((dung, 0, 1, ax), (~dung, 1, 0, ay)):
            v, c = dinh(G, j[q], i[q], ay[q], ax[q], dj, di, r)
            if v is not None and abs(v) > .75 and c < .3:
                ben = [dinh(G, j[p], i[p], ay[p], ax[p], dj, di, r)[0] for p in (q & (huong > 0), q & (huong < 0))]
                if None not in ben and min(np.sign(v) * np.array(ben)) < .3 and abs(ben[0] - ben[1]) > 1:
                    c = 0.
            d.append((v, c))
        ra[int(k)] = tuple(d)
    return ra


def so(v):
    return '--' if v is None or v != v else f'{v:.2f}'


def ghi_so(ten, that, chieu, mat, lech):
    """Ba ảnh cạnh nhau: hình thật, hình chiếu lên khối (hồng: không hình nào thấy), sai khác x4."""
    c = chieu.copy()
    c[~mat] = (255, 0, 255)
    C = np.concatenate([that, c, 255 - np.clip(lech[..., None] * 4, 0, 255).repeat(3, 2)], 1).round().astype(np.uint8)
    d = os.path.join(O, 'check', ten)
    Image.fromarray(C).save(d + '.tam', 'WEBP', quality=80)
    os.replace(d + '.tam', d)


G = {}                                                      # khối, danh sách hình và kho hình đã đọc của từng tiến trình


def nap():
    J = json.load(open(os.path.join(O, 'views.json')))
    G['D'] = [v for v in J['views'] if v['set'] == 'd' and v['ready']]
    G['bu'] = [v for v in J['views'] if v['set'] == 'fill' and v['ready']]
    G['khoi'] = doc_khoi()
    G['kho'] = {}


def khung(v, w=1024):
    """Máy quay của một hình, tính trên bản rộng 1024."""
    return May(v['eye'], v['look'], v['fovX'], w, round(w * v['size'][1] / v['size'][0]))


def nguon(v):
    """Hình thu về rộng 1024, bản đồ 1/độ sâu của khối nhìn từ máy đó, hình ấy thu nữa còn nửa, và mặt nạ mép (chỉ hình d cần)."""
    kho = G['kho']
    if v['file'] not in kho:
        while len(kho) > 11:
            del kho[next(iter(kho))]
        m = khung(v)
        im = Image.open(os.path.join(O, v['file'])).convert('RGB')
        im = im.resize((m.w, m.h), Image.LANCZOS) if im.width != m.w else im
        zs = sau_hinh(*G['khoi'], m)
        kho[v['file']] = np.asarray(im, np.float32), zs, np.asarray(im.resize((m.w // 2, m.h // 2), Image.BOX), np.float32), mat_na(zs) if v['set'] == 'd' else None
    return kho[v['file']]


def giua(x):
    """Một chỗ nằm giữa hai mốc."""
    V, T, K, N = G['khoi']
    that = np.asarray(Image.open(os.path.join(O, 'check', f'that-{x:g}.webp')).convert('RGB'), np.float32)
    h, w = that.shape[:2]
    m = May((x, -2.3, 1.45), (x, 0, 1.45), 46, w, h)
    yy, xx, P, tri = diem_nhin(V, T, m)
    n3 = phap(V, T, tri[yy, xx], P, m.e)
    # Lượt đầu chỉ nhận góc nhìn không quá xiên và khớp từ 3 điểm. Chỗ hình d chỉ còn thấy lờ mờ thì hình bù pha dần vào; chỗ vẫn trống mới nhận góc rất xiên, khớp lác đác.
    # Hình bù: dưới mặt kệ lấy hai hình chụp từ dưới lên, trên mặt kệ lấy năm hình nhìn đồ vật.
    B = sorted(G['bu'], key=lambda v: abs(v['look'][0] - x))
    D4, thap = can_nang(hai_ben(G['D'], x), x, 4), P[:, 2] < .92
    nhom = (thap, can_nang([v for v in B if v['eye'][2] < .9], x, 2)), (~thap, can_nang([v for v in B if v['eye'][2] > .9], x, 5))
    t, n, tho = lay_tu_hinh(P, n3, D4, nguon, mep=m.e)
    thay = n > 0

    def bu_vao(he, k, can, **k2):
        for q, L in nhom:
            i = q[k]
            if L and i.any():
                a, b, _ = lay_tu_hinh(P[k[i]], n3[k[i]], L, nguon, mat=m.e, can=[c[i] for c in can], **k2)
                t[k[i]] += he[i, None] * a
                n[k[i]] += he[i] * b

    k = np.nonzero(tho < .1)[0]
    kinh, s = np.array([d['kind'] == 'glass' for d in N])[K[tri[yy[k], xx[k]]]], np.clip((n3[k, 2] - .5) / .3, 0, 1)
    bong = np.maximum(kinh, s * s * (3 - 2 * s))            # chỉ mặt nằm ngửa (gỗ bóng) và vật kính cần chỉnh màu hình bù
    can = [*mau_canh(P[k], n3[k], D4, nguon, bong), bong, kinh]
    bu_vao(.02 * (1 - 10 * tho[k]), k, can)
    c = (n[k] < .001) & (tho[k] < .001)
    k, can = k[c], [q[c] for q in can]
    he = 1e-4 * (1 - 1000 * n[k])
    a, b, _ = lay_tu_hinh(P[k], n3[k], D4, nguon, .01, 1, 9, mep=m.e)
    t[k] += he[:, None] * a
    n[k] += he * b
    thay[k] |= b > 0
    bu_vao(.02 * he, k, can, goc=.01, khop=1, che=9)
    co = n > 0
    mau = t / np.maximum(n, 1e-30)[:, None]
    phu, phu_bu = round(100 * float(thay.sum()) / (w * h), 2), round(100 * float(co.sum()) / (w * h), 2) if G['bu'] else None
    chieu, mat = np.zeros_like(that), np.zeros((h, w), bool)
    chieu[yy[co], xx[co]], mat[yy[co], xx[co]] = mau[co], True
    lech = np.abs(chieu - that).mean(2)
    vat = noi((tri >= 0) & np.array(['station' in d for d in N])[K[np.maximum(tri, 0)]], 6)
    d = xe_dich(that, chieu, mat, vat)[1]
    b = vien(that, V, T, K, N, x)
    do = [(abs(v), c) for o in b.values() for v, c in o if v is not None]
    q = [v for v, c in do if v <= .75 or c > .12]           # lệch nhiều mà không chắc thì coi như không đo được
    if '--hinh' in sys.argv:
        ghi_so(f'so-{x:g}.webp', that, chieu, mat, lech)
    kq = dict(x=x, rong=w, phu=phu, phu_bu=phu_bu, lech=round(float(lech[mat].mean()), 2), lech_vat=round(float(lech[mat & vat].mean()), 2) if (mat & vat).any() else None,
              xau=round(100 * float((lech[mat] > 24).mean()), 2), so_o=len(d), xe=round(float(np.median(d)), 2) if len(d) else None, xe90=round(float(np.percentile(d, 90)), 2) if len(d) else None,
              vien=round(float(np.median(q)), 2) if q else None, vien_max=round(float(max(q)), 2) if q else None, mo=len(do) - len(q), vat={f"{N[k]['name']} (trạm {N[k]['station']})": v for k, v in b.items()})
    kq['khop'] = bool(phu > 98.5 and (phu_bu is None or phu_bu > 99.9) and kq['lech'] < 4 and kq['xau'] < 3 and len(d) and kq['xe'] < .6 and kq['xe90'] < 1.2 and (not q or (kq['vien'] < .5 and kq['vien_max'] < .75)))
    return kq


def bu(v):
    """Một hình bù. Nhìn từ góc khác hẳn nên mặt gỗ, men bóng đổi màu theo góc: chỉ xét nét có nằm đúng chỗ không, ở những ô còn nhận ra nhau
    (tương quan trên 0,6). Máy bù đứng sát đồ vật nên một điểm ảnh của hình d phủ hơn một điểm ở đây: lệch dưới 2 điểm trên ảnh rộng 512 là khớp."""
    V, T = G['khoi'][:2]
    w = h = 512
    that = np.asarray(Image.open(os.path.join(O, v['file'])).convert('RGB').resize((w, h), Image.LANCZOS), np.float32)
    m = May(v['eye'], v['look'], v['fovX'], w, h)
    yy, xx, P, tri = diem_nhin(V, T, m)
    n3 = phap(V, T, tri[yy, xx], P, m.e)
    chieu, mat = np.zeros_like(that), np.zeros((h, w), bool)
    gan = np.abs(P[:, 0] - v['look'][0]) < 2.2
    for x in np.unique(np.round(P[gan, 0])):
        q = np.nonzero(gan & (np.round(P[:, 0]) == x))[0]
        t, n, _ = lay_tu_hinh(P[q], n3[q], [(d, 1 / (abs(d['eye'][0] - x) + .02)) for d in G['D'] if abs(d['eye'][0] - x) < 1.8], nguon, .01, 1, 9)
        c = n > 0
        chieu[yy[q[c]], xx[q[c]]], mat[yy[q[c]], xx[q[c]]] = t[c] / n[c, None], True
    lech = np.abs(chieu - that).mean(2)
    d = xe_dich(that, chieu, mat, mat, 6, tin=.6)[1]
    ten = v['file'].split('/')[-1][:-5]
    if '--hinh' in sys.argv:
        ghi_so(f'so-{ten}.webp', that, chieu, mat, lech)
    return dict(ten=ten, chung=round(100 * float(mat.mean()), 1), lech=round(float(np.median(lech[mat])), 1) if mat.any() else None, so_o=len(d), xe=round(float(np.median(d)), 2) if len(d) else None,
                khop=bool(len(d) and np.median(d) < 2))


def chay(ham, viec):
    """Chia đều cho các nhân; chỗ gần nhau vào cùng một tiến trình để dùng chung hình đã đọc."""
    n = max(1, min(os.cpu_count() or 1, 4, len(viec)))
    with mp.Pool(n, nap) as p:
        yield from p.imap(ham, viec, -(-len(viec) // n))


def main():
    t0 = time.time()
    nap()
    V, T, K, N = G['khoi']
    print(f"khối: {len(V)} đỉnh, {len(T)} tam giác, {len(N)} vật; hình: {len(G['D'])} d, {len(G['bu'])} bù", flush=True)
    if '--bu' in sys.argv:
        ra = []
        for k in chay(bu, G['bu']) if G['bu'] else ():
            ra.append(k)
            print(f"{k['ten']}  cùng thấy {k['chung']:5.1f}% khung hình  lệch màu giữa {so(k['lech'])}/255  xê dịch {so(k['xe'])} px ({k['so_o']} ô)  {'KHỚP' if k['khop'] else 'XEM LẠI'}  {time.time() - t0:.0f}s", flush=True)
        n = sum(k['khop'] for k in ra)
        print(f'TỔNG: {n}/{len(ra)} hình bù khớp, {time.time() - t0:.0f}s')
        return int(n < len(ra) or not ra)
    xs = [float(a) for a in sys.argv[1:] if not a.startswith('--')]
    du = not xs
    if du:
        xs = sorted(float(f[5:-5]) for f in os.listdir(os.path.join(O, 'check')) if f.startswith('that-') and f.endswith('.webp'))
    if not xs:
        print('chưa có hình check/that-*.webp')
        return 1
    ra = []
    for k in chay(giua, xs):
        ra.append(k)
        print(f"x={k['x']:5.2f}  phủ {k['phu']:6.2f}%" + (f" (thêm hình bù {k['phu_bu']:.2f}%)" if k['phu_bu'] is not None else '') + f"  lệch màu {k['lech']:4.2f}/255 (đồ vật {so(k['lech_vat'])})  điểm lệch hơn 24: {k['xau']:4.2f}%  xê dịch {so(k['xe'])} px ({k['so_o']} ô, 90% dưới {so(k['xe90'])})  "
              f"viền {so(k['vien'])} px (xa nhất {so(k['vien_max'])}, {len(k['vat'])} vật{', ' + str(k['mo']) + ' không đo chắc' if k['mo'] else ''})  {'KHỚP' if k['khop'] else 'XEM LẠI'}  {time.time() - t0:.0f}s", flush=True)
    n = sum(k['khop'] for k in ra)
    tram = {int(t.split('trạm ')[1][:-1]) for k in ra for t in k['vat']}
    thieu = sorted({d['station'] for d in N if 'station' in d} - tram) if du else []
    tv = lambda q: so(float(np.median(q)) if q else None)
    print(f"TỔNG: {n}/{len(ra)} chỗ khớp; lệch màu tb {np.mean([k['lech'] for k in ra]):.2f}/255; xê dịch giữa {tv([k['xe'] for k in ra if k['xe'] is not None])} px, "
          f"viền đồ vật giữa {tv([k['vien'] for k in ra if k['vien'] is not None])} px trên ảnh rộng {ra[0]['rong']}" + (f'; CHƯA ĐO VIỀN trạm {thieu}' if thieu else '') + f"; {time.time() - t0:.0f}s")
    if du:
        t = os.path.join(O, 'check', 'ket-qua.json')
        json.dump(ra, open(t + '.tam', 'w'), indent=0, ensure_ascii=False)
        os.replace(t + '.tam', t)
    return int(n < len(ra) or bool(thieu))


if __name__ == '__main__':
    sys.exit(main())
