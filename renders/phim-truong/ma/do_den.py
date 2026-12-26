# -*- coding: utf-8 -*-
"""Đèn và chân đèn: chân đỡ ba khúc, chân C, bao cát, đầu Fresnel, chao bát giác trên cần, đèn cây chao vải, đèn kẹp, đèn bàn.
Hàm nào mang nguồn sáng thì nhận tên nhóm đèn ('den1'..'den5'); None là đèn tắt."""
import math, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from cong_cu import *
import vat_lieu as V
from phong import Rx, Ry, Rz, Tr, tru, ong_noi, tu_toi, huong, nhom

RAD = math.radians
KELVIN = {2700: (1., .60, .28), 2900: (1., .65, .33), 3200: (1., .71, .42), 3600: (1., .78, .53), 4300: (1., .87, .70), 5200: (1., .95, .89), 6500: (.93, .96, 1.)}


def nguon(ten, kieu, M, w, mau, den, **k):
    """Nguồn sáng thật của Blender, rọi theo -Z của M."""
    L = bpy.data.lights.new(ten, kieu)
    L.energy, L.color = w, KELVIN.get(mau, mau)
    for a, b in k.items():
        setattr(L, a, b)
    o = bpy.data.objects.new(ten, L)
    o.matrix_world = M
    o['den'] = den
    bo_suu_tap('den').objects.link(o)
    return o


# ------------------------------------------------------------------ chân đèn
def num_van(k=1.):
    """Núm vặn chữ T bằng nhựa đen trên trục ren, trục theo Z."""
    ds = [(tru(.004 * k, .026 * k, 10), Matrix(), 0)]
    ho = vat([(0, .018 * k), (.0105 * k, .018 * k), (.0125 * k, .024 * k), (.0125 * k, .036 * k), (.009 * k, .040 * k), (0, .040 * k)], [0, .002, .002, .002, .002, 0], 2)
    t = tien('n', ho, 18)
    for v in t.vertices:                               # ba thuỳ cho dễ vặn
        a = math.atan2(v.co.y, v.co.x)
        q = 1 + .22 * math.cos(3 * a)
        v.co.x *= q
        v.co.y *= q
    ds.append((t, Matrix(), 0))
    return gop('num-van', ds)


def chan_den(ten, x, y, cao, xoay=0, r0=.0175, mo=.46, bao=None, dau='chot', mau='#1C1D1F'):
    """Chân đèn ba chạc: ống lồng ba khúc, đai khoá, thanh giằng. dau: 'chot' hoặc 'u' (đỡ thanh phông)."""
    M = Tr(x, y, 0) @ Rz(xoay)
    son = V.sat_son(mau, .40, .2, xuoc=.7)
    bac = V.nhom_xuoc('#9B9C9B', .32)
    ds = []
    z1, z2 = min(1.18, cao * .42), min(2.10, cao * .72)
    ds += [(tru(r0, z1 - .10, 20, .002), Tr(0, 0, .10), 0), (tru(r0 - .003, z2 - z1 + .02, 18, .001), Tr(0, 0, z1 - .01), 1), (tru(r0 - .006, cao - z2 + .02, 16, .001), Tr(0, 0, z2 - .01), 1)]
    nv = num_van()
    for z, r in ((z1, r0 + .0055), (z2, r0 + .0025)):
        ds.append((tien('dai', vat([(r - .006, -.028), (r, -.028), (r + .001, -.010), (r + .001, .016), (r - .002, .022), (r - .008, .022)], [0, .002, .001, .002, .002, 0], 2), 20), Tr(0, 0, z), 2))
        ds.append((hop('tai', .020, .024, .026, .004, 2), Tr(r + .006, 0, z - .012), 2))
        ds.append((nv, Tr(r + .012, 0, z + .001) @ Ry(90), 2))
    zt, zd = .46, .135
    for z, r in ((zt, r0 + .010), (zd, r0 + .009)):
        ds.append((tien('o', vat([(r0 - .001, -.018), (r, -.018), (r, .018), (r0 - .001, .018)], [0, .003, .003, 0], 2), 20), Tr(0, 0, z), 2))
    ds.append((nv, Tr(r0 + .008, 0, zt) @ Rz(0) @ Ry(90), 2))
    for i in range(3):
        A = Rz(60 + 120 * i)
        a, b = Vector((r0 + .012, 0, zt)), Vector((mo, 0, .014))
        d = b - a
        c = a + d * .56
        ds.append((hop('chan', .013, .024, d.length, .003, 2), A @ tu_toi(a, b) @ Rz(0), 0))
        e = Vector((r0 + .010, 0, zd))
        for s in (-1, 1):
            ds.append((hop('giang', .0032, .013, (c - e).length, .001, 1), A @ Tr(0, s * .0155, 0) @ tu_toi(e, c), 1))
        ds.append((tru(.0042, .038, 8), A @ Tr(c.x, -.019, c.z) @ Rx(-90), 1))
        ds.append((hop('tai', .018, .038, .020, .003, 1), A @ Tr(r0 + .012, 0, zt - .010), 2))
        ds.append((hop('tai', .016, .038, .018, .003, 1), A @ Tr(r0 + .010, 0, zd - .009), 2))
        ds.append((hop('de', .020, .032, .040, .006, 2), A @ tu_toi(b - d.normalized() * .030, b + d.normalized() * .01), 3))
    if dau == 'chot':
        ds.append((tien('chot', vat([(0, 0), (.011, 0), (.011, .012), (.0079, .014), (.0079, .030), (.0062, .032), (.0062, .038), (.0079, .040), (.0079, .052), (0, .052)], [0, .001, .001, .0005, .0005, .0005, .0005, .0005, .001, 0], 1), 16), Tr(0, 0, cao - .03), 1))
    else:
        ds.append((hop('u', .034, .060, .006, .0015, 1), Tr(0, -.0, cao - .040), 2))
        for s in (-1, 1):
            ds.append((hop('u', .034, .006, .052, .0015, 1), Tr(0, s * .027, cao - .040), 2))
        ds.append((nv, Tr(0, -.030, cao - .016) @ Rx(90) @ Tr(0, 0, -.004), 2))
    ob = dat(ten, gop(ten, ds), [son, bac, V.nhua('#161617', .45), V.cao_su()], M, tron=35)
    if bao:
        s, m = bao
        A = M @ Rz(60 + 120 * (0 if s > 0 else 1))
        bao_cat_yen(ten + '-bao', A @ Tr(mo * .60, 0, .235) @ Rz(0), m)
    return ob


def bao_cat_yen(ten, M, mau='#1A1B1D', hat=3, k=1.):
    """Bao cát hai túi vắt qua chân đèn; gốc ở chỗ vắt, hai túi thõng xuống chạm sàn theo ±Y."""
    rs = np.random.RandomState(hat)
    z0 = -(M.translation.z)                               # sàn theo hệ riêng (M chỉ xoay quanh Z)
    ds = []
    for s in (-1, 1):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=2)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=11, use_grid_fill=True)
        W, H, D = .125 * k, .098 * k, .046 * k
        for v in bm.verts:
            x, y, z = v.co
            day = (max(0, 1 - abs(x) ** 2.5) * max(0, 1 - abs(z) ** 2.5)) ** .5      # phồng tròn như gối, dẹp dần về mép may
            bung = 1 - .42 * z                                                        # cát dồn xuống đáy
            eo = 1 - .055 * (1 - z * z) * abs(x) ** 3 + .03 * (1 - z) * .5
            cao = 1 - .050 * (1 - x * x) * abs(z) ** 3
            nhan = (.0050 * math.sin(9 * x + 1.7 * math.sin(3 * z + hat) + hat) * max(0, z + .25) + .0028 * math.sin(7 * x - 8 * z + hat * 2) + .0022 * math.sin(17 * x + 5 * z)) * day
            v.co = Vector((x * W * eo + .004 * math.sin(3 * z + s), y * (D * 1.35 * day * bung + nhan), z * H * cao))
        t = tu_bm('tui', bm)
        # túi nằm nghiêng tựa sàn
        A = Tr(0, s * (.088 * k), z0 + H * .95) @ Rx(s * -13)
        ds.append((t, A, 0))
        # viền may và quai
        vi = [Vector((W * 1.0 * math.copysign(abs(math.cos(a)) ** .75, math.cos(a)), 0, H * 1.0 * math.copysign(abs(math.sin(a)) ** .75, math.sin(a)))) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
        ds.append((ong('vien', vi, .0038 * k, 6, kin=True), A, 1))
    # đai vắt qua chân
    zt = .012
    P = [(0, -.090 * k, z0 + .165 * k), (0, -.050 * k, -.028), (0, -.016 * k, zt), (0, .016 * k, zt), (0, .050 * k, -.028), (0, .090 * k, z0 + .165 * k)]
    td = [(-.022 * k, -.0016), (.022 * k, -.0016), (.022 * k, .0016), (-.022 * k, .0016)]
    D = duong_cong(P, 5)
    VV, FF = [], []
    for i, p in enumerate(D):
        t = (D[min(i + 1, len(D) - 1)] - D[max(i - 1, 0)]).normalized()
        m = Vector((1, 0, 0)).cross(t)
        for a, b in td:
            VV.append(p + Vector((a, 0, 0)) + m * b)
    for i in range(len(D) - 1):
        for j in range(4):
            FF.append((i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j))
    ds.append((luoi('dai', VV, FF), Matrix(), 2))
    return dat(ten, gop(ten, ds), [V.bao_cat(mau), V.nhua('#0F0F10', .7), V.bao_cat('#A8542F')], M, tron=50)


def chan_c(ten, x, y, cao, xoay=0, bao=True):
    """Chân C thép mạ: ba chân cong chồng ba tầng, cột ba khúc, khoá đai."""
    M = Tr(x, y, 0) @ Rz(xoay)
    ma_, den = V.nhom_xuoc('#B2B1AC', .20), V.nhua('#141415', .45)
    ds = []
    for i, (a, z) in enumerate(((0, .300), (122, .262), (240, .224))):
        P = [(.018, 0, z), (.055, 0, z + .004), (.100, 0, z - .012), (.36, 0, .050), (.43, 0, .017), (.475, 0, .0135)]
        ds.append((ong('c', duong_cong(P, 5), .0125, 12), Rz(a), 0))
        ds.append((tien('o', vat([(.0165, -.019), (.0245, -.019), (.0245, .019), (.0165, .019)], [0, .003, .003, 0], 2), 20), Tr(0, 0, z), 0))
        ds.append((tien('d', vat([(0, -.004), (.0150, -.004), (.0162, .006), (.0150, .026), (0, .026)], [0, .003, .003, .003, 0], 2), 14), Rz(a) @ Tr(.466, 0, .0135) @ Ry(90), 1))
    z1, z2 = 1.22, min(2.05, cao - .25)
    ds += [(tru(.0175, z1 - .06, 20, .002), Tr(0, 0, .06), 0), (tru(.0150, z2 - z1 + .02, 18), Tr(0, 0, z1 - .01), 0), (tru(.0125, cao - z2 + .02, 16), Tr(0, 0, z2 - .01), 0)]
    tay = gop('tay', [(tru(.0046, .034, 10), Matrix(), 0), (hop('t', .058, .011, .011, .0045, 2), Tr(0, 0, .034), 0)])
    for z, r in ((z1, .0225), (z2, .0195)):
        ds.append((tien('dai', vat([(r - .007, -.030), (r, -.030), (r + .001, -.006), (r + .001, .020), (r - .007, .020)], [0, .002, .001, .003, 0], 2), 20), Tr(0, 0, z), 0))
        ds.append((hop('tai', .022, .022, .022, .004, 2), Tr(r + .006, 0, z - .008), 0))
        ds.append((tay, Tr(r + .014, 0, z + .003) @ Ry(90) @ Rz(30), 0))
    dat(ten, gop(ten, ds), [ma_, den], M, tron=35)
    if bao:
        bao_cat_yen(ten + '-bao', M @ Rz(122) @ Tr(.265, 0, .125), '#1A1B1D', 7)


def dau_kep(M, k=1.):
    """Đầu kẹp hai đĩa của chân C: trục theo Y riêng."""
    r = .032 * k
    ho = vat([(0, 0), (r, 0), (r, .010 * k), (r * .8, .013 * k), (0, .013 * k)], [0, .002, .002, .002, 0], 2)
    d = tien('dia', ho, 28)
    tay = gop('tay', [(tru(.0052, .040, 10), Matrix(), 0), (hop('t', .066, .013, .013, .005, 2), Tr(0, 0, .040), 0)])
    return [(d, M @ Rx(-90), 0), (d, M @ Rx(90), 0), (tay, M @ Tr(0, .012, 0) @ Rx(-90) @ Rz(25), 0)]


# ------------------------------------------------------------------ đầu Fresnel
def dau_fresnel(ten, M, nghieng=-25, k=1., den=None, w=0., mau=3200, mo=48, canh=(58, 62, 42, 48), son='#26292C', treo=False, ga=.55):
    """Đầu đèn Fresnel vỏ thép có gờ tản nhiệt, thấu kính nấc, bốn cánh chắn, càng chữ U. Gốc ở chốt càng (treo: càng hướng lên).
    Trục rọi +Y sau khi nghiêng quanh X."""
    W, H, D = .235 * k, .245 * k, .245 * k
    Rk = .078 * k
    B = M @ Tr(0, 0, (-.215 * k if treo else .215 * k)) @ Rx(nghieng)
    ds = []
    # thân: hộp vai tròn đùn dọc Y
    ho = chu_nhat_bo(W, H, .045 * k, 5)
    t = tam('than', ho, D, .004 * k, 2)
    ds.append((t, Tr(0, D * .42, 0) @ Rx(90), 0))
    ds.append((tam('duoi', chu_nhat_bo(W * .80, H * .80, .035 * k, 5), .045 * k, .006 * k, 2), Tr(0, -D * .58 + .001, 0) @ Rx(90), 0))
    for i in range(6):                                                   # gờ tản nhiệt trên lưng
        ds.append((tam('go', chu_nhat_bo(W + .012 * k, H + .012 * k, .049 * k, 5), .0032 * k, .001 * k, 1), Tr(0, -D * .06 - i * .018 * k, 0) @ Rx(90), 0))
    for s in (-1, 1):                                                     # khe thoát nóng hông
        for i in range(4):
            ds.append((hop('khe', .003 * k, .040 * k, .006 * k, .001, 1), Tr(s * (W / 2 + .0005), D * .22, -.045 * k + i * .024 * k), 3))
    # vành trước, giá cài cánh chắn
    vanh = vat([(Rk, .0), (Rk + .024 * k, .0), (Rk + .026 * k, .010 * k), (Rk + .020 * k, .022 * k), (Rk + .004 * k, .024 * k), (Rk, .018 * k)], [0, .002, .003, .003, .002, 0], 2)
    ds.append((tien('vanh', vanh, 40), Tr(0, D * .42, 0) @ Rx(-90), 0))
    for a in (45, 135, 225, 315):
        ds.append((hop('tai', .030 * k, .012 * k, .016 * k, .003 * k, 2), Tr(0, D * .42 + .026 * k, 0) @ Ry(a) @ Tr(0, 0, Rk + .012 * k), 0))
    # khung cài: vành mỏng
    ds.append((tien('khung', [(Rk + .010 * k, 0), (Rk + .030 * k, 0), (Rk + .030 * k, .0022), (Rk + .010 * k, .0022)], 32), Tr(0, D * .42 + .030 * k, 0) @ Rx(-90), 0))
    # bốn cánh chắn: trên, dưới, trái, phải
    yk = D * .42 + .034 * k
    a0, a1, b1, h1 = .085 * k, .070 * k, .120 * k, .135 * k
    la = lambda w0, w1, h: tam('la', [(-w0, 0), (w0, 0), (w1, h), (-w1, h)], .0018, .0005, 1)
    for i, (xo, goc_, w0, w1, h) in enumerate(((0, canh[0], .098 * k, .070 * k, .150 * k), (180, canh[1], .098 * k, .070 * k, .150 * k), (90, canh[2], .094 * k, .128 * k, .150 * k), (270, canh[3], .094 * k, .128 * k, .150 * k))):
        A = Tr(0, yk, 0) @ Ry(xo) @ Tr(0, 0, .100 * k) @ Rx(-(90 - goc_)) if False else Tr(0, yk, 0) @ Ry(xo) @ Tr(0, .001, .102 * k) @ Rx(90 - goc_ + 0)
        # lá mở ra phía trước: bản gốc nằm trong XY (Y dọc lá), dựng về +Y rồi nghiêng ra ngoài
        ds.append((la(w0, w1, h), Tr(0, yk, 0) @ Ry(xo) @ Tr(0, .001, .102 * k) @ Rx(goc_ - 0), 0))
        ds.append((tru(.0036 * k, 2 * w0 * .9, 8), Tr(0, yk, 0) @ Ry(xo) @ Tr(-w0 * .9, .002, .102 * k) @ Ry(90), 1))
    # càng chữ U
    u = W / 2 + .016 * k
    P = [(-u, 0, 0), (-u, 0, -.150 * k), (-u + .020 * k, 0, -.182 * k), (0, 0, -.190 * k), (u - .020 * k, 0, -.182 * k), (u, 0, -.150 * k), (u, 0, 0)]
    td = [(-.0022, -.013 * k), (.0022, -.013 * k), (.0022, .013 * k), (-.0022, .013 * k)]
    D_ = duong_cong(P, 5)
    VV, FF = [], []
    for i, p in enumerate(D_):
        t_ = (D_[min(i + 1, len(D_) - 1)] - D_[max(i - 1, 0)]).normalized()
        m = t_.cross(Vector((0, 1, 0)))
        for a, b in td:
            VV.append(p + m * a + Vector((0, b, 0)))
    for i in range(len(D_) - 1):
        for j in range(4):
            FF.append((i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j))
    FF += [(3, 2, 1, 0), tuple(len(VV) - 4 + j for j in range(4))]
    C = [(luoi('cang', VV, FF), M @ Tr(0, 0, (-.215 if treo else .215) * k) @ (Rx(180) if treo else Matrix()), 1)]
    nv = num_van(1.25 * k)
    for s in (-1, 1):
        C.append((tru(.014 * k, .010 * k, 16, .002), M @ Tr(s * (u - .006 * k), 0, (-.215 if treo else .215) * k) @ Ry(90 * s), 1))
    C.append((nv, M @ Tr(u + .004 * k, 0, (-.215 if treo else .215) * k) @ Ry(90), 2))
    if not treo:
        C.append((tien('coc', vat([(0, -.045 * k), (.014 * k, -.045 * k), (.016 * k, -.020 * k), (.016 * k, .012 * k), (.012 * k, .026 * k), (0, .026 * k)], [0, .002, .002, .002, .002, 0], 2), 18), M, 1))
        C.append((num_van(.9 * k), M @ Tr(.014 * k, 0, -.018 * k) @ Ry(90), 2))
    else:                                                                    # móc treo ống 48 mm
        C.append((tru(.008 * k, .06, 12), M @ Tr(0, 0, -.03), 1))
        hk = [(.030, 0, .026), (.031, 0, .060), (.024, 0, .085), (0, 0, .096), (-.024, 0, .085), (-.031, 0, .062)]
        C.append((ong('moc', duong_cong(hk, 5), 1.0, tiet=[(.0045 * a, .014 * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), M, 1))
        C.append((hop('de', .066, .030, .012, .003, 1), M @ Tr(0, 0, .018), 1))
        C.append((num_van(.9), M @ Tr(.030, 0, .040) @ Ry(90), 2))
    # núm chỉnh chụm sáng sau lưng, dây nguồn
    ds.append((tru(.016 * k, .024 * k, 18, .003), Tr(.05 * k, -D * .58 - .045 * k, -.05 * k) @ Rx(90), 2))
    ds.append((tru(.012 * k, .035 * k, 14, .003), Tr(-.05 * k, -D * .58 - .045 * k, -.06 * k) @ Rx(90), 2))
    ds2 = [(m, B @ A, i) for m, A, i in ds] + C
    vl = [V.sat_son(son, .42, .2, xuoc=.6), V.nhom_xuoc('#83847F', .36), V.nhua('#131314', .5), V.son_toi('#050506', .8)]
    dat(ten, gop(ten, ds2), vl, tron=32)
    # thấu kính nấc
    ho = [(0, .012 * k)]
    n = 9
    for i in range(n):
        r = Rk * (i + 1) / n
        ho += [(r - .0006, .012 * k - .0030 * k * (.4 + i / n)), (r, .012 * k - .0002)]
    ho[-1] = (Rk, .010 * k)
    L = tien('kinh', ho, 48)
    mk = B @ Tr(0, D * .42 + .002, 0) @ Rx(-90)
    if den:
        ob = dat(ten + '-kinh', L, V.kinh_fresnel(KELVIN[mau]), mk, tron=20)
        ob['den'] = den
        nguon(ten + '-roi', 'SPOT', B @ Tr(0, D * .42 + .030 * k, 0) @ Rx(90), w, mau, den, spot_size=RAD(mo), spot_blend=ga, shadow_soft_size=.055 * k)
    else:
        dat(ten + '-kinh', L, V.son_bong('#3C4247', .10, coat=.8), mk, tron=20)
    return B


# ------------------------------------------------------------------ chao sáng bát giác trên cần dài
def chao_bat_giac(ten, tam_, dich, den='den4', w=70., mau=4300, D=1.2, sau=.40):
    """Chao tám cạnh đường kính D, mặt tản sáng ở tam_, hướng về dich."""
    c, d = Vector(tam_), (Vector(dich) - Vector(tam_)).normalized()
    M = Matrix.Translation(c) @ huong(d) @ Rz(0)
    R = D / 2
    G = [Vector((math.cos(RAD(22.5 + 45 * i)), math.sin(RAD(22.5 + 45 * i)), 0)) for i in range(8)]
    # vỏ vải đen: phồng cong từ vành ngoài về cổ, căng giữa các gọng
    n, m = 12, 6
    VV, FF = [], []
    for j in range(n + 1):
        t = j / n
        r = R * (1 - t) ** .62 * .87 + R * .13 * (1 - t)
        r = max(r, .085)
        z = -sau * t ** 1.25
        for i in range(8):
            for q in range(m):
                s = q / m
                p = G[i].lerp(G[(i + 1) % 8], s)
                lom = 1 - .045 * math.sin(math.pi * s) * math.sin(math.pi * min(1, t * 1.05)) ** .7       # vải võng vào giữa hai gọng
                VV.append(Vector((p.x * r * lom, p.y * r * lom, z)))
    w8 = 8 * m
    for j in range(n):
        for i in range(w8):
            FF.append((j * w8 + i, j * w8 + (i + 1) % w8, (j + 1) * w8 + (i + 1) % w8, (j + 1) * w8 + i))
    # vành trước gập vào 45 mm quanh mặt tản sáng
    for rr, z in ((R, .052), (R - .004, .052)):
        for i in range(8):
            for q in range(m):
                p = G[i].lerp(G[(i + 1) % 8], q / m)
                VV.append(Vector((p.x * rr, p.y * rr, z)))
    a, b, e = 0, (n + 1) * w8, (n + 2) * w8
    for i in range(w8):
        k = (i + 1) % w8
        FF.append((a + k, a + i, b + i, b + k))
        FF.append((b + k, b + i, e + i, e + k))
    # mặt trong vành
    g = len(VV)
    for i in range(8):
        for q in range(m):
            p = G[i].lerp(G[(i + 1) % 8], q / m)
            VV.append(Vector((p.x * (R - .006), p.y * (R - .006), .002)))
    for i in range(w8):
        k = (i + 1) % w8
        FF.append((e + k, e + i, g + i, g + k))
    vo = luoi('vo', VV, FF)
    dat(ten + '-vo', vo, V.vai_tho('#17181A', .0018, .3, .85, .1), M, tron=28)
    # gọng, cổ, thân đèn
    ds = []
    for i in range(8):
        P = []
        for j in range(n + 1):
            t = j / n
            r = max(.085, R * (1 - t) ** .62 * .87 + R * .13 * (1 - t))
            P.append(G[i] * (r + .004) + Vector((0, 0, -sau * t ** 1.25)))
        ds.append((ong('gong', P, .0042, 6), Matrix(), 0))
    ds.append((tien('co', vat([(.078, 0), (.100, 0), (.100, .022), (.086, .030), (.078, .030)], [0, .003, .003, .003, 0], 2), 32), Tr(0, 0, -sau - .026), 0))
    # thân đèn COB: hộp tròn có gờ tản nhiệt
    ho = [(0, 0), (.058, 0), (.062, .006)]
    for i in range(9):
        z = .020 + i * .016
        ho += [(.062, z), (.052, z + .001), (.052, z + .007), (.062, z + .008)]
    ho += [(.062, .190), (.058, .235), (.040, .245), (0, .245)]
    ds.append((tien('than', ho, 32), Tr(0, 0, -sau - .026) @ Rx(180), 1))
    ds.append((tru(.050, .012, 24, .003), Tr(0, 0, -sau - .270) @ Rx(180), 0))
    dat(ten + '-khung', gop(ten + '-khung', ds), [V.nhom_xuoc('#3C3D3E', .4), V.sat_son('#1D1E20', .42, .3)], M, tron=35)
    # mặt tản sáng: vải trắng phát sáng, giữa sáng hơn mép
    n2 = 10
    VV, FF = [Vector((0, 0, 0))], []
    for j in range(1, n2 + 1):
        r = (R - .006) * j / n2
        for i in range(8):
            for q in range(m):
                p = G[i].lerp(G[(i + 1) % 8], q / m)
                VV.append(Vector((p.x * r, p.y * r, .010 * (1 - (j / n2) ** 2))))
    for i in range(w8):
        FF.append((0, 1 + i, 1 + (i + 1) % w8))
    for j in range(n2 - 1):
        for i in range(w8):
            a_ = 1 + j * w8 + i
            b_ = 1 + j * w8 + (i + 1) % w8
            FF.append((a_, a_ + w8, b_ + w8, b_))
    ob = dat(ten + '-mat', luoi('mat-tan', VV, FF), mat_tan(w, KELVIN[mau]), M, tron=60)
    ob['den'] = den
    return M


def mat_tan(manh, mau):
    s = V.N('mat-tan')
    o = s.toa()
    x = s.n('VectorMath', {0: o}, operation='LENGTH').outputs[1]
    f = s.doi(x, .0, .60, 1.25, .62, True)
    v = s.nhieu(o, 5, 3)
    # lưới tổ ong mềm gắn trước chao: ánh sáng gom về phía ghế, ít tràn ra sàn và phông
    g = s.n('NewGeometry')
    c = s.toan('ABSOLUTE', s.n('VectorMath', {0: g.outputs['Incoming'], 1: g.outputs['Normal']}, operation='DOT_PRODUCT').outputs[1])
    gom = s.toan('MAXIMUM', s.toan('MULTIPLY', s.toan('POWER', c, 3.2), 1.35), s.toan('MULTIPLY', s.n('LightPath').outputs['Is Glossy Ray'], .8))
    e = s.n('Emission', {'Color': (*mau, 1), 'Strength': s.toan('MULTIPLY', s.toan('MULTIPLY', s.toan('MULTIPLY', f, manh), gom), s.doi(v, .3, .7, .95, 1.05))}).outputs[0]
    d = s.n('BsdfDiffuse', {'Color': (.62, .62, .60, 1)}).outputs[0]
    m = s.xong(s.n('AddShader', {0: e, 1: d}).outputs[0])
    m.cycles.emission_sampling = 'FRONT'
    return m


def can_dai(ten, goc_, M_chao, sau=.40, xoay=0, cao=2.62):
    """Chân đứng ở goc_ (x, y), cần nghiêng nối tới cổ chao, đối trọng bao cát ở đuôi cần."""
    x, y = goc_
    chan_den(ten + '-chan', x, y, cao, xoay=xoay, r0=.0190, mo=.52, bao=(1.0, '#1A1B1D'))
    co = M_chao @ Vector((0, 0, -sau - .10))
    tru_ = Vector((x, y, cao + .035))
    d = (co - tru_)
    L = d.length
    d.normalize()
    dau = tru_ + d * (L - .015)
    duoi = tru_ - d * .62
    ds = [(*ong_noi(duoi, dau, .0140, 16), 0), (*ong_noi(tru_ - d * .05, tru_ + d * L * .52, .0172, 16), 0)]
    ngang = d.cross(Vector((0, 0, 1))).normalized()
    Mk = Matrix.Translation(tru_) @ Matrix((( ngang.x, d.x, 0, 0), (ngang.y, d.y, 0, 0), (ngang.z, d.z, 1, 0), (0, 0, 0, 1)))
    ds += [(hop('khop', .050, .070, .052, .006, 2), Mk @ Tr(0, 0, -.026), 1), (tru(.020, .05, 18, .003), Mk @ Tr(0, 0, -.070), 1), (num_van(1.3), Mk @ Tr(.026, 0, 0) @ Ry(90), 2)]
    # khớp nối cổ chao
    ds += [(hop('khop', .036, .050, .040, .006, 2), Matrix.Translation(dau) @ huong(d) @ Tr(0, 0, -.02), 1)]
    ds.append((*ong_noi(dau, M_chao @ Vector((0, 0, -sau - .13)), .012, 12), 1))
    ds.append((*ong_noi(duoi, duoi - d * .02, .017, 14), 2))
    dat(ten + '-can', gop(ten + '-can', ds), [V.nhom_xuoc('#8C8D8B', .34), V.sat_son('#1C1D1F', .4), V.nhua('#141415', .5)], tron=35)
    # bao cát treo đuôi cần
    q = duoi + d * .10
    ds = [(ong('q', duong_cong([(0, 0, .017), (.0, .016, .0), (0, .012, -.05), (0, 0, -.12), (0, -.012, -.05), (0, -.016, 0), (0, 0, .017)], 4), .0035, 6), Matrix.Translation(q), 2)]
    dat(ten + '-quai', gop(ten + '-quai', ds), [V.bao_cat(), V.nhua(), V.bao_cat('#A8542F')], tron=40)
    bao_treo(ten + '-doi-trong', q + Vector((0, 0, -.245)), math.degrees(math.atan2(d.y, d.x)) + 90)
    return tru_, d


def bao_treo(ten, p, xoay, k=1.):
    """Bao cát treo thõng: hai túi áp nhau."""
    ds = []
    for s in (-1, 1):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=2)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=9, use_grid_fill=True)
        for v in bm.verts:
            x, y, z = v.co
            day = max(0, 1 - max(abs(x), abs(z)) ** 3.0) ** .5
            bung = 1 - .42 * z
            v.co = Vector((x * .125 * k * (1 - .10 * (z + 1) / 2), y * .040 * k * day * bung + .0035 * math.sin(7 * x + 3 * z + s) * day, z * .105 * k))
        ds.append((tu_bm('tui', bm), Tr(0, s * .030 * k, 0) @ Rx(s * 5), 0))
    return dat(ten, gop(ten, ds), [V.bao_cat(), V.nhua('#0F0F10', .7)], Matrix.Translation(Vector(p)) @ Rz(xoay), tron=50)


# ------------------------------------------------------------------ đèn cây chao vải
def den_cay(ten, x, y, den='den1', w=22., cao=1.52):
    dong, sat = V.dong_thau(.28, .55), V.sat_son('#1E1D1C', .4)
    ds = [(tien('de', vat([(0, 0), (.140, 0), (.142, .006), (.138, .018), (.030, .024), (.014, .040), (0, .040)], [0, .002, .003, .006, .008, .006, 0], 3), 56), Matrix(), 1),
          (tru(.0085, cao - .25, 16), Tr(0, 0, .03), 0), (tien('g', vat([(.0085, -.012), (.0125, -.010), (.0125, .010), (.0085, .012)], [0, .003, .003, 0], 2), 16), Tr(0, 0, .72), 0),
          (tien('dui', vat([(0, 0), (.016, 0), (.019, .008), (.019, .045), (.016, .055), (0, .055)], [0, .002, .003, .003, .003, 0], 2), 20), Tr(0, 0, cao - .26), 0)]
    zc, hc, r1, r2 = cao - .28, .285, .235, .165                     # chao: đáy rộng, miệng hẹp
    # khung dây đỡ chao
    for i in range(3):
        a = RAD(120 * i + 15)
        ds.append((ong('n', [(0, 0, cao - .012), (r2 * .5 * math.cos(a), r2 * .5 * math.sin(a), cao - .010), ((r2 - .003) * math.cos(a), (r2 - .003) * math.sin(a), zc + hc - .006)], .0022, 6), Matrix(), 0))
    ds.append((tien('cum', vat([(0, 0), (.010, 0), (.011, .006), (.006, .016), (.004, .024), (0, .026)], [0, .002, .002, .002, .002, 0], 2), 16), Tr(0, 0, cao - .014), 0))
    ds.append((tru(.0030, .20, 8), Tr(0, 0, cao - .21), 0))
    dat(ten + '-than', gop(ten + '-than', ds), [dong, sat], Tr(x, y, 0), tron=35)
    n = 64
    ho = [(r1, 0), (r2, hc)]
    P, F, U = [], [], []
    for j in range(9):
        t = j / 8
        for i in range(n):
            a = 2 * math.pi * i / n
            r = r1 + (r2 - r1) * t + .0012 * math.sin(16 * a) * math.sin(math.pi * t)
            P.append((r * math.cos(a), r * math.sin(a), hc * t))
    for j in range(8):
        for i in range(n):
            F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    ch = luoi('chao', P, F)
    ob = dat(ten + '-chao', ch, chao_vai(w), Tr(x, y, zc), tron=60)
    ob['den'] = den
    vi = []
    for r, z in ((r1, 0), (r2, hc)):                                  # viền gấp may ở hai mép chao
        vi.append((tien('v', [(r - .0022, z - .002), (r + .0022, z - .002), (r + .0022 + (r2 - r1) / hc * .013 * (1 if z < .1 else -1), z + (.013 if z < .1 else -.013)), (r - .0010, z + (.013 if z < .1 else -.013))], n), Matrix(), 0))
    ob2 = dat(ten + '-vien', gop(ten + '-vien', vi), chao_vai(w * .55, 'vien'), Tr(x, y, zc), tron=30)
    ob2['den'] = den
    # bóng: cầu nhỏ phát sáng, đèn điểm lo phần rọi lên trần và xuống sàn
    b = tien('bong', [(.0325 * math.sin(a), -.0325 * math.cos(a)) for a in np.linspace(0, math.pi, 13)], 20)
    ob3 = dat(ten + '-bong', b, V.phat(KELVIN[2700], 60., 'bong-cay', chi_may=True, hai=True), Tr(x, y, cao - .165), tron=80)
    ob3['den'] = den
    ob3.visible_shadow = False
    o = nguon(ten + '-roi', 'POINT', Tr(x, y, cao - .165), w, 2700, den, shadow_soft_size=.032)
    for q in (ob, ob2):                                                # chao chặn tia của đèn điểm, phần xuyên vải do chính chao phát ra
        q.visible_shadow = True
    return ob


def chao_vai(w, ten='than'):
    """Vải lanh của chao đang sáng: nóng nhất ngang tầm bóng, nhạt dần về hai mép, thấy sợi dệt."""
    s = V.N('chao-vai-' + ten)
    o = s.toa()
    z = s.n('SeparateXYZ', {'Vector': o}).outputs[2]
    a = s.n('TexWave', {'Vector': o, 'Scale': 95., 'Distortion': 2.5, 'Detail': 2., 'Detail Scale': 2.}, bands_direction='Z').outputs[1]
    b = s.nhieu(s.n('Mapping', {'Vector': o, 'Scale': (420, 420, 30)}).outputs[0], 1, 2, .7)
    k = s.nhieu(o, 7, 3, .5)
    f = s.toan('ADD', s.toan('POWER', s.doi(s.toan('ABSOLUTE', s.toan('SUBTRACT', z, .115)), 0, .20, 1, 0, True), 1.4), .22)
    soi = s.toan('MULTIPLY', s.doi(a, .1, .9, .84, 1.10), s.doi(b, .32, .70, .80, 1.12))
    lp = s.n('LightPath').outputs['Is Camera Ray']
    e = s.toan('MULTIPLY', s.toan('MULTIPLY', f, soi), s.toan('MULTIPLY', s.toan('ADD', w * .15, s.toan('MULTIPLY', lp, 1.55 - w * .15)), s.doi(k, .3, .7, .94, 1.05)))
    em = s.n('Emission', {'Color': s.tron(s.doi(f, .2, 1.2), (1., .50, .20, 1), (1., .66, .36, 1)), 'Strength': e}).outputs[0]
    p = s.bs('#CDBE9F', .92, 0, s.go(s.toan('ADD', a, b), .3, .0006), Specular_IOR_Level=.15)
    m = s.xong(s.n('AddShader', {0: em, 1: p}).outputs[0])
    m.cycles.emission_sampling = 'FRONT_BACK'
    return m


# ------------------------------------------------------------------ đèn kẹp làm việc, đèn bàn
def den_kep(ten, p, dich, den='den3', w=26., mau=3600):
    """Đèn chụp nhôm nhỏ có kẹp lò xo, cổ ngỗng; p: miệng chụp, dich: chỗ rọi."""
    p, d = Vector(p), (Vector(dich) - Vector(p)).normalized()
    M = Matrix.Translation(p) @ huong(d)
    R = .078
    n = [(R * math.sin(t), -.082 * (1 - math.sin(t) ** 1.0) ** .62 if False else -.078 * math.cos(t) ** .8) for t in np.linspace(.26, math.pi / 2, 12)]
    ngoai = n + [(R + .0045, .0015), (R + .0035, .0045)]
    trong = [(r - .0014, z + .0008) for r, z in reversed(n)]
    chup = tien('chup', ngoai + trong, 44)
    ds = [(chup, Matrix(), 0), (tien('dui', vat([(0, -.150), (.017, -.150), (.021, -.142), (.021, -.084), (.026, -.078), (.026, -.070), (0, -.070)], [0, .003, .003, .002, .002, .001, 0], 2), 24), Matrix(), 1)]
    for i in range(6):
        ds.append((hop('khe', .003, .012, .020, .001, 1), Rz(60 * i) @ Tr(.0208, 0, -.128), 2))
    ob = dat(ten + '-chup', gop(ten + '-chup', ds), [V.nhom_xuoc('#B4B3AE', .30), V.sat_son('#1F3B35', .4), V.son_toi('#050506')], M, tron=35)
    b = tien('bong', [(0, -.012)] + [(.029 * math.sin(a), -.040 - .029 * math.cos(a) * -1) for a in np.linspace(.0, 2.4, 12)][1:], 22)
    ob = dat(ten + '-bong', b, V.phat(KELVIN[mau], 22., 'bong-kep', chi_may=True, hai=True), M, tron=80)
    ob['den'] = den
    ob.visible_shadow = False
    nguon(ten + '-roi', 'SPOT', M @ Tr(0, 0, .004) @ Rx(180), w, mau, den, spot_size=RAD(128), spot_blend=.75, shadow_soft_size=.030)
    return M


def den_ban(ten, x, y, z, xoay, den='den5', w=9.):
    """Đèn bàn tay gập nhỏ: đế tròn, hai tay thép, chao nón sơn xanh đêm. Rọi xuống mặt bàn."""
    M = Tr(x, y, z) @ Rz(xoay)
    son, thep_ = V.sat_son('#16304A', .34, .1), V.nhom_xuoc('#9A9A96', .3)
    A, B, C = Vector((0, 0, .028)), Vector((-.105, 0, .285)), Vector((.150, 0, .455))
    ds = [(tien('de', vat([(0, 0), (.078, 0), (.080, .010), (.070, .020), (.016, .026), (.010, .034), (0, .034)], [0, .002, .004, .005, .006, .003, 0], 3), 40), Matrix(), 0)]
    for s in (-1, 1):
        ds += [(*ong_noi(A + Vector((0, s * .0085, 0)), B + Vector((0, s * .0085, 0)), .0036, 10), 1), (*ong_noi(B + Vector((0, s * .0085, 0)), C + Vector((0, s * .0085, 0)), .0036, 10), 1)]
    for q in (A, B, C):
        ds.append((tru(.0105, .026, 16, .002), Matrix.Translation(q) @ Tr(0, -.013, 0) @ Rx(-90), 0))
    H = Matrix.Translation(C) @ Ry(20) @ Tr(.012, 0, -.018)
    ho = [(.0, .030), (.016, .030), (.021, .022), (.022, -.012), (.034, -.030), (.066, -.088), (.0675, -.094), (.0655, -.094), (.0645, -.088), (.033, -.032), (.0, -.024)]
    ds.append((tien('chao', vat(ho, [0, .004, .003, .006, .008, .002, 0, 0, .002, .006, 0], 2), 40), H, 0))
    dat(ten, gop(ten, ds), [son, thep_], M, tron=35)
    b = tien('bong', [(.022 * math.sin(a), -.056 - .022 * math.cos(a)) for a in np.linspace(0, math.pi, 11)], 18)
    ob = dat(ten + '-bong', b, V.phat(KELVIN[2900], 26., 'bong-ban', chi_may=True, hai=True), M @ H, tron=80)
    ob['den'] = den
    ob.visible_shadow = False
    nguon(ten + '-roi', 'SPOT', M @ H @ Tr(0, 0, -.060), w, 2900, den, spot_size=RAD(118), spot_blend=.6, shadow_soft_size=.022)
