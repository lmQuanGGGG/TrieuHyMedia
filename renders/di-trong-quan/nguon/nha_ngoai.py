# -*- coding: utf-8 -*-
"""Quanh nhà: vòm trời sau hoàng hôn, đất, tường rào, mái tôn, nóc nhà phía xa."""
import math
import numpy as np
from luoi import *
from nha_vo import tx, ty, tz, G1, tam_song, quay_mieng, mu
XR = -6.2          # tường rào bên trái
def vom_troi(C, R=70.):
    """Vòm trời: nửa cầu nhìn từ trong, màu theo độ cao (vật liệu 'troi')."""
    n, k = 40, 10; V = []; N = []; T = []
    for j in range(k + 1):
        t = math.radians(-6 + 96 * j / k)
        for i in range(n): a = 2 * math.pi * i / n; d = np.array([math.cos(t) * math.cos(a), math.cos(t) * math.sin(a), math.sin(t)]); V.append(d * R + np.array([0, -3, 0])); N.append(-d)
    for j in range(k):
        for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; T += [(a, b, b + n), (a, b + n, a + n)]
    V, N = np.array(V), np.array(N); C.them('troi', Phan(V, N, None, sua_chieu(V, N, np.array(T)), 'troi'), loai='troi')
def dat_quanh(C):
    C.them('dat-xa', [tz(-.16, -45, 45, -45, 45, 1, 'dat-xa')])
def tuong_rao(C):
    L = [tx(XR, -16.5, -1.6, -.12, 2.62, 1, 'be-tong-rao', 2.6)]; C.them('rao-trai', L + [mu(XR - .16, XR, -16.5, -1.6, 2.66)])
    H = 3.35; L = [tx(9., -16.5, -.62, -.12, H, -1, 'gach', G1), tx(9.03, -16.5, -.62, H, 5.0, -1, 'vua-trang', 2.2)]; C.them('tuong-phai', L + [hop(8.93, 9.04, -16.5, -.62, H - .02, H + .06, 'da-vien', r=.006, chia=2.)])
    C.them('rao-sau', [ty(-16.5, XR, 9., -.12, 2.8, 1, 'be-tong-rao', 2.6)])
def mai_ton(C):
    """Mái fibro lượn sóng che lối đi bên phải hộp kính."""
    x0, x1, y0, y1 = -1.05, 2.98, -5.45, -2.35; n = 26; b = (x1 - x0) / n; K = 5; V = []; N = []
    for i in range(n * K + 1):
        t = i / K * 2 * math.pi; x = x0 + i * b / K; h = .026 * math.cos(t); d = -.026 * math.sin(t) * 2 * math.pi / b; q = math.hypot(1, d)
        for y, z in ((y0, 3.70), (y1, 3.58)): V.append((x, y, z + h)); N.append((d / q, 0, -1 / q))
    T = [];
    for i in range(n * K): a = 2 * i; T += [(a, a + 2, a + 3), (a, a + 3, a + 1)]
    V = np.array(V); N = np.array(N); U = V[:, :2] / 1.6; P = Phan(V, N, U, sua_chieu(V, N, np.array(T)), 'ton'); Q = Phan(V + [0, 0, .006], -N, U, sua_chieu(V, -N, np.array(T)), 'ton')
    L = [hop(x0 - .02, x1 + .02, y - .025, y + .025, 3.60 - (y + 5.45) * .038 - .02, 3.655 - (y + 5.45) * .038 - .01, 'thep-den', r=.004, chia=1.) for y in (-5.2, -3.9, -2.6)]; C.them('mai-ton', [P, Q] + L)
def noc_nha(C):
    """Khối nhà và mái dốc tối phía xa, có vài ô cửa sáng."""
    r = np.random.default_rng(5); L = []
    for x, y, w, d, h, g in ((-15, 2, 7, 9, 5.2, 1), (-13, 14, 9, 8, 7.4, 0), (0, 18, 10, 8, 9.0, 1), (12, 17, 8, 8, 10.6, 0), (17, 6, 7, 9, 7.6, 1), (16, -8, 6, 9, 6.0, 1), (-14, -9, 7, 9, 5.6, 1), (-22, -2, 7, 12, 9.4, 0), (24, 0, 7, 12, 11., 0)):
        L.append(hop(x - w / 2, x + w / 2, y - d / 2, y + d / 2, -.2, h, 'nha-xa', r=.02, chia=9))
        if g: q = .6; V = np.array([(x - w / 2 - q, y - d / 2 - q, h), (x + w / 2 + q, y - d / 2 - q, h), (x + w / 2 + q, y + d / 2 + q, h), (x - w / 2 - q, y + d / 2 + q, h), (x, y - d / 2 - q, h + 1.7), (x, y + d / 2 + q, h + 1.7)]); T = [(0, 4, 5), (0, 5, 3), (1, 2, 5), (1, 5, 4), (0, 1, 4), (2, 3, 5)]; W = V[np.array(T)].reshape(-1, 3); M_ = np.cross(W[1::3] - W[0::3], W[2::3] - W[0::3]); M_ /= np.linalg.norm(M_, axis=1, keepdims=True); M_[(M_ * (W.reshape(-1, 3, 3).mean(1) - V.mean(0))).sum(1) < 0] *= -1; NN = np.repeat(M_, 3, 0); L.append(Phan(W, NN, W[:, :2] / 2, sua_chieu(W, NN, np.arange(18).reshape(-1, 3)), 'ngoi-xa'))
    C.them('nha-xa', L)
def ngoai(C): vom_troi(C); dat_quanh(C); tuong_rao(C); mai_ton(C); noc_nha(C)
