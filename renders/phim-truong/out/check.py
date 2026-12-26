# -*- coding: utf-8 -*-
"""Phép thử khối và hình có khớp nhau không. Chỉ cần numpy và Pillow:

    python check.py                 # mọi hình thật trong check/that.json
    python check.py --hinh          # ghi thêm ảnh so sánh vào check/so-*.webp (hình thật | hình chiếu lên khối | sai khác x4)
    python check.py --goc           # đứng đúng từng mốc: khối trong mesh.bin có nằm đúng chỗ trong hình của mốc đó không

Máy đứng ở chỗ nằm GIỮA hai mốc, nơi không có hình nào dựng sẵn, rồi so với hình Cycles dựng thật ở đúng chỗ ấy (check/that-xx.webp).
  1. Màu: lấy khối trong mesh.bin làm hình học, mỗi điểm ảnh lấy màu từ hai mốc gần nhất nhìn thấy điểm đó (cộng a + b trong không gian
     tuyến tính theo đúng trạng thái đèn). Bắt được máy quay sai, ảnh lật, lớp đèn sai, chỗ không hình nào thấy.
  2. Xê dịch: từng ô ảnh của hình chiếu nằm lệch hình thật bao nhiêu điểm ảnh.
  3. Viền: đường bao từng vật trong khối phải nằm đúng chỗ hình thật đổi màu mạnh nhất.
Mặt bóng (sàn mài, kim loại) đổi vệt sáng theo góc nhìn nên màu không bao giờ trùng tuyệt đối; hai phép đo hình học mới là chỗ phải khớp."""
import sys, os, json, time
import multiprocessing as mp
import numpy as np
from PIL import Image

O = os.path.dirname(os.path.abspath(__file__))
RONG = 960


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
    """Những lớp của mốc v cộng lại đúng bằng trạng thái đèn cần có; không có thì None."""
    a, b = set(v['lamps']['a']), set(v['lamps'].get('b', []))
    d = set(den)
    return ['a'] if d == a else ['a', 'b'] if b and d == a | b else None


def lay_tu_hinh(P, p, den, D, nguon):
    """Màu tuyến tính của các điểm P: mỗi điểm lấy từ hai mốc gần tiến độ p nhất nhìn thấy nó và có đúng trạng thái đèn.
    Lượt đầu bỏ những chỗ sát mép vật khác nằm gần máy hơn (màu của vật đó lem sang), lượt sau mới nhận cho điểm còn trống."""
    gom, tong, dem = np.zeros((len(P), 3)), np.zeros(len(P)), np.zeros(len(P), int)
    ds = [(v, lop) for v in sorted(D, key=lambda v: abs(v['p'] - p) if v['p'] is not None else 9) for lop in [dung_den(v, den)] if lop]
    for luot in (0, 1):
        for v, lop in ds:
            con = dem < 2 if luot == 0 and v['p'] is not None else dem == 0      # hình bù chỉ dùng cho chỗ chưa mốc nào thấy
            if not con.any():
                break
            A, m, xa, gan = nguon(v, tuple(lop))
            sx, sy, sz = m.chieu(P)
            c = (sz > .05) & (sx > .5) & (sx < m.w - .5) & (sy > .5) & (sy < m.h - .5) & con
            i, j = np.clip(sx.astype(int), 0, m.w - 1), np.clip(sy.astype(int), 0, m.h - 1)
            c &= sz < xa[j, i] + .004 + .0015 * sz                  # chỗ xa nhất trong ô 3x3: mép vật không bị coi là khuất
            if luot == 0:
                c &= sz < gan[j, i] + .02 + .012 * sz               # chỗ gần nhất trong ô 5x5: không đứng sát mép vật che phía trước
            g = 1 / (abs((v['p'] if v['p'] is not None else p) - p) + .01)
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
    G['V'] = [v for v in J['views'] if v['ready']]
    G['khoi'] = doc_khoi()
    G['kho'], G['zs'] = {}, {}


def mo(v, k, w, h):
    im = Image.open(os.path.join(O, v['files'][k])).convert('RGB')
    return np.asarray(im.resize((w, h), Image.LANCZOS) if im.width != w else im, np.float32)


def nguon(v, lop):
    n = v['name']
    w = 1200
    h = round(w * v['size'][1] / v['size'][0])
    if n not in G['zs']:
        m = May(v['eye'], v['look'], v['fovX'], w, h)
        z = 1 / np.maximum(to_sau(*G['khoi'][:2], m)[0], 1e-6)
        q = np.pad(z, 2, mode='edge')
        o = lambda a, b: q[2 + a:2 + a + h, 2 + b:2 + b + w]
        G['zs'][n] = (m, np.max([o(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)], 0), np.min([o(a, b) for a in range(-2, 3) for b in range(-2, 3)], 0))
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
    D = [v for v in G['V'] if v['set'] == c['set']]
    mau, co = lay_tu_hinh(P, c['p'], c['lamps'], D, nguon)
    chieu, mat = np.zeros_like(that), np.zeros((h, w), bool)
    chieu[yy[co], xx[co]], mat[yy[co], xx[co]] = ma_hoa(mau[co]), True
    lech = np.abs(chieu - that).mean(2)
    san = np.isin(K[np.maximum(tri, 0)], [k for k, d in enumerate(N) if d['name'] == 'san']) & (tri >= 0)
    d = xe_dich(that, chieu, mat & ~noi(san, 1))
    b = vien(that, V, T, K, N, (c['eye'], c['look'], c['fovX']))
    q = [np.hypot(*v[:2]) for v in b.values()]
    if '--hinh' in sys.argv:
        s = chieu.copy()
        s[~mat] = (255, 0, 255)
        C = np.concatenate([that, s, 255 - np.clip(lech[..., None] * 4, 0, 255).repeat(3, 2)], 1).round().clip(0, 255).astype(np.uint8)
        t = os.path.join(O, 'check', 'so-' + c['file'].split('-', 1)[1])
        Image.fromarray(C).save(t + '.tam', 'WEBP', quality=82)
        os.replace(t + '.tam', t)
    kq = dict(ten=c['name'], p=c['p'], giua=c['giua'], rong=w, phu=round(100 * float(mat.mean()), 2), lech=round(float(lech[mat].mean()), 2), lech_do=round(float(lech[mat & ~san].mean()), 2),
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
    if '--goc' in sys.argv:
        J = json.load(open(os.path.join(O, 'views.json')))
        xau = 0
        for n, a, m, b in chay(goc, [v for v in J['views'] if v['ready']]):
            bo = b.pop('_bo')[2]
            xa = max(b.items(), key=lambda t: np.hypot(*t[1][:2])) if b else ('', (0, 0, 0))
            ok = a is not None and a < .6 and m < 1.6
            xau += not ok
            print(f"{n}: viền {len(b)} vật, giữa {so(a)} px, xa nhất {so(m)} px ({xa[0]}) {'KHỚP' if ok else 'XEM LẠI'}" + (f"; tối quá không đo được: {', '.join(bo)}" if bo else ''), flush=True)
        print(f'{time.time() - t0:.0f}s')
        return int(xau > 0)
    C = json.load(open(os.path.join(O, 'check', 'that.json')))
    ra = []
    for k in chay(giua, C):
        ra.append(k)
        print(f"{k['ten']} p={k['p']:.3f} (giữa {k['giua']}): phủ {k['phu']:6.2f}%  lệch màu {k['lech']:4.2f}/255 (trừ sàn bóng {so(k['lech_do'])})  điểm lệch hơn 24: {k['xau']:4.2f}%  "
              f"xê dịch {so(k['xe'])} px ({k['so_o']} ô, 90% dưới {so(k['xe90'])})  viền {so(k['vien'])} px (xa nhất {so(k['vien_max'])}, {len(k['vat'])} vật)  {'KHỚP' if k['khop'] else 'XEM LẠI'}  {time.time() - t0:.0f}s", flush=True)
    n = sum(k['khop'] for k in ra)
    print(f"TỔNG: {n}/{len(ra)} chỗ khớp; lệch màu tb {np.mean([k['lech'] for k in ra]):.2f}/255; xê dịch giữa {so(float(np.median([k['xe'] for k in ra if k['xe'] is not None])))} px trên ảnh rộng {ra[0]['rong']}; {time.time() - t0:.0f}s")
    t = os.path.join(O, 'check', 'ket-qua.json')
    json.dump(ra, open(t + '.tam', 'w'), indent=0, ensure_ascii=False)
    os.replace(t + '.tam', t)
    return int(n < len(ra))


if __name__ == '__main__':
    sys.exit(main())
