# -*- coding: utf-8 -*-
"""Sinh ảnh bề mặt lặp liền mép cho cảnh đi trong quán: mỗi loại có màu (sRGB 8 bit), độ cao (16 bit, đơn vị mét ghi trong tex.json)
và độ nhám (8 bit). Chỉ dùng numpy, không có ảnh ngoài.   python ve_be_mat.py <thư-mục-tex> [tên ...]"""
import os, sys, json, math, time
import numpy as np
import cv2
from be_mat import *            # S, X, Y, nhieu, mo, meo, buoc, pha, lin, srgb, go
YY, XX = np.mgrid[0:S, 0:S]


def mang(L): return np.stack([lin(c) for c in L])
def hop_bo(lx, ly, hx, hy, r): qx = np.abs(lx) - hx + r; qy = np.abs(ly) - hy + r; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def luu(ra, ten, mau, cao, nham):
    """cao: mét (đã trừ đáy), nham: 0..1."""
    os.makedirs(ra, exist_ok=True)
    def ghi(t, a): cv2.imwrite(os.path.join(ra, t + '.tam.png'), a, [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(os.path.join(ra, t + '.tam.png'), os.path.join(ra, t + '.png'))
    ghi(ten + '-mau', np.round(srgb(mau) * 255).astype(np.uint8)[..., ::-1])
    lo, hi = float(cao.min()), float(cao.max())
    ghi(ten + '-cao', np.round((cao - lo) / max(hi - lo, 1e-9) * 65535).astype(np.uint16))
    ghi(ten + '-nham', np.round(np.clip(nham, 0, 1) * 255).astype(np.uint8))
    tb = lin(srgb(mau)).reshape(-1, 3).mean(0)
    json.dump(dict(cao=hi - lo, tb=[float(x) for x in tb], nham=float(np.mean(nham))), open(os.path.join(ra, ten + '.json'), 'w'))
    print('  tex %-10s cao %.1f mm  mau %s  nham %.2f' % (ten, (hi - lo) * 1000, np.round(srgb(tb) * 255).astype(int), nham.mean()), flush=True)


# ------------------------------------------------------------------ gạch thẻ: 1 lần lặp 1,76 x 1,76 m, 8 viên x 24 hàng
def gach(seed=101, nx=8, ny=24, W=1.76):
    r = np.random.default_rng(seed); a, b = W / nx, W / ny
    wx = nhieu(seed + 1, 1.3, 1, 1, 8, 260) * .0013; wy = nhieu(seed + 2, 1.3, 1, 1, 8, 260) * .0012
    v = Y * ny; j = np.floor(v).astype(int) % ny; u = X * nx + .5 * (j % 2) + r.uniform(-.018, .018, ny)[j]; i = np.floor(u).astype(int) % nx
    lx = (u - np.floor(u) - .5) * a + wx; ly = (v - np.floor(v) - .5) * b + wy
    g = lambda s, k=1.: (r.normal(0, s, (ny, nx)) * k)[j, i]
    xo = g(.0045); ly2 = ly + lx * xo                                       # viên xây hơi nghiêng
    hx = a / 2 - .0050 - r.uniform(0, .0016, (ny, nx))[j, i]; hy = b / 2 - .0052 - r.uniform(0, .0014, (ny, nx))[j, i]
    d = hop_bo(lx, ly2, hx, hy, .007)                                       # âm: trong viên gạch
    P = mang(['#96543f', '#854836', '#a5634a', '#743e31', '#9b5c46', '#8c5748', '#ab6f55', '#5f362b'])
    p = r.choice(len(P), (ny, nx), p=[.2, .18, .14, .14, .13, .1, .05, .06])[j, i]
    c = P[p] * (1 + g(.12))[..., None]
    n1 = nhieu(seed + 3, .9, 1, 1.5, 6, 400); n2 = nhieu(seed + 4, .25, 1, 1, 160, 1000); n0 = nhieu(seed + 9, 1.4, 1, 1, 2, 60)
    dom = buoc(1.5, 2.6, nhieu(seed + 5, .8, 1, 1, 20, 400)); dm2 = buoc(1.6, 2.6, nhieu(seed + 8, .8, 1, 1, 20, 360))
    c = c * (1 + .12 * n1 + .07 * n2 + .05 * n0)[..., None]
    c = pha(c, np.broadcast_to(lin('#cbaa8d'), c.shape), .38 * dom); c = pha(c, np.broadcast_to(lin('#4c2d27'), c.shape), .42 * dm2)
    ria = buoc(-.007, -.0005, d); c = c * (1 - .18 * ria)[..., None]
    lo = buoc(2.05, 2.9, nhieu(seed + 12, .55, 1, 1, 60, 700))              # rỗ
    mv = nhieu(seed + 6, .5, 1, 1, 60, 1000); mv2 = nhieu(seed + 7, 1.5, 1, 1, 0, 50)
    m = lin('#5f564c') * (1 + .12 * mv + .10 * mv2)[..., None]
    t = buoc(.0010, -.0012, d)
    mau = pha(m, c * (1 - .45 * lo)[..., None], t)
    be = .0072 + g(.0011) + lx * g(.006) + ly * g(.012)                      # mặt viên nhô khỏi mạch, hơi nghiêng
    vat = buoc(.0004, -.0042, d)
    cao = vat * (be + .00055 * n1 + .00022 * n2 - .0016 * lo) + (1 - vat) * (.0011 * mv + .0007 * mv2)
    nham = np.where(d < 0, .80 + .05 * n1 + .04 * n2, .93)
    return mau, cao, np.clip(nham, .6, .98)


# ------------------------------------------------------------------ gạch khối ba màu của quán: 1,072 x 1,12 m
def qua_tram(seed=201, kx=2, ky=5):
    x = X * kx * .536; y = (1 - Y) * ky * .224
    e1 = np.array([.084, .112]); e2 = np.array([-.084, .112]); e3 = np.array([.184, 0.]); a1 = np.array([.268, .112]); a2 = np.array([0, .224])
    TR, XA, NA = mang(['#e4dfd5', '#a3a695', '#605b55'])
    c = np.zeros((S, S, 3)); done = np.zeros((S, S), bool); dm = np.full((S, S), 9.); h = np.zeros((S, S)); ro = np.zeros((S, S))
    w = nhieu(seed + 1, 1.2, 1, 1, 10, 200) * .00035
    for i in range(-3, 2 * kx + 3):
        for j in range(-8, ky * 2 + 4):
            P = i * a1 + j * a2
            for q, (a, b, m) in enumerate([(e1, e2, NA), (e1, e3, XA), (e2, -e3, TR)]):
                D = a[0] * b[1] - a[1] * b[0]; dx = x - P[0] + w; dy = y - P[1] + w
                s = (dx * b[1] - dy * b[0]) / D; t = (a[0] * dy - a[1] * dx) / D
                hs = abs(D) / np.hypot(*b); ht = abs(D) / np.hypot(*a); d = np.minimum(np.minimum(s, 1 - s) * hs, np.minimum(t, 1 - t) * ht); tr = (d > 0) & ~done
                if not tr.any(): continue
                cx, cy = ((P + (a + b) / 2) / np.array([kx * .536, ky * .224])) % 1; rr = np.random.default_rng(int(cx * 997) * 1000 + int(cy * 991) * 7 + q)
                c[tr] = m * (1 + .055 * rr.normal()) * np.array([1 + .014 * rr.normal(), 1, 1 + .014 * rr.normal()])
                h[tr] = rr.normal(0, .00012) + (s[tr] - .5) * rr.normal(0, .00030) + (t[tr] - .5) * rr.normal(0, .00030)      # lát tay: viên hơi nghiêng
                ro[tr] = rr.normal(0, .03); dm[tr] = d[tr]; done |= tr
    n1 = nhieu(seed + 2, 1.2, 1, 1, 4, 160); n2 = nhieu(seed + 3, .3, 1, 1, 200, 1000); n3 = nhieu(seed + 5, 1.7, 1, 1, 1, 24)
    ban = buoc(.7, 2.4, nhieu(seed + 6, 1.1, 1, 1, 6, 220))                 # vết đi lại
    c = c * (1 + .045 * n1 + .025 * n2 - .05 * ban)[..., None]
    ron = lin('#b4ab9b') * (1 + .10 * nhieu(seed + 7, .6, 1, 1, 20, 900))[..., None]
    t = buoc(.0007, .0019, dm)
    vat = buoc(.0006, .0030, dm)
    cao = vat * (.0012 + h + .00003 * n1) + (1 - vat) * .00010 * n2
    nham = np.where(dm > .0012, .30 + ro + .045 * n3 + .05 * n1 * .5 + .12 * ban, .80)
    return pha(ron, c, t), cao, np.clip(nham, .16, .95)


# ------------------------------------------------------------------ gỗ
def van_go(seed, sang, toi, vong=5, doc=9, lo_=.45, net=.9):
    """Tấm gỗ thớ dọc theo trục đứng của ảnh: trả màu, cao, nhám."""
    w = nhieu(seed, 2.1, 1, doc, 0, 40); w2 = nhieu(seed + 1, 1.6, 1, doc * 2.2, 0, 160)
    r_ = X * vong + w * .62 + w2 * .10; v = (.5 + .5 * np.cos(2 * np.pi * r_)) ** 1.5
    soi = nhieu(seed + 2, .55, 1, 55, 30, 700); soi2 = nhieu(seed + 3, .4, 1, 26, 160, 1000); lo = buoc(1.30, 2.5, nhieu(seed + 4, .25, 1, 20, 220, 1000)); may = nhieu(seed + 5, 1.8, 1, 3, 0, 14)
    t = np.clip(.46 + .30 * (v - .45) * net + .09 * soi + .05 * soi2 + .10 * may, 0, 1)
    c = pha(lin(sang), lin(toi), t); c = c * (1 - .42 * lo_ * lo)[..., None]
    cao = -.00016 * lo - .00006 * t + .000025 * soi
    nham = .40 + .10 * lo + .045 * may + .05 * t + .02 * soi2
    return c, cao, np.clip(nham, .2, .8)
def tam_go(seed, sang, toi, n=7, vong=.0052, net=1., lo_=.6, dai=1.15, mat=0, mach=.5, tuong=.07):
    """Mặt gỗ ghép thanh: mỗi thanh xẻ từ một khúc gỗ riêng nên có vân núi thật (mặt cắt của các vòng năm hình nón), lỗ gỗ, đường ghép mảnh.
    n: số thanh trên một lần lặp, vong: bề rộng một vòng năm (m), dai: cỡ thật của ảnh (m), mat: số mắt gỗ."""
    r = np.random.default_rng(seed); v = X * n; j = np.floor(v).astype(int) % n; fx = v - np.floor(v) - .5; rong = dai / n; x = fx * rong; ty = 2 * np.pi * Y
    d = np.zeros((S, S)); xc = np.zeros((S, S)); lech = np.zeros((S, S)); vg = np.zeros((S, S)); to = np.zeros((S, S)); am = np.zeros((S, S))
    for k in range(n):
        t = j == k; y = ty[t]; q = r.uniform(0, 6.3); nui = r.uniform() < .55; bd = r.uniform(.022, .042); d0 = r.uniform(-.2, 1.4) * bd      # thanh xẻ tiếp tuyến có vân núi; thanh xẻ xuyên tâm có vân thẳng
        d[t] = d0 + bd * np.sin(y + q) + .0022 * np.sin(3 * y + r.uniform(0, 6)) + .0007 * np.sin(8 * y + r.uniform(0, 6)); xc[t] = (r.uniform(-.30, .30) if nui else r.choice([-1, 1]) * r.uniform(.8, 1.7)) * rong + .008 * np.sin(y + r.uniform(0, 6)) + .0016 * np.sin(4 * y + r.uniform(0, 6)); lech[t] = r.uniform(0, 1); vg[t] = vong * r.uniform(.8, 1.5); to[t] = r.normal(0, 1); am[t] = r.normal(0, 1)
    w = nhieu(seed + 1, 2., 1, 7, 0, 60) * .0013 + nhieu(seed + 2, 1.3, 1, 16, 0, 240) * .0004
    R = np.sqrt((x - xc) ** 2 + d ** 2 + 1e-6) + w; ma = np.zeros((S, S))
    for _ in range(mat):                     # mắt gỗ: vòng năm lượn quanh
        cx, cy, rr = r.uniform(0, 1), r.uniform(0, 1), r.uniform(.006, .013); dx = ((X - cx + .5) % 1 - .5) * dai; dy = ((Y - cy + .5) % 1 - .5) * dai; q = np.hypot(dx, dy * .55); R = R + .016 * np.exp(-(q / (rr * 2.2)) ** 2); ma = np.maximum(ma, buoc(rr * 1.05, rr * .55, q))
    f = R / vg + lech; f = f - np.floor(f); v = np.where(f < .86, (f / .86) ** 2.4, (1 - f) / .14)      # sớm nhạt dần đậm, muộn tắt nhanh
    dm = 1 / np.maximum(1., .00056 * 2.2 / np.maximum(vg * np.abs(np.gradient(R, axis=1)) * 0 + vg, 1e-4)); v = v * dm
    soi = nhieu(seed + 3, .5, 1, 60, 60, 1000); soi2 = nhieu(seed + 4, .9, 1, 30, 10, 200); lo = buoc(1.15, 2.4, nhieu(seed + 5, .2, 1, 26, 260, 1020)) * (.35 + .65 * (1 - v)); may = nhieu(seed + 6, 1.8, 1, 2.5, 0, 12); tia = buoc(1.5, 2.6, nhieu(seed + 7, .4, .5, 3, 60, 500))
    t = np.clip(.40 + .34 * (v - .33) * net + .055 * soi + .06 * soi2 + .07 * may + tuong * to, 0, 1)
    c = pha(lin(sang), lin(toi), t); c = c * (1 - .50 * lo_ * lo + .05 * tia)[..., None] * np.stack([1 + .015 * am, np.ones_like(am), 1 - .03 * am], 2); c = pha(c, np.broadcast_to(lin(toi) * .28, c.shape), ma * .8)
    e = (.5 - np.abs(fx)) * rong; gh = buoc(.00095, .00035, e) if n > 1 else 0 * e; c = c * (1 - mach * gh)[..., None]
    cao = -.00016 * lo - .00005 * v + .00002 * soi + .00006 * to - .00018 * gh; nham = .40 + .12 * lo + .04 * may + .06 * v + .02 * soi + .10 * gh
    return c, cao, np.clip(nham, .2, .8)
def go_soi(): return tam_go(307, '#dcc29c', '#9a7448', 7, .0046, .62, .55)
def go_nau(): return tam_go(331, '#bb8857', '#5f3a20', 7, .0056, .80, .6, mat=1)
def go_toi(): return tam_go(353, '#8f6240', '#3f2415', 6, .0050, .85, .6)
def go_teak(): return tam_go(371, '#c3925c', '#6d4124', 5, .0062, .85, .6, mat=1, mach=.0, tuong=.0)


def van_san(seed=401, n=14):
    """Sàn gỗ ngoài hiên: ván chạy ngang ảnh, 14 hàng trên 1,96 m, mặt ván có rãnh mịn."""
    r = np.random.default_rng(seed); v = Y * n; j = np.floor(v).astype(int) % n; fy = v - np.floor(v) - .5
    c0, h0, _ = van_go(seed + 1, '#b98a5c', '#75492a', 5, 10, .5)
    G = np.transpose(c0, (1, 0, 2)); H = h0.T; dx = r.uniform(0, 1, n); noi = r.uniform(0, 1, n); c = np.zeros((S, S, 3)); h = np.zeros((S, S)); tl = np.zeros((S, S))
    for k in range(n):
        t = j == k; y2 = (YY[t] + int(dx[(k * 3 + 1) % n] * S)) % S; x2 = (XX[t] + int(dx[(k * 5 + 3) % n] * S)) % S
        c[t] = G[y2, x2] * (1 + .12 * r.normal()) * np.array([1 + .02 * r.normal(), 1, 1 - .03 * r.normal()]); h[t] = H[y2, x2]; tl[t] = r.normal()
    ranh = .5 + .5 * np.cos(2 * np.pi * v * 11)
    khe = buoc(.474, .490, np.abs(fy)); dn = np.abs((X - noi[j] + .5) % 1 - .5); k2 = buoc(.0016, .0007, dn); k_ = np.maximum(khe, k2)
    n1 = nhieu(seed + 7, 1.3, 1, 1, 3, 90); n2 = nhieu(seed + 8, .4, 3, 1, 60, 900)
    c = c * (1 - .10 * (1 - ranh) + .05 * n1 + .03 * n2)[..., None]
    mau = pha(c, np.broadcast_to(lin('#24170e'), c.shape), k_ * .94)
    vat = 1 - buoc(.440, .478, np.abs(fy)) * .28
    cao = (h + .00045 * ranh + tl * .00025 + fy * tl * .0006) * 1.0 + vat * .0040 - .0040 * k_ - .0000
    nham = .46 + .06 * n1 + .05 * n2 + .08 * (1 - ranh) + .3 * k_
    return mau, cao, np.clip(nham, .25, .95)


def xuong_ca(seed=501, N=20, n=5, mau2=('#a98767', '#6d4f37')):
    """Sàn xương cá: 1 lần lặp 20 ô, thanh 1x5 ô (xoay 45 độ khi đặt)."""
    r = np.random.default_rng(seed); G, H, R = tam_go(seed + 1, *mau2, 3, .0060, .75, .55, dai=1.31, mach=0., tuong=0.)
    u = X * N; v = Y * N; i = np.floor(u).astype(int); j = np.floor(v).astype(int); k = (i - j) % (2 * n); ng = k < n
    i0 = np.where(ng, (i - k) % N, i); j0 = np.where(ng, j, (j - (2 * n - 1 - k)) % N); sx = np.where(ng, (k + u - i), (u - i)); sy = np.where(ng, v - j, (2 * n - 1 - k) + v - j)
    doc = np.where(ng, sx, sy); nga = np.where(ng, sy, sx); a = r.uniform(0, 1, (N, N, 2)); s = a[j0, i0] * S; P = S / N
    gx = ((s[..., 0] + nga * P) % S).astype(int); gy = ((s[..., 1] + doc * P) % S).astype(int); c = G[gy, gx]; h = H[gy, gx]; rr = R[gy, gx]
    q = np.random.default_rng(seed + 9); to = (1 + .13 * q.normal(0, 1, (N, N)))[j0, i0]; am = q.normal(0, 1, (N, N))[j0, i0]; ng1 = q.normal(0, 1, (N, N))[j0, i0]; ng2 = q.normal(0, 1, (N, N))[j0, i0]
    c = c * to[..., None] * np.stack([1 + .018 * am, np.ones_like(am), 1 - .035 * am], 2)
    d = np.minimum(np.minimum(nga, 1 - nga), np.minimum(doc, n - doc))
    n1 = nhieu(seed + 5, 1.5, 1, 1, 2, 60); vat = buoc(.010, .050, d)
    mau = pha(np.broadcast_to(lin('#4a392b'), c.shape), c * (1 + .04 * n1)[..., None], buoc(.006, .022, d))
    cao = h + vat * .0011 + (nga - .5) * ng1 * .00022 + (doc / n - .5) * ng2 * .00030
    return mau, cao, np.clip(rr - .06 + .04 * am + .05 * n1 + .25 * (1 - vat), .2, .9)


# ------------------------------------------------------------------ đá, bê tông, vữa, đất
def be_tong(seed=601):
    n = nhieu(seed, 1.8, 1, 1, 0, 40); n1 = nhieu(seed + 1, 1.2, 1.8, 1, 8, 260); n2 = nhieu(seed + 2, .3, 1, 1, 160, 1000)
    lo = buoc(2.30, 3.1, nhieu(seed + 3, .3, 1, 1, 60, 500)); vet = buoc(1.0, 2.4, nhieu(seed + 4, 1.6, .35, 1.8, 4, 120)); loang = nhieu(seed + 5, 2.0, 1.4, 1, 0, 12)
    v = 1 + .085 * n + .055 * n1 + .032 * n2 + .07 * loang; v = v * (1 - .32 * lo) * (1 - .07 * vet)
    g = np.repeat((np.clip(v, .3, 1.5) * .52)[..., None], 3, 2) * np.stack([1.015 + .012 * loang, np.ones_like(n), .975 - .014 * loang], 2)
    cao = .0011 * n1 + .00025 * n2 - .0016 * lo + .0014 * n * .5 - .0006 * vet
    return g, cao, np.clip(.78 + .05 * n1 + .05 * n2 + .1 * lo, .5, .97)
def san_mai(seed=621):
    """Sàn bê tông mài: loang mây, hạt đá nhỏ li ti, bóng mờ không đều."""
    n = nhieu(seed, 1.9, 1, 1, 0, 30); n1 = nhieu(seed + 1, 1.3, 1, 1, 6, 200); n2 = nhieu(seed + 2, .3, 1, 1, 200, 1000); hat = buoc(1.6, 2.4, nhieu(seed + 3, .5, 1, 1, 120, 600)); hat2 = buoc(1.7, 2.5, nhieu(seed + 4, .5, 1, 1, 120, 600))
    v = 1 + .13 * n + .06 * n1 + .025 * n2 + .10 * hat - .13 * hat2
    g = np.repeat((np.clip(v, .3, 1.6) * .36)[..., None], 3, 2) * np.stack([1.03 + .02 * n, np.ones_like(n), .95 - .02 * n], 2)
    vet = buoc(.8, 2.2, nhieu(seed + 6, 1.2, 1, 1, 3, 160))
    return g, .00006 * n1 + .00002 * n2, np.clip(.20 + .045 * n + .05 * n1 + .14 * vet, .08, .6)
def vua(seed=641):
    """Tường sơn lăn: hạt lăn mịn, loang rất nhẹ."""
    n = nhieu(seed, 1.7, 1, 1, 0, 40); n1 = nhieu(seed + 1, .15, 1, 1, 130, 520); n2 = nhieu(seed + 2, 1.2, 1, 1, 10, 120)
    v = 1 + .022 * n + .012 * n1 + .012 * n2
    return np.repeat((v * .66)[..., None], 3, 2), .00016 * n1 + .00030 * n2 + .0005 * n, np.clip(.62 + .05 * n + .04 * n2 + .03 * n1, .4, .9)
def da_lat(seed=701, n=3, W=1.8):
    """Đá lát 60x60 cm màu cát."""
    r = np.random.default_rng(seed); u = X * n; v = Y * n; i = np.floor(u).astype(int) % n; j = np.floor(v).astype(int) % n; lx = (u - np.floor(u) - .5) * .6; ly = (v - np.floor(v) - .5) * .6
    w = nhieu(seed + 9, 1.1, 1, 1, 20, 300) * .0006; d = hop_bo(lx + w, ly - w, .2960, .2960, .006); g = lambda s: r.normal(0, s, (n, n))[j, i]
    n1 = nhieu(seed + 1, 1.5, 1, 1, 3, 120); n2 = nhieu(seed + 2, .5, 1, 1, 80, 900); n4 = nhieu(seed + 5, 1.1, 1.5, 1, 8, 300)
    c = lin('#bfb199') * ((1 + g(.06)) * (1 + .08 * n1 + .06 * n2 + .05 * n4))[..., None]; am = g(1.); c = c * np.stack([1 + .014 * am, np.ones_like(am), 1 - .025 * am], 2)
    lo = buoc(1.8, 2.8, nhieu(seed + 3, .5, 1, 1, 60, 600)); c = c * (1 - .30 * lo)[..., None]; ban = buoc(.6, 2.2, nhieu(seed + 6, 1.3, 1, 1, 2, 90)); c = c * (1 - .10 * ban)[..., None]
    vat = buoc(.0006, -.0045, d)
    cao = vat * (.0040 + g(.0004) + lx * g(.0022) + ly * g(.0022) + .00035 * n4 + .00015 * n2 - .0011 * lo) + (1 - vat) * .0003 * n2
    return pha(np.broadcast_to(lin('#57503f'), c.shape), c, buoc(.0010, -.0016, d)), cao, np.clip(np.where(d < 0, .52 + .06 * n1 + .05 * n2 + .12 * ban, .92), .3, .97)
def dat(seed=901):
    n1 = nhieu(seed, 1.3, 1, 1, 4, 300); n2 = nhieu(seed + 1, .3, 1, 1, 120, 1000); c = lin('#4a3a2a') * (1 + .20 * n1 + .18 * n2)[..., None]; h = .010 * n1 + .003 * n2
    for k, (m, ng) in enumerate((('#6d5c45', 1.5), ('#3a4527', 1.30), ('#85765d', 2.0), ('#241c15', 1.5))):
        q = nhieu(seed + 3 + k, .9, 1, 1, 24, 260); t = buoc(ng, ng + .35, q); c = pha(c, lin(m) * (1 + .15 * n2)[..., None], t * .85); h = h + .006 * t
    return np.clip(c, .003, 1), h, np.full((S, S), .95)
def vo_cay(seed=951):
    """Vỏ cây: mảng vảy nứt dọc."""
    v = nhieu(seed, 1.1, 1, 3.2, 5, 200); r_ = np.abs(v); nut = buoc(.34, .04, r_); w = nhieu(seed + 1, .6, 1, 1.4, 40, 800); w2 = nhieu(seed + 2, 1.5, 1, 2, 2, 50); w3 = nhieu(seed + 4, .8, 1, 1, 12, 120)
    t = np.clip(.5 + .24 * w2 + .13 * w, 0, 1); c = pha(lin('#a88e70'), lin('#675140'), t); c = pha(c, np.broadcast_to(lin('#7d8264'), c.shape), .45 * buoc(1.0, 2.2, w3)); c = c * (1 - .66 * nut)[..., None] * (1 + .08 * nhieu(seed + 3, .2, 1, 1, 200, 1000))[..., None]
    return c, .010 * buoc(0, .7, r_) + .0016 * w + .002 * w2, np.clip(.86 + .05 * w, .6, 1)


# ------------------------------------------------------------------ vải, thảm, da
def vai(seed=11, n=150):
    """Vải dệt thưa sợi to, trung tính để nhuộm: 1 lần lặp 0,5 m."""
    r = np.random.default_rng(seed); wx = X * n + nhieu(seed + 6, 1.2, 1, 6, 0, 60) * .10; wy = Y * n + nhieu(seed + 7, 1.2, 6, 1, 0, 60) * .10
    ix = np.floor(wx).astype(int) % n; iy = np.floor(wy).astype(int) % n; fx = wx - np.floor(wx); fy = wy - np.floor(wy); tren = (ix + iy) % 2 == 0; ax = r.normal(0, 1, n)[ix]; ay = r.normal(0, 1, n)[iy]
    g = np.where(tren, np.sin(np.pi * fx) * (.55 + .45 * np.sin(np.pi * fy)), np.sin(np.pi * fy) * (.55 + .45 * np.sin(np.pi * fx))); g = np.clip(g, 0, 1)
    xo = nhieu(seed + 1, .3, 1, 1, 200, 1000); lo = nhieu(seed + 2, 1.6, 1, 1, 0, 40)
    v = (.58 + .42 * g ** .7) * (1 + .07 * np.where(tren, ax, ay)) * (1 + .07 * xo + .05 * lo); v = v / v.mean() * .60
    return np.repeat(np.clip(v, .02, 1)[..., None], 3, 2), .00075 * g + .00010 * xo + .0003 * lo, np.clip(.92 - .06 * g, .6, 1)
def nhung(seed=21):
    """Nỉ/nhung mịn trung tính cho băng ghế và ghế bầu."""
    n1 = nhieu(seed, .35, 1, 2.2, 90, 1000); n2 = nhieu(seed + 1, 1.3, 1, 1.4, 2, 60); n3 = nhieu(seed + 2, .7, 1, 1, 20, 220)
    v = (1 + .10 * n1 + .07 * n2 + .05 * n3) * .60
    return np.repeat(np.clip(v, .05, 1)[..., None], 3, 2), .00016 * n1 + .00025 * n3 + .0006 * n2 * .5, np.clip(.94 + .02 * n1, .7, 1)
def luoi_det(seed=51, n=100):
    """Lưới thoáng lưng ghế làm việc."""
    fx = X * n - np.floor(X * n) - .5; fy = Y * n * .8 - np.floor(Y * n * .8) - .5; lo = buoc(.30, .18, np.hypot(fx, fy)); v = (1 - .75 * lo) * (1 + .05 * nhieu(seed, .4, 1, 1, 60, 900)) * .62
    return np.repeat(v[..., None], 3, 2), .0009 * (1 - lo), np.full((S, S), .7)
def tham(seed=801):
    """Thảm lông ngắn có loang hoa văn dập nổi nhẹ."""
    n1 = nhieu(seed, .25, 1, 1, 160, 1000); n2 = nhieu(seed + 1, 1.3, 1, 1, 6, 140); n3 = nhieu(seed + 2, 1.8, 1, 1, 0, 16); q = nhieu(seed + 3, .9, 1, 1, 10, 34); vn = buoc(.0, .28, np.abs(q))
    v = (1 + .16 * n1 + .08 * n2 + .05 * n3) * (.80 + .20 * vn) * .55
    return np.repeat(np.clip(v, .02, 1)[..., None], 3, 2), .0011 * n1 + .0016 * vn + .0006 * n2, np.full((S, S), .97)
def coi(seed=821, n=46):
    """Thảm cói bện vòng: sợi chạy dọc trục đứng."""
    r = np.random.default_rng(seed); u = X * n; i = np.floor(u).astype(int) % n; fx = u - np.floor(u) - .5; b = Y * 60 + i * .5; fb = b - np.floor(b) - .5; g = np.sqrt(np.clip(1 - (fx * 2) ** 2, 0, 1)) * (.62 + .38 * np.sqrt(np.clip(1 - (fb * 2 + fx) ** 2, 0, 1)))
    k = (1 + .10 * r.normal(0, 1, (60, n)))[np.floor(b).astype(int) % 60, i]; v = (.35 + .65 * g) * k * (1 + .08 * nhieu(seed + 1, .4, 1, 1, 80, 1000))
    return lin('#c09a6a') * v[..., None], .0045 * g, np.full((S, S), .9)
def da(seed=841):
    """Da bò: vân hạt nhỏ, nếp nhăn mờ."""
    n = nhieu(seed, .5, 1, 1, 60, 260); v = np.abs(n); van = buoc(.02, .30, v); n2 = nhieu(seed + 1, 1.5, 1, 1, 0, 40); n3 = nhieu(seed + 2, 1.0, 1, 3, 4, 60)
    c = (1 + .10 * n2 - .18 * (1 - van)) * .60; return np.repeat(np.clip(c, .05, 1)[..., None], 3, 2), .00022 * van + .0006 * n2 * .4 + .0004 * n3 * .4, np.clip(.44 + .08 * n2 + .12 * (1 - van), .25, .8)
def tam_mo(seed=861):
    """Tấm lợp mờ bám lá và rêu: màu trung tính với vệt đọng."""
    n = nhieu(seed, 1.6, 2.2, 1, 1, 80); n1 = nhieu(seed + 1, 1.2, 1, 1, 6, 240); dom = buoc(1.0, 2.0, nhieu(seed + 2, 1.0, 1, 1, 8, 160)); v = 1 + .14 * n + .06 * n1
    c = pha(lin('#b9ad86') * v[..., None], np.broadcast_to(lin('#4b4a26'), (S, S, 3)), .72 * dom); return np.clip(c, 0, 1), .002 * n + .0008 * n1, np.clip(.35 + .08 * n1 + .3 * dom, .15, .9)
def ton(seed=881):
    """Tôn/fibro cũ: xỉn, vệt gỉ chảy dọc."""
    n = nhieu(seed, 1.6, 1, 5, 1, 120); n1 = nhieu(seed + 1, 1., 1, 1, 6, 300); gi = buoc(1.1, 2.3, nhieu(seed + 2, 1.3, 1, 6, 3, 120)); v = 1 + .12 * n + .08 * n1
    return np.clip(pha(lin('#a79c8a') * v[..., None], np.broadcast_to(lin('#6b4a30'), (S, S, 3)), .5 * gi), 0, 1), .0006 * n1, np.clip(.55 + .1 * n1 + .15 * gi, .3, .95)


T = {'gach': gach, 'qua-tram': qua_tram, 'go-soi': go_soi, 'go-nau': go_nau, 'go-toi': go_toi, 'go-teak': go_teak, 'van-san': van_san, 'xuong-ca': xuong_ca, 'be-tong': be_tong, 'san-mai': san_mai, 'vua': vua, 'da-lat': da_lat, 'dat': dat, 'vo-cay': vo_cay,
     'vai': vai, 'nhung': nhung, 'luoi-det': luoi_det, 'tham': tham, 'coi': coi, 'da': da, 'tam-mo': tam_mo, 'ton': ton}
def lam(q): ra, t = q; t0 = time.time(); luu(ra, t, *T[t]()); return t
if __name__ == '__main__':
    from multiprocessing import Pool
    ra = sys.argv[1]; ds = sys.argv[2:] or list(T)
    with Pool(4) as p: list(p.imap_unordered(lam, [(ra, t) for t in ds]))
