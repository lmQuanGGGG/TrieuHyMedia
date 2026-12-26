# -*- coding: utf-8 -*-
"""Phòng: tường gạch sơn xám than, cửa sổ thép cao, trần giàn ống, sàn bê tông, cửa kho, phông giấy cuộn, băng keo, dây điện."""
import math, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from cong_cu import *
import vat_lieu as V

RAD = math.radians
X0, X1, Y0, Y1, ZT = -5., 5., -8., 4., 4.2
CUA_SO = ((1.15, 2.75), (-3.9, -2.3))            # hai cửa sổ trên tường trái: khoảng Y; Z từ 2,2 tới 3,9
CZ0, CZ1 = 2.2, 3.9


def Rx(a): return Matrix.Rotation(RAD(a), 4, 'X')
def Ry(a): return Matrix.Rotation(RAD(a), 4, 'Y')
def Rz(a): return Matrix.Rotation(RAD(a), 4, 'Z')
def Tr(x, y, z): return Matrix.Translation((x, y, z))


def huong(d, len_='Y'):
    """Ma trận xoay đưa trục Z của vật về hướng d."""
    return Vector(d).to_track_quat('Z', len_).to_matrix().to_4x4()


def tu_toi(a, b):
    """Ma trận đặt vật dựng dọc Z từ điểm a hướng tới b."""
    a, b = Vector(a), Vector(b)
    return Matrix.Translation(a) @ huong(b - a)


def tru(r, h, n=24, bo=.001, lo=0.):
    """Trụ tròn vát hai đầu, đáy ở z=0. lo: bán kính rỗng."""
    ho = [(lo, 0), (r, 0), (r, h), (lo, h)]
    return tien('tru', vat(ho, [0, bo, bo, 0], 2), n)


def ong_noi(a, b, r, n=16):
    """Ống thẳng từ a tới b (toạ độ thế giới), trả (lưới, ma trận)."""
    a, b = Vector(a), Vector(b)
    return tru(r, (b - a).length, n, min(.001, r * .3)), tu_toi(a, b)


def nhom(ten):
    TRAM_HIEN[0] = ten


def vo_phong():
    nhom('phong')
    q = lambda ten, P, vl: dat(ten, luoi(ten, P, [(0, 1, 2, 3)]), vl, tron=None)
    q('san', [(X0, Y0, 0), (X1, Y0, 0), (X1, Y1, 0), (X0, Y1, 0)], V.be_tong())
    q('tuong-sau', [(X1, Y1, 0), (X0, Y1, 0), (X0, Y1, ZT), (X1, Y1, ZT)][::-1], V.gach_son('x'))
    q('tuong-phai', [(X1, Y0, 0), (X1, Y1, 0), (X1, Y1, ZT), (X1, Y0, ZT)][::-1], V.gach_son('y'))
    q('tuong-truoc', [(X0, Y0, 0), (X1, Y0, 0), (X1, Y0, ZT), (X0, Y0, ZT)][::-1], V.gach_son('x'))
    q('tran', [(X0, Y1, ZT), (X1, Y1, ZT), (X1, Y0, ZT), (X0, Y0, ZT)][::-1], V.son_toi())
    # tường trái có hai lỗ cửa sổ
    ys = sorted([Y0, Y1] + [y for c in CUA_SO for y in c])
    F, P = [], []
    def o(a, b, c, d):
        g = len(P)
        P.extend([(X0, a, c), (X0, b, c), (X0, b, d), (X0, a, d)])
        F.append((g, g + 1, g + 2, g + 3))
    o(Y0, Y1, 0, CZ0)
    o(Y0, Y1, CZ1, ZT)
    for a, b in zip(ys, ys[1:]):
        if (a, b) not in [tuple(sorted(c)) for c in CUA_SO]:
            o(a, b, CZ0, CZ1)
    dat('tuong-trai', luoi('tuong-trai', P, F), V.gach_son('y'), tron=None)
    # hốc cửa, bậu, khung thép, ô kính
    D = .20
    for k, (a, b) in enumerate(CUA_SO):
        P = [(X0, a, CZ0), (X0, b, CZ0), (X0, b, CZ1), (X0, a, CZ1)]
        P += [(x - D, y, z) for x, y, z in P]
        dat(f'hoc-cua-{k}', luoi('hoc', P, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]), V.son_toi('#3A3C3F', .7), tron=None)
        ds = [(hop('bau', D + .045, b - a + .10, .035, .004, 2), Tr(X0 - D / 2 + .0225 + .0, (a + b) / 2, CZ0 - .035), 1)]
        xk = X0 - .13
        w, h = b - a, CZ1 - CZ0
        for y in (a + .02, b - .02):
            ds.append((hop('k', .045, .04, h, .002, 1), Tr(xk, y, CZ0), 0))
        for z in (CZ0, CZ1 - .04):
            ds.append((hop('k', .045, w, .04, .002, 1), Tr(xk, (a + b) / 2, z), 0))
        for i in range(1, 4):
            ds.append((hop('k', .032, .020, h, .0015, 1), Tr(xk, a + w * i / 4, CZ0), 0))
        for i in range(1, 5):
            ds.append((hop('k', .030, w, .020, .0015, 1), Tr(xk, (a + b) / 2, CZ0 + h * i / 5 - .01), 0))
        # ô mở được: khung thứ hai và tay cài
        yb, zb = a + w * .5, CZ0 + h * .4
        for y in (a + w * .25 + .02, a + w * .75 - .02):
            ds.append((hop('k', .036, .022, h * .4 - .02, .0015, 1), Tr(xk + .016, y, zb + .01), 0))
        for z in (zb + .01, zb + h * .4 - .032):
            ds.append((hop('k', .036, w * .5 - .03, .022, .0015, 1), Tr(xk + .016, yb, z), 0))
        ds.append((hop('t', .016, .016, .13, .003, 2), Tr(xk + .045, yb, zb + .02) @ Rx(0), 0))
        dat(f'khung-cua-{k}', gop('khung-cua', ds), [V.sat_son('#202224', .45), V.son_toi('#55575A', .75)], tron=35)
        g = luoi('kinh-troi', [(xk - .012, a, CZ0), (xk - .012, b, CZ0), (xk - .012, b, CZ1), (xk - .012, a, CZ1)], [(0, 1, 2, 3)])
        ob = dat(f'kinh-troi-{k}', g, V.kinh_troi(), tron=None)
        ob['den'] = 'nen'


def tran_gian():
    nhom('tran')
    # dầm thép chữ I sơn đen
    for i, y in enumerate((-6.6, -4.4, -2.2, 0., 2.2)):
        ho = [(-.05, 0), (.05, 0), (.05, .012), (.006, .018), (.006, .172), (.05, .178), (.05, .19), (-.05, .19), (-.05, .178), (-.006, .172), (-.006, .018), (-.05, .012)]
        P = [(x, y + a, ZT - .19 + b) for x in (X0, X1) for a, b in ho]
        n = len(ho)
        dat(f'dam-{i}', luoi('dam', P, [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]), V.son_toi('#1B1C1E', .7), tron=None)
    # giàn ống 48 mm, khoá nối, ti treo
    r = .0242
    ds, kh = [], []
    zt = 3.66
    ngang, doc = (-1.3, .55, 2.05), (-3.15, .1, 3.2)
    for y in ngang:
        ds.append((*ong_noi((-4.75, y, zt), (4.75, y, zt), r, 20), 0))
    for x in doc:
        ds.append((*ong_noi((x, -2.2, zt + 2 * r), (x, 3.4, zt + 2 * r), r, 20), 0))
    dat('gian-ong', gop('gian-ong', ds), V.nhom_xuoc('#6E7072', .42, 'z'), tron=40)
    for x in doc:
        for y in ngang:
            kh += [(hop('kh', .072, .062, .058, .006, 2), Tr(x, y, zt - .030), 0), (hop('kh', .062, .072, .058, .006, 2), Tr(x, y, zt + 2 * r - .028), 0),
                   (tru(.007, .10, 8), Tr(x + .043, y, zt - .03), 1)]
            kh.append((tru(.0055, ZT - zt - .05, 8), Tr(x, y + .052, zt + .05), 1))
    dat('khoa-ong', gop('khoa-ong', kh), [V.sat_son('#2A2B2C', .5), V.thep('#8E8D88', .35)], tron=35)
    # nắp nhựa đầu ống
    dat('nap-ong', gop('nap-ong', [(tru(.0265, .02, 18, .003), Tr(s * 4.75, y, zt) @ Ry(90 * s) @ Tr(0, 0, -.004), 0) for y in ngang for s in (-1, 1)]), V.bang_keo('#C6572B'), tron=35)
    # dây nguồn chạy dọc ống, buộc bằng băng keo
    P = []
    rs = random.Random(8)
    for i in range(30):
        x = -4.6 + i * .32
        P.append((x, .55 + .030 + rs.uniform(-.004, .004), zt + .012 + rs.uniform(-.016, .010)))
    dat('day-tran', ong('day-tran', duong_cong(P, 5), .0055, 8), V.cao_su('#151515', .6), tron=60)
    dat('buoc-tran', gop('buoc-tran', [(tien('b', [(.034, 0), (.0352, .001), (.0352, .024), (.034, .025)], 16), Tr(x, .555, zt + .004) @ Ry(90), 0) for x in (-4.1, -2.5, -.95, .7, 2.3, 3.9)]), V.bang_keo('#E9E4D6', .2), tron=40)


def cua_kho():
    nhom('phong')
    # cửa cuốn thép: nan lượn 90 mm
    W, H, b = 4.0, 3.55, .09
    ho = []
    for i in range(int(H / b) + 1):
        z = i * b
        ho += [(.0, z), (.004, z + .012), (.020, z + .030), (.022, z + .048), (.020, z + .066), (.004, z + .082)]
    ho = [(y, min(z, H)) for y, z in ho]
    P = [(x, Y0 + .02 + y, z) for x in (-W / 2, W / 2) for y, z in ho]
    n = len(ho)
    dat('cua-kho', luoi('cua-kho', P, [(j, n + j, n + j + 1, j + 1) for j in range(n - 1)]), V.sat_son('#4A5052', .5, .1), tron=40)
    ds = [(hop('r', .11, .09, H + .12, .004, 2), Tr(s * (W / 2 + .03), Y0 + .045, 0), 0) for s in (-1, 1)]
    ds.append((hop('h', W + .30, .34, .36, .006, 2), Tr(0, Y0 + .17, H + .02), 0))
    ds.append((hop('d', W, .05, .07, .004, 2), Tr(0, Y0 + .035, .012), 0))
    dat('khung-kho', gop('khung-kho', ds), V.sat_son('#2B2E30', .5), tron=35)
    # đèn an toàn có lồng, trên góc cửa
    M = Tr(2.75, Y0 + .02, 2.95)
    ds = [(tru(.085, .045, 28, .006), M @ Rx(-90), 0)]
    for i in range(6):
        a = i * 30
        L = [(.078 * math.cos(t), .045 + .095 * math.sin(t)) for t in np.linspace(0, math.pi, 11)]
        ds.append((ong('l', [Rz(0) @ Vector((x * math.cos(RAD(a)), y, x * math.sin(RAD(a)))) for x, y in L], .0032, 6), M, 0))
    ds.append((ong('v', [(.066 * math.cos(t), .085, .066 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)], .003, 6, kin=True), M, 0))
    dat('den-an-toan', gop('den-an-toan', ds), V.sat_son('#35373A', .5), tron=35)
    ob = dat('bong-an-toan', tien('bong', [(.055 * math.cos(t), .055 + .066 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 9)][:-1] + [(0, .121)], 20), V.phat((1., .63, .33), 9., 'an-toan', hai=True), M @ Rx(-90), tron=60)
    ob['den'] = 'nen'


# ------------------------------------------------------------------ phông giấy
PX, PW, PY, PZ = 0., 2.75, 3.2, 3.1


def mat_phong(s, u):
    """s: chiều dài dọc giấy từ trục cuộn xuống tới mép trước; u: 0..1 bề ngang. Trả toạ độ và chỗ nhấp nhô thật của tờ giấy treo."""
    y0, R = PY - .062, .88
    L1 = PZ - .004 - R                       # đoạn treo thẳng
    L2 = R * math.pi / 2
    x = (u - .5) * PW
    if s < L1:
        y, z, n = y0, PZ - .004 - s, (0, -1, 0)
    elif s < L1 + L2:
        a = (s - L1) / R
        y, z = y0 - R + R * math.cos(a), .004 + R - R * math.sin(a)
        n = (0, -math.cos(a), math.sin(a))
    else:
        y, z, n = y0 - R - (s - L1 - L2), .004, (0, 0, 1)
    e = abs(u - .5) * 2
    treo = min(1, s / .5) * max(0, 1 - max(0, s - L1 - L2 * .6) / (L2 * .4)) if s < L1 + L2 else 0
    # sóng đứng của giấy treo, mép cong vào nhẹ
    d = treo * (.0045 * math.sin(5.1 * x + .8 + .35 * s) + .0030 * math.sin(11.7 * x + 1.9 - .8 * s) + .010 * max(0, e - .80) / .20 * math.sin(2.1 * s + (0 if u < .5 else 1.7)))
    d += treo * .0022 * math.sin(26 * x + 3 * math.sin(1.7 * s)) * min(1, max(0, s - .1) / .4) * (.4 + .6 * abs(math.sin(1.3 * s)))
    if s > L1 + L2:                           # phần trải sàn: gợn rất nhẹ, mép trước vểnh lên một chút
        t = s - L1 - L2
        d = .0012 * (1 + math.sin(7 * x + 3 * t)) * min(1, t / .3)
        T = L_GIAY - (L1 + L2)
        d += .020 * max(0, (t - T + .16) / .16) ** 2 * (.45 + .55 * math.sin(3.3 * x + .6) ** 2) * (0 if abs(x) < .16 or abs(abs(x) - 1.18) < .1 else 1)
    return (x + PX, y + n[1] * d, max(.0012, z + n[2] * d))


L_GIAY = (PZ - .004 - .88) + .88 * math.pi / 2 + (PY - .062 - .88 - .5)


def phong_giay():
    nhom('phong-giay')
    nx, ns = 110, 190
    P, F, U = [], [], []
    for j in range(ns + 1):
        for i in range(nx + 1):
            P.append(mat_phong(L_GIAY * j / ns, i / nx))
            U.append((i / nx * PW, L_GIAY * j / ns))
    w = nx + 1
    for j in range(ns):
        for i in range(nx):
            a = j * w + i
            F.append((a, a + w, a + w + 1, a + 1))
    dat('phong-giay', luoi('phong-giay', P, F, uv=U), V.giay_phong(), tron=80)
    # cuộn giấy: các lớp ở hai đầu, lõi bìa
    ho = [(.036, 0), (.036, -.03), (.0395, -.03), (.0395, .0), (.0565, .0), (.0575, .001), (.0575, PW - .001), (.0565, PW), (.0395, PW), (.0395, PW + .03), (.036, PW + .03), (.036, PW)]
    ch = [1, 1, 1, 2, 0, 0, 0, 2, 1, 1, 1]
    dat('cuon-giay', tien('cuon-giay', ho, 40, chat=ch), [V.giay_phong(), V.giay('#A88D68', 0), V.mep_giay('#2A5A4C', .4)], Tr(PX - PW / 2, PY - .005, PZ) @ Ry(90), tron=35)
    # thanh ngang nhôm xuyên lõi, hai kẹp giữ cuộn
    dat('thanh-phong', tru(.0175, 3.28, 20, .002), V.nhom_xuoc('#8F918F', .34), Tr(PX - 1.64, PY - .005, PZ - .018) @ Ry(90), tron=35)
    for s, x in ((-1, -1.18), (1, 1.12)):
        kep_a(f'kep-phong-{s}', Tr(PX + x, PY - .012, PZ + .050) @ Rz(90) @ Rx(-78 + 4 * s), .062, '#C6572B')
    # hai chân đỡ
    from do_den import chan_den
    for s in (-1, 1):
        chan_den(f'chan-phong-{s}', PX + s * 1.60, PY, 3.10, xoay=20 + 40 * s, r0=.0175, mo=.46, bao=(s * 1.0, '#1A1B1D'), dau='u')
    # băng keo giữ mép giấy ở sàn
    keo = V.bang_keo('#1C1D1F')
    ds = []
    for x, a in ((-1.18, 2), (0., -1), (1.18, -3)):
        ds.append((mieng_keo(.21, .048, 7), Tr(PX + x, .5, .0024) @ Rz(90 + a), 0))
    for x, y, a in ((-1.375, 1.25, 3), (1.375, 1.4, -4)):
        ds.append((mieng_keo(.19, .048, 8), Tr(PX + x, y, .0024) @ Rz(a), 0))
    dat('keo-phong', gop('keo-phong', ds), keo, tron=30, xuat=False)


def mieng_keo(dai, rong, hat=1, day=.0005):
    """Miếng băng keo vải xé tay: hai đầu tưa, mặt gợn nhẹ. Nằm trên mặt phẳng XY, dài theo X."""
    rs = random.Random(hat)
    n, m = 14, 8
    tua = [[rs.uniform(-.004, .004) for _ in range(m + 1)] for _ in range(2)]
    P, F = [], []
    for i in range(n + 1):
        for j in range(m + 1):
            x = (i / n - .5) * dai
            if i in (0, n):
                x += tua[i > 0][j]
            y = (j / m - .5) * rong + .0008 * math.sin(i * .9 + hat)
            z = day + .0009 * max(0, math.sin(i * 1.3 + j * .7 + hat)) ** 3
            P.append((x, y, z))
    w = m + 1
    F = [(i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1) for i in range(n) for j in range(m)]
    return luoi('keo', P, F)


def kep_a(ten, M, dai=.10, mau='#C6572B', mo=9.):
    """Kẹp chữ A: hai má thép dập, lò xo, đầu và tay bọc nhựa màu. Trục kẹp theo +Y (mũi), gốc ở chốt."""
    k = dai / .10
    ds = []
    for s in (-1, 1):
        A = Rx(s * mo)
        ho = [(-.011 * k, -.048 * k), (.011 * k, -.048 * k), (.0145 * k, -.01 * k), (.0145 * k, .006 * k), (.008 * k, .050 * k), (-.008 * k, .050 * k), (-.0145 * k, .006 * k), (-.0145 * k, -.01 * k)]
        t = tam('ma', ho, .0022 * k, .0006, 1)
        ds.append((t, A @ Tr(0, 0, s * .0085 * k - (.0022 * k if s < 0 else 0)), 0))
        ds.append((hop('tay', .025 * k, .040 * k, .0062 * k, .0026 * k, 2), A @ Tr(0, -.036 * k, s * .0085 * k - .0031 * k), 1))
        ds.append((hop('mui', .019 * k, .018 * k, .0085 * k, .003 * k, 2), A @ Tr(0, .047 * k, s * .0085 * k - (.0085 * k if s > 0 else 0) - s * -.0012), 1))
    L = [(.0065 * k * math.cos(t), .0065 * k * math.sin(t), -.012 * k + .024 * k * t / (8 * math.pi)) for t in np.linspace(0, 8 * math.pi, 48)]
    ds.append((ong('lx', L, .0012 * k, 5), Ry(90), 0))
    ds.append((tru(.0024 * k, .036 * k, 8), Tr(-.018 * k, 0, 0) @ Ry(90), 0))
    return dat(ten, gop(ten, ds), [V.thep('#A7A59E', .3), V.nhua(mau, .5)], M, tron=35)


# ------------------------------------------------------------------ băng keo dấu chữ T, dây và nẹp
def dau_san():
    nhom('phong')
    cam, trang = V.bang_keo('#C6572B', .1), V.bang_keo('#E7E2D5', .15)
    i = 0
    for x, y, a, c in ((.25, .98, 0, 0), (-.62, -.55, 24, 1), (.52, -2.35, -12, 1), (1.62, -.35, 38, 0), (-1.95, .15, -32, 0), (-.35, -3.9, 6, 0), (2.25, -2.6, -40, 1)):
        ds = [(mieng_keo(.20, .048, 20 + i), Tr(0, .085, .0002), 0), (mieng_keo(.17, .048, 40 + i), Tr(0, -.012, .0009) @ Rz(90), 0)]
        dat(f'dau-t-{i}', gop('dau-t', ds), (cam, trang)[c], Tr(x, y, .0004 + (.004 if y > .5 else 0)) @ Rz(a), tron=30, xuat=False)
        i += 1
    # vệt keo cũ còn sót, nhạt
    cu = V.bang_keo('#6B6760', .4)
    rs = random.Random(4)
    ds = []
    for k in range(9):
        ds.append((mieng_keo(rs.uniform(.05, .13), rs.uniform(.02, .045), 70 + k, .0001), Tr(rs.uniform(-3.4, 3.2), rs.uniform(-5.6, .2), .0002) @ Rz(rs.uniform(0, 180)), 0))
    dat('keo-cu', gop('keo-cu', ds), cu, tron=30, xuat=False)


def nep_day(ten, P, w=.092, h=.016):
    """Nẹp cao su che dây trên sàn, theo đường gãy khúc P (x, y)."""
    td = vat([(-w / 2, 0), (-w * .30, h * .92), (-w * .16, h), (w * .16, h), (w * .30, h * .92), (w / 2, 0)], [0, .004, .003, .003, .004, 0], 2)
    VV, FF = [], []
    n = len(td)
    P = [Vector((*p, 0)) for p in P]
    for i, p in enumerate(P):
        a = (p - P[i - 1]).normalized() if i else None
        b = (P[i + 1] - p).normalized() if i < len(P) - 1 else None
        t = ((a or b) + (b or a)).normalized()
        k = 1 / max(.5, t.dot(b or a))
        m = Vector((-t.y, t.x, 0)) * k
        for u, z in td:
            VV.append(p + m * u + Vector((0, 0, z)))
    for i in range(len(P) - 1):
        for j in range(n - 1):
            FF.append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j))
    FF.append(tuple(range(n)))
    FF.append(tuple((len(P) - 1) * n + j for j in reversed(range(n))))
    return dat(ten, luoi(ten, VV, FF), V.cao_su('#1D1D1E', .58), tron=40)


def day_san(ten, P, r=.0048, mau='#141415', lech=.006, hat=1, k=7):
    """Dây nằm sàn: đi qua các điểm (x, y) hoặc (x, y, z), lượn nhẹ như dây thật."""
    rs = random.Random(hat)
    Q = []
    for i, p in enumerate(P):
        z = p[2] if len(p) > 2 else r + .0006
        Q.append(Vector((p[0], p[1], z)))
    D = duong_cong(Q, k)
    f = [rs.uniform(0, 6.28) for _ in range(3)]
    s = 0
    R = []
    for i, p in enumerate(D):
        if i:
            s += (D[i] - D[i - 1]).length
        q = p.copy()
        if p.z < .02:
            q.x += lech * (math.sin(3.1 * s + f[0]) + .5 * math.sin(7.3 * s + f[1]))
            q.y += lech * (math.cos(2.7 * s + f[2]) + .5 * math.sin(6.1 * s + f[0]))
            q.z = max(q.z, r + .0004)
        R.append(q)
    return dat(ten, ong(ten, R, r, 8), V.cao_su(mau, .5), tron=60)


def chi_tiet_tuong():
    nhom('phong')
    den, xam = V.sat_son('#3A3C3E', .5), V.nhom_xuoc('#7D7F7F', .42)
    # tủ điện và ống dẫn trên tường phải
    M = Tr(X1, 1.05, 1.30) @ Rz(-90)
    ds = [(hop('tu', .42, .13, .56, .006, 2), M @ Tr(0, -.065, 0), 0), (hop('canh', .385, .010, .52, .004, 2), M @ Tr(0, -.133, .020), 0), (tru(.010, .012, 16), M @ Tr(.165, -.137, .28) @ Rx(90), 1)]
    for x in (-.12, 0.02, .13):
        ds.append((tru(.0125, ZT - 1.86, 14), M @ Tr(x, -.030, .56), 1))
        for z in (.95, 1.75):
            ds.append((hop('dai', .046, .034, .016, .003, 1), M @ Tr(x, -.018, z), 1))
    ds.append((hop('hop', .11, .07, .11, .006, 2), M @ Tr(-.45, -.035, -.72), 0))
    ds.append((hop('hop', .11, .07, .11, .006, 2), M @ Tr(-.62, -.035, -.72), 0))
    ds.append((*ong_noi(M @ Vector((-.12, -.03, 0)), M @ Vector((-.12, -.03, -.60)), .0125, 14), 1))
    dat('tu-dien', gop('tu-dien', ds), [den, xam], tron=35)
    # ổ cắm công nghiệp và ống dẫn sát chân tường sau
    ds = [(*ong_noi((1.75, Y1 - .022, .34), (4.95, Y1 - .022, .34), .0125, 14), 1)]
    for x in (2.35, 2.52, 4.4):
        ds.append((hop('hop', .11, .065, .11, .006, 2), Tr(x, Y1 - .033, .29), 0))
    for x in (1.95, 3.1, 3.9, 4.8):
        ds.append((hop('dai', .018, .036, .042, .003, 1), Tr(x, Y1 - .019, .319), 1))
    dat('o-cam-sau', gop('o-cam-sau', ds), [den, xam], tron=35)


def dung_phong():
    vo_phong()
    tran_gian()
    cua_kho()
    phong_giay()
    dau_san()
    chi_tiet_tuong()
