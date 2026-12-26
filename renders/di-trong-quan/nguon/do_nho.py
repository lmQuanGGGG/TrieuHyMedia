# -*- coding: utf-8 -*-
"""Đồ nhỏ và đèn bản nhìn gần: máy tính, ly tách, sách, nến, chậu cây, đèn chao, đèn ray, đèn lồng, bóng dây tóc, máy quay.
Quy ước như do_dac.py. Chi tiết nổi dưới 4 mm (phím, dây tóc, chữ) mang bản nhẹ rỗng nên không xuất khối."""
import math
import numpy as np
from luoi import *
from do_dac import tam_anh
from cay import *
from mem import nhieu3
import chu as chu_
RONG = (np.zeros((0, 3)), np.zeros((0, 3), int))


def chi_hinh(ds):
    """Chỉ có trong hình: bản xuất rỗng."""
    L = [p.chep() for p in phang(ds)]
    for p in L: p.nhe = RONG
    return L
def hop_bo(w, d, h, r, m, vat=.0008, uv=.5, n=6): return dun(bo_goc(w, d, r, n), 0, h, m, vat=vat, uv=uv)


# ------------------------------------------------------------------ đồ trên bàn
def may_tinh(mo=108, m='nhom-xam', seed=0):
    """Máy tính xách tay 14 inch: thân nhôm bo góc, bàn phím từng phím, bàn di, nắp mỏng, màn tối bóng. Người dùng ở +Y."""
    w, d = .312, .221; L = [hop_bo(w, d, .0125, .011, m, .0012).bien(dich(0, 0, .0022))]; L += [xoay([(0, 0), (.006, 0), (.006, .003), (0, .003)], 12, 'nhua-den').bien(dich(x, y, 0)) for x in (-.13, .13) for y in (-.09, .09)]
    z = .0148; K = [hop(-.137, .137, -.071, .032, z - .0006, z + .0002, 'nhua-den', r=.0001)]; hang = [[1] * 14, [1] * 13 + [1.5], [1.5] + [1] * 12 + [1], [1.8] + [1] * 11 + [1.7], [2.3] + [1] * 10 + [2.2], [1, 1, 1, 1.25, 5.6, 1.25, 1, 1, 1, 1]]
    for j, h in enumerate(hang):
        q = .272 / sum(h); x = .136; y = -.069 + j * .0170; c = .0100 if j == 0 else .0150
        for k in h: K.append(hop_bo(k * q - .0024, c - .0004, .0014, .0016, 'phim', .0004, n=2).bien(dich(x - k * q / 2, y + c / 2, z))); x -= k * q
    K.append(hop_bo(.112, .068, .0002, .004, 'nhom-toi', .0001).bien(dich(0, .070, z - .0001))); K.append(ong([(x, y, z) for x, y in np.array(bo_goc(.112, .068, .004, 4)) + [0, .070]], .00025, 'nhua-den', n=4, kin=True)); L += chi_hinh(K)
    M = dich(0, -d / 2 + .0045, .0125) @ quay('x', mo - 90); N = hop_bo(w, d - .004, .0052, .010, m, .0011).bien(dich(0, 0, (d - .004) / 2) @ quay('x', 90)); L += bien([N], M); a, b = w / 2 - .0012, d - .0055
    L += chi_hinh(bien([hop(-a, a, .0001, .0004, .003, b, 'man-hinh-den', r=.0001, bo='-y'), hop(-a + .006, a - .006, .0004, .0005, .014, b - .008, 'man-hinh-toi', r=.00005, bo='-y')], M)); L.append(ong([(-.12, -d / 2 + .0045, .0125), (.12, -d / 2 + .0045, .0125)], .0042, 'nhua-den', n=12)); return L
def coc_su(m='su-den', r=.041, h=.094, ca=True, quai=True):
    """Ca sứ quai tròn, có cà phê bên trong."""
    L = [xoay([(0, .002), (r * .60, .002), (r * .64, 0), (r * .70, 0), (r * .80, .004), (r * .95, .014), (r, .028), (r, h - .002), (r - .0012, h), (r - .0034, h - .001), (r - .0042, h - .004), (r - .0046, .020), (r * .6, .008), (0, .008)], 40, m, vat=.0010, goc=34)]
    if ca: L.append(xoay([(0, h - .018), (r - .0045, h - .018)], 36, 'ca-phe').bien(np.eye(4)))
    if quai: L.append(ong(muot([(r - .003, 0, h * .80), (r + .014, 0, h * .86), (r + .030, 0, h * .74), (r + .033, 0, h * .50), (r + .022, 0, h * .27), (r - .003, 0, h * .20)], 6), 1, m, n=14, det=(.0105, .0070), len_=(0, 1, 0)))
    return L
def tach_dia(m='su-xanh', goc=40):
    """Tách cà phê với đĩa lót, thìa inox."""
    L = [xoay([(0, .0035), (.028, .003), (.030, 0), (.034, 0), (.036, .0035), (.055, .006), (.074, .0135), (.0755, .0150), (.0740, .0158), (.054, .0092), (.034, .0062), (0, .0062)], 48, m, vat=.0010, goc=40)]; r, h = .0400, .058
    t = [xoay([(0, .002), (.020, .002), (.021, 0), (.0245, 0), (.027, .004), (.0355, .018), (r, .040), (r + .0008, h - .001), (r - .0006, h), (r - .0028, h - .0012), (r - .0040, .040), (.032, .018), (.020, .008), (0, .007)], 44, m, vat=.0009, goc=36), xoay([(0, .0470), (r - .0034, .0470)], 40, 'ca-phe-bot'), ong(muot([(r - .003, 0, .048), (r + .013, 0, .050), (r + .021, 0, .039), (r + .013, 0, .026), (r - .006, 0, .022)], 6), 1, m, n=12, det=(.0085, .0052), len_=(0, 1, 0))]; L += bien(t, dich(0, 0, .0062) @ quay('z', goc))
    c = [quet([(.036, -.046, .0145), (.050, -.012, .0165), (.058, .030, .0205), (.060, .062, .0215)], [.0040, .0032, .0036, .0060], .0016, 'inox', 12, 2.4), xoay([(0, 0), (.0085, .0004), (.0100, .0022), (.0090, .0022), (0, .0012)], 20, 'inox', goc=60).bien(dich(.034, -.055, .0128) @ co(.9, 1.35, 1))]; return L + chi_hinh(c)
def sach(i=0, w=.150, d=.210, h=.022):
    """Sách bìa cứng: bìa trên dưới, gáy tròn, ruột giấy lùi vào; i: số bìa trong bảng in-bia."""
    u0, v0 = (i % 2) * .5, .5 - (i // 2 % 2) * .5; t = .0024; L = [hop(-w / 2 + .004, w / 2 - .0035, -d / 2 + .0035, d / 2 - .0035, t, h - t, 'giay-sach', r=.0006)]; m = 'bia-%d' % (i % 4)
    L += [hop(-w / 2, w / 2, -d / 2, d / 2, 0, t, m, r=.0008), hop(-w / 2, w / 2, -d / 2, d / 2, h - t, h, m, r=.0008), hop(-w / 2 - .0016, -w / 2 + .0040, -d / 2, d / 2, 0, h, m, r=.0024)]; q = tam_anh([(-w / 2 + .006, -d / 2 + .001, h + .00025), (w / 2 - .001, -d / 2 + .001, h + .00025), (w / 2 - .001, d / 2 - .001, h + .00025), (-w / 2 + .006, d / 2 - .001, h + .00025)], (u0 + .004, v0 + .003, u0 + .496, v0 + .497), 'in-bia'); return L + chi_hinh([q])
def so_tay(m='bia-den', w=.148, d=.210):
    """Sổ mở sẵn bút bi đặt chéo."""
    return [hop_bo(w, d, .003, .006, m, .0008), hop_bo(w - .006, d - .006, .0070, .004, 'giay-sach', .0006).bien(dich(.001, 0, .003))] + bien([ong([(0, -.068, 0), (0, -.060, 0), (0, .066, 0)], [.0014, .0042, .0042], 'nhom', n=14), ong([(0, .060, 0), (0, .074, 0)], .0030, 'nhua-den', n=12)], dich(.018, .010, .0144) @ quay('z', 34))
def nen_coc(r=.037, h=.086):
    """Nến trong ly thuỷ tinh, ngọn lửa nhỏ."""
    return [xoay([(0, 0), (r - .004, 0), (r - .001, .003), (r, .010), (r + .001, h), (r - .001, h + .0008), (r - .0032, h), (r - .0036, .012), (r - .007, .0085), (0, .0085)], 40, 'thuy-tinh-ho', vat=.0008, goc=40), xoay([(r - .0045, .010), (r - .0045, .046), (r - .008, .0475), (r - .016, .0445), (0, .0440)], 32, 'nen', vat=.001, goc=50), ong([(0, 0, .044), (.0006, 0, .050), (.0010, 0, .0555)], .0007, 'nhua-den', n=6)] + chi_hinh([xoay([(0, .0530), (.0032, .0565), (.0043, .0610), (.0033, .0685), (.0014, .0760), (0, .0815)], 16, 'lua', goc=80)])
def binh_hoa(h=.125, r=.052):
    """Bình thuỷ tinh cổ thắt, nước lưng bình."""
    P = muot([(r * .72, 0), (r, h * .22), (r * .98, h * .50), (r * .58, h * .80), (r * .54, h * .90), (r * .70, h)], 5)[:, :2] if False else np.array([(r * .72, 0), (r * .92, h * .08), (r, h * .24), (r * .98, h * .48), (r * .80, h * .66), (r * .57, h * .81), (r * .54, h * .90), (r * .68, h)]); I = [(max(0, a - .0026), b) for a, b in P[::-1]]
    return [xoay([(0, 0)] + [tuple(p) for p in P] + I[:-1] + [(I[-1][0], .0045), (0, .0045)], 40, 'thuy-tinh-ho', vat=.0006, goc=42), xoay([(0, .0050), (r * .70 - .0032, .0050), (r - .0032, h * .24), (r * .97 - .0032, h * .47), (0, h * .47)], 36, 'nuoc', vat=.0006, goc=42)]
def binh_canh(seed=1, n=9, h=.30):
    """Bình thuỷ tinh cắm vài cành lá non."""
    C = Cay(seed); r = C.r
    for i in range(n): a = i * 2.39996 + r.uniform(-.3, .3); P = C.nhanh((math.cos(a) * .008, math.sin(a) * .008, .012), (math.cos(a) * (.18 + .42 * (i / n)), math.sin(a) * (.18 + .42 * (i / n)), 1.), h * r.uniform(.72, 1.05), .0022, .0010, 5, .20, .10, 5, 'cuong-la'); C.cum(P, 9, 1., (38, 72), .46)
    return binh_hoa() + C.ra(la_mau(.054, .024, 'bau', 4, .20, 32, 6), 'la-non')
def dieu_khien():
    """Điều khiển máy chiếu, hộp nhựa dài bo góc, vài nút."""
    return [hop_tron(.052, .165, .020, .007, 'nhua-den', seg=3).bien(dich(0, 0, .010))] + chi_hinh([xoay([(0, 0), (.0045, 0), (.0045, .0012), (0, .0014)], 14, 'nhua-xam', vat=.0004).bien(dich(x, y, .0200)) for x in (-.012, .012) for y in (-.05, -.03, -.01, .01)] + [xoay([(.011, 0), (.016, 0), (.016, .0012), (.011, .0012)], 24, 'nhua-xam', vat=.0004).bien(dich(0, .045, .0200))])
def khay_dong(r=.108):
    """Khay tròn sơn đen với bình giữ nhiệt đồng và ly thép như ảnh văn phòng."""
    L = [xoay([(0, .002), (r - .006, .002), (r - .004, 0), (r - .001, 0), (r + .001, .004), (r + .0015, .013), (r - .0006, .0138), (r - .0022, .013), (r - .004, .005), (0, .0042)], 48, 'thep-den', vat=.0008, goc=36)]
    L += bien([xoay([(0, .001), (.029, .001), (.031, .004), (.031, .078), (.026, .092), (.0135, .102), (.0125, .112), (0, .112)], 32, 'dong', vat=.0014, goc=40), xoay([(0, .112), (.0150, .112), (.0150, .134), (.013, .137), (0, .137)], 28, 'go-dam', vat=.0012)], dich(.028, .022, .0042)); L += bien([xoay([(0, .001), (.027, .001), (.029, .003), (.031, .072), (.0298, .0726), (.0288, .072), (.027, .006), (0, .005)], 32, 'inox', vat=.0008, goc=40)], dich(-.040, -.022, .0042)); return L


# ------------------------------------------------------------------ chậu và cây trong chậu
def chau(r, h, m, day=.012, r2=None, kieu='thon', soi=True, seed=1):
    """Chậu men hoặc xi măng: vành dày bo tròn, thành thon, đất tơi có sỏi."""
    r2 = r * .74 if r2 is None else r2; g = r - r2; T = [(0, .004), (r2 - .010, .004), (r2 - .008, 0), (r2 - .002, 0), (r2 + .001, .003)] + ([(r2 + g * .42, h * .35), (r2 + g * .80, h * .72), (r - .001, h * .97)] if kieu == 'thon' else [(r2 + g * .85, h * .16), (r, h * .42), (r, h * .97)]) + [(r, h - .003), (r - .003, h), (r - day + .003, h), (r - day, h - .003), (r - day - .002, h - .050)]
    L = [xoay(T, 40, m, vat=.0014, goc=34, uv=.5)]; R = r - day - .001; k = 30; q = 5; V = [(0, 0, h - .034)]; s = np.random.default_rng(seed)
    for i in range(1, q + 1): V += [(R * i / q * math.cos(a), R * i / q * math.sin(a), h - .034 - .004 * (i / q) ** 2 + (s.normal(0, .0016) if i < q else -.004)) for a in np.linspace(0, 2 * math.pi, k, endpoint=False)]
    F = [(0, 1 + j, 1 + (j + 1) % k) for j in range(k)] + [t for i in range(q - 1) for j in range(k) for t in ((1 + i * k + j, 1 + (i + 1) * k + j, 1 + (i + 1) * k + (j + 1) % k), (1 + i * k + j, 1 + (i + 1) * k + (j + 1) % k, 1 + i * k + (j + 1) % k))]; V = np.array(V); F = np.array(F); N = np.zeros_like(V); g_ = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); [np.add.at(N, F[:, j], g_) for j in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True); a = np.linspace(0, 2 * math.pi, 10, endpoint=False); Vn = np.concatenate([[(0, 0, h - .036)], np.stack([R * np.cos(a), R * np.sin(a), 0 * a + h - .039], 1)]); L.append(Phan(V, N, V[:, :2] / .5, F, 'dat', None, (Vn, np.array([(0, 1 + j, 1 + (j + 1) % 10) for j in range(10)]))))
    if soi:
        n = int(34 * min(1., R / .12)); K = []
        for i in range(n): b, c = s.uniform(0, 6.3), R * .92 * math.sqrt(s.uniform(.04, 1)); e = s.uniform(.0045, .0095) * (1 if R > .06 else .6); K.append(hon(e, int(s.integers(1e6)), 'soi-chau').bien(dich(c * math.cos(b), c * math.sin(b), h - .033)))
        L += chi_hinh(K)
    return L
def hon(s, seed, m='da-cuoi', nu=8, nv=5, det=(1., .8, .62), sd=.12):
    """Hòn sỏi, đá cuội bầu dục hơi méo."""
    r = np.random.default_rng(seed); a = np.array(det) * r.uniform(.8, 1.2, 3) * s; w = r.normal(0, 1, (4, 3)); u = np.linspace(0, 2 * math.pi, nu + 1); v = np.linspace(0, math.pi, nv + 1); D = np.stack([np.sin(v)[:, None] * np.cos(u), np.sin(v)[:, None] * np.sin(u), np.repeat(np.cos(v)[:, None], nu + 1, 1)], -1); k = 1 + sd * np.sin(2.1 * (D @ w.T) + np.arange(4)).sum(-1) / 1.8; P = D * k[..., None]; g = r.uniform(0, 6.3); c, q = math.cos(g), math.sin(g); P = P * a; n = P / a ** 2; n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9); R = np.array([[c, q, 0], [-q, c, 0], [0, 0, 1]]); V = P.reshape(-1, 3) @ R; N = n.reshape(-1, 3) @ R; return Phan(V, N, V[:, :2] / .4, sua_chieu(V, N, luoi_o(nu, nv)), m)
def cay_ban(kieu=0, r=.056, h=.100, m='chau-xam', seed=1):
    """Chậu cây nhỏ trên bàn: 0 dứa cảnh, 1 huyết dụ, 2 ráng, 3 lan chi."""
    z = h - .036; L = chau(r, h, m, day=.006, seed=seed); g = [ong([(0, 0, z - .004), (0, 0, z + .022)], [.011, .008], 'cuong-la', n=8, uv=.3, nap=False)]      # g: gốc nhô khỏi đất, lá xoè ngang miệng chậu
    if kieu == 0: L += g + gac_vanh(la_xoe_that(26, .150, .026, seed, (6, 80), 'mac', 40, 4, 'la-non', z + .020, .005), h, r, .006)
    elif kieu == 1: L += g + gac_vanh(la_xoe_that(24, .150, .030, seed, (6, 74), 'mac', 46, 4, 'la-cam', z + .020, .005), h, r, .006)
    elif kieu == 2: L += vat_vanh(bien(rang(24, .21, seed, 'la-cay', 10, kl=1), dich(0, 0, z + .006)), h, r, .006, z)
    else: L += gac_vanh(bien(co_la(34, .19, seed, 'la-co', .008, .018), dich(0, 0, z)), h, r, .006)
    return L
def cay_agave_to(r=.105, h=.140, m='chau-xam', seed=5):
    """Cụm dứa cảnh ba khóm giữa bàn dài như ảnh quán."""
    L = chau(r, h, m, day=.010, r2=r * .82, seed=seed); z = h - .038
    for i, (x, y, k, d) in enumerate(((0, 0, 30, .215), (.050, .030, 18, .150), (-.045, -.036, 18, .150))): L += [ong([(x, y, z - .004), (x, y, z + .024)], [.013, .009], 'cuong-la', n=8, uv=.3, nap=False)] + gac_vanh(bien(la_xoe_that(k, d, .034 if i == 0 else .028, seed + i, (4, 80), 'mac', 42, 4, 'la-non', 0, .006), dich(x, y, z + .022)), h, r, .010)
    return L


# ------------------------------------------------------------------ đèn
def day_toc(h, r, n=5, m='toc-den'):
    """Dây tóc gấp khúc kiểu bóng cổ."""
    P = []
    for i in range(n + 1): a = 2 * math.pi * i / n; P += [(r * math.cos(a), r * math.sin(a), 0), (r * .8 * math.cos(a + math.pi / n), r * .8 * math.sin(a + math.pi / n), h)]
    return [ong(P, .00042, m, n=5), ong([(0, 0, h * 1.25), (0, 0, h * .35)], .0014, 'kinh-tru', n=8)]
def bong_toc(r=.030, h=.092, duoi='den', sang='kinh-bong'):
    """Bóng dây tóc: vỏ thuỷ tinh trong, dây tóc cam, đuôi bakelite. Đỉnh dưới ở z=0, đuôi hướng lên."""
    v = [(0, 0), (r * .42, r * .09), (r * .80, r * .38), (r, r * .98), (r * .92, r * 1.42), (r * .60, r * 2.02), (r * .46, r * 2.45), (.0125, h - .010), (.0125, h)]; return [xoay(v, 28, sang, vat=.0010, goc=80)] + chi_hinh(bien(day_toc(r * 1.25, r * .40), dich(0, 0, r * .52))) + [xoay([(.0128, h - .006), (.0165, h - .004), (.0175, h), (.0175, h + .030), (.0150, h + .036), (.0070, h + .040), (0, h + .040)], 24, 'nhua-den', vat=.0010, goc=34)]
def den_chao(z, r=.205, tran=3.2, m='thep-den'):
    """Đèn chao sơn tĩnh điện đen, lòng tráng men trắng, vành cuộn, bóng tròn, dây bọc vải, đế trần."""
    h = r * .95; ng = [(r, .002), (r + .0012, .006), (r * .985, .014), (r * .955, h * .16), (r * .88, h * .36), (r * .74, h * .54), (r * .55, h * .68), (r * .38, h * .76), (r * .295, h * .80), (r * .285, h * .84), (r * .285, h * 1.06), (r * .27, h * 1.09), (r * .17, h * 1.13), (r * .155, h * 1.16), (r * .155, h * 1.30), (r * .13, h * 1.33), (.010, h * 1.36), (0, h * 1.36)]; tr = [(0, h * .775), (r * .30, h * .765), (r * .54, h * .665), (r * .73, h * .525), (r * .87, h * .35), (r * .945, h * .155), (r * .972, .016), (r - .0010, .004), (r, .002)]
    L = [xoay(ng, 56, m, vat=.0012, goc=36), xoay(tr, 56, 'long-chao', vat=.001, goc=70), xoay([(0, h * .13), (.020, h * .15), (.0335, h * .25), (.0365, h * .38), (.030, h * .52), (.0165, h * .66), (.0145, h * .76)], 28, 'bong-sang', goc=80)]
    L += [ong([(0, 0, h * 1.36), (0, 0, h * 1.36 + .030)], .0085, m, n=16), ong([(0, 0, h * 1.36), (0, 0, tran - z - .02)], .0036, 'day-vai', n=8, nap=False), xoay([(.0, tran - z - .032), (.020, tran - z - .031), (.050, tran - z - .022), (.056, tran - z - .012), (.057, tran - z), (0, tran - z)], 32, m, vat=.0015)]
    L += chi_hinh([xoay([(0, 0), (.0042, 0), (.0042, .003), (0, .0034)], 12, m).bien(dich(r * .287 * math.cos(a), r * .287 * math.sin(a), h * .95) @ quay('z', math.degrees(a)) @ quay('y', 90)) for a in np.linspace(0, 2 * math.pi, 4, endpoint=False)]); return bien(L, dich(0, 0, z))
def den_ray(L_, n, m='thep-den', cui=40):
    """Thanh ray nam châm (dọc trục x) với n đầu rọi chúc xuống phía +Y, thấu kính lõm."""
    R = [hop(-L_ / 2, L_ / 2, -.0175, .0175, -.034, 0, m, r=.0016)] + chi_hinh([hop(-L_ / 2 + .006, L_ / 2 - .006, -.006, .006, -.0345, -.0338, 'nhua-den', r=.0001)])
    for i in range(n):
        x = -L_ / 2 + L_ * (i + .5) / n; R += bien([xoay([(.0245, .012), (.0290, .0010), (.0300, 0), (.0325, .0008), (.0330, .003), (.0330, .118), (.0315, .1205), (0, .1210)], 32, m, vat=.0010, goc=34), xoay([(0, .0130), (.0246, .0120)], 28, 'bong-sang').bien(np.diag([1, -1, -1, 1.]) @ dich(0, 0, -.025)) if False else xoay([(.0246, .0125), (0, .0132)], 28, 'bong-sang')], dich(x, .012, -.170) @ quay('x', cui)); c = dich(x, .012, -.170) @ quay('x', cui) @ np.array([0, 0, .085, 1.]); R += [hop(x - .024, x + .024, -.015, .015, -.066, -.034, m, r=.002)] + [quet([(x + s * .0365, .0, -.060), (x + s * .0365, c[1], c[2])], .003, .016, m, 10, 3., (0, 1, 0)) for s in (-1, 1)] + [ong([(x - .037, c[1], c[2]), (x + .037, c[1], c[2])], .0055, m, n=12)]
    return R
def den_lon(r=.042, h=.13, m='thep-den'):
    """Đèn ống gắn trần, thấu kính lùi sâu. Gốc ở mép trên."""
    return [xoay([(r - .011, -h + .020), (r - .0045, -h + .0012), (r - .002, -h), (r - .0005, -h + .0008), (r, -h + .003), (r, -.004), (r - .001, -.0015), (r - .003, 0), (0, 0)], 40, m, vat=.0008, goc=34), xoay([(r - .0108, -h + .0205), (0, -h + .0212)], 32, 'bong-sang')]
def den_long_may(z, tran, r=.24):
    """Đèn lồng mây: khung vành uốn, nan mây xếp chéo hai lớp, bóng ấm bên trong."""
    pr = muot([(.112, 0, 0), (.196, .013, 0), (.237, .066, 0), (.242, .128, 0), (.208, .186, 0), (.110, .216, 0)], 5)[:, :2] * [r / .24, 1]; Q = pr[rut(np.c_[pr, 0 * pr[:, 0]], .0014)]; s = xoay([tuple(p) for p in Q], 26, 'dan-may-dac', goc=80); L = [ong([(q[0] * math.cos(a), q[0] * math.sin(a), q[1]) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)], rr, 'soi-may', n=8, kin=True) for q, rr in ((pr[0], .0042), (pr[-1], .0042), (pr[10], .0022), (pr[16], .0022))]; K = []; n = 84
    for i in range(n):
        for v in (-1, 1): a = 2 * math.pi * i / n + v * np.linspace(0, .42, len(pr)); e = 1 + .0045 * v * np.cos(np.linspace(0, 1, len(pr)) * 34 + i); K.append(ong(np.stack([pr[:, 0] * e * np.cos(a), pr[:, 0] * e * np.sin(a), pr[:, 1]], 1), 1, 'soi-may', n=4, det=(.0046, .0010), len_=(0, 0, 1), nap=False))
    s.ve = False; L += chi_hinh(K); L.append(xoay([(0, .070), (.020, .073), (.034, .088), (.0365, .108), (.028, .134), (.0165, .156), (.0145, .176)], 26, 'bong-sang', goc=80)); L += [xoay([(0, .174), (.019, .174), (.0195, .206), (.012, .214), (0, .216)], 20, 'nhua-den', vat=.001), ong([(0, 0, .214), (0, 0, tran - z - .02)], .0032, 'day-vai', n=8, nap=False), xoay([(0, tran - z - .028), (.045, tran - z - .020), (.050, tran - z - .008), (.050, tran - z), (0, tran - z)], 28, 'thep-den', vat=.0014)] + [ong([(.0, 0, .207), (pr[-1][0] * math.cos(a), pr[-1][0] * math.sin(a), pr[-1][1])], .0020, 'thep-den', n=6) for a in (0, 2.094, 4.189)]; return bien(L, dich(0, 0, z)), bien([s], dich(0, 0, z))
def den_dung(h=1.50):
    """Đèn cây: đế gang, thân thép, chao vải lanh có viền, dây kéo."""
    c = [(.150, 0), (.1515, .001), (.1090, .205), (.1075, .2055)]; return [xoay([(0, 0), (.128, 0), (.131, .003), (.131, .010), (.128, .014), (.030, .021), (.014, .030), (0, .030)], 44, 'thep-den', vat=.0014, goc=34), ong(lam([(0, 0, .02), (0, 0, h - .10), (.004, 0, h - .045), (.030, 0, h - .012), (.075, 0, h - .012), (.112, 0, h - .030), (.120, 0, h - .055)]), .0078, 'thep-den', n=16), xoay(c, 52, 'chao-vai', uv=.3, goc=60).bien(dich(.12, 0, h - .235)), xoay([(.1075, .2045), (.148, .001)], 52, 'chao-vai-trong', uv=.3).bien(dich(.12, 0, h - .235))] + [ong([(.12 + q * math.cos(a), q * math.sin(a), h - .235 + z) for a in np.linspace(0, 2 * math.pi, 60, endpoint=False)], .0018, 'vai-vien', n=6, kin=True) for q, z in ((.1510, .001), (.1085, .2050))] + [xoay([(0, 0), (.020, .003), (.030, .022), (.029, .042), (.016, .070), (.0145, .090)], 24, 'bong-sang', goc=80).bien(dich(.12, 0, h - .165)), ong([(.12 + .035, .0, h - .08), (.12 + .035, 0, h - .30)], .0009, 'dong', n=6), xoay([(0, 0), (.006, .002), (.0065, .008), (.003, .016), (0, .017)], 14, 'go-dam').bien(dich(.155, 0, h - .315))]
def lam(P, k=8): return muot(P, k)
def den_ban():
    """Đèn bàn dáng nấm: chao thuỷ tinh trắng sữa, thân gỗ óc chó tiện."""
    return [xoay([(0, 0), (.070, 0), (.0735, .003), (.0735, .010), (.069, .0135), (.032, .019), (.0215, .034), (.0185, .070), (.0185, .150), (.024, .172), (0, .174)], 40, 'go-dam', vat=.0012, goc=36, uv=.4), xoay([(.1085, .0010)] + [(max(0., .1100 * math.cos(t) ** .92), .003 + .117 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 17)[:-1]] + [(0, .1200)], 64, 'chao-sang', goc=70).bien(dich(0, 0, .160)), xoay([(0, .012), (.060, .010), (.1085, .0010)], 44, 'chao-sang-duoi', goc=80).bien(dich(0, 0, .160))]
def den_long_san(z, tran, r=.21):
    """Đèn hiên: chụp thép tráng men sẫm, chuông kính, lồng thép uốn, bóng dây tóc."""
    L = [xoay([(r, .152), (r + .0018, .155), (r, .162), (r * .90, .176), (r * .62, .198), (r * .40, .214), (r * .33, .222), (r * .315, .236), (r * .315, .292), (r * .27, .306), (r * .12, .316), (0, .318)], 48, 'thep-den', vat=.0012, goc=34), xoay([(0, .208), (r * .36, .206), (r * .62, .192), (r * .90, .170), (r - .001, .156), (r, .152)], 48, 'long-chao-san', goc=60), xoay([(0, .002), (.030, .005), (.058, .022), (.073, .058), (.0745, .100), (.066, .148), (.056, .186), (.054, .205)], 36, 'kinh-bong', goc=80)] + bien(bong_toc(.032, .098)[:-1], dich(0, 0, .060)) + [xoay([(.0128, .150), (.021, .152), (.022, .160), (.022, .205), (0, .206)], 24, 'nhua-den', vat=.001)]
    for k in range(6): a = 2 * math.pi * k / 6; c, s = math.cos(a), math.sin(a); L.append(ong(muot([(c * .006, s * .006, -.014), (c * .046, s * .046, -.004), (c * .080, s * .080, .034), (c * .0865, s * .0865, .085), (c * .080, s * .080, .150), (c * .066, s * .066, .205)], 4), .0024, 'thep-den', n=6, nap=False))
    L += [ong([(q * math.cos(t), q * math.sin(t), y) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .0024, 'thep-den', n=6, kin=True) for q, y in ((.0862, .072), (.0835, .128))]; L.append(xoay([(0, -.018), (.008, -.016), (.009, -.011), (0, -.009)], 14, 'thep-den')); L.append(ong([(0, 0, .31), (0, 0, tran - z)], .0070, 'thep-den', n=12, nap=False)); L.append(xoay([(0, tran - z - .014), (.050, tran - z - .012), (.052, tran - z), (0, tran - z)], 28, 'thep-den', vat=.0012)); return bien(L, dich(0, 0, z))


# ------------------------------------------------------------------ máy quay phim
def may_quay():
    """Máy quay phim trên chân ba: thân hộp, ống kính lớn có vành răng, tay cầm trên, màn ngắm, khung che nắng, chân sợi than."""
    T = 'nhua-den'; L = []; z = 1.30
    for k in range(3):
        a = math.radians(90 + 120 * k); c, s = math.cos(a), math.sin(a); t = np.array([-s, c, 0]) * .016
        for v in (-1, 1): L.append(ong([np.array([c * .055, s * .055, 1.14]) + t * v, np.array([c * .30, s * .30, .52]) + t * v], .0095, 'soi-than', n=14))
        L += [ong([(c * .235, s * .235, .68), (c * .49, s * .49, .045)], .0105, 'soi-than', n=14), hop(-.030, .030, -.018, .018, -.025, .025, T, r=.004).bien(dich(c * .30, s * .30, .52) @ quay('z', math.degrees(a) + 90)), xoay([(0, 0), (.022, 0), (.024, .006), (.012, .040), (0, .044)], 18, 'nhua-den', vat=.0015).bien(dich(c * .49, s * .49, 0)), ong([(c * .27, s * .27, .60), (c * .03, s * .03, .50)], .005, 'xam-dam', n=8)]
    L += [xoay([(0, .488), (.030, .490), (.034, .500), (.030, .512), (0, .514)], 20, T), xoay([(0, 1.110), (.060, 1.112), (.066, 1.120), (.066, 1.140), (.055, 1.150), (.040, 1.156), (.046, 1.170), (.050, 1.180), (.050, 1.215), (0, 1.217)], 36, 'xam-dam', vat=.0015), hop(-.038, .038, -.070, .070, 1.212, 1.262, T, r=.008), hop(-.026, .026, -.105, .075, 1.262, 1.280, 'xam-dam', r=.003), ong(lam([(.040, -.030, 1.235), (.075, -.10, 1.225), (.105, -.28, 1.160), (.115, -.36, 1.135)], 6), .0075, T, n=14), ong([(.111, -.315, 1.152), (.117, -.395, 1.124)], .0125, 'nhua-den', n=16)]
    L += [hop(-.062, .062, -.130, .085, z - .02, z + .118, 'than-may', r=.007), hop(-.050, .050, -.205, -.130, z - .012, z + .100, T, r=.006), hop(.062, .068, -.105, .060, z + .010, z + .100, 'xam-dam', r=.002)] + chi_hinh([hop(.068, .0695, -.095 + i * .026, -.078 + i * .026, z + .020, z + .036, 'nhua-xam', r=.001) for i in range(5)] + [hop(.068, .0692, -.090, .010, z + .050, z + .090, 'man-hinh-toi', r=.0005)])
    M = dich(0, .085, z + .050) @ quay('x', -90); L += bien([xoay([(0, 0), (.040, 0), (.044, .004), (.044, .026), (.0475, .030), (.0475, .050), (.044, .054), (.044, .074), (.050, .078), (.050, .100), (.046, .104), (.046, .128), (.054, .134), (.054, .160), (.050, .163), (.047, .160), (.043, .140), (0, .136)], 48, T, vat=.0010, goc=30), xoay([(.0428, .1405), (.030, .1465), (0, .1490)], 40, 'kinh-ong')], M)
    L += bien([ong([(x, 0, z_) for x, z_ in [(.0478 * math.cos(q), .0478 * math.sin(q)) for q in np.linspace(0, 6.283, 72, endpoint=False)]], .0014, T, n=4, kin=True)], dich(0, .125, z + .050)); L += [hop(-.080, .080, .245, .258, z - .012, z + .112, T, r=.003), hop(-.080, .080, .254, .330, z + .108, z + .112, T, r=.001).bien(np.eye(4))] + [hop(s * .078, s * .081, .254, .315, z - .005, z + .108, T, r=.001) for s in (-1, 1)] + [ong([(s * .030, -.06, z - .004), (s * .030, .26, z - .004)], .0072, 'soi-than', n=14) for s in (-1, 1)]
    L += [ong(lam([(0, .070, z + .116), (0, .066, z + .160), (0, .040, z + .176), (0, -.080, z + .176), (0, -.112, z + .160), (0, -.116, z + .116)], 6), .0100, T, n=16), ong([(-.05, .02, z + .118), (-.10, .03, z + .165)], .0055, 'xam-dam', n=10), hop(-.178, -.050, .022, .044, z + .150, z + .238, T, r=.004)] + chi_hinh([hop(-.172, -.056, .0215, .0222, z + .156, z + .232, 'man-ngam', r=.0004)]); return L
