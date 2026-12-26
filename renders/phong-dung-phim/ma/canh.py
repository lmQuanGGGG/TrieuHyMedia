# -*- coding: utf-8 -*-
"""Phòng dựng phim ban đêm TRIEU HY MEDIA: vỏ phòng, bàn dựng, đồ trên bàn, kệ, ánh sáng. Mọi khối dựng bằng mã.
Mét, X sang phải, Y vào trong, Z lên. Tường sau Y = 1,3; mặt bàn Z = 0,74; màn hình tâm (0,22; 0,72; 1,20)."""
import bpy, bmesh, math, random
import numpy as np
import cv2
from mathutils import Vector, Matrix
from cong_cu import *
import vat_lieu as V
import do_vat as D

X0, X1, Y0, Y1, Z1 = -3.2, 3.2, -4.4, 1.3, 3.1
XN = -1.1                                   # hết nan gỗ, bắt đầu gạch
CUA = (1.45, 2.85, .80, 2.45)               # cửa lưới thép
CHOM = .02                                  # mặt tường, sàn, trần chờm qua cạnh nhau: vẽ lại khối thì góc phòng không lọt khe li ti
ZB = .74
MAN = (.22, .72, 1.20, 1.0, .5625)          # tâm x, mặt kính y, tâm z, rộng, cao


# ================================================================= tường gạch
def anh_nhieu(rs, w, h, buoc):
    g = rs.rand(int(h / buoc) + 4, int(w / buoc) + 4).astype(np.float32)
    return cv2.resize(g, (int(w / .002) + 2, int(h / .002) + 2), interpolation=cv2.INTER_CUBIC) - .5


def gach(ten, x0, x1, z0, z1, lo, M, hat, min_=True):
    """Tường gạch thật từng viên trên mặt phẳng XZ (phòng ở phía -Y): mép vát 3 mm sứt nhẹ, mặt lồi lõm, mạch lõm 5 mm.
    lo: các ô trống (x0, x1, z0, z1). Khối xuất ra là mặt phẳng lùi 1,2 mm (lệch lớn nhất dưới 4 mm)."""
    rs = np.random.RandomState(hat)
    L, H, m = .205, .060, .010
    vien = []
    for j in range(int(math.ceil((z1 - z0) / (H + m) - 1e-6))):
        za = z0 + j * (H + m) + m / 2
        zb = min(za + H, z1)
        if zb - za < .012:
            continue
        x = x0 - (L + m) * (rs.uniform(.45, .55) if j % 2 else rs.uniform(-.03, .03)) - (L + m)
        while x < x1:
            doan = [(max(x + rs.normal(0, .0014), x0), min(x + L + rs.normal(0, .0014), x1))]
            for a, b, c, d in lo:
                if zb > c + .004 and za < d - .004:
                    q = []
                    for u, w in doan:
                        if w <= a or u >= b:
                            q.append((u, w))
                        else:
                            q += [(u, a)] if u < a else []
                            q += [(b, w)] if w > b else []
                    doan = q
            vien += [(u, w, za + rs.normal(0, .0007), zb + rs.normal(0, .0007)) for u, w in doan if w - u > .014]
            x += L + m
    B = np.array(vien, np.float32)
    n = len(B)
    tu = np.concatenate([[0, .0012, .0034, .0075], np.linspace(.0115, .1935, 43 if min_ else 11), [.1975, .2016, .2038, .205]]) / .205
    tw = np.concatenate([[0, .0012, .0034, .0080], np.linspace(.012, .048, 9 if min_ else 3), [.052, .0566, .0588, .060]]) / .060
    nx, nz = len(tu), len(tw)
    rong, cao = B[:, 1] - B[:, 0], B[:, 3] - B[:, 2]
    U = tu[None, :] * rong[:, None]                                       # (n, nx)
    W = tw[None, :] * cao[:, None]
    # giữ bề rộng dải mép như nhau cho cả viên cắt ngắn
    for q, r in ((U, rong), (W, cao)):
        s = np.minimum(1, r / (.05 if q is U else .03))[:, None]
        k = 4
        goc = np.array([0, .0012, .0034, .0075])[None] * s
        q[:, :k] = goc
        q[:, -k:] = r[:, None] - goc[:, ::-1]
        q[:, k:-k] = np.linspace(0, 1, q.shape[1] - 2 * k + 2)[None, 1:-1] * (r[:, None] - 2 * goc[:, -1:]) + goc[:, -1:]
    P = np.empty((n, nz, nx, 3), np.float32)
    P[..., 0] = B[:, 0, None, None] + U[:, None, :]
    P[..., 2] = B[:, 2, None, None] + W[:, :, None]
    du = np.minimum(U, rong[:, None] - U)[:, None, :]
    dw = np.minimum(W, cao[:, None] - W)[:, :, None]
    w_, h_ = x1 - x0, z1 - z0
    n1, n2, n3, n4 = anh_nhieu(rs, w_, h_, .035), anh_nhieu(rs, w_, h_, .011), anh_nhieu(rs, w_, h_, .0055), anh_nhieu(rs, w_, h_, .020)
    lay = lambda a, sx=0., sz=0.: cv2.remap(a, ((P[..., 0] - x0 + sx) / .002).reshape(n, -1).astype(np.float32), ((P[..., 2] - z0 + sz) / .002).reshape(n, -1).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).reshape(n, nz, nx)
    # mép uốn trong mặt phẳng tường
    vien_ = np.exp(-(np.minimum(du, dw) / .004))
    n5 = anh_nhieu(rs, w_, h_, .0042)
    P[..., 0] += (lay(n2) * .0010 + lay(n3) * .0012 + lay(n5) * .0010) * vien_
    P[..., 2] += (lay(n2, .3, .2) * .0010 + lay(n3, .2, .3) * .0012 + lay(n5, .1, .1) * .0010) * vien_
    r = .0034
    bo = lambda d: r - np.sqrt(np.maximum(0, r * r - np.maximum(0, r - d) ** 2))
    y = np.sqrt(bo(du) ** 2 + bo(dw) ** 2 + 0 * du)
    d = np.minimum(du, dw)
    y = y + np.maximum(0, lay(n4) * .75 + lay(n2, .2, .1) * .35 + lay(n5) * .12 - .285) * .055 * np.exp(-(d / .007) ** 2)  # vài chỗ mép sứt
    y = y + lay(n1) * .0024 + lay(n2) * .0012 + lay(n3) * .0009 + lay(n5) * .0007
    ng = rs.normal(0, 1, (n, 3))
    y = y + (ng[:, 0] * .0007)[:, None, None] + (ng[:, 1] * .005)[:, None, None] * (U / rong[:, None] - .5)[:, None, :] * rong[:, None, None] * 1.2 + (ng[:, 2] * .008)[:, None, None] * (W / cao[:, None] - .5)[:, :, None] * cao[:, None, None]
    P[..., 1] = y
    # váy quanh viên cắm vào mạch
    I = np.arange(nx * nz).reshape(nz, nx)
    vong = np.concatenate([I[0, :-1], I[:-1, -1], I[-1, :0:-1], I[:0:-1, 0]])
    mat = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
    k = len(vong)
    nv = nx * nz + k
    vay = np.stack([vong, np.arange(k) + nx * nz, (np.arange(k) + 1) % k + nx * nz, np.roll(vong, -1)], -1)
    A = P.reshape(n, -1, 3)
    S = A[:, vong].copy()
    S[..., 1] = .012
    A = np.concatenate([A, S], 1).reshape(-1, 3)
    F = (np.concatenate([mat, vay])[None] + (np.arange(n) * nv)[:, None, None]).reshape(-1, 4)
    me = luoi_nhanh(ten, A, F)
    r3 = rs.rand(n, 3).astype(np.float32)
    r3[:, 0] = np.clip(r3[:, 0] * .92 + .04, 0, 1)
    thuoc_tinh(me, 'gach', np.repeat(r3, nv, 0), 'FLOAT_VECTOR')
    mep = np.broadcast_to(np.clip(d / .012, 0, 1), (n, nz, nx)).reshape(n, -1)
    thuoc_tinh(me, 'mep', np.concatenate([mep, np.zeros((n, k))], 1))
    dat(ten, me, V.gach_nung(), M, xuat=False, tron=180)
    # vữa và khối thay
    def phang(y, du=0.):
        x_, z_ = sorted({x0 - du, x1 + du, *[c for q in lo for c in q[:2]]}), sorted({z0 - du, z1 + du, *[c for q in lo for c in q[2:]]})
        P_, F_ = [], []
        for a, b in zip(x_, x_[1:]):
            for c, e in zip(z_, z_[1:]):
                if any(a >= q[0] - 1e-6 and b <= q[1] + 1e-6 and c >= q[2] - 1e-6 and e <= q[3] + 1e-6 for q in lo):
                    continue
                i = len(P_)
                P_ += [(a, y, c), (b, y, c), (b, y, e), (a, y, e)]
                F_.append((i, i + 1, i + 2, i + 3))
        return P_, F_
    dat(ten + '-vua', luoi(ten + '-vua', *phang(.0050, .04)), V.vua_mach(), M, xuat=False, tron=None)
    dat(ten + '-khoi', luoi(ten + '-khoi', *phang(.0014, CHOM)), None, M, chi_khoi=True, tron=None)


# ================================================================= nan gỗ tiêu âm
def nan(ten, x0, x1, z0, z1, M, hat, sang=.62):
    """Nan óc chó đứng 36 mm, khe 14 mm, dày 18 mm, trên nền nỉ đen. Mặt phẳng XZ, phòng ở phía -Y."""
    rs = np.random.RandomState(hat)
    b, k, t, r = .036, .014, .018, .0022
    n = int((x1 - x0 + k) / (b + k))
    du = (x1 - x0 - n * (b + k) + k) / 2
    ho = [(0, 0), (0, -(t - r)), (r * .3, -(t - r * .3)), (r, -t), (b - r, -t), (b - r * .3, -(t - r * .3)), (b, -(t - r)), (b, 0)]
    VV, FF, UV, TT = [], [], [], []
    for i in range(n):
        x = x0 + du + i * (b + k)
        g = len(VV)
        u0, hang = rs.uniform(0, 2), rs.randint(8)
        v0 = hang * .128 + rs.uniform(.004, .128 - b - .004)
        tr = rs.rand(3)
        s = 0
        for c, z in enumerate((z0, z1)):
            for q, (p, y) in enumerate(ho):
                VV.append((x + p, y, z))
                UV.append(((u0 + z) / 2.048, (v0 + min(max(p, 0), b)) / 1.024))
                TT.append(tr)
        m = len(ho)
        FF += [(g + q, g + q + 1, g + m + q + 1, g + m + q) for q in range(m - 1)]
        FF.append(tuple(g + q for q in reversed(range(m))))
    me = luoi(ten, VV, FF, uv=UV)
    thuoc_tinh(me, 'thanh', TT, 'FLOAT_VECTOR')
    dat(ten, me, V.go('go-oc', sang, .03, .40, '#2E2119', .3), M, tron=50)
    a, b, c, d = x0 - CHOM, x1 + CHOM * .4, z0 - CHOM, z1 + CHOM
    dat(ten + '-nen', luoi(ten + '-nen', [(a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d)], [(0, 1, 2, 3)]), V.nen_toi(), M, tron=None)


def phong():
    q = lambda ten, P: luoi(ten, P, [(0, 1, 2, 3)])
    I = Matrix()
    # tường sau: nan bên trái, gạch bên phải; tường phải gạch; tường trái nan
    nan('nan-sau', X0 + .018, XN - .006, .07, Z1, Tr(0, Y1, 0), 3)
    nan('nan-trai', Y0, Y1 - .0, .07, Z1, Matrix.Translation((X0, 0, 0)) @ Rz(90), 4)
    dat('chan-nan-sau', hop('chan-nan-sau', XN - X0, .012, .07, .001), V.son_den(.6), Tr((XN + X0) / 2, Y1 - .006, 0), tron=30)
    dat('chan-nan-trai', hop('chan-nan-trai', .012, Y1 - Y0, .07, .001), V.son_den(.6), Tr(X0 + .006, (Y0 + Y1) / 2, 0), tron=30)
    dat('nep-gach', hop('nep-gach', .010, .026, Z1, .0008), V.son_den(.45), Tr(XN - .001, Y1 - .013, 0), tron=30)
    gach('gach-sau', XN + .004, X1, 0, Z1, [(CUA[0], CUA[1], .77, CUA[3])], Tr(0, Y1, 0), 11)
    gach('gach-phai', Y0, Y1, 0, Z1, [], Matrix.Translation((X1, 0, 0)) @ Rz(-90) @ Sc(-1, 1, 1), 12, False)
    dat('tuong-truoc', q('tuong-truoc', [(X1 + CHOM, Y0, -CHOM), (X0 - CHOM, Y0, -CHOM), (X0 - CHOM, Y0, Z1 + CHOM), (X1 + CHOM, Y0, Z1 + CHOM)]), V.son_mau('#2A2724', .85), tron=None)
    dat('tran', q('tran', [(X0 - CHOM, Y0 - CHOM, Z1), (X0 - CHOM, Y1 + CHOM, Z1), (X1 + CHOM, Y1 + CHOM, Z1), (X1 + CHOM, Y0 - CHOM, Z1)]), V.tran(), tron=None)
    san()
    # thảm dưới bàn, mép viền may
    w, d, t = 3.9, 2.55, .0085
    dat('tham', hop('tham', w, d, t, .003, 2), V.tham(), Tr(.02, -.33, .0006), tron=50)
    dat('tham-vien', ong('tham-vien', [(x, y, 0) for x, y in chu_nhat_bo(w, d, .010, 3)], .0050, 8, kin=True), V.vai('#4F4B45', .95, 1300), Tr(.02, -.33, .0052), tron=70)


def san():
    """Sàn xương cá: thanh 110 x 550 mm, từng thanh là khối riêng vát mép 0,7 mm, nghiêng lệch rất nhẹ. Khối xuất ra là mặt phẳng Z = 0."""
    rs = np.random.RandomState(5)
    w, n = .11, 5
    VV, FF, UV, TT = [], [], [], []
    c45 = math.sqrt(.5)
    khe, vat_ = .0005, .0010
    tam_ = Vector((0, -1.55))
    R = 48
    def thanh(a0, b0, dai, dung):
        a1, b1 = (a0 + (1 if dung else dai)), (b0 + (dai if dung else 1))
        P = [(a0 * w + khe, b0 * w + khe), (a1 * w - khe, b0 * w + khe), (a1 * w - khe, b1 * w - khe), (a0 * w + khe, b1 * w - khe)]
        g = lambda p: (p[0] * c45 - p[1] * c45 + tam_.x, p[0] * c45 + p[1] * c45 + tam_.y)
        cx, cy = g(((a0 + a1) / 2 * w, (b0 + b1) / 2 * w))
        if not (X0 - .4 < cx < X1 + .4 and Y0 - .4 < cy < Y1 + .4):
            return
        i = len(VV)
        z0_, nx, ny = rs.normal(0, .00012), rs.normal(0, .0011), rs.normal(0, .0011)
        u0, v0 = rs.uniform(0, 2), rs.randint(10) * .128 + rs.uniform(.004, .012)
        tr = rs.rand(3)
        trong = [(P[0][0] + vat_, P[0][1] + vat_), (P[1][0] - vat_, P[1][1] + vat_), (P[2][0] - vat_, P[2][1] - vat_), (P[3][0] + vat_, P[3][1] - vat_)]
        for ds, z in ((trong, 0), (P, -.0007), (P, -.004)):
            for p in ds:
                x, y = g(p)
                VV.append((x, y, z + (z0_ + (x - cx) * nx + (y - cy) * ny)))
                l, ng = (p[1] - b0 * w, p[0] - a0 * w) if dung else (p[0] - a0 * w, p[1] - b0 * w)
                UV.append(((u0 + l) / 2.56, (v0 + ng) / 1.28))
                TT.append(tr)
        FF.append((i, i + 1, i + 2, i + 3))
        for k in (0, 4):
            FF.extend((i + k + j, i + k + 4 + j, i + k + 4 + (j + 1) % 4, i + k + (j + 1) % 4) for j in range(4))
    for j in range(-R, R):
        for m in range(-R // 5, R // 5):
            thanh(j + 2 * n * m, j, n, False)
            thanh(j, j + 1 + 2 * n * m, n, True)
    me = luoi('san', VV, FF, uv=UV)
    thuoc_tinh(me, 'thanh', TT, 'FLOAT_VECTOR')
    dat('san', me, V.go_san(), xuat=False, tron=20)
    q = [(X0 - .3, Y0 - .3), (X1 + .3, Y0 - .3), (X1 + .3, Y1 + .3), (X0 - .3, Y1 + .3)]
    dat('san-mach', luoi('san-mach', [(x, y, -.0022) for x, y in q], [(0, 1, 2, 3)]), V.san_mach(), xuat=False, tron=None)
    q = [(X0 - CHOM, Y0 - CHOM), (X1 + CHOM, Y0 - CHOM), (X1 + CHOM, Y1 + CHOM), (X0 - CHOM, Y1 + CHOM)]
    dat('san-khoi', luoi('san-khoi', [(x, y, 0) for x, y in q], [(0, 1, 2, 3)]), None, chi_khoi=True, tron=None)


# ================================================================= cửa lưới thép và vườn đêm
def cua():
    x0, x1, z0, z1 = CUA
    xanh = V.son_mau('#123A32', .38, .03, .15)
    ds = []
    y, d = .055, .050                              # tâm khung lùi vào tường, bề dày
    B = .050
    ds += [(hop('a', x1 - x0, d, B, .0025), Tr((x0 + x1) / 2, Y1 + y, z0), None), (hop('b', x1 - x0, d, B, .0025), Tr((x0 + x1) / 2, Y1 + y, z1 - B), None)]
    ds += [(hop('c', B, d, z1 - z0 - 2 * B + .002, .0025), Tr(x, Y1 + y, z0 + B - .001), None) for x in (x0 + B / 2, x1 - B / 2)]
    cot, hang = 3, 5
    xs = [x0 + B + (x1 - x0 - 2 * B) * i / cot for i in range(1, cot)]
    zs = [z0 + B + (z1 - z0 - 2 * B) * i / hang for i in range(1, hang)]
    ds += [(hop('d', .030, .034, z1 - z0 - 2 * B + .002, .002), Tr(x, Y1 + y, z0 + B - .001), None) for x in xs]
    ds += [(hop('e', x1 - x0 - 2 * B + .002, .030, .026, .002), Tr((x0 + x1) / 2, Y1 + y, z - .013), None) for z in zs]
    # ba mặt thành cửa bằng thép tấm cùng màu, bậu cửa
    ds += [(hop('f', .006, .13, z1 - .77, .0008), Tr(x, Y1 + .062, .77), None) for x in (x0 - .001, x1 + .001)]
    ds += [(hop('g', x1 - x0 + .008, .13, .006, .0008), Tr((x0 + x1) / 2, Y1 + .062, z1 - .001), None)]
    ds += [(hop('h', x1 - x0 + .03, .155, .030, .003), Tr((x0 + x1) / 2, Y1 + .052, .770), None)]
    dat('cua', gop('cua', ds), xanh, tron=30)
    # nẹp giữ kính, tay chốt
    kinh = luoi('kinh-cua', [(x0 + .02, Y1 + y + .008, z0 + .02), (x1 - .02, Y1 + y + .008, z0 + .02), (x1 - .02, Y1 + y + .008, z1 - .02), (x0 + .02, Y1 + y + .008, z1 - .02)], [(0, 1, 2, 3)])
    dat('kinh-cua', kinh, V.kinh_cua(), loai='glass', tron=None)
    tay = [(hop('a', .016, .010, .10, .002), Tr(xs[0], Y1 + y - .021, 1.50), None), (ong('b', [(xs[0], Y1 + y - .028, 1.555), (xs[0], Y1 + y - .050, 1.553), (xs[0] - .002, Y1 + y - .056, 1.545), (xs[0] - .004, Y1 + y - .056, 1.455)], .0052, 10), Matrix(), None)]
    dat('tay-cua', gop('tay-cua', tay), V.son_den(.42), tron=40)


def vuon():
    """Ảnh sân vườn đặt xa 5 m, hai dây bóng đèn thật treo giữa nên có chiều sâu khi máy đi."""
    y = Y1 + 5.0
    w, h = 8.4, 6.3
    cx, cz = 6.05, 2.25
    me = luoi('vuon', [(cx - w / 2, y, cz - h / 2), (cx + w / 2, y, cz - h / 2), (cx + w / 2, y, cz + h / 2), (cx - w / 2, y, cz + h / 2)], [(0, 1, 2, 3)], uv=[(1, 0), (0, 0), (0, 1), (1, 1)])
    dat('vuon', me, V.anh_vuon(.90), den='vuon', tron=None)
    rs = random.Random(6)
    bong = tien('bong', [(max(0, p.x), p.y) for p in duong_cong([(0, 0, 0), (.0120, .0030, 0), (.0205, .0115, 0), (.0238, .0240, 0), (.0210, .0360, 0), (.0142, .0470, 0), (.0098, .0580, 0)], 4)], 26)
    dui = tien('dui', vat([(.0098, .056), (.0110, .058), (.0110, .080), (.0070, .088), (0, .088)], [0, .001, .002, .002, 0], 2), 12)
    ds, dd, day = [], [], []
    for (a, b, vong, n) in (((1.2, 2.5, 2.62), (6.4, 3.6, 2.95), .42, 11), ((.9, 4.4, 2.75), (8.2, 3.1, 2.60), .55, 13)):
        a, b = Vector(a), Vector(b)
        P = [a.lerp(b, t) - Vector((0, 0, vong * 4 * t * (1 - t))) for t in np.linspace(0, 1, 40)]
        day.append((ong('day', P, .0022, 6), Matrix(), None))
        for i in range(n):
            t = (i + .5) / n
            p = a.lerp(b, t) - Vector((0, 0, vong * 4 * t * (1 - t)))
            M = Matrix.Translation(p - Vector((0, 0, .088))) @ Ry(rs.uniform(-6, 6)) @ Rx(rs.uniform(-6, 6))
            ds.append((bong, M, None)); dd.append((dui, M, None))
    dat('bong-den', gop('bong-den', ds), V.phat((1, .60, .25), 2.3), den='vuon', tron=60)
    dat('dui-den', gop('dui-den', dd), V.nhua('#121212', .5), tron=50)
    dat('day-den', gop('day-den', day), V.cao_su(), xuat=False, tron=60)


# ================================================================= bàn
def ban():
    me = hop('mat-ban', 3.0, .95, .045, .0032, 3)
    lay = me.uv_layers.new(name='UV')
    for p in me.polygons:
        ben = abs(p.normal.x) > .8
        for l in p.loop_indices:
            c = me.vertices[me.loops[l].vertex_index].co
            y, sau = c.y + .475, .045 - c.z                    # y tính từ mép trước, sâu tính từ mặt trên
            hang = (.95 - y) + (sau if y < .02 and not ben else 0)
            u = (c.x + 1.5) / 3.0
            if ben:
                u, hang = .5 + (y - .4) * .05, .2 + sau * 6
            lay.data[l].uv = (u, 1 - min(hang, .994) / .995)
    dat('mat-ban', me, V.go_mat_ban(), Tr(0, .475, ZB - .045), tron=40)
    den = V.son_den(.50)
    ds = []
    zt = ZB - .045
    for x in (-1.26, 1.26):
        ds += [(hop('c', .030, .060, zt - .030, .002), Tr(x, y, .0), None) for y in (.095, .855)]
        ds += [(hop('t', .030, .82, .030, .002), Tr(x, .475, zt - .030), None), (hop('d', .030, .70, .030, .002), Tr(x, .475, .0), None)]
    ds += [(hop('x', 2.49, .030, .060, .002), Tr(0, .84, zt - .060), None), (hop('x', 2.49, .030, .040, .002), Tr(0, .20, zt - .040), None)]
    dat('chan-ban', gop('chan-ban', ds), den, tron=30)
    # máng dây thép dưới bàn
    ds = [(hop('m', 1.5, .11, .003, .0005), Tr(.1, .72, .575), None), (hop('m', 1.5, .003, .075, .0005), Tr(.1, .667, .575), None), (hop('m', 1.5, .003, .115, .0005), Tr(.1, .775, .575), None)]
    dat('mang-day', gop('mang-day', ds), den, tron=30)
    o = tien('o', vat([(0, .0035), (.028, .0035), (.030, .0025), (.030, 0)], [0, .001, .0008, 0], 2), 32)
    dat('o-luon-day', o, V.son_den(.5), Tr(-.115, .845, ZB), tron=40)


# ================================================================= trần: hai thanh ray, đèn chiếu
RAY = dict(trai=-1.62, phai=1.62)
CHIEU = [  # (thanh, y, điểm chiếu tới, sáng)
    ('phai', .30, (1.02, .42, .80), 1.),
    ('phai', -1.00, (.42, .20, .78), .85),
    ('phai', -2.7, (2.6, -2.2, 0), 0),
    ('trai', .35, (-1.25, 1.28, 1.35), .16),
    ('trai', -1.35, (-1.9, -.4, 0), .25),
    ('trai', -3.0, (-2.4, -2.6, 0), 0),
]


def tran():
    den = V.son_den(.45)
    ds = []
    for x in RAY.values():
        ds += [(hop('r', .034, 4.9, .020, .0012), Tr(x, -1.55, Z1 - .020), None)]
        ds += [(hop('n', .037, .012, .023, .001), Tr(x, y, Z1 - .023), None) for y in (-4.0, .90)]
    dat('ray', gop('ray', ds), den, tron=30)
    than = gop('than', [
        (tien('v', vat([(0, 0), (.026, 0), (.0285, .0025), (.0285, .128), (.0265, .130), (.0262, .110), (.0215, .104), (0, .104)], [0, .001, .001, .001, .0006, .001, .001, 0], 2), 28, chat=None), Matrix(), None)])
    ranh = tien('ranh', [(.0287, 0), (.0287, .0012)], 28)
    for i, (t, y, toi, s) in enumerate(CHIEU):
        x = RAY[t]
        g = Vector((x, y, Z1 - .115))
        h = (Vector(toi) - g).normalized()
        q = h.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        M = Matrix.Translation(g) @ q @ Tr(0, 0, -.055)
        ga = [(hop('a', .030, .090, .018, .0015), Tr(x, y, Z1 - .038), None), (tien('b', [(0, -.075), (.0065, -.075), (.0065, 0), (0, 0)], 14), Tr(x, y, Z1 - .034), None),
              (than, M, None)]
        dat(f'den-ray-{i}', gop(f'den-ray-{i}', ga), den, tron=35)
        ch = tien('ch', [(0, 0), (.0212, 0)], 24)
        dat(f'den-ray-mat-{i}', ch, V.phat((1, .80, .60), 30. * s) if s else V.nhua('#1B1A19', .3), M @ Tr(0, 0, .1045), den='ray' if s else None, xuat=False, tron=None)
        if s:
            L = bpy.data.lights.new(f'chieu-{i}', 'SPOT')
            L.energy = 110 * s
            L.color = (1.0, .82, .62)
            L.spot_size, L.spot_blend = math.radians(46), .75
            L.shadow_soft_size = .021
            o = bpy.data.objects.new(f'chieu-{i}', L)
            o.matrix_world = Matrix.Translation(g + h * .080) @ h.to_track_quat('-Z', 'Y').to_matrix().to_4x4()
            o.lightgroup = 'ray'
            bo_suu_tap('den').objects.link(o)


# ================================================================= ánh sáng
NHOM = ('ban', 'ke', 'ray', 'vuon', 'phu', 'man')


def den_dien_tich(ten, M, w, h, watt, mau, nhom, goc=180):
    A = bpy.data.lights.new(ten, 'AREA')
    A.shape, A.size, A.size_y = 'RECTANGLE', w, h
    A.energy, A.color = watt, mau
    A.spread = math.radians(goc)
    o = bpy.data.objects.new(ten, A)
    o.matrix_world = M
    o.lightgroup = nhom
    o.visible_camera = False
    bo_suu_tap('den').objects.link(o)
    return o


def anh_sang():
    # vườn hắt qua cửa: ấm nhạt, yếu
    x0, x1, z0, z1 = CUA
    den_dien_tich('hat-vuon', Matrix.Translation(((x0 + x1) / 2, Y1 + .30, (z0 + z1) / 2 + .1)) @ Rx(90 + 14) @ Rz(0), 1.3, 1.5, 5.0, (1, .76, .50), 'vuon')
    # nền dịu để chỗ tối vẫn nhìn ra vật: ánh dội từ hành lang phía sau bên phải máy và từ trần; nửa trái phòng tối hơn
    huong = Vector((-.10, 1, -.10)).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    den_dien_tich('phu-sau', Matrix.Translation((1.5, Y0 + .25, 1.9)) @ huong, 3.0, 1.6, 66., (1, .90, .78), 'phu')
    den_dien_tich('phu-tren', Matrix.Translation((.9, -.9, Z1 - .06)), 3.0, 2.2, 46., (.86, .93, 1.0), 'phu')
    # hai đèn nền là đèn giả định: không để màn hình tắt và kính cửa soi ra hình chữ nhật của chúng
    tru = bpy.data.collections.new('khong-soi')
    for t in ('man-hinh', 'kinh-cua'):
        tru.objects.link(bpy.data.objects[t])
    for t in ('phu-sau', 'phu-tren'):
        bpy.data.objects[t].light_linking.receiver_collection = tru
    for c in tru.collection_objects:
        c.light_linking.link_state = 'EXCLUDE'
    w = bpy.data.worlds.new('the-gioi')
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[1].default_value = 0


def dung_canh(sang=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    GOC.clear()
    V._kho.clear()
    random.seed(1)
    phong()
    cua()
    vuon()
    ban()
    tran()
    D.tat_ca()
    anh_sang()
    vl = bpy.context.scene.view_layers[0]
    for t in NHOM:
        vl.lightgroups.add(name=t)
    if not sang:
        for o in [o for o in bpy.data.objects if o.type == 'LIGHT']:
            bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
