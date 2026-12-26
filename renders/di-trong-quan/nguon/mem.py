# -*- coding: utf-8 -*-
"""Đồ mềm: gối, nệm, vỏ ghế bọc vải. Gối tính bằng mô phỏng vải thật của Blender (áp suất trong ruột gối), kết quả giữ ở thư mục TEX
để lần sau khỏi tính lại. Nệm và vỏ ghế dựng theo tham số, thêm nếp nhăn nhỏ, đường may, viền."""
import math, os
import numpy as np
from luoi import *
KHO = os.path.join(os.environ.get('TEX', '/tmp/tex'), 'mem')


def _phap(V, T):
    N = np.zeros_like(V); g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    for i in range(3): np.add.at(N, T[:, i], g)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
def nhieu3(P, seed, tan=1., ct=3):
    """Nhiễu trơn 3 chiều (tổng sóng), trả giá trị khoảng -1..1."""
    r = np.random.default_rng(seed); s = np.zeros(len(P)); a = 1.; t = 0
    for o in range(ct):
        for _ in range(4): d = r.normal(0, 1, 3); d /= np.linalg.norm(d); s += a * np.sin(P @ d * tan * 2 ** o * r.uniform(.7, 1.4) * 6.28 + r.uniform(0, 6.28)); t += a
        a *= .55
    return s / t * 2


# ------------------------------------------------------------------ gối: mô phỏng vải
def _vai(V, T, khung, ap=4., cung=15., uon=.4, co=0., ghim=None, tl=(0, 0, 0)):
    """Chạy vải của Blender. V, T: lưới kín; ap: áp suất; ghim: trọng số ghim từng đỉnh. Trả vị trí đỉnh."""
    import bpy
    sc = bpy.data.scenes.new('vai'); cu = bpy.context.window.scene if bpy.context.window else None
    me = bpy.data.meshes.new('vai'); me.from_pydata([tuple(v) for v in V], [], [tuple(t) for t in T]); ob = bpy.data.objects.new('vai', me); sc.collection.objects.link(ob); sc.gravity = tl; sc.use_gravity = any(tl); sc.frame_start = 1; sc.frame_end = khung
    m = ob.modifiers.new('c', 'CLOTH'); s = m.settings; s.quality = 7; s.mass = .25; s.tension_stiffness = s.compression_stiffness = cung; s.shear_stiffness = cung * .5; s.bending_stiffness = uon; s.air_damping = 2.; s.tension_damping = s.compression_damping = 8; s.shear_damping = 6; s.bending_damping = 1.; s.use_pressure = ap > 0; s.uniform_pressure_force = ap; s.shrink_min = co; m.collision_settings.use_collision = False; m.point_cache.frame_start = 1; m.point_cache.frame_end = khung
    if ghim is not None:
        g = ob.vertex_groups.new(name='g')
        for i, w in enumerate(ghim):
            if w > 0: g.add([i], float(w), 'REPLACE')
        s.vertex_group_mass = 'g'; s.pin_stiffness = 1.
    if bpy.context.window: bpy.context.window.scene = sc
    vl = sc.view_layers[0]
    for f in range(1, khung + 1): sc.frame_set(f)
    dg = vl.depsgraph; dg.update(); e = ob.evaluated_get(dg); q = e.data; R = np.empty(len(q.vertices) * 3, np.float32); q.vertices.foreach_get('co', R); R = R.reshape(-1, 3).astype(float)
    if cu: bpy.context.window.scene = cu
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); bpy.data.scenes.remove(sc); return R
def goi_vai(w, h, m, seed=0, day=4., n=26, dep=.0, vien=True, uv=.5, lun=0.):
    """Gối tựa w x h: hai mảnh vải may mép, phồng lên, có nếp ở góc. Đứng trong mặt phẳng XZ, tâm ở gốc, mặt trước là -Y.
    lun: võng xuống dưới sức nặng (0..1)."""
    os.makedirs(KHO, exist_ok=True); ten = os.path.join(KHO, 'goi-%d-%d-%d-%d-%d-%d.npz' % (w * 1000, h * 1000, seed, day * 100, n, lun * 100)); a = np.linspace(-1, 1, n + 1); A, B = np.meshgrid(a, a); K = (n + 1) ** 2; bien_ = (np.abs(A) > .999) | (np.abs(B) > .999); bien_ = bien_.ravel(); ax = np.arange(K); sau = np.full(K, -1); trong = np.where(~bien_)[0]; sau[trong] = K + np.arange(len(trong)); sau[bien_] = ax[bien_]; T1 = luoi_o(n, n); alt = (np.arange(len(T1)) // 2 + np.arange(len(T1)) // 2 // n) % 2 == 1
    i, j = np.meshgrid(np.arange(n), np.arange(n)); q = (j * (n + 1) + i).ravel(); le = ((i + j) % 2).ravel().astype(bool); b_, c_, d_ = q + 1, q + n + 1, q + n + 2; T1 = np.concatenate([np.stack([np.where(le, q, q), np.where(le, b_, b_), np.where(le, d_, c_)], 1), np.stack([np.where(le, q, b_), np.where(le, d_, d_), np.where(le, c_, c_)], 1)]); T2 = sau[T1][:, ::-1]; TT = np.concatenate([T1, T2])
    if os.path.exists(ten): V = np.load(ten)['V']
    else:
        r = np.random.default_rng(seed + 77); k = 1.09; X, Z = A.ravel() * w / 2 * k, B.ravel() * h / 2 * k; f = np.maximum(0, (1 - A ** 2) * (1 - B ** 2)).ravel() ** .5 * .022 * (1 + .25 * r.normal(0, 1, K)); V = np.stack([X, -f, Z], 1); V2 = np.stack([X, f, Z], 1)[trong]; V = _vai(np.concatenate([V, V2]), TT, 46, ap=day, cung=14, uon=.25, tl=(0, 0, -9.8 * lun) if lun else (0, 0, 0), ghim=(np.concatenate([(np.abs(Z) > h / 2 * k * .97) * (Z < 0) * .6, np.zeros(len(trong))]) if lun else None))
        V -= (V.max(0) + V.min(0)) / 2; V *= np.array([w / np.ptp(V[:, 0]), 1, h / np.ptp(V[:, 2])]); np.savez_compressed(ten, V=V.astype(np.float32))
    V = V.astype(float); N = _phap(V, sua_ngoai(V, TT)); TT = sua_ngoai(V, TT); U = np.concatenate([np.stack([A.ravel() * w / 2, B.ravel() * h / 2], 1), np.stack([A.ravel() * w / 2 + .37, B.ravel() * h / 2 + .21], 1)[trong]]) / uv; L = [Phan(V, N, U, TT, m)]
    if vien:                                    # sợi viền chạy quanh mép
        vong = np.concatenate([ax.reshape(n + 1, n + 1)[0, :-1], ax.reshape(n + 1, n + 1)[:-1, -1], ax.reshape(n + 1, n + 1)[-1, :0:-1], ax.reshape(n + 1, n + 1)[:0:-1, 0]]); P = V[vong] * np.array([1.004, 1, 1.004]); P = .5 * P + .25 * (np.roll(P, 1, 0) + np.roll(P, -1, 0)); L.append(mong(ong(P, .0028, m, n=5, kin=True, uv=.5)))
    return L
def sua_ngoai(V, T):
    """Mọi tam giác quay mặt ra ngoài so với tâm khối."""
    c = V.mean(0); g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); T = T.copy()
    if ((V[T].mean(1) - c) * g).sum() < 0: T = T[:, ::-1]
    return T


# ------------------------------------------------------------------ nệm hộp có viền và đường may
def nem(w, d, h, m, r=.035, phong=.012, seed=0, o=.028, nep=.0016, vien=.0042, uv=.5, vien_m=None, duoi=True, cat=0, bo=''):
    """Nệm hộp w x d x h, tâm ở gốc: mặt phồng, góc bo, sợi viền ở mép trên và mép dưới, nếp nhăn nhỏ gần đường may.
    cat: số múi chia theo bề ngang bằng đường may lõm."""
    L = [hop_tron(w, d, h, r, m, seg=3, phong=phong, uv=uv, chia=o, bo=bo)]; p = L[0]; V, N = p.V, p.N; q = nhieu3(V * np.array([1, 1, 2.]), seed + 1, 5.5, 3); mep = np.exp(-np.maximum(0, h / 2 - np.abs(V[:, 2])) / .02) ; e = np.minimum(w / 2 - np.abs(V[:, 0]), d / 2 - np.abs(V[:, 1])); gan = np.exp(-np.maximum(e, 0) / .06); V += N * (nep * q * (.35 + 1.3 * gan))[:, None]
    if cat:
        for i in range(1, cat): x = -w / 2 + w * i / cat; V -= N * (.007 * np.exp(-((V[:, 0] - x) / .006) ** 2) + .004 * np.exp(-((V[:, 0] - x) / .022) ** 2))[:, None]
    p.N = N = _phap_han(V, p.T, N)
    if vien:
        for s in ((1, -1) if duoi else (1,)):
            P = bo_goc(w - .004, d - .004, r + .004, 6); P = np.concatenate([P, P[:1]]); Q = []
            for i in range(len(P) - 1): k = max(1, int(np.linalg.norm(P[i + 1] - P[i]) / .06)); Q += [P[i] + (P[i + 1] - P[i]) * t / k for t in range(k)]
            Q = np.array(Q); z = s * (h / 2 - r * .42); L.append(mong(ong(np.concatenate([Q, np.full((len(Q), 1), z)], 1), vien, vien_m or m, n=6, kin=True, uv=.5)))
    return L
def _phap_han(V, T, N0):
    """Pháp tuyến trơn qua cả chỗ đỉnh trùng vị trí (các mảnh ghép mép)."""
    k = np.round(V / 2e-5).astype(np.int64); _, i = np.unique(k, axis=0, return_inverse=True); i = i.ravel(); g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros((i.max() + 1, 3))
    for j in range(3): np.add.at(N, i[T[:, j]], g)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); N = N[i]; s = (N * N0).sum(1); N[s < 0] *= -1; return N


def mat_hang(truc, W, R0, R1, g, nu=26, n=30):
    """Mặt vỏ có góc bo thật. truc: đường giữa (y, z), W: nửa bề ngang tại từng điểm, R0 R1: bán kính góc ở đầu và cuối.
    g(s, y, z, t) -> (y, z): cong thêm theo s = x / W (-1..1), t là phần đường đã đi (0..1). Trả lưới điểm và pháp tuyến."""
    P = muot(np.c_[np.asarray(truc, float), np.asarray(W, float)], 12); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]); D = d[-1]; a = np.linspace(0, math.pi / 2, 10); s = np.concatenate([R0 * (1 - np.cos(a)), np.linspace(R0, D - R1, n)[1:-1], D - R1 + R1 * np.sin(a)]); c = np.concatenate([R0 * (1 - np.sin(a)), np.zeros(n - 2), R1 * (1 - np.cos(a))]); s[0] += 1e-6; s[-1] -= 1e-6
    def h(x, q): y, z, w = [np.interp(q, d, P[:, i]) for i in range(3)]; yy, zz = g(x / w, y, z, q / D); return np.array([x, yy, zz])
    A = np.zeros((len(s), nu + 1, 3)); N = np.zeros_like(A); e = 2e-3
    for i, q in enumerate(s):
        w = np.interp(q, d, P[:, 2]) - c[i]
        for j, k in enumerate(np.linspace(-1, 1, nu + 1)): x = w * k; A[i, j] = h(x, q); N[i, j] = np.cross(h(x + e, q) - h(x - e, q), h(x, min(q + e, D)) - h(x, max(q - e, 0)))
    return A, N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)


# ------------------------------------------------------------------ vỏ ghế bọc: mặt tham số dày, viền tròn, đường may
def vo_boc(f, nu, nv, day, m, uv=.5, m2=None, nep=.0014, seed=0, may=(), may2=(), vien=None, lat=False, vm=None):
    """Như vo_day nhưng mịn, mép tròn 5 điểm, có nếp vải và đường may lõm. may: các u (0..1) có đường may dọc; may2: các v."""
    if isinstance(f, tuple): P, N = f; nu, nv = P.shape[1] - 1, P.shape[0] - 1
    u = np.linspace(0, 1, nu + 1); v = np.linspace(0, 1, nv + 1)
    if not isinstance(f, tuple): P = np.array([[f(a, b) for a in u] for b in v], float); du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    if lat: N = -N
    D = np.array([[(day(a, b) if callable(day) else day) for a in u] for b in v]); lu = np.concatenate([np.zeros((nv + 1, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); lv = np.concatenate([np.zeros((1, nu + 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)], 0); lu = lu - lu[:, -1:] / 2; U = np.stack([lu, lv], 2) / uv; k = (nu + 1) * (nv + 1); A_, B_ = np.meshgrid(u, v)
    e = np.minimum(np.minimum(A_, 1 - A_) * lu.max() * 2, np.minimum(B_, 1 - B_) * lv.max()); ra = []; q = nhieu3(P.reshape(-1, 3), seed, 5., 3).reshape(nv + 1, nu + 1) * nep * (.5 + np.exp(-e / .05))
    lom = np.zeros_like(q)
    for s in may: x = np.abs(A_ - s) * lu.max() * 2; lom += .0045 * np.exp(-(x / .0045) ** 2) + .0030 * np.exp(-(x / .016) ** 2)
    for s in may2: x = np.abs(B_ - s) * lv.max(); lom += .0045 * np.exp(-(x / .0045) ** 2) + .0030 * np.exp(-(x / .016) ** 2)
    P1 = P + N * (q - lom)[..., None]; Q1 = P - N * (D + q * .8 - lom * .6)[..., None]; T = luoi_o(nu, nv); idx = np.arange(k).reshape(nv + 1, nu + 1); vong = np.concatenate([idx[0, :-1], idx[:-1, -1], idx[-1, :0:-1], idx[:0:-1, 0]]); Pp = P1.reshape(-1, 3)[vong]; Qq = Q1.reshape(-1, 3)[vong]; Nn = N.reshape(-1, 3)[vong]; K = len(vong); tt = np.roll(Pp, -1, 0) - np.roll(Pp, 1, 0); tt /= np.maximum(np.linalg.norm(tt, axis=1, keepdims=True), 1e-9); ng = np.cross(tt, Nn)
    if ((Pp - Pp.mean(0)) * ng).sum() < 0: ng = -ng
    R = np.linalg.norm(Pp - Qq, axis=1, keepdims=True) / 2; C = (Pp + Qq) / 2; V = [Pp]; NN = [Nn]; g = np.linspace(0, math.pi, 6)[1:-1]
    for a in g: V.append(C + Nn * R * math.cos(a) + ng * R * math.sin(a) * .95); NN.append(Nn * math.cos(a) + ng * math.sin(a))
    V.append(Qq); NN.append(-Nn); UU = [U.reshape(-1, 2)[vong] + np.array([0, .02 * j]) for j in range(len(V))]; TT = []
    for j in range(len(V) - 1):
        for i in range(K): b = (i + 1) % K; TT += [(j * K + i, j * K + b, (j + 1) * K + b), (j * K + i, (j + 1) * K + b, (j + 1) * K + i)]
    V, NN, UU = np.concatenate(V), np.concatenate(NN), np.concatenate(UU); m2 = m2 or m; V1, V2 = P1.reshape(-1, 3), Q1.reshape(-1, 3); T1, T2 = sua_chieu(V1, N.reshape(-1, 3), T), sua_chieu(V2, -N.reshape(-1, 3), T); TT = sua_chieu(V, NN, np.array(TT)); VV = np.concatenate([V1, V2, V]); T0 = np.concatenate([T1, T2 + k, TT + 2 * k]); NA = _phap_han(VV, T0, np.concatenate([N.reshape(-1, 3), -N.reshape(-1, 3), NN])); ra = [Phan(V1, NA[:k], U.reshape(-1, 2), T1, m), Phan(V2, NA[k:2 * k], U.reshape(-1, 2) + .5, T2, m2), Phan(V, NA[2 * k:], UU, TT, vm or m)]
    if vien: ra.append(mong(ong(C + ng * R * .95, vien, vm or m, n=6, kin=True, uv=.5)))
    return ra
