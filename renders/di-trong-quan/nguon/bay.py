# -*- coding: utf-8 -*-
"""Bày đồ trong nhà: quán, văn phòng, hành lang, tầng trên. Vị trí đo từ bốn ảnh thật; vài ghế dời để đường máy thông
và góc dưới bên trái ở các mốc dừng là mặt phẳng yên (ghi trong GHI-CHU.md). Đồ lặp lại dùng chung một lưới (C.ban)."""
import math
import numpy as np
from luoi import *
from mem import *
from cay import *
from do_moi import *
from do_nho import *
from nha_vo import T3, tx, ty, tz, YK
from nha_do import D, khung_he, dai_khung, vom, cua_go, khuon_cua, canh_cua, tham_quan, bien_hop, ban_hop_vp, cau_thang, lat_nguoc
import chu as chu_


def tru_vat(w, h, r, n=8): return bo_goc(w, h, r, n)
def may_lanh(w=1.0, h=.30, d=.215):
    """Máy lạnh treo tường: vỏ nhựa cong, cánh gió, khe hút, đèn báo."""
    q = muot([(0, .004, 0), (.110, .000, 0), (.168, .022, 0), (.200, .070, 0), (.212, .140, 0), (.208, .215, 0), (.190, .270, 0), (.150, h - .004, 0), (0, h, 0)], 5)[:, :2]; n = len(q); V = []; N = []; t = np.gradient(q, axis=0); nn = np.stack([t[:, 1], -t[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    for a in (-w / 2, w / 2): V += [(a, b, c) for c, b in q]; N += [(0, y, x) for x, y in nn]
    V, N = np.array(V), np.array(N); T = luoi_o(n - 1, 1); L = [Phan(V, N, None, sua_chieu(V, N, T), 'nhua-trang')]
    for s in (-1, 1): Q = np.array([(s * w / 2, b, c) for c, b in q]); VV = np.concatenate([Q.mean(0)[None], Q]); NN = np.tile((s, 0., 0), (n + 1, 1)); L.append(Phan(VV, NN, None, sua_chieu(VV, NN, np.array([(0, 1 + i, 1 + (i + 1) % n) for i in range(n)])), 'nhua-trang'))
    for p in L: p.nhe = None
    return L + [hop(-w / 2 + .05, w / 2 - .05, .010, .040, .150, .198, 'nhua-den', r=.004), quet([(-w / 2 + .045, .036, .204), (w / 2 - .045, .036, .204)], .012, .050, 'nhua-trang', 14, 3., (0, 1, .55))] + chi_hinh([hop(-w / 2 + .02, w / 2 - .02, .058, .0592, .194, .1985, 'nhua-xam', r=.0002), hop(w / 2 - .16, w / 2 - .10, .100, .106, .2085, .2098, 'man-hinh-toi', r=.0004)])
def ban_tron(r=.42, h=.745, m='go-soi'):
    """Bàn tròn quán: mặt gỗ sồi dày bo mép, trụ gang đen, đế đĩa."""
    return [xoay([(0, h - .034), (r - .008, h - .034), (r - .001, h - .027), (r, h - .020), (r, h - .008), (r - .002, h - .002), (r - .008, h), (0, h)], 72, m, vat=.0014, goc=40, uv=1.15), xoay([(0, 0), (r * .63, 0), (r * .638, .003), (r * .638, .009), (r * .625, .013), (.060, .024), (.044, .034), (.0385, .055), (.0385, h - .060), (.052, h - .052), (.150, h - .044), (.150, h - .034), (0, h - .034)], 48, 'thep-den', vat=.0014, goc=30)]
def ban_dai(x0, x1, y0, y1, h=.75):
    """Bàn dài gỗ sồi ghép thanh, hai khung chân thép hộp."""
    L = [hop(x0, x1, y0, y1, h - .046, h, 'go-soi', r=.0035, go=0, uv=1.15, chia=.3)]
    for x in (x0 + .115, x1 - .14):
        a, b = y0 + .16, y1 - .16; k = dict(r=.0022, uv=1.); L += [hop(x - .03, x + .03, a, a + .055, .045, h - .05, 'thep-den', **k), hop(x - .03, x + .03, b - .055, b, .045, h - .05, 'thep-den', **k), hop(x - .03, x + .03, a, b, 0, .045, 'thep-den', **k), hop(x - .03, x + .03, a, b, h - .095, h - .046, 'thep-den', **k)]
    return L
def khung_tranh(w, h, m_anh, m='thep-den', b=.018, d=.030, bo_=0.):
    """Khung thanh mảnh, tranh lùi sau; hệ dán tường, gốc giữa mép dưới."""
    L = [hop(-w / 2, w / 2, 0, b, 0, d, m, r=.002, go=0), hop(-w / 2, w / 2, h - b, h, 0, d, m, r=.002, go=0), hop(-w / 2, -w / 2 + b, b, h - b, 0, d, m, r=.002, go=1), hop(w / 2 - b, w / 2, b, h - b, 0, d, m, r=.002, go=1)]
    if bo_: L.append(hop(-w / 2 + b, w / 2 - b, b, h - b, .010, .0125, 'giay', r=.0004)); e = b + bo_; z = .0128
    else: e = b; z = .0125
    return L + [tam_anh([(-w / 2 + e, e, z), (w / 2 - e, e, z), (w / 2 - e, h - e, z), (-w / 2 + e, h - e, z)], (0, 0, 1, 1), m_anh)]
def o_dien(m='nhua-trang'): return chi_hinh([hop(-.058, .058, -.038, .038, 0, .0038, m, r=.0012)] + [xoay([(.0165, .0036), (.0165, .0024), (0, .0024)], 20, 'nhua-xam', vat=.0003).bien(dich(x, 0, .0014)) for x in (-.026, .026)])
def cong_tac(m='nhua-trang'): return chi_hinh([hop(-.036, .036, -.058, .058, 0, .0038, m, r=.0012)] + [hop(-.026, .026, y - .021, y + .021, .0036, .0054, m, r=.0008) for y in (-.024, .024)])


# =================================================== QUÁN
def quan(C):
    q, vien = tham_quan(); vien = ong(np.array([(-5.05 + 1.27 + 1.27 * math.cos(a), 1.435 + 1.27 * math.sin(a), .007) for a in np.linspace(math.pi / 2, 1.5 * math.pi, 60)] + [(-.95 - 1.27 + 1.27 * math.cos(a), 1.435 + 1.27 * math.sin(a), .007) for a in np.linspace(-math.pi / 2, math.pi / 2, 60)]), .0075, 'tham-vien', n=8, kin=True); C.them('tham-quan', [q]); C.them('tham-quan-vien', [vien])
    L = []; M = khung_he('-y', (0, 4.72, 0)); A = vom(-1.86, -.21, 1.18, 2.87, .825, seg=30, q=2); B = vom(-1.49, -.42, 1.18, 2.55, .535, seg=30, q=2); L += bien(dai_khung(A, B, 0, .032, 'son-cam', vat=.003), M)
    # ---- băng ghế dài: bệ gỗ sồi ghép tấm, nệm ngồi và nệm lưng bọc nhung xanh đêm có viền
    n = 7; w = (8.9 - .17) / n; L += [hop(-8.9 + w * i + .0015, -8.9 + w * (i + 1) - .0015, 4.35, 4.72, .055, .335, 'go-soi', r=.003, go=0, uv=1.1, lech=(i * .37 % 1, i * .61 % 1)) for i in range(n)] + [hop(-8.9, -.17, 4.39, 4.72, 0, .055, 'nhua-den', r=.002), hop(-.17, -.13, 4.18, 4.72, 0, 1.22, 'go-soi', r=.004, go=2, uv=1.1), hop(-8.94, -.13, 4.650, 4.72, 1.203, 1.224, 'go-soi', r=.003, go=0, uv=1.1), hop(-8.85, -.20, 4.697, 4.710, 1.2245, 1.230, 'day-led', r=.0008, bo='-z')]; C.them('quan-be-ghe', L)
    C.ban('quan-nem-ngoi', nem(w - .010, .500, .140, 'vai-dem', .034, .012, 21, .05), [(-8.9 + w * (i + .5), 4.452, .405, 0) for i in range(n)]); C.ban('quan-nem-lung', [p.bien(quay('x', 90)) for p in nem(w - .010, .720, .130, 'vai-dem', .034, .013, 22, .05)], [(-8.9 + w * (i + .5), 4.652, .842, 0) for i in range(n)])
    for i, (x, y, z, m, g, a, kt) in enumerate(((-3.92, 4.470, .672, 'vai-reu', -5, -9, .44), (-3.44, 4.400, .655, 'vai-cam', 7, 10, .42), (-2.50, 4.455, .672, 'vai-o-liu', -8, 6, .44), (-1.62, 4.460, .670, 'vai-xo', 6, -7, .43), (-.96, 4.450, .665, 'vai-o-liu', -5, 9, .42), (-.42, 4.440, .660, 'vai-cam', 8, -10, .42))): C.them('quan-goi', bien(goi_vai(kt, kt - .03, m, seed=i % 5, day=4.2), dich(x, y, z) @ quay('z', a) @ quay('x', 16) @ quay('y', g)))
    # ---- năm bàn tròn, bảy ghế vỏ
    C.ban('quan-ban-tron', ban_tron(), [(x, y, 0, g) for x, y, g in ((-3.30, 4.02, 10), (-1.68, 4.06, 80), (-.12, 4.10, 200), (-1.2, -1.02, 140), (-3.3, -1.02, 260))])
    for m, m2, V in (('vai-reu', None, [(-2.76, 3.56, 0, 24)]), ('vai-kem', None, [(-1.98, 3.44, 0, -8), (-.52, 3.54, 0, 10)]), ('vai-reu', 'vai-cam', [(-.66, -.84, 0, 104), (-2.76, -1.10, 0, 96)]), ('vai-cam', None, [(-1.86, -1.06, 0, -82), (-3.90, -.90, 0, -76)])): C.ban('quan-ghe-vo', ghe_vo(m, m2=m2, seed=len(V)), V)
    # ---- bàn dài và ghế xoay
    C.them('quan-ban-dai', ban_dai(-4.62, -.46, .72, 2.03)); C.ban('quan-ghe-xoay', ghe_xoay(), [(-2.98, 2.36, 0, 186), (-1.94, 2.34, 0, 175), (-2.90, .40, 0, -4), (-1.86, .42, 0, 5)]); C.them('quan-ghe-dem', D(ghe_xoay('luoi-dem', 'nhua-xam', 'vai-dem', 4), -3.95, .50, 0, -10))
    # ---- đồ trên bàn
    C.ban('may-tinh', may_tinh(), [(-3.92, 1.80, .75, -166 + 180), (-3.58, 1.02, .75, -8), (4.92, 4.42, T3 + .742, 72), (4.92, 2.96, T3 + 1.05, 12)]); L = D(coc_su(), -4.30, 1.50, .75, -40) + D(so_tay(), -4.16, .95, .75, -76); C.them('quan-do-ban', L)
    C.them('quan-cay-ban-dai', D(cay_agave_to(), -3.10, 1.40, .75)); C.ban('quan-cay-xam', cay_ban(0, seed=11), [(-3.05, 4.22, .745, 0), (-1.02, -1.16, .745, 130), (.86, .05, .862, 60)]); C.ban('quan-cay-toi', cay_ban(1, m='chau-toi', seed=12), [(-1.46, 4.24, .745, 40)]); C.ban('quan-cay-toi2', cay_ban(0, m='chau-toi', seed=13), [(.08, 4.24, .745, 100), (-3.08, -1.20, .745, 220)])
    C.them('quan-thuc-don', chi_hinh(D([hop_bo(.18, .125, .0016, .004, 'giay', .0004)], -3.36, -1.12, .745, 24) + D([hop_bo(.18, .125, .0016, .004, 'giay', .0004)], -1.36, -.86, .745, -30)))
    # cây đứng góc tường thì lá ngả về phía thoáng, không xuyên tường, tủ, bàn; cây cau còn chừa lối cửa cho máy đi (Y dưới 3,93)
    goc_cau = lambda V: not ((V[:, 0] + .50 > .962) | (V[:, 1] + 4.36 > 4.685) | (V[:, 1] + 4.36 < 3.93) | ((V[:, 0] + .50 < .34) & (V[:, 2] + .31 < 1.0)) | ((V[:, 0] + .50 < -.08) & (V[:, 1] + 4.36 > 4.48) & (V[:, 2] + .31 < 1.27))).any()
    goc_thien_dieu = lambda V: not ((V[:, 0] + .60 > .962) | (V[:, 1] - .84 < -1.40) | ((V[:, 1] - .84 > -.63) & (V[:, 0] + .60 > .69))).any()
    C.them('quan-cay-cau', D(chau(.185, .350, 'chau-toi', day=.016), .50, 4.36) + bien(cau_kieng(15, 1.42, 31, 0., 'la-cay', 15, (6, 50), .030, tranh=goc_cau), dich(.50, 4.36, .31))); C.them('quan-thien-dieu', D(chau(.180, .370, 'chau-toi', day=.016), .60, -.84) + bien(thien_dieu(11, 1.72, 33, 0., 'la-cay', .21, .66, (5, 34), tranh=goc_thien_dieu), dich(.60, -.84, .33)))
    # ---- hốc tường: khung viền xanh đêm, ria cam, đèn hắt, kệ, ti vi, biển
    M = khung_he('-x', (1., 0, 0)); v = lambda a0, a1, z0, z1, r, **k: vom(-a1, -a0, z0, z1, r, **k); A = v(-.52, 3.05, .86, 3.03, .46, seg=22, q=3); B = v(-.32, 2.88, .86, 2.85, .30, seg=22, q=3); L = bien(dai_khung(A, B, 0, .125, 'son-dem', 'son-cam'), M); I = v(-.305, 2.865, .87, 2.835, .285, seg=16, q=3); L += [hop(.715, 1.0, -.59, 3.09, .68, .862, 'son-dem', r=.006, bo='+x'), hop(.74, .76, -.54, 3.04, .668, .679, 'day-led', r=.001, bo='+z'), ong(np.concatenate([I, np.full((len(I), 1), .030)], 1), .006, 'day-led', n=8, nap=False).bien(M)]
    p = v(-.32, 2.88, .862, 2.85, .30, seg=10); L.append(tam_dagiac((.985, 0, 0), (0, -1, 0), (0, 0, 1), p, 'vua-trang', 2.2)); C.them('quan-hoc-tuong', L)
    TV = [(2.40, 2.225), (.40, 2.225), (.40, 1.10), (2.40, 1.10)]; x = .924; C.them('quan-khung-ti-vi', [hop(.926, .952, .386, 2.414, 1.084, 2.241, 'nhua-den', r=.0025), hop(.952, .984, .80, 2.0, 1.30, 2.02, 'nhua-den', r=.004, bo='+x')]); C.them('quan-ti-vi', [tam_anh([(x, 2.40, 1.10), (x, .40, 1.10), (x, .40, 2.225), (x, 2.40, 2.225)], (0, 0, 1, 1), 'ti-vi')], loai='tv', goc4=[(x, a, b) for a, b in TV])
    C.them('quan-bien', chi_hinh(bien(chu_.bien_hy_garden(1.47), khung_he('-x', (.985, 1.365, 2.525)))))
    # ---- cửa gỗ mở 88 độ, máy lạnh, chân tường, xà, đèn
    L = [hop(.986, 1.264, 3.16, 3.96, -.03, .006, 'go-cua', r=.003, go=1, uv=1.1)] + bien(khuon_cua(.88, 2.56), khung_he('-x', (1., 3.56, 0))) + bien(canh_cua(.80, 2.505), dat(1.25, 3.955, 0, 2)) + bien(may_lanh(1.10, .33), khung_he('-y', (-2.80, 4.72, 2.74)))
    k = dict(r=.0025); L += [hop(.985, 1.0, 3.09, 3.12, 0, .09, 'chan-tuong', bo='+x', **k), hop(.985, 1.0, 4.0, 4.72, 0, .09, 'chan-tuong', bo='+x', **k), hop(.985, 1.0, -.55, 3.09, 0, .09, 'chan-tuong', bo='+x', **k), hop(-.13, 1.0, 4.705, 4.72, 0, .09, 'chan-tuong', bo='+y', **k), hop(-8.92, -4.05, -1.45, -1.435, 0, .09, 'chan-tuong', bo='-y', **k)] + [hop(x - .04, x + .04, -1.45, 4.72, 3.12, 3.2, 'thep-den', r=.003) for x in (-3.5, -1.1)] + bien(cong_tac(), khung_he('-x', (1., 4.12, 1.20))) + bien(o_dien(), khung_he('-x', (1., 4.40, .30))); C.them('quan-cua', L)
    C.ban('den-chao-quan', den_chao(2.72, .205, 3.12), [(-3.5, y, 0, 17 * i) for i, y in enumerate((3.87, 2.93, 1.97, 1.04, .08))]); C.ban('den-ray-3', den_ray(2.35, 3, cui=48), [(-1.35, 4.02, 3.12, 0), (-1.30, .02, 3.12, 180)]); C.them('den-ray-4', D(den_ray(1.85, 4, cui=42), -1.1, 1.95, 3.12, -90))


# =================================================== VĂN PHÒNG VÀ HÀNH LANG
def sofa_cong(m='vai-o-liu-sang'):
    """Sofa cong ba chỗ: đệm ngồi và lưng ôm liền, rãnh chia nệm, chân gỗ, hai gối."""
    a0, a1 = 211, 329; ng = [(.42, .120), (.385, .135), (.365, .180), (.360, .330), (.372, .385), (.405, .418), (.460, .432), (.620, .438), (.800, .432), (.862, .420)]; lg = [(.812, .400), (.815, .560), (.826, .680), (.850, .760), (.890, .800), (.940, .815), (.995, .812), (1.045, .788), (1.075, .735), (1.092, .640), (1.100, .420), (1.098, .200), (1.075, .135), (1.040, .120)]; L = []
    for pr in (ng, lg):
        P = muot([(a, b, 0) for a, b in pr], 4)[:, :2]; s = xoay([tuple(p) for p in P], 56, m, goc=80, uv=.35, cung=(a0, a1)); g = np.arctan2(s.V[:, 1], s.V[:, 0]) % (2 * math.pi); r = np.zeros(len(g))
        for c in (250.4, 289.6): r -= .010 * np.exp(-((np.degrees(g) - c) / .55) ** 2)
        s.V += s.N * (r + nhieu3(s.V, 3, 3.5, 3) * .0025)[:, None]; s.nhe = None; L.append(s)
        for a, d in ((a0, -1), (a1, 1)):       # hai đầu sofa bo tròn
            q = math.radians(a); t = np.array([-math.sin(q), math.cos(q), 0]) * d; e = np.array([math.cos(q), math.sin(q), 0]); c = P.mean(0); V = []; N = []; K = len(P); h = 5
            for j in range(h + 1): w = j / h; k = math.cos(w * math.pi / 2) * .0 + (1 - w); z = math.sin(math.acos(k)) * .045; V += [e * (c[0] + (p[0] - c[0]) * k) + np.array([0, 0, c[1] + (p[1] - c[1]) * k]) + t * z for p in P]
            V = np.array(V); T = np.array([x for j in range(h) for i in range(K) for x in ((j * K + i, j * K + (i + 1) % K, (j + 1) * K + (i + 1) % K), (j * K + i, (j + 1) * K + (i + 1) % K, (j + 1) * K + i))]); G = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); f = (G @ t) < 0; G[f] *= -1; T[f] = T[f, ::-1]; N = np.zeros_like(V); [np.add.at(N, T[:, j], G) for j in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); L.append(Phan(V, N, V[:, [0, 2]] / .35, T, m))
    L += [chan_go((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), .135), (r * 1.01 * math.cos(math.radians(a)), r * 1.01 * math.sin(math.radians(a)), 0), .021, .014, 'go-dam', .001) for a in (220, 270, 320) for r in (.46, 1.0)]; L.append(xoay([(.42, .118), (1.04, .118)], 40, 'nhua-den', cung=(a0, a1)))
    return L + bien(goi_vai(.43, .41, 'vai-den-o', seed=1, day=4.0), dich(-.500, -.455, .640) @ quay('z', -42) @ quay('x', 15) @ quay('z', 180)) + bien(goi_vai(.43, .40, 'vai-cam', seed=2, day=4.0), dich(.440, -.520, .640) @ quay('z', 34) @ quay('x', 15) @ quay('y', 7) @ quay('z', 180))
def van_phong(C):
    L = [hop(4.95, 8.37, 2.20, 5.48, 0, .013, 'tham-nau', r=.005, uv=1.25, bo='-z'), xoay([(0, .013), (1.092, .013), (1.100, .007), (1.098, 0)], 72, 'tham-be', vat=.002, uv=1.1).bien(dich(4.45, 1.30, .0022))]; C.them('vp-tham', L); L = ban_hop_vp(); L += chi_hinh([hop_bo(.18, .11, .0012, .004, 'nhua-den', .0004).bien(dat(6.57, 4.805, .7500, 0))] + [hop_bo(.034, .062, .0014, .003, 'xam-dam', .0004).bien(dat(6.57 + x, 4.805, .7508, 0)) for x in (-.05, 0, .05)]); C.them('vp-ban', L)
    for m, V in (('vai-xanh', [(7.62, 4.72, .012, 84)]), ('vai-gach', [(6.60, 5.80, .012, 176), (5.42, 2.36, .012, -62), (6.62, 2.32, .012, 4)]), ('vai-reu2', [(5.50, 4.08, .012, -84)]), ('vai-ghi', [(5.46, 3.16, .012, -94)])): C.ban('vp-ghe-bau', ghe_bau(m, seed=len(m)), V)
    C.them('vp-sofa', D(sofa_cong(), 4.52, .74)); L = D([xoay([(0, .392), (.366, .392), (.378, .400), (.380, .408), (.379, .416), (.374, .420), (0, .420)], 64, 'go-dam', vat=.0014, goc=40, uv=.8)] + [ong([(.30 * math.cos(a), .30 * math.sin(a), .395), (.33 * math.cos(a), .33 * math.sin(a), 0)], .009, 'thep-den', n=14) for a in (.5, 2.6, 4.7)] + [ong([(.317 * math.cos(t), .317 * math.sin(t), .13) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)], .006, 'thep-den', n=10, kin=True)], 4.35, 1.52)
    L += D([xoay([(0, .498), (.206, .498), (.210, .503), (.210, .512), (.207, .516), (.200, .512), (0, .511)], 48, 'thep-den', vat=.001), xoay([(0, 0), (.150, 0), (.152, .004), (.150, .010), (.024, .018), (.014, .03), (.014, .498)], 40, 'thep-den', vat=.0012)], 5.55, .22) + D(cay_ban(0, seed=21), 4.35, 1.52, .42) + D(sach(2), 4.50, 1.40, .42, 40) + D(cay_ban(2, m='chau-toi', seed=22), 5.55, .22, .512); C.them('vp-ban-tra', L)
    L = D(chau(.130, .128, 'chau-toi', day=.010, r2=.088, kieu='bau') + vat_vanh(bien(rang(22, .30, 41, 'la-cay', 12, kl=1), dich(0, 0, .098)), .128, .130, .010, .094) + gac_vanh(la_xoe_that(16, .24, .050, 42, (4, 50), 'trung', 34, 4, 'la-non', .094, .010), .128, .130, .010), 6.50, 4.26, .75); L += D(khay_dong(), 6.24, 4.44, .75, 60) + D(nen_coc(), 6.80, 3.40, .75) + D(so_tay('bia-3'), 6.98, 4.30, .75, 82) + D(tach_dia('su-kem', 30), 6.05, 3.30, .75, 120); C.them('vp-do-ban', L)
    C.them('vp-cay', D(chau(.205, .500, 'chau-toi', day=.016, kieu='bau'), 8.50, 1.40) + bien(ficus(1.46, .40, 43, 6, 560, .22, .125, 'la-sung'), dich(8.50, 1.40, .46)) + D(chau(.185, .540, 'chau-toi', day=.016), 3.76, 1.52) + bien(la_xoe_that(24, .62, .115, 44, (6, 70), 'trung', 44, 4, 'la-cay', 0, .020), dich(3.76, 1.52, .50)))
    bien_hop(C)
    L = bien(khung_tranh(.99, 1.19, 'in-tranh'), khung_he('+y', (4.335, -.5, 1.15))) + bien(khung_tranh(2.24, 1.13, 'in-bang', 'nhom', .024, .022), khung_he('-y', (5.55, 7.3, .97))) + bien([hop(-.45, .45, -.016, .004, 0, .075, 'nhom', r=.002)] + [ong([(x, .012, .045), (x + .115, .012, .045)], .0075, m, n=12) for x, m in ((-.3, 'nhua-den'), (-.12, 'bia-3'), (.05, 'son-cam'))], khung_he('-y', (5.55, 7.3, .95))) + bien(may_lanh(1.0, .31), khung_he('-y', (7.75, 7.3, 2.70)))
    L += [hop(3.72, 5.32, 6.88, 7.27, .10, .70, 'go-dam', r=.003, go=0, uv=1.1)] + [hop(3.742 + i * .525, 4.249 + i * .525, 6.864, 6.88, .115, .685, 'go-oc-cho', r=.002, go=2, uv=1.1, lech=(i * .37 % 1, .2)) for i in range(3)] + [hop(x - .012, x + .012, 6.858, 6.866, .36, .44, 'dong', r=.002) for x in (4.21, 4.31, 5.26)] + [hop(x - .02, x + .02, y - .02, y + .02, 0, .10, 'thep-den', r=.002) for x in (3.80, 5.24) for y in (6.93, 7.22)]
    L += D(sach(0), 3.98, 7.05, .70, 8) + D(sach(3), 3.99, 7.06, .722, -7) + D(cay_ban(3, .080, .135, 'chau-trang', 24), 5.05, 7.06, .70) + D(den_ban(), 4.55, 7.08, .70); C.them('vp-tuong', L); C.them('vp-may-quay', D(may_quay(), 8.10, 6.35, 0, 150))
    L = [hop(6.14, 6.22, -.5, 7.3, 3.12, 3.2, 'thep-den', r=.003), hop(3.4, 9., 1.07, 1.15, 3.125, 3.2, 'thep-den', r=.003), hop(1.88, 1.95, -.5, 7.3, 3.14, 3.2, 'thep-den', r=.003)]; C.them('vp-xa', L); C.ban('den-chao-vp', den_chao(2.25, .22, 3.12), [(6.18, y, 0, 23 * i) for i, y in enumerate((5.14, 4.31, 3.49))]); C.ban('den-lon-hl', den_lon(.045, .11), [(1.915, y, 3.14, 0) for y in (.25, 1.45, 2.65, 3.85, 5.05, 6.25)])
    a, b = den_long_may(2.20, 3.125); C.them('den-may', D(a, 4.23, 1.11)); C.them('den-may-vo', D(b, 4.23, 1.11), ve=False)
    # hành lang
    k = dict(r=.0025); L = bien(cua_go(.78, 2.10, tay=1), khung_he('+x', (1.25, -.03, 0))) + [hop(1.25, 1.265, .36, 2.0, 0, .09, 'chan-tuong', bo='-x', **k), hop(1.75, 2.50, -.5, -.485, 0, .09, 'chan-tuong', bo='-y', **k), hop(1.25, 3.40, 7.285, 7.3, 0, .09, 'chan-tuong', bo='+y', **k)] + bien(cong_tac(), khung_he('+x', (1.25, 1.06, 1.24))) + bien(khung_tranh(1.20, .86, 'in-nui', 'go-dam', .018, .026, .06), khung_he('+x', (1.25, 5.15, 1.10)))
    C.them('hanh-lang', L); C.them('hanh-lang-cay', D(chau(.170, .420, 'chau-xam'), 1.66, 6.84) + bien(xe_thuy(11, .34, 45, 'la-dam', .62, 7, tranh=lambda V: not ((V[:, 0] + 1.66 < 1.29) | (V[:, 1] + 6.84 > 7.27)).any()), dich(1.66, 6.84, .39)))


# =================================================== TẦNG TRÊN
def tang_tren(C):
    Z = T3; up = lambda L: bien(L, dich(0, 0, Z)); th = lambda t, L, **k: C.them(t, up(L), **k); U = lambda V: [(x, y, z + Z, g) for x, y, z, g in V]
    th('tren-tham', [xoay([(0, .010), (.985, .010), (1.0, .006), (.998, 0)], 72, 'tham-day', vat=.0015, uv=.9).bien(dich(7.18, 5.66, 0) @ co(1, .92, 1)), hop(4.35, 7.45, .25, 2.05, 0, .011, 'tham-ghi', r=.004, uv=1.2, bo='-z')]); th('tren-cau-thang', cau_thang())
    L = [hop(4.58, 5.1975, 3.79, 4.65, .700, .742, 'go-nau-sang', r=.0025, go=0, uv=1.15), hop(5.2025, 5.82, 3.79, 4.65, .700, .742, 'go-nau-sang', r=.0025, go=0, uv=1.15, lech=(.31, .53))] + [hop(x - .042, x + .042, y - .042, y + .042, 0, .70, 'go-nau-sang', r=.004, go=2, uv=1.1, lech=(x % 1, y % 1)) for x in (4.68, 5.72) for y in (3.89, 4.55)] + [hop(4.72, 5.68, y - .012, y + .012, .615, .70, 'go-nau-sang', r=.002, go=0, uv=1.1) for y in (3.87, 4.57)] + [hop(x - .012, x + .012, 3.93, 4.51, .615, .70, 'go-nau-sang', r=.002, go=1, uv=1.1) for x in (4.66, 5.74)]
    L += D(tach_dia('su-xanh'), 4.83, 4.13, .742, 120) + D([hop_bo(.075, .24, .045, .010, 'nhua-den', .002)], 5.36, 4.12, .742, -8) + D(cay_ban(3, .078, .130, 'chau-dong', 32), 5.36, 4.40, .742) + D(sach(1), 5.62, 4.24, .742, 100); th('tren-ban', L)
    C.ban('tren-ghe-may', ghe_may(mn='vai-may'), U([(4.24, 3.70, 0, -64), (5.56, 4.93, 0, 178), (6.20, 4.24, 0, 92)])); C.ban('tren-ghe-nau', ghe_bau('vai-nau', w=.30, cao=.45, tay=.235, chan='sao5', seed=7), U([(5.02, 3.44, 0, 8), (5.76, 3.42, 0, -6)]))
    k = dict(uv=1.1); L = [hop(3.0, 5.72, 2.725, 3.19, 1.005, 1.05, 'go-nau-sang', r=.004, go=0, uv=1.15), hop(3.0, 5.72, 2.72, 2.742, 1.05, 1.20, 'da-bac', r=.003, uv=1.), hop(3.02, 5.70, 2.76, 2.79, .90, 1.005, 'thep-den', r=.003)]
    for x in (3.10, 5.60): L += [hop(x - .02, x + .02, 2.76, 3.14, 0, .03, 'thep-den', r=.003), hop(x - .02, x + .02, 2.76, 2.80, .03, 1.005, 'thep-den', r=.003), hop(x - .02, x + .02, 3.10, 3.14, .03, 1.005, 'thep-den', r=.003)]
    L += D(den_ban(), 5.34, 2.86, 1.05) + D(tach_dia('su-xanh'), 4.52, 3.02, 1.05, 60) + bien(o_dien('nhua-den'), khung_he('+y', (4.48, 2.742, 1.125))) + D(so_tay(), 3.72, 2.98, 1.05, 74) + D(cay_ban(2, .088, .150, 'chau-toi', 33), 5.58, 2.86, 1.05); th('tren-quay', L); C.ban('tren-ghe-quay', ghe_dau(), U([(5.66, 3.05, 0, 184), (5.18, 3.05, 0, 175), (4.60, 3.10, 0, 183)]))
    C.ban('tren-ghe-banh', ghe_banh('vai-reu2'), U([(7.72, 6.02, 0, 128), (7.92, 4.80, 0, 62)])); L = D([xoay([(0, .474), (.258, .474), (.268, .481), (.270, .488), (.269, .495), (.264, .500), (0, .500)], 56, 'go-nau', vat=.0014, goc=40, uv=.8)] + [chan_go((.17 * math.cos(q), .17 * math.sin(q), .476), (.22 * math.cos(q), .22 * math.sin(q), 0), .013, .0088, 'go-nau', .002) for q in (.8, 2.37, 3.94, 5.5)], 7.60, 5.42) + D(den_dung(1.52), 8.16, 5.62, 0, 178) + D(sach(2), 7.50, 5.34, .50, 30) + D(sach(1), 7.50, 5.34, .522, 12) + D(cay_ban(0, .055, .10, 'chau-toi', 34), 7.68, 5.52, .50)
    L += bien(khung_tranh(.66, 1.07, 'in-ap-phich', 'thep-den', .006, .028), khung_he('-x', (9., 4.26, .88))) + bien(may_lanh(1.19, .32), khung_he('-x', (9., .73, 2.58))); th('tren-goc-doc', L)
    th('tren-cay', D(chau(.215, .370, 'chau-toi', day=.018, kieu='bau'), 8.52, 3.36) + bien(ficus(1.66, .40, 46, 5, 620, .26, .118, 'la-sung'), dich(8.52, 3.36, .33)) + D(chau(.175, .340, 'chau-dong', day=.016), 5.80, 6.98, .318) + bien(ficus(1.30, .36, 47, 5, 420, .28, .108, 'la-sung'), dich(5.80, 6.98, .61)) + D(chau(.180, .420, 'chau-xam'), 1.62, 6.75) + bien(cau_kieng(10, 1.15, 48, 0., 'la-cay', 13, (6, 52), .028, tranh=lambda V: not ((V[:, 0] + 1.62 < 1.32) | (V[:, 1] + 6.75 > 7.27) | ((V[:, 0] + 1.62 > 1.40) & (V[:, 1] + 6.75 > 6.82) & (V[:, 2] + .38 < .76)) | ((V[:, 0] + 1.62 > 1.50) & (V[:, 1] + 6.75 > 7.0) & (V[:, 2] + .38 > 1.05))).any()), dich(1.62, 6.75, .38)))
    # phòng dựng phim sau vách kính
    L = [hop(4.55, 7.25, .12, .80, .705, .74, 'go-soi', r=.003, go=0, uv=1.15)] + [hop(x - .02, x + .02, y - .02, y + .02, 0, .705, 'thep-den', r=.003) for x in (4.64, 7.16) for y in (.18, .74)] + [hop(4.64, 7.16, .17, .19, .62, .705, 'thep-den', r=.002)]
    for x in (5.22, 6.52): L += D([hop(-.310, .310, -.020, .008, .125, .480, 'nhua-den', r=.003), xoay([(0, 0), (.108, 0), (.110, .004), (.108, .008), (.020, .012), (.016, .020), (.016, .30)], 36, 'nhom-xam', vat=.0012).bien(dich(0, -.045, 0)), hop_bo(.42, .125, .012, .008, 'nhom-xam', .002).bien(dich(0, .26, 0)), hop_tron(.062, .108, .030, .014, 'nhua-den', seg=3, phong=.004).bien(dich(-.30, .27, .015)), tam_anh([(.302, .0084, .133), (-.302, .0084, .133), (-.302, .0084, .473), (.302, .0084, .473)], (0, 0, 1, 1), 'man-hinh-dung')], x, .36, .74)
    L += [hop(8.58, 8.98, .25, 2.35, .08, .62, 'go-nau-sang', r=.003, go=1, uv=1.1)] + [hop(8.564, 8.58, .27 + i * .69, .95 + i * .69, .095, .605, 'go-soi', r=.002, go=2, uv=1.1, lech=(i * .3, .1)) for i in range(3)] + [hop(x - .02, x + .02, y - .02, y + .02, 0, .08, 'thep-den', r=.002) for x in (8.64, 8.92) for y in (.32, 2.28)] + D(sach(0), 8.78, 1.9, .62, 85) + D(sach(3), 8.78, 1.9, .642, 97) + D(cay_ban(2, .075, .125, 'chau-trang', 35), 8.78, .55, .62); th('tren-phong-dung', L); C.ban('tren-ghe-dung', ghe_xoay('luoi-xam', 'nhua-den', 'vai-xam', 9), U([(5.27, 1.22, 0, 176), (6.57, 1.24, 0, 186)]))
    th('tren-xa', [hop(5.78, 5.90, YK, 7.3, 2.75, 3.10, 'thep-den', r=.003)]); C.ban('den-lon-tren', den_lon(.043, .135), U([(x, y, z, 0) for x, y, z in ((5.84, 5.43, 2.75), (5.84, 4.71, 2.75), (7.62, 2.80, 2.86), (4.6, 2.80, 2.86), (6.04, 2.52, 2.86), (7.45, 2.52, 2.86), (4.5, 2.52, 2.86))]))
    # kệ gỗ trên tường gạch phía sau
    r = np.random.default_rng(5); L = [hop(1.55, 3.35, 7.03, 7.29, z, z + .034, 'go-nau-sang', r=.002, go=0, uv=1.1) for z in (1.10, 1.55)] + [hop(x - .012, x + .012, 7.05, 7.29, z - .14, z, 'thep-den', r=.002) for x in (1.75, 3.15) for z in (1.10, 1.55)]; x = 2.02
    for i in range(12): h, t = r.uniform(.19, .245), r.uniform(.016, .036); L += bien(sach(i % 4, .150, h, t), dich(x, 7.175, 1.134 + h / 2) @ np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])); x += t + .0012
    L += D(sach(1), 1.74, 7.16, 1.134, 90) + D(sach(0), 1.74, 7.16, 1.156, 82) + D(sach(2), 2.05, 7.16, 1.584, 94) + D(cay_ban(0, seed=36), 3.12, 7.15, 1.134) + D(cay_ban(3, m='chau-dong', seed=37), 2.80, 7.15, 1.584); L += [hop(1.45, 3.40, 6.86, 7.28, .08, .72, 'go-nau-sang', r=.003, go=0, uv=1.1), hop(1.52, 3.33, 6.92, 7.25, 0, .08, 'nhua-den', r=.002)] + [hop(1.47 + i * .645, 2.105 + i * .645, 6.844, 6.86, .095, .705, 'go-soi', r=.002, go=2, uv=1.1, lech=(i * .3, .4)) for i in range(3)]; th('tren-ke', L)
