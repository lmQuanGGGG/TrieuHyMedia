# -*- coding: utf-8 -*-
"""Đồ đạc bản nhìn gần. Quy ước như do_dac.py: món đặt ở gốc toạ độ, mặt trước hướng +Y, chân ở z=0, đơn vị mét.
Tên hàm trùng do_dac.py thì thay bản cũ."""
import math
import numpy as np
from luoi import *
from do_dac import *
from do_dac import nsp, chan_xien, tam_anh
from mem import *
from cay import *


def lam_tron(P, k=8): return muot(P, k)
def deu(P, buoc):
    """Lấy lại đường P với bước đều."""
    P = np.asarray(P, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(2, int(round(d[-1] / buoc))); s = np.linspace(0, d[-1], n + 1); return np.stack([np.interp(s, d, P[:, i]) for i in range(3)], 1)
def chan_go(a, b, r0, r1, m, giua=None):
    """Chân gỗ tiện thon, giữa hơi phình."""
    a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, 9); R = r0 + (r1 - r0) * t + (giua or 0) * np.sin(np.pi * t); return ong(a + (b - a) * t[:, None], R, m, n=14, uv=.5)
def day_cang(T, D, n, r, m, chan=2):
    """n sợi dây tròn căng từ đường T xuống đường D (cùng số điểm chia đều)."""
    T, D = deu(T, .004), deu(D, .004); a = np.linspace(.012, .988, n); g = lambda P, s: P[min(int(s * (len(P) - 1)), len(P) - 1)]
    return [ong([g(T, s), (g(T, s) + g(D, s)) / 2, g(D, s)], r, m, n=6, uv=.05, nap=False) for s in a]


# ------------------------------------------------------------------ bộ ghế ngoài sân: khung gỗ, lưng căng dây, nệm vải thô
def ghe_day(mg='go-teak', mn='vai-san', goi=True, seed=0):
    """Ghế ăn ngoài sân: vành gỗ ôm lưng liền tay, dây căng dọc, nệm có viền, gối tựa."""
    T = lam_tron([(.262, .225, .620), (.276, .06, .648), (.262, -.12, .700), (.165, -.255, .752), (0, -.290, .766), (-.165, -.255, .752), (-.262, -.12, .700), (-.276, .06, .648), (-.262, .225, .620)], 8); D = T * [.90, .90, 0] + [0, .004, .415]; L = [quet(T, .024, .034, mg, 24, 2.6, uv=.5), ong(D, .0095, mg, n=10, uv=.5)]
    k = (T[:, 1] < .19); L += day_cang(T[k], D[k], 74, .0036, 'day-thung'); k = T[:, 1] > .10
    L.append(hop(-.232, .232, -.215, .225, .372, .410, mg, r=.007, chia=.2, uv=.8, go=0)); L += [p.bien(dich(0, .0, .445)) for p in nem(.455, .435, .068, mn, .026, .012, seed, .030)]
    for s in (-1, 1): L.append(chan_go((s * .260, .212, .622), (s * .236, .236, 0), .0165, .0115, mg, .003)); L.append(chan_go((s * .186, -.252, .748), (s * .224, -.292, 0), .0145, .0110, mg, .004)); L.append(thanh_vuong((s * .236, .20, .385), (s * .222, -.23, .385), .018, .034, mg, r=.004))
    if goi: L += bien(goi_vai(.42, .36, mn, seed=seed % 3, day=3.6), dich(.01 * (seed % 3 - 1), -.178, .640) @ quay('x', 14) @ quay('z', 180 + 5 * (seed % 3 - 1)) @ quay('y', 3 * (seed % 3 - 1)))
    return L
def ghe_banh_day(mg='go-teak', mn='vai-san', seed=0):
    """Ghế bành ngoài sân cùng bộ."""
    T = lam_tron([(.362, .325, .560), (.382, .10, .578), (.365, -.12, .630), (.262, -.315, .708), (.10, -.385, .742), (-.10, -.385, .742), (-.262, -.315, .708), (-.365, -.12, .630), (-.382, .10, .578), (-.362, .325, .560)], 8); D = T * [.92, .92, 0] + [0, 0, .262]; L = [quet(T, .030, .042, mg, 24, 2.6, uv=.5), ong(D, .012, mg, n=10, uv=.5)]; k = T[:, 1] < .29; L += day_cang(T[k], D[k], 92, .0038, 'day-thung')
    L += [hop(-.335, .335, -.30, .32, .225, .268, mg, r=.008, chia=.2, uv=.8, go=0)] + [p.bien(dich(0, .02, .333)) for p in nem(.62, .62, .128, mn, .040, .016, seed + 5, .034)]
    for s in (-1, 1): L.append(chan_go((s * .360, .312, .560), (s * .352, .345, 0), .0205, .0140, mg, .004)); L.append(chan_go((s * .285, -.310, .700), (s * .305, -.375, 0), .0185, .0135, mg, .005)); L.append(thanh_vuong((s * .345, .30, .246), (s * .318, -.32, .246), .022, .042, mg, r=.005))
    L += bien(goi_vai(.54, .48, mn, seed=3 + seed % 2, day=4.4), dich(.0, -.215, .625) @ quay('x', 17) @ quay('z', 180 + (6 if seed % 2 else -5)) @ quay('y', -4 if seed % 2 else 3)); return L
def sofa_san(w=2.32, mg='go-teak', mn='vai-san'):
    """Sofa ngoài sân: khung gỗ đặc, tay phẳng bo tròn, một nệm dài hai múi, bảy gối xếp lệch nhau."""
    h = w / 2; L = [hop(-h + .03, h - .03, -.36, .37, .195, .250, mg, r=.008, uv=.9, go=0, chia=.3)] + [p.bien(dich(0, .025, .330)) for p in nem(w - .17, .71, .155, mn, .046, .016, 8, .036)]
    for s in (-1, 1):
        L += [chan_go((s * (h - .028), .345, .600), (s * (h - .034), .352, 0), .0245, .0185, mg, .004), chan_go((s * (h - .028), -.350, .690), (s * (h - .034), -.372, 0), .0235, .0185, mg, .004)]; A = lam_tron([(s * (h - .030), .405, .604), (s * (h - .024), .22, .622), (s * (h - .028), -.10, .640), (s * (h - .040), -.375, .690)], 8); L.append(quet(A, .082, .030, mg, 24, 3.2, uv=.6)); L.append(thanh_vuong((s * (h - .034), .33, .40), (s * (h - .034), -.35, .40), .022, .040, mg, r=.005))
    L += [thanh_vuong((-h + .03, -.366, z), (h - .03, -.366, z), .026, .055, mg, r=.006, len_=(0, 0, 1)) for z in (.40, .52, .660)]
    for i, (x, y, z, a, b, c, kt, sd) in enumerate(((-.86, -.235, .640, 15, -4, 8, (.52, .47), 0), (-.50, -.245, .650, 13, 3, -3, (.52, .48), 1), (-.10, -.235, .645, 16, -2, 2, (.53, .47), 2), (.31, -.245, .650, 14, 3, -4, (.52, .48), 0), (.74, -.225, .640, 15, 2, -7, (.53, .47), 1), (-.70, -.075, .600, 24, 9, -12, (.44, .42), 3), (.55, -.070, .600, 25, -10, 14, (.44, .42), 4))): L += bien(goi_vai(*kt, mn, seed=sd, day=4.2), dich(x * (w - .1) / 2.32, y, z) @ quay('z', c) @ quay('x', a) @ quay('y', b) @ quay('z', 180))
    return L
def ban_tra(mg='go-teak', w=1.06, d=.70):
    """Bàn trà nan gỗ hai tầng."""
    L = []; m = 6; b = (d - .012) / m; L += [hop(-w / 2, w / 2, -d / 2 + i * b + .008, -d / 2 + (i + 1) * b, .352, .384, mg, r=.005, go=0, uv=.9, chia=.3, lech=(i * .37 % 1, i * .61 % 1)) for i in range(m)]; L += [hop(-w / 2 + .04, w / 2 - .04, s * (d / 2 - .05) - .012, s * (d / 2 - .05) + .012, .290, .352, mg, r=.004, go=0, uv=.9) for s in (-1, 1)] + [hop(s * (w / 2 - .05) - .012, s * (w / 2 - .05) + .012, -d / 2 + .06, d / 2 - .06, .290, .352, mg, r=.004, go=1, uv=.9) for s in (-1, 1)]
    for sx in (-1, 1):
        for sy in (-1, 1): L.append(thanh_vuong((sx * (w / 2 - .055), sy * (d / 2 - .055), .352), (sx * (w / 2 - .030), sy * (d / 2 - .035), 0), .044, .044, mg, r=.006, len_=(0, 1, 0), chia=.2))
    L += [hop(-w / 2 + .05, w / 2 - .05, -d / 2 + .055 + i * .118, -d / 2 + .165 + i * .118, .088, .108, mg, r=.004, go=0, uv=.9, lech=(i * .23 % 1, i * .7 % 1)) for i in range(5)]; return L
def ban_an(mg='go-teak', w=1.08, d=1.90):
    """Bàn ăn ngoài sân: mặt ghép ván dọc, chân vuông."""
    L = []; m = 7; b = w / m; L += [hop(-w / 2 + i * b + .003, -w / 2 + (i + 1) * b - .003, -d / 2 + .075, d / 2 - .075, .706, .740, mg, r=.004, go=1, uv=.9, chia=.3, lech=(i * .37 % 1, i * .61 % 1)) for i in range(m)] + [hop(-w / 2, w / 2, s * d / 2, s * (d / 2 - .072), .705, .741, mg, r=.005, go=0, uv=.9, chia=.3) for s in (-1, 1)]
    for x in (-w / 2 + .05, w / 2 - .05):
        for y in (-d / 2 + .06, d / 2 - .06): L.append(hop(x - .034, x + .034, y - .034, y + .034, 0, .706, mg, r=.006, go=2, uv=.9, chia=.3))
    return L + [hop(s * (w / 2 - .055) - .012, s * (w / 2 - .055) + .012, -d / 2 + .1, d / 2 - .1, .620, .706, mg, r=.004, go=1, uv=.9) for s in (-1, 1)] + [hop(-w / 2 + .09, w / 2 - .09, s * (d / 2 - .065) - .012, s * (d / 2 - .065) + .012, .620, .706, mg, r=.004, go=0, uv=.9) for s in (-1, 1)]


# ------------------------------------------------------------------ ghế trong quán
def ghe_vo(m, mc='thep-den', m2=None, seed=0):
    """Ghế vỏ bọc nhung: lòng ghế và lưng một mảnh, mép viền, chân thép thanh mảnh."""
    def g(s, y, z, t): b = min(1, max(0, (z - .455) / .13)) if y < -.05 else 0; b = b * b * (3 - 2 * b); k = 1 - .35 * min(1, max(0, (z - .66) / .155)) ** 2; return y + .115 * b * k * abs(s) ** 2.1, z + (1 - b) * .040 * abs(s) ** 2.4 * min(1, max(0, (.245 - y)) / .12)
    L = vo_boc(mat_hang([(.232, .432), (.20, .452), (.08, .444), (-.05, .436), (-.150, .446), (-.212, .490), (-.246, .580), (-.264, .690), (-.276, .815)], [.218, .226, .236, .240, .242, .244, .240, .230, .208], .085, .130, g), 0, 0, lambda a, b: .034 * (1 - .30 * abs(2 * a - 1) ** 3) + .010 * math.exp(-((b - .30) / .2) ** 2), m, uv=.35, m2=m2, seed=seed, nep=.0011, vien=.0032)
    K = [[(s * .165, .150, .425), (s * .185, .185, .22), (s * .212, .222, 0)] for s in (-1, 1)] + [[(s * .150, -.120, .415), (s * .182, -.175, .22), (s * .212, -.236, 0)] for s in (-1, 1)]; L += [ong(k, [.0088, .0082, .0072], mc, n=12) for k in K]; L += [ong([(s * .165, .150, .424), (s * .150, -.120, .414)], .008, mc, n=10) for s in (-1, 1)] + [ong([(-.165, .150, .424), (.165, .150, .424)], .008, mc, n=10), ong([(-.150, -.120, .414), (.150, -.120, .414)], .008, mc, n=10)] + [xoay([(0, 0), (.0095, 0), (.0095, .010), (0, .010)], 10, 'nhua-den').bien(dich(k[2][0], k[2][1], 0)) for k in K]; return L
def banh_xe(x, y, goc, m='nhua-den', mk='nhua-xam'):
    """Bánh xe đôi có chụp."""
    M = dich(x, y, .027) @ quay('z', goc); L = [xoay([(0, -.0085), (.0215, -.0085), (.026, -.005), (.026, .005), (.0215, .0085), (0, .0085)], 18, m, vat=.0012, goc=25).bien(M @ dich(0, s * .0135, 0) @ quay('x', 90)) for s in (-1, 1)]; g = np.linspace(-.35, 2.6, 9); L.append(ong(np.stack([.0285 * np.cos(g), 0 * g, .0285 * np.sin(g)], 1), 1, mk, n=10, det=(.022, .006), len_=(0, 1, 0)).bien(M)); L.append(tru(0, 0, .022, .050, .0065, mk).bien(M @ dich(-.010, 0, 0))); return L
def chan_sao(n, r, m, z=.080, banh=True, goc=0, mk=None, day=.020):
    """Chân sao: cánh thon, tiết diện bo, bánh xe hoặc nút đệm ở đầu."""
    L = []
    for k in range(n):
        a = math.radians(goc + k * 360 / n); c, s = math.cos(a), math.sin(a); t = np.linspace(0, 1, 7); P = np.stack([c * (.012 + (r - .004) * t), s * (.012 + (r - .004) * t), z + .030 * (1 - t) ** 1.5], 1); L.append(quet(P, .036 - .013 * t, day * (1.2 - .35 * t), m, 20, 3.))
        if banh: L += banh_xe(c * r, s * r, goc + k * 360 / n + 35 + 20 * k, mk=mk or m)
        else: L += [xoay([(0, 0), (.016, 0), (.017, .003), (.017, .010), (.012, z - .004), (0, z)], 14, m).bien(dich(c * r, s * r, 0))]
    return L
def ghe_xoay(ml='luoi-xam', mk='nhua-xam', mn='vai-xam', seed=0):
    """Ghế làm việc lưng lưới: khung lưng nhựa ôm, tay chữ T, đệm ngồi có mép vải, chân sao năm cánh bánh đôi."""
    L = vo_boc(mat_hang([(.250, .468), (.225, .488), (.12, .500), (-.03, .496), (-.155, .500), (-.218, .506)], [.226, .230, .236, .238, .230, .220], .075, .085, lambda s, y, z, t: (y, z - .016 * abs(s) ** 3), 20, 16), 0, 0, .052, mn, uv=.35, seed=seed + 3, nep=.0010, lat=True, vien=.003)
    L.append(hop_tron(.36, .34, .030, .014, mk, seg=2, phong=0, chia=.08).bien(dich(0, .02, .432))); L.append(hop(-.085, .085, -.10, .10, .392, .428, 'nhua-den', r=.010, chia=.1))
    A, N = mat_hang([(-.226, .558), (-.256, .640), (-.268, .745), (-.280, .850), (-.302, .945), (-.326, 1.022)], [.200, .216, .226, .224, .212, .194], .055, .090, lambda s, y, z, t: (y + .070 * abs(s) ** 2.2, z), 16, 16); L += vo_boc((A, N), 0, 0, .006, ml, uv=.22, nep=0, seed=seed); L.append(ong(np.concatenate([A[0, :-1], A[:-1, -1], A[-1, :0:-1], A[:0:-1, 0]]) + [0, .003, 0], .0105, mk, n=12, kin=True)); k = int(len(A) * .42); L.append(quet(A[k] - [0, .012, 0], .012, .052, mk, 20, 3.))
    L.append(quet(lam_tron([(0, -.04, .425), (0, -.18, .418), (0, -.262, .455), (0, -.300, .56), (0, -.302, .690)], 6), .060, .026, mk, 20, 3., (0, 1, .3)))
    for s in (-1, 1): L.append(quet(lam_tron([(s * .12, .0, .428), (s * .235, -.005, .432), (s * .272, -.010, .475), (s * .276, -.012, .560), (s * .276, -.014, .648)], 6), .022, .046, mk, 20, 3., (0, 1, 0))); L.append(hop_tron(.078, .245, .026, .012, mk if ml != 'luoi-dem' else 'nhua-den', seg=3, phong=.002, chia=.05).bien(dich(s * .272, .012, .662)))
    L += [xoay([(0, .105), (.027, .105), (.027, .235), (.019, .240), (.019, .395), (0, .395)], 20, 'nhua-den', vat=.002), xoay([(0, .088), (.034, .088), (.038, .098), (.036, .128), (.028, .134), (0, .134)], 20, mk, vat=.002)] + chan_sao(5, .295, mk, .080, True, 18); return L


# ------------------------------------------------------------------ ghế bầu văn phòng
def ghe_bau(m, mc='thep-den', w=.312, cao=.478, tay=.205, chan='sao4', seed=0, z0=.390):
    """Ghế bầu bọc nỉ: thành ôm liền tay, vát dần ra trước, đệm ngồi rời có viền, đường may chạy quanh mép."""
    am = 126
    def f(u, v):
        a = 2 * u - 1; q = abs(a); g = math.radians(a * am); t = min(1, max(0, (q - .26) / .54)); t = t * t * (3 - 2 * t); h = cao - (cao - tay) * t; e = min(1, max(0, (q - .86) / .14)); h -= .050 * e * e; r = w * (.80 + .24 * math.sin(min(1, v * 1.02) * 1.35) + .020 * math.cos(2 * g)); y = -r * math.cos(g); x = r * math.sin(g) * 1.05; return (x * (1 - .05 * e * v), y - .070 * v * v * max(0, math.cos(g)) + .012 * e, z0 + h * v)
    L = vo_boc(f, 64, 14, lambda a, b: .046 * (1.0 - .30 * b), m, uv=.35, lat=True, seed=seed, nep=.0012, vien=.0034, may=(.30, .70))
    day = lambda r: [(r * math.sin(t) * 1.05, -r * math.cos(t), 0) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    L.append(xoay([(0, .338), (.09, .342), (w * .60, .360), (w * .82, .392), (w * .86, .420)], 40, m, goc=80, uv=.35)); D = xoay([(w * .74, .404), (w * .795, .418), (w * .805, .446), (w * .77, .470), (w * .62, .482), (w * .30, .487), (0, .488)], 44, m, goc=80, uv=.35); q = nhieu3(D.V, seed + 4, 4.5, 3); D.V += D.N * (q * .0018)[:, None]; D.nhe = None; D.V[:, 1] = D.V[:, 1] * 1.06 + .012; L.append(D); L.append(ong([(w * .800 * math.cos(t), w * .800 * 1.06 * math.sin(t) + .012, .447) for t in np.linspace(0, 2 * math.pi, 64, endpoint=False)], .0036, m, n=8, kin=True, uv=.4))
    if chan == 'sao4': L += [xoay([(0, .085), (.024, .085), (.024, .325), (.055, .335), (.055, .345), (0, .345)], 20, mc, vat=.002)] + chan_sao(4, .305, mc, .045, False, 45, day=.018)
    elif chan == 'sao5': L += [xoay([(0, .100), (.026, .100), (.026, .215), (.018, .220), (.018, .330), (.055, .336), (.055, .346), (0, .346)], 20, mc, vat=.002)] + chan_sao(5, .290, mc, .080, True, 10, mk='nhua-den')
    return L
def ghe_banh(m, mg='go-dam', seed=0):
    """Ghế bành nhung viền gỗ ở góc đọc sách."""
    L = [p.bien(dich(0, 0, -.045) @ co(1.10, 1.10, 1.)) for p in ghe_bau(m, w=.320, cao=.410, tay=.190, chan='', seed=seed)]; L += bien(goi_vai(.40, .25, m, seed=5, day=3.4), dich(0, -.185, .555) @ quay('x', 15) @ quay('z', 180)); L.append(quet(lam_tron([(.375 * math.sin(math.radians(a)) * 1.03, -.375 * math.cos(math.radians(a)) - .012, .352) for a in range(-128, 129, 32)], 6), .020, .034, mg, 20, 2.8, uv=.5)); return L + [chan_go((x, y, .362), (x * 1.12, y * 1.14, 0), .0185, .0115, mg, .002) for x, y in ((-.29, .22), (.29, .22), (-.235, -.285), (.235, -.285))]


# ------------------------------------------------------------------ ghế gỗ lưng mây
def dan_may_that(w, h, cong, M, buoc=.0135, r=.00115, m='soi-may'):
    """Mặt mây đan mắt cáo thật: hai lớp dọc, ngang đôi và hai lớp chéo. Mặt cong theo y = cong(x). Chỉ để dựng hình."""
    b = w / 2; c = h / 2; bo = .055; L = []; tr = lambda x, z: (abs(x) <= b and abs(z) <= c and (abs(x) <= b - bo or abs(z) <= c - bo or math.hypot(abs(x) - b + bo, abs(z) - c + bo) <= bo)); V = []; T = []
    def soi(p, q, lech):
        n = max(2, int(np.linalg.norm(np.subtract(q, p)) / .016)); t = np.linspace(0, 1, n + 1); X = p[0] + (q[0] - p[0]) * t; Z = p[1] + (q[1] - p[1]) * t; k = np.array([tr(x, z) for x, z in zip(X, Z)]); d = np.array([q[0] - p[0], q[1] - p[1]]) / np.linalg.norm(np.subtract(q, p)); i = 0
        while i <= n:
            if not k[i]: i += 1; continue
            j = i
            while j < n and k[j + 1]: j += 1
            if j > i:
                x, z = X[i:j + 1], Z[i:j + 1]; y = np.array([cong(a) for a in x]) + lech + .0006 * np.sin((x + z) / buoc * math.pi); o = len(V); a = np.array([-d[1], d[0]]) * r * 1.25
                for e in range(j - i + 1): V.extend([(x[e] - a[0], y[e], z[e] - a[1]), (x[e], y[e] - r * .9, z[e]), (x[e] + a[0], y[e], z[e] + a[1]), (x[e], y[e] + r * .9, z[e])])
                for e in range(j - i):
                    for s in range(4): p0, p1, p2, p3 = o + 4 * e + s, o + 4 * e + (s + 1) % 4, o + 4 * e + 4 + (s + 1) % 4, o + 4 * e + 4 + s; T.extend([(p0, p1, p2), (p0, p2, p3)])
            i = j + 1
    for i in range(int(w / buoc) + 1):
        for s in (-1, 1): x = -b + i * buoc + s * .0017; soi((x, -c), (x, c), 0)
    for i in range(int(h / buoc) + 1):
        for s in (-1, 1): z = -c + i * buoc + s * .0017; soi((-b, z), (b, z), .0016)
    for i in range(int((w + h) / buoc) + 2): x = -b - h + i * buoc + buoc / 2; soi((x, -c), (x + h, c), -.0014); soi((x + h, -c), (x, c), .0030)
    V, T = np.array(V), np.array(T); N = np.zeros_like(V); g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    for j in range(3): np.add.at(N, T[:, j], g)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); xs = np.linspace(-b, b, 9); Vn = []; Tn = []
    for i, x in enumerate(xs): e = c - (0 if abs(x) < b - bo else bo - math.sqrt(max(0, bo ** 2 - (abs(x) - b + bo) ** 2))); Vn += [(x, cong(x), -e), (x, cong(x), e)]
    for i in range(8): a = 2 * i; Tn += [(a, a + 2, a + 3), (a, a + 3, a + 1)]
    p = Phan(V, N, np.stack([V[:, 0], V[:, 2]], 1) / .2, sua_chieu(V, N, T), m, None, (np.array(Vn), np.array(Tn))); return [p.bien(M)]
def ghe_may(mg='go-nau', mn='vai-be', seed=0):
    """Ghế gỗ lưng mây đan mắt cáo, tay cong, đệm vải."""
    cg = lambda x: -.052 * math.cos(x / .24 * math.pi / 2) + .030; w, h = .455, .262; M = dich(0, -.246, .742) @ quay('x', 9); K = bo_goc(w + .024, h + .024, .085, 8); K2 = []
    for i in range(len(K)): a, b = K[i], K[(i + 1) % len(K)]; n = max(1, int(np.linalg.norm(b - a) / .03)); K2 += [a + (b - a) * t / n for t in range(n)]
    P = np.array([(x, cg(x), z) for x, z in K2]); P = P @ M[:3, :3].T + M[:3, 3]; L = [ong(P, 1, mg, n=16, kin=True, det=(.027, .024), uv=.5)] + dan_may_that(w, h, cg, M)
    P = np.array([(x * .955, cg(x) + .004, z * .93) for x, z in K2]) @ M[:3, :3].T + M[:3, 3]; L.append(ong(P, .0030, 'soi-may', n=6, kin=True))
    S = bo_goc(.475, .455, .085, 8); L.append(dun(S, .398, .440, mg, vat=.007, uv=.8, go=0)); L += [p.bien(dich(0, .002, .461)) for p in nem(.435, .415, .046, mn, .021, .014, seed + 2, .028, vien=.0032)]
    for s in (-1, 1):
        L.append(ong(lam_tron([(s * .222, -.268, .0), (s * .212, -.232, .21), (s * .208, -.222, .42), (s * .214, -.246, .600), (s * .216, -.268, .730)], 5), np.concatenate([np.linspace(.0125, .0175, 11), np.linspace(.0175, .0140, 10)]), mg, n=14, uv=.5)); L.append(chan_go((s * .206, .196, .420), (s * .216, .214, 0), .0170, .0115, mg, .002)); L.append(ong(lam_tron([(s * .222, -.262, .712), (s * .262, -.150, .682), (s * .284, .010, .662), (s * .274, .140, .642), (s * .240, .196, .590), (s * .212, .200, .500), (s * .207, .198, .420)], 6), .0125, mg, n=14, uv=.5)); L.append(thanh((s * .210, -.228, .20), (s * .212, .205, .20), .008, mg, n=10))
    L.append(thanh((-.211, .0, .20), (.211, .0, .20), .008, mg, n=10)); return L
def ghe_dau(mg='go-nau', mc='thep-den', seed=0):
    """Ghế quầy: mặt và lưng gỗ uốn, khung thép tròn sơn đen."""
    L = vo_boc(mat_hang([(.185, .716), (.165, .726), (.06, .730), (-.07, .730), (-.165, .738), (-.188, .748)], [.172, .176, .184, .184, .176, .168], .055, .060, lambda s, y, z, t: (y, z + .010 * s * s), 20, 14), 0, 0, .014, mg, uv=.8, nep=0, lat=True)
    L += vo_boc(mat_hang([(-.178, .905), (-.188, .950), (-.196, 1.000), (-.203, 1.078)], [.176, .180, .180, .172], .050, .062, lambda s, y, z, t: (y + .050 * s * s, z), 20, 8), 0, 0, .012, mg, uv=.8, nep=0)
    for s in (-1, 1): L.append(ong(lam_tron([(s * .118, .132, .712), (s * .140, .160, .45), (s * .172, .206, .0)], 4), .0092, mc, n=14)); L.append(ong(lam_tron([(s * .176, -.222, 0), (s * .148, -.172, .40), (s * .124, -.146, .690), (s * .116, -.176, .82), (s * .112, -.196, 1.02)], 6), .0092, mc, n=14)); L.append(xoay([(0, 0), (.012, 0), (.012, .012), (0, .012)], 12, 'nhua-den').bien(dich(s * .172, .206, 0))); L.append(xoay([(0, 0), (.012, 0), (.012, .012), (0, .012)], 12, 'nhua-den').bien(dich(s * .176, -.222, 0))); L += [tru(s * .112, 0, 0, .004, .006, 'inox').bien(dich(0, -.2045, z) @ quay('x', 90)) for z in (.965, 1.015)]
    a = [(.153, .180, .28), (-.153, .180, .28), (-.157, -.190, .28), (.157, -.190, .28)]; P = [];
    for i in range(4): p, q = np.array(a[i]), np.array(a[(i + 1) % 4]); P += [p + (q - p) * t for t in (.04, .5, .96)]
    L.append(ong(P, .0078, mc, n=12, kin=True)); return L + [ong([(-.118, .132, .706), (.118, .132, .706)], .008, mc, n=10), ong([(-.124, -.146, .700), (.124, -.146, .700)], .008, mc, n=10)]
