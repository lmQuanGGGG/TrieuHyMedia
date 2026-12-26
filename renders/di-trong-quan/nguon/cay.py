# -*- coding: utf-8 -*-
"""Cây lá bằng khối thật: mỗi lá vài tam giác có sống giữa và độ cong, không dùng ảnh lá có lỗ.
Khối xuất ra dùng đúng những lá này. Quy ước: gốc cây ở gốc toạ độ, Z lên."""
import math
import numpy as np
from luoi import *


# ------------------------------------------------------------------ một chiếc lá
def _uon(t, dai, cong, dau=0.):
    """Trục lá: đi theo +Y, cong dần xuống (góc `cong` độ ở ngọn), dau: góc ngóc lên ở cuống."""
    n = 24; s = np.linspace(0, 1, n + 1); g = np.radians(dau - cong * s ** 1.3); y = np.concatenate([[0], np.cumsum(np.cos((g[1:] + g[:-1]) / 2) / n)]); z = np.concatenate([[0], np.cumsum(np.sin((g[1:] + g[:-1]) / 2) / n)])
    return np.interp(t, s, y) * dai, np.interp(t, s, z) * dai, np.interp(t, s, g)
DANG = {                                       # bề rộng tương đối theo chiều dài
    'bau': lambda t: np.sin(np.pi * t ** .86) ** .82, 'trung': lambda t: np.sin(np.pi * t ** 1.18) ** .80, 'mac': lambda t: np.sin(np.pi * t ** .62) ** .9 * (1 - .25 * t),
    'dai': lambda t: np.minimum(1, t / .10) ** .5 * np.minimum(1, (1 - t) / .55) ** .75, 'chuoi': lambda t: np.sin(np.pi * t ** .80) ** .55, 'tim': lambda t: np.sin(np.pi * np.clip(t, 0, 1) ** .50) ** .75}
def la_mau(dai, rong, dang='bau', k=3, gap=.22, cong=22., dau=8., luon=0.):
    """Mẫu lá: k đoạn dọc, mỗi mặt cắt 3 điểm (mép, sống, mép); số tam giác 4(k-1) (k>=2). Trả (V, U, T)."""
    t = np.linspace(0, 1, k + 1); f = DANG[dang]; V = []; U = []; T = []
    y, z, g = _uon(t, dai, cong, dau)
    for i, q in enumerate(t):
        if i in (0, k): V.append((0, y[i], z[i])); U.append((.5, q)); continue
        w = rong / 2 * float(f(np.array(q))); s = luon * math.sin(i * 2.4)
        n = np.array([-math.sin(g[i]), math.cos(g[i])])
        for a in (-1, 0, 1): h = gap * w * abs(a) + s * w * a; V.append((a * w * math.cos(math.atan(gap)), y[i] + n[0] * h, z[i] + n[1] * h)); U.append((.5 + a * .5, q))
    if k == 1:                       # lá hai tam giác gấp theo sống: dùng cho tán cây lớn
        w = rong / 2; t = .44; y, z, g = _uon(np.array([0, t, 1.]), dai, cong, dau); h = gap * w; return np.array([(0, 0, 0), (-w, y[1], z[1] + h), (0, y[2], z[2]), (w, y[1], z[1] + h)], float), np.array([(.5, 0), (0, t), (.5, 1), (1, t)], float), np.array([(0, 3, 2), (0, 2, 1)])
    if k == 2: T = [(0, 3, 2), (0, 2, 1), (4, 2, 3), (4, 1, 2)]
    else:
        T = [(0, 3, 2), (0, 2, 1)]
        for i in range(k - 2): a, b = 1 + 3 * i, 4 + 3 * i; T += [(a, a + 1, b + 1), (a, b + 1, b), (a + 1, a + 2, b + 2), (a + 1, b + 2, b + 1)]
        e = 1 + 3 * (k - 2); T += [(e, e + 1, e + 3), (e + 1, e + 2, e + 3)]
    return np.array(V, float), np.array(U, float), np.array(T)
def la_min(mau, rong, dang='bau', e=.0030, a=.0020):
    """Bản mịn của mẫu lá thô (k = 1 hoặc 2) để dựng hình: mép bầu, phiến lượn, sống cong. Khối xuất ra vẫn là mẫu thô, nên mép không lệch quá `e`, mặt không vồng quá `a` (mét)."""
    V0, _, T0 = mau; f = DANG[dang]; goc, ngon = V0[0], V0[2] if len(V0) == 4 else V0[4]; phai = V0[3]; w = phai[0]
    giua = ngon * (phai[1] / ngon[1]) if len(V0) == 4 else V0[2]; tc = giua[1] / ngon[1]; c = phai - giua; t = np.array([.07, .18, .31, .44, .58, .73, .87]); S5 = np.array([-1, -.55, 0, .55, 1]); V = [goc]; U = [(.5, 0)]; k = len(t)
    for q in t:
        M = goc + (giua - goc) * (q / tc) if q < tc else giua + (ngon - giua) * ((q - tc) / (1 - tc)); x0 = w * (q / tc if q < tc else (1 - q) / (1 - tc)); d = (.94 if dang == 'bau' else 1.03) * rong / 2 * float(f(np.array(q))) - x0; x = x0 + e * math.tanh(d / e) * (1 - .75 * max(0., (q - .72) / .28) ** 2)
        for s in S5: V.append(M + np.array([abs(c[0]) * s, c[1], c[2] * abs(s)]) * (x / w) + np.array([0, 0, a * 4 * q * (1 - q) * (1 - .8 * s * s) + .25 * a * math.sin(11 * q + 2.1 * s) * abs(s)])); U.append((.5 + .5 * s, q))
    V.append(ngon); U.append((.5, 1)); T = [(0, 2 + j, 1 + j) for j in range(4)]
    for i in range(k - 1):
        for j in range(4): p = 1 + 5 * i + j; T += [(p, p + 1, p + 6), (p, p + 6, p + 5)]
    p = 1 + 5 * (k - 1); T += [(p + j, p + j + 1, p + 5) for j in range(4)]; T = np.array(T); V = np.array(V, float)
    n0 = np.cross(V0[T0[0, 1]] - V0[T0[0, 0]], V0[T0[0, 2]] - V0[T0[0, 0]])[2]; n1 = np.cross(V[T[0, 1]] - V[T[0, 0]], V[T[0, 2]] - V[T[0, 0]])[2]; return V, np.array(U, float), T if n0 * n1 > 0 else T[:, ::-1]
def rai_la(mau, P, H, L, S, m, sac=None, xoan=None, min_=None):
    """Rải lá: P gốc lá, H hướng lá, L hướng mặt trên, S cỡ. Dựng cả loạt bằng numpy. `min_`: mẫu mịn chỉ dùng khi dựng hình (xem la_min)."""
    if min_ is not None: A = rai_la(mau, P, H, L, S, m, sac, xoan); B = rai_la(min_, P, H, L, S, m, sac, xoan); B.nhe = (A.V, A.T); return B
    V0, U0, T0 = mau; P = np.asarray(P, float).reshape(-1, 3); n = len(P)
    if not n: return Phan(np.zeros((0, 3)), np.zeros((0, 3)), None, np.zeros((0, 3), int), m, 0)
    H = np.broadcast_to(np.asarray(H, float), (n, 3)); L = np.broadcast_to(np.asarray(L, float), (n, 3)); S = np.broadcast_to(np.asarray(S, float), (n,))
    y = H / np.maximum(np.linalg.norm(H, axis=1, keepdims=True), 1e-9); x = np.cross(y, L); q = np.linalg.norm(x, axis=1); x[q < 1e-3] = np.cross(y[q < 1e-3], [.3, .8, .5]); x /= np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-9); z = np.cross(x, y)
    if xoan is not None: c, s = np.cos(xoan)[:, None], np.sin(xoan)[:, None]; x, z = x * c + z * s, z * c - x * s
    V = P[:, None] + S[:, None, None] * (V0[None, :, :1] * x[:, None] + V0[None, :, 1:2] * y[:, None] + V0[None, :, 2:] * z[:, None])
    F = V[:, T0]; g = np.cross(F[:, :, 1] - F[:, :, 0], F[:, :, 2] - F[:, :, 0]); N = np.zeros_like(V)
    for j in range(len(T0)):
        for i in range(3): N[:, T0[j, i]] += g[:, j]
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12); k = len(V0); T = (T0[None] + (np.arange(n) * k)[:, None, None]).reshape(-1, 3)
    return Phan(V.reshape(-1, 3), N.reshape(-1, 3), np.tile(U0, (n, 1)), T, m, np.repeat(np.asarray(sac, float) if sac is not None else np.zeros(n), k), 'y')
def huong(az, ng):
    """Véc tơ theo phương vị az và góc so với trục đứng ng (radian)."""
    return np.stack([np.cos(az) * np.sin(ng), np.sin(az) * np.sin(ng), np.cos(ng)], -1)


# ------------------------------------------------------------------ cành, tán
def moc(P, r, m, n=5, uv=.4, nap=False): return ong(P, r, m, n=n, uv=uv, nap=nap)
class Cay:
    """Mọc cây bằng cách rẽ nhánh: thân -> nhánh -> nhánh con; lá mọc so le trên nhánh con."""
    def __init__(s, seed): s.r = np.random.default_rng(seed); s.go = []; s.la = []
    def nhanh(s, p, d, dai, r0, r1, k=5, cong=.25, len_=.12, n=5, m='vo-cay-nho', giu=True):
        """Một nhánh lượn từ p theo hướng d. Trả đường tâm."""
        d = chuan(d); P = [np.asarray(p, float)]; w = s.r.normal(0, 1, 3)
        for i in range(k): d = chuan(d + s.r.normal(0, cong / k ** .5, 3) * .6 + np.array([0, 0, len_ / k]) + w * cong * .12); P.append(P[-1] + d * dai / k)
        P = np.array(P)
        if giu: s.go.append(ong(muot(P, 2), np.linspace(r0, r1, 2 * k + 1), m, n=n, uv=.4, nap=False, sai=.0034 if r0 < .013 else None))
        return P
    def cum(s, P, n, dai, ra=(35, 75), tu=.25, dau=2):
        """Lá mọc quanh nhánh P: n lá, từ đoạn `tu` tới ngọn; ra: góc tách khỏi cành."""
        P = np.asarray(P); K = len(P) - 1
        for i in range(n):
            t = tu + (1 - tu) * (i + s.r.uniform(.1, .9)) / n if i < n - dau else 1.; j = min(int(t * K), K - 1); f = t * K - j; p = P[j] * (1 - f) + P[j + 1] * f; d = chuan(P[j + 1] - P[j]); a = i * 2.39996 + s.r.uniform(-.5, .5); u = chuan(np.cross(d, [.12, .23, 1.])); v = np.cross(d, u); g = math.radians(s.r.uniform(*ra) if t < 1 else s.r.uniform(8, 40)); h = d * math.cos(g) + (u * math.cos(a) + v * math.sin(a)) * math.sin(g); h = chuan(h + np.array([0, 0, s.r.uniform(-.25, .20)]))
            s.la.append((p, h, chuan(np.array([0, 0, 1.]) + s.r.normal(0, .35, 3)), dai * s.r.uniform(.70, 1.15), s.r.uniform()))
    def ra(s, mau, m, min_=None):
        L = list(s.go)
        if s.la: P, H, U, S, Q = zip(*s.la); L.append(rai_la(mau, P, H, U, S, m, Q, None, min_))
        return L
def than_cay(P, r0, r1, m='vo-cay', n=14, seed=0, sd=.10, re=.35, buoc=.10):
    """Thân cây: vỏ sần, phình ở gốc, u mắt theo cao độ."""
    r = np.random.default_rng(seed); Q = muot(P, 6); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); K = max(6, int(d[-1] / buoc)); s = np.linspace(0, d[-1], K + 1); Q = np.stack([np.interp(s, d, Q[:, i]) for i in range(3)], 1); t = s / d[-1]
    R = r0 + (r1 - r0) * t ** .85 + r0 * re * np.exp(-s / (r0 * 2.4)); L = ong(Q, R, m, n=n, uv=.62, nap=False, _nhe=False); k = n + 1; A = np.linspace(0, 2 * math.pi, k); V = L.V.reshape(K + 1, k, 3); f = np.zeros((K + 1, k))
    for q in range(7): a, b, c = r.integers(1, 5), r.uniform(1.5, 9), r.uniform(0, 6.3); f += np.sin(a * A[None] + b * s[:, None] + c) * r.uniform(.2, 1) / (1 + .35 * a)
    f *= sd / 3 * (1 + 1.2 * np.exp(-s / .5))[:, None]; V = Q[:, None] + (V - Q[:, None]) * (1 + f[..., None]); L.V = V.reshape(-1, 3)
    P_ = V; du = np.roll(P_[:, :-1], -1, 1) - np.roll(P_[:, :-1], 1, 1); du = np.concatenate([du, du[:, :1]], 1); dv = np.gradient(P_, axis=0); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); g = ((P_ - Q[:, None]) * N).sum(2, keepdims=True); L.N = (N * np.where(g < 0, -1, 1)).reshape(-1, 3); L.T = sua_chieu(L.V, L.N, L.T); L.nhe = None; return L, Q


# ------------------------------------------------------------------ các loài
def ficus(h, ban, seed, than=4, la=330, cao0=.35, dl=.085, m='la-dam', goc=(0, 0, 0), kl=2):
    """Bụi ficus trong chậu: vài thân mảnh, lá bầu dục xanh đậm dày ở trên."""
    C = Cay(seed); g = np.asarray(goc, float); r = C.r
    for i in range(than):
        a = i * 2 * math.pi / than + r.uniform(-.5, .5); d = np.array([math.cos(a) * .16, math.sin(a) * .16, 1.]); P = C.nhanh(g + [math.cos(a) * .025, math.sin(a) * .025, 0], d, h * r.uniform(.80, .98), .012, .0045, 7, .22, .05, 6); nh = 7
        for j in range(nh):
            t = cao0 + (1 - cao0) * (j + r.uniform(.2, .8)) / nh; q = t * (len(P) - 1); k = min(int(q), len(P) - 2); p = P[k] + (P[k + 1] - P[k]) * (q - k); b = j * 2.4 + a + r.uniform(-.4, .4); dd = huong(np.array(b), np.array(math.radians(r.uniform(35, 62)))); l = ban * r.uniform(.55, 1.05) * (1.12 - .55 * t); R = C.nhanh(p, dd, l, .005, .0022, 3, .25, .35, 4); C.cum(R, max(4, int(la / than / nh * r.uniform(.8, 1.2))), 1., (35, 80), .22)
        C.cum(P[-3:], int(la / than / 8), 1., (30, 70), .1)
    M = la_mau(dl, dl * .43, 'bau', kl, .18, 26, 6); return C.ra(M, m, la_min(M, dl * .43) if kl < 3 else None)
def la_xoe_that(n, dai, rong, seed, ng=(6, 78), dang='mac', cong=42., k=4, m='la-non', z=0., r0=.006, gap=.30):
    """Khóm lá mọc xoè từ gốc (dứa cảnh, huyết dụ, lan chi)."""
    r = np.random.default_rng(seed); i = np.arange(n); a = i * 2.39996 + r.uniform(-.22, .22, n); t = (i + .5) / n; g = np.radians(ng[0] + (ng[1] - ng[0]) * t ** .8 + r.uniform(-6, 6, n)); H = huong(a, g); P = np.stack([np.cos(a) * r0, np.sin(a) * r0, z + .012 * (1 - t)], 1); U = -np.stack([np.cos(a), np.sin(a), 0 * a], 1) + np.array([0, 0, .9]); L = []
    for b in range(3):                          # ba độ cong khác nhau cho đỡ đều
        c = i % 3 == b; L.append(rai_la(la_mau(dai, rong, dang, k, gap, cong * (.6 + .4 * b), 6), P[c], H[c], U[c], (r.uniform(.72, 1.1, n) * (1.05 - .25 * t))[c], m, r.uniform(0, 1, n)[c]))
    return L
def _doc_nhat(L):
    """Mọi đỉnh của một loạt Phan."""
    return np.concatenate([p.V for p in phang(L)])
def ne(r, dung, a, g, tranh):
    """Dựng một tàu lá theo hướng `a`, độ ngả `g`. Vướng tường hay tủ (tranh(V) sai) thì xoay dần về phía thoáng và dựng đứng lên, lấy thế ít đổi nhất. Dãy số ngẫu nhiên đi tiếp y như khi không vướng."""
    st = r.bit_generator.state; L = dung(a, g)
    if tranh is None or tranh(_doc_nhat(L)): return L
    cuoi = r.bit_generator.state
    for da, kg in sorted(((s * d, k) for d in range(0, 133, 12) for s in (1, -1) for k in (1., .85, .7, .55, .4, .25, .1)), key=lambda q: abs(q[0]) / 60 + 1.5 * (1 - q[1])):
        r.bit_generator.state = st; L = dung(a + math.radians(da), g * kg)
        if tranh(_doc_nhat(L)): break
    r.bit_generator.state = cuoi; return L
def gac_vanh(L, H, R, day, e=.0025):
    """Lá mọc từ giữa chậu gác lên vành chứ không đâm qua thành: lá nào cắt thành chậu (bán kính R, dày `day`, miệng ở z=H) thì ngóc lên quanh gốc lá tới khi vừa qua vành."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    t = np.linspace(0, 1, 13)[:, None, None]; ra = []
    for p in phang(L):
        if not p.m.startswith('la-'): ra.append(p); continue
        p = p.chep(); n = len(p.V); E = np.unique(np.sort(np.concatenate([p.T[:, :2], p.T[:, 1:], p.T[:, ::2]]), 1), axis=0); _, lb = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)), directed=False)
        for c in range(lb.max() + 1):
            i = np.where(lb == c)[0]; F = np.searchsorted(i, E[lb[E[:, 0]] == c]); g = p.V[i[0]]; V = p.V[i] - g; u = V[np.argmax((V ** 2).sum(1))] * [1, 1, 0]; u = u / max(np.linalg.norm(u), 1e-9); k = np.array([-u[1], u[0], 0.])
            for do in range(0, 80, 2):
                q, s = math.cos(math.radians(do)), math.sin(math.radians(do)); xo = lambda W: (W @ u * q - W[:, 2] * s)[:, None] * u + (W @ k)[:, None] * k + (W @ u * s + W[:, 2] * q)[:, None] * [0, 0, 1.]; W = xo(V) + g; Q = W[F[:, 0]] * (1 - t) + W[F[:, 1]] * t; rr = np.hypot(Q[..., 0], Q[..., 1]); vt = (rr > R - day - .002) & (rr < R + .002)
                if not (Q[..., 2][vt] < H + e).any(): break
            p.V[i] = W; p.N[i] = xo(p.N[i])
        ra.append(p)
    return ra
def vat_vanh(L, H, R, day, z0, e=.004):
    """Tàu ráng mềm mọc trong chậu vắt qua vành: chỗ nào thấp hơn đường gác (từ mặt đất lên mép trong, ngang qua vành, rồi rủ dần ra ngoài) thì được nâng lên đường ấy."""
    r1, r2 = .70 * (R - day), 1.35 * R; ra = []
    for p in phang(L):
        p = p.chep(); r = np.hypot(p.V[:, 0], p.V[:, 1]); h = H + e - np.clip((r1 - r) / r1, 0, 1) * (H + e - z0) - np.maximum(r - r2, 0) * .8 + (.006 * p.sac if p.sac is not None else 0.); d = p.V[:, 2] - h; p.V[:, 2] = h + .5 * (d + np.sqrt(d * d + .003 ** 2)); 
        if p.m.startswith('la-'):
            g = np.cross(p.V[p.T[:, 1]] - p.V[p.T[:, 0]], p.V[p.T[:, 2]] - p.V[p.T[:, 0]]); N = np.zeros_like(p.V); [np.add.at(N, p.T[:, j], g) for j in range(3)]; q = np.linalg.norm(N, axis=1, keepdims=True); p.N = np.where(q > 1e-14, N / np.maximum(q, 1e-14), p.N)
        ra.append(p)
    return ra
def cau_kieng(n, dai, seed, z=0., m='la-cay', la=17, ng=(8, 62), rong=.022, tranh=None):
    """Cây cau cảnh: tàu lá lông chim, cuống mảnh, mỗi tàu hai hàng lá chét."""
    r = np.random.default_rng(seed); L = []; mau = la_mau(1., rong / (dai * .30), 'mac', 2, .25, 34, 4)
    for i in range(n):
        a = i * 2.39996 + r.uniform(-.3, .3); t = (i + .5) / n; g = math.radians(ng[0] + (ng[1] - ng[0]) * t + r.uniform(-5, 5)); l = dai * r.uniform(.78, 1.08); u = np.linspace(0, 1, 9); sac = r.uniform()
        def tau(a, g_, g=g, l=l, sac=sac, t=t):
            PP, HH, UU, SS, QQ = [], [], [], [], []; gg = (g + np.radians(50) * u ** 1.6 * (.55 + .6 * t)) * (g_ / g); d = np.stack([np.cos(a) * np.sin(gg), np.sin(a) * np.sin(gg), np.cos(gg)], 1); P = np.concatenate([[[math.cos(a) * .02, math.sin(a) * .02, z]], [[math.cos(a) * .02, math.sin(a) * .02, z]] + np.cumsum((d[1:] + d[:-1]) / 2 * l / 8, 0)]); s = np.array([-math.sin(a), math.cos(a), 0])
            for j in range(la):
                q = .34 + .66 * j / (la - 1); x = q * 8; k = min(int(x), 7); p = P[k] + (P[k + 1] - P[k]) * (x - k); dd = chuan(P[k + 1] - P[k]); up = np.cross(s, dd); up = up if up[2] > 0 else -up; e = math.sin(math.pi * (.16 + .80 * (j / (la - 1)))) ** .7
                for v in (-1, 1): h = dd * math.cos(math.radians(52 - 22 * q)) + s * v * math.sin(math.radians(52 - 22 * q)) + up * .22; PP.append(p); HH.append(h + r.normal(0, .05, 3)); UU.append(up + s * v * .25); SS.append(l * .30 * e * r.uniform(.9, 1.1)); QQ.append(np.clip(sac + r.uniform(-.15, .15), 0, 1))
            PP.append(P[-1]); HH.append(P[-1] - P[-2]); UU.append((0, 0, 1.)); SS.append(l * .16); QQ.append(sac); return [ong(P, np.linspace(.0062, .0016, 9), 'cuong-la', n=4, uv=.3, nap=False), rai_la(mau, PP, HH, UU, SS, m, QQ)]
        L += ne(r, tau, a, g, tranh)
    return L
def thien_dieu(n, h, seed, z=0., m='la-cay', rong=.21, dl=.62, ng=(5, 36), tranh=None):
    """Thiên điểu: cuống dài đứng, phiến lá to có gân ngang, vài đường rách."""
    r = np.random.default_rng(seed); L = []
    for i in range(n):
        a = i * 2.39996 + .4 + r.uniform(-.2, .2); t = (i + .5) / n; g = math.radians(ng[0] + (ng[1] - ng[0]) * t + r.uniform(-3, 3)); l = (h - dl * .85) * r.uniform(.78, 1.) * (1 - .22 * t); k1, k2 = r.uniform(.85, 1.1), r.uniform(.9, 1.1)
        def tau(a, g, l=l, t=t, k1=k1, k2=k2): d = huong(np.array(a), np.array(g)); p0 = np.array([math.cos(a) * .025, math.sin(a) * .025, z]); P = np.array([p0 + d * l * q + np.array([math.cos(a), math.sin(a), 0]) * .05 * q * q for q in np.linspace(0, 1, 5)]); return [ong(P, np.linspace(.0105, .0062, 5), 'cuong-la', n=6, uv=.3, nap=False), la_to(P[-1], chuan(P[-1] - P[-2] + np.array([math.cos(a), math.sin(a), 0]) * .10), np.array([-math.cos(a), -math.sin(a), .55]), dl * k1, rong * k2, m, r, cong=30 + 22 * t)]
        L += ne(r, tau, a, g, tranh)
    return L
def la_to(p, d, u, dai, rong, m, r, cong=35, k=8, rach=.35, dang='chuoi', gap=.30):
    """Một phiến lá lớn (chuối, thiên điểu): nhiều dải ngang, có chỗ rách tới gần sống."""
    y, z, g = _uon(np.linspace(0, 1, k + 1), dai, cong, 4); f = DANG[dang]; V = []; U = []; T = []
    for v in (-1, 1):
        o = r.uniform(0, 1, k) < rach
        for i in range(k):
            t0, t1 = i / k, (i + 1) / k; e = [(t0, i), (t1, i + 1)]; b = len(V); kh = .018 if o[i] else 0.; vs = r.uniform(-.10, .10) if o[i] else 0.
            for j, (q, n) in enumerate(e):
                w = rong / 2 * float(f(np.array(min(max(q, .012), .985)))); w *= 1 if 0 < n < k else .12; nn = np.array([-math.sin(g[n]), math.cos(g[n])]); q2 = q + (kh if j == 0 else 0); ho = gap * w + vs * w; yy = np.interp(min(q2 + .06, 1.), np.linspace(0, 1, k + 1), y) if 0 < n < k else y[n]
                V += [(0, y[n], z[n]), (v * w, yy + nn[0] * ho, z[n] + nn[1] * ho)]; U += [(.5, q), (.5 + v * .5, q)]
            T += [(b, b + 1, b + 3), (b, b + 3, b + 2)] if v > 0 else [(b, b + 3, b + 1), (b, b + 2, b + 3)]
    return rai_la((np.array(V), np.array(U), np.array(T)), [p], [d], [u], [1.], m, [r.uniform()])
def chan_vit(n, h, seed, m='la-cay', la=7, dl=.125, tan=.42):
    """Chân vịt (ngũ gia bì): cuống dài, đầu cuống 6 tới 8 lá chét xoè như bàn tay."""
    r = np.random.default_rng(seed); L = []; PP, HH, UU, SS, QQ = [], [], [], [], []
    for i in range(n):
        a = i * 2.39996 + r.uniform(-.3, .3); t = (i + .5) / n; ng = math.radians(6 + 64 * t + r.uniform(-8, 8)); d = huong(np.array(a), np.array(ng)); l = h * r.uniform(.62, 1.) * (1 - .30 * t); p0 = np.array([r.normal(0, .04), r.normal(0, .04), 0]); P = np.array([p0, p0 + d * l * .5 + [0, 0, .02], p0 + d * l]); L.append(ong(P, [.0055, .004, .003], 'cuong-la', n=3, uv=.3, nap=False)); q = la + r.integers(-1, 2); b0 = r.uniform(0, 6.3); u = chuan(d * .5 + np.array([0, 0, 1.])); x = chuan(np.cross(u, [.3, .8, .1])); y = np.cross(u, x); sac = r.uniform()
        for j in range(q): b = b0 + j * 2 * math.pi / q; PP.append(P[-1]); HH.append((x * math.cos(b) + y * math.sin(b)) + u * r.uniform(.05, .35)); UU.append(u); SS.append(r.uniform(.72, 1.12)); QQ.append(np.clip(sac + r.uniform(-.12, .12), 0, 1))
    M = la_mau(dl, dl * .34, 'trung', 2, .22, 34, 4); L.append(rai_la(M, PP, HH, UU, SS, m, QQ, None, la_min(M, dl * .34, 'trung'))); return L
def rang(n, dai, seed, m='la-non', la=12, z=0., ng=(12, 84), kl=2):
    """Dương xỉ: tàu lá nhỏ cong rủ, lá chét ngắn dần về ngọn."""
    r = np.random.default_rng(seed); L = []; PP, HH, UU, SS, QQ = [], [], [], [], []
    for i in range(n):
        a = i * 2.39996 + r.uniform(-.3, .3); t = (i + .5) / n; g = math.radians(ng[0] + (ng[1] - ng[0]) * t); l = dai * r.uniform(.75, 1.1); u = np.linspace(0, 1, 6); gg = g + np.radians(62) * u ** 1.4; d = np.stack([np.cos(a) * np.sin(gg), np.sin(a) * np.sin(gg), np.cos(gg)], 1); P = np.concatenate([[[0, 0, z]], [0, 0, z] + np.cumsum((d[1:] + d[:-1]) / 2 * l / 5, 0)]); L.append(ong(P, np.linspace(.0022, .0008, 6), 'cuong-la', n=3, uv=.2, nap=False)); s = np.array([-math.sin(a), math.cos(a), 0]); sac = r.uniform()
        for j in range(la):
            q = .14 + .86 * j / la; x = q * 5; k = min(int(x), 4); p = P[k] + (P[k + 1] - P[k]) * (x - k); dd = chuan(P[k + 1] - P[k]); up = np.cross(s, dd); up = up if up[2] > 0 else -up; e = l * .26 * (1 - q) ** .6 + l * .03
            for v in (-1, 1): PP.append(p); HH.append(s * v + dd * .35 + up * .1); UU.append(up); SS.append(e); QQ.append(np.clip(sac + r.uniform(-.1, .1), 0, 1))
    L.append(rai_la(la_mau(1., .30, 'bau', kl, .2, 25, 5), PP, HH, UU, SS, m, QQ)); return L
def chuoi(n, h, seed, m='la-chuoi', dl=1.25, rong=.36):
    """Chuối cảnh: thân giả, lá lớn rách dải."""
    r = np.random.default_rng(seed); L = [than_cay([(0, 0, 0), (.02, 0, h * .20), (.03, .02, h * .40)], .070, .045, 'cuong-la', 9, seed, .05, .2, .2)[0]]
    for i in range(n): a = i * 2.39996 + r.uniform(-.3, .3); t = (i + .5) / n; g = math.radians(8 + 46 * t + r.uniform(-5, 5)); d = huong(np.array(a), np.array(g)); p0 = np.array([.03, .02, h * .36]); l = h * .30 * r.uniform(.8, 1.1); P = np.array([p0, p0 + d * l * .5, p0 + d * l]); L.append(ong(P, [.026, .017, .012], 'cuong-la', n=6, uv=.3, nap=False)); L.append(la_to(P[-1], chuan(d + np.array([math.cos(a), math.sin(a), 0]) * .12), np.array([-math.cos(a), -math.sin(a), .5]), dl * r.uniform(.8, 1.1), rong * r.uniform(.85, 1.1), m, r, cong=48 + 35 * t, k=12, rach=.5))
    return L
def xe_thuy(n, dai, seed, m='la-dam', cuong=.45, k=7, tranh=None):
    """Trầu bà lá xẻ: phiến chia thuỳ hai bên sống."""
    r = np.random.default_rng(seed); L = []
    for i in range(n):
        a = i * 2.39996 + r.uniform(-.3, .3); t = (i + .5) / n; g = math.radians(12 + 58 * t + r.uniform(-6, 6)); l = cuong * r.uniform(.75, 1.1); D = dai * r.uniform(.8, 1.1); y, z, gg = _uon(np.linspace(0, 1, 13), D, 55, 0); V = []; U = []; T = []; q = np.linspace(0, 1, 13)
        for j in range(12): b = len(V); w0, w1 = [D * .020 * (1 - .6 * q[jj]) for jj in (j, j + 1)]; V += [(-w0, y[j], z[j]), (w0, y[j], z[j]), (-w1, y[j + 1], z[j + 1]), (w1, y[j + 1], z[j + 1])]; U += [(.46, q[j]), (.54, q[j]), (.46, q[j + 1]), (.54, q[j + 1])]; T += [(b, b + 1, b + 3), (b, b + 3, b + 2)]
        for v in (-1, 1):
            for j in range(k):
                s = .04 + .84 * j / (k - 1); yy, zz = np.interp(s, q, y), np.interp(s, q, z); w = D * .46 * math.sin(math.pi * (.20 + .72 * s)) ** .8; b = len(V); e = D * .046; go = math.radians(118 - 88 * s); dx, dy = math.sin(go) * v, math.cos(go) * -1 if False else math.cos(go); dy = -math.cos(math.radians(60 + 88 * s)); tx_, ty_ = -dy, dx * 1.; h = .16 * w
                V += [(0, yy - e * .8, zz), (0, yy + e * .8, zz), (dx * w * .55 - v * 0, yy + dy * w * .55 - e, zz + h), (dx * w * .55, yy + dy * w * .55 + e, zz + h), (dx * w, yy + dy * w, zz + h * .6)]; U += [(.5, s), (.5, s + .05), (.5 + v * .3, s), (.5 + v * .3, s + .07), (.5 + v * .5, s + .04)]; T += [(b, b + 2, b + 3), (b, b + 3, b + 1), (b + 2, b + 4, b + 3)] if v > 0 else [(b, b + 3, b + 2), (b, b + 1, b + 3), (b + 2, b + 3, b + 4)]
        W = (np.array(V), np.array(U), np.array(T)); sac = r.uniform()
        def tau(a, g, l=l, W=W, sac=sac): d = huong(np.array(a), np.array(g)); P = np.array([[0, 0, 0], d * l * .55 + [0, 0, .03], d * l]); return [ong(P, [.008, .006, .005], 'cuong-la', n=4, uv=.3, nap=False), rai_la(W, [P[-1]], [chuan(d + np.array([math.cos(a), math.sin(a), -.15]) * .5)], [np.array([0, 0, 1.]) - d * .2], [1.], m, [sac])]
        L += ne(r, tau, a, g, tranh)
    return L
def co_la(n, dai, seed, m='la-co', rong=.010, ban=.05, kl=3):
    """Khóm cỏ lan chi, mạch môn viền lối đi."""
    r = np.random.default_rng(seed); a = np.arange(n) * 2.39996; t = (np.arange(n) + .5) / n; g = np.radians(6 + 62 * t + r.uniform(-8, 8, n)); H = huong(a, g); P = np.stack([np.cos(a) * ban * t, np.sin(a) * ban * t, 0 * a], 1); U = -np.stack([np.cos(a), np.sin(a), 0 * a], 1) + np.array([0, 0, .7])
    return [rai_la(la_mau(dai, rong, 'dai', kl, .35, 78, 0), P, H, U, r.uniform(.65, 1.1, n), m, r.uniform(0, 1, n))]
def tre(n, h, seed, m='la-tre', ban=.35, la=26, dl=.13):
    """Khóm trúc: thân có đốt, lá mảnh thành chùm ở nửa trên."""
    r = np.random.default_rng(seed); L = []; PP, HH, UU, SS, QQ = [], [], [], [], []
    for i in range(n):
        a = r.uniform(0, 6.3); q = ban * r.uniform(.1, 1) ** .6; b = np.array([math.cos(a) * q, math.sin(a) * q, 0]); d = np.array([math.cos(a) * r.uniform(.02, .12), math.sin(a) * r.uniform(.02, .12), 1]); H = h * r.uniform(.72, 1.05); K = 7; P = np.array([b + d * H * s + np.array([math.cos(a), math.sin(a), 0]) * .12 * H * s ** 3 for s in np.linspace(0, 1, K)]); rr = r.uniform(.008, .013); L.append(ong(P, np.linspace(rr, rr * .4, K), 'than-tre', n=5, uv=.3, nap=False))
        for j in range(la): s = r.uniform(.30, 1.); x = s * (K - 1); k = min(int(x), K - 2); p = P[k] + (P[k + 1] - P[k]) * (x - k); c = r.uniform(0, 6.3); o = np.array([math.cos(c), math.sin(c), 0]) * r.uniform(.03, .22) + np.array([0, 0, r.uniform(-.05, .1)]); PP += [p + o] * 2; HH += [o * 2 + [0, 0, -.12] + r.normal(0, .12, 3), o * 1.2 + [0, 0, -.2] + r.normal(0, .16, 3)]; UU += [(0, 0, 1.)] * 2; SS += list(r.uniform(.7, 1.2, 2)); QQ += list(r.uniform(0, 1, 2))
    M = la_mau(dl, dl * .13, 'mac', 1, .2, 30, 0); L.append(rai_la(M, PP, HH, UU, SS, m, QQ, None, la_min(M, dl * .13, 'mac'))); return L
def leo_tuong(x0, x1, z0, z1, n, seed, m='la-leo', dl=.095, cao=None, kl=2):
    """Mảng trầu bà bám tường (mặt phẳng XZ tại y=0, mặt quay về -Y)."""
    r = np.random.default_rng(seed); L = []; PP, HH, UU, SS, QQ = [], [], [], [], []
    day = [(r.uniform(x0, x1), z0) for _ in range(max(3, int((x1 - x0) / .35)))]
    for x, z in day:
        P = [np.array([x, -.012, z])]; H = (cao(x) if cao else z1) - z0; k = 9; w = r.uniform(-.5, .5)
        for j in range(k): P.append(P[-1] + np.array([r.normal(w * .25, .5) * H / k * .7, 0, H / k * r.uniform(.8, 1.2)])); P[-1][1] = -.012 - r.uniform(0, .02)
        P = np.array(P); L.append(ong(muot(P, 2), np.linspace(.006, .002, 2 * k + 1), 'cuong-la', n=3, uv=.3, nap=False)); q = int(n / len(day))
        for j in range(q): s = r.uniform(0, 1) ** .85; x_ = s * k; i = min(int(x_), k - 1); p = P[i] + (P[i + 1] - P[i]) * (x_ - i) + np.array([r.normal(0, .10), -r.uniform(.01, .06), r.normal(0, .06)]); PP.append(p); HH.append((r.normal(0, .8), -.45, -1. + r.normal(0, .4))); UU.append((r.normal(0, .25), -1, .35)); SS.append(r.uniform(.6, 1.25)); QQ.append(r.uniform())
    M = la_mau(dl, dl * .74, 'tim', kl, .16, 30, 0); L.append(rai_la(M, PP, HH, UU, SS, m, QQ, None, la_min(M, dl * .74, 'tim') if kl < 3 else None)); return L


# ------------------------------------------------------------------ cây lớn ngoài sân
def cay_lon(than, tan, seed, m='la-cay', dl=.11, la=9, k=2, mv='vo-cay', dang='bau', ty=.46):
    """Cây to: than = [(đường, r gốc, r ngọn)], tan = [(tâm, bán kính, số cành con)]; cành con mọc từ thân gần nhất, lá dày ở nửa ngoài."""
    C = Cay(seed); r = C.r; Q = []
    for i, (P, r0, r1) in enumerate(than): t, q = than_cay(P, r0, r1, mv, 18 if r0 > .06 else 12, seed + i, .16, .30, .07 if r0 > .06 else .10); C.go.append(t); R = np.linspace(r0, r1, len(q)); Q += [(p, a) for p, a in zip(q[len(q) // 3:], R[len(q) // 3:])]
    X = np.array([p for p, _ in Q]); Ra = np.array([a for _, a in Q])
    for c, R, n in tan:
        c, R = np.asarray(c, float), np.asarray(R, float)
        for i in range(n):
            a = i * 2.39996 + r.uniform(-.3, .3); z = 1 - 2 * (i + .5) / n; s = math.sqrt(max(0, 1 - z * z)); d = np.array([s * math.cos(a), s * math.sin(a), z]); e = c + d * R * r.uniform(.55, 1.); w = np.linalg.norm(X - (e - [0, 0, .35]), axis=1) + .8 * np.maximum(0, X[:, 2] - e[2]); j = int(np.argmin(w)); o = X[j]; v = e - o; l = np.linalg.norm(v); ra = min(Ra[j] * .55, .010 + .012 * l); P = np.array([o + v * t + np.array([0, 0, 1.]) * .16 * l * math.sin(math.pi * t) * .6 + r.normal(0, .014 * l, 3) * (0 < t < 1) for t in np.linspace(0, 1, 6)]); C.go.append(ong(muot(P, 2), np.linspace(ra, .0035, 11), 'vo-cay-nho', n=5, uv=.4, nap=False, sai=.0036)); C.cum(P, la, 1., (35, 85), .42)
            for b in range(2): t = r.uniform(.45, .85); p = P[0] + v * t + np.array([0, 0, 1.]) * .16 * l * math.sin(math.pi * t) * .6; h = chuan(d + r.normal(0, .6, 3)); K = np.array([p, p + h * .16 * max(.8, R.min()), p + h * .32 * max(.8, R.min()) + [0, 0, -.02]]); C.go.append(ong(K, [.0055, .0035, .002], 'vo-cay-nho', n=4, uv=.4, nap=False, sai=.0036)); C.cum(K, max(4, la // 2 + 1), 1., (30, 80), .3)
    M = la_mau(dl, dl * ty, dang, k, .18, 26, 5); return C.ra(M, m, la_min(M, dl * ty, dang) if k < 3 else None)
