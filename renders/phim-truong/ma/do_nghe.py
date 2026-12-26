# -*- coding: utf-8 -*-
"""Xe đồ nghề: xe đẩy thép hai tầng, băng keo vải, găng da, dây cuộn, kẹp chữ A, hộp gỗ kê, tấm hắt sáng, cờ đen, đèn kẹp.
Kèm mấy món dựa tường: ống phông giấy, thang gấp, bình chữa cháy."""
import math, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils import noise as mn
from cong_cu import *
import vat_lieu as V
from phong import Rx, Ry, Rz, Tr, tru, ong_noi, tu_toi, huong, nhom, day_san, kep_a, X1, Y1
from do_den import num_van, den_kep, bao_cat_yen

RAD = math.radians
XE = Tr(3.30, .20, 0) @ Rz(-37)                     # mặt trước xe là -Y riêng, quay về phía máy
XW, XD, Z1, Z2 = .90, .50, .300, .815                 # rộng, sâu, mặt tầng dưới, mặt tầng trên


def banh_xe(M):
    """Bánh xoay cao su, càng thép."""
    ds = [(tien('b', vat([(.012, -.013), (.040, -.013), (.0475, -.009), (.050, 0), (.0475, .009), (.040, .013), (.012, .013)], [0, .001, .003, .006, .003, .001, 0], 2), 32), M @ Tr(0, .022, .050) @ Rx(90), 1),
          (tru(.026, .030, 20, .002), M @ Tr(0, .037, .050) @ Rx(90), 0), (tru(.006, .050, 10), M @ Tr(0, .047, .050) @ Rx(90), 0)]
    for s in (-1, 1):
        ds.append((tam('c', [(-.018, 0), (.018, 0), (.026, .062), (-.026, .062)], .0025, .0006, 1), M @ Tr(s * .0195 + (.00125), .022 - .0, .040) @ Rz(90) @ Rx(90), 0))
    ds.append((hop('t', .062, .062, .005, .0015, 1), M @ Tr(0, .010, .103), 0))
    ds.append((tru(.020, .012, 18, .003), M @ Tr(0, .010, .094), 0))
    return ds


def xe_day():
    son = V.sat_son('#6F7B66', .40, .1, '#8F8C84', .55)
    thep_, cs = V.nhom_xuoc('#A5A5A0', .3), V.cao_su('#202021', .6)
    ds = []
    t = .028
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (XW / 2 - t / 2), sy * (XD / 2 - t / 2)
            cao = .93 if sx < 0 else .93
            ds.append((hop('tru', t, t, cao - .115, .003, 2), Tr(x, y, .115), 0))
            ds.append((hop('nap', t + .001, t + .001, .006, .002, 1), Tr(x, y, cao - .002), 2))
    for z in (Z1, Z2):                                             # khay: đáy tôn, bốn gờ gập
        ds.append((hop('day', XW - .02, XD - .02, .0025, .0006, 1), Tr(0, 0, z - .0025), 0))
        for sx in (-1, 1):
            ds.append((hop('go', .003, XD - 2 * t, .042, .001, 1), Tr(sx * (XW / 2 - .006), 0, z - .018), 0))
        for sy in (-1, 1):
            ds.append((hop('go', XW - 2 * t, .003, .042, .001, 1), Tr(0, sy * (XD / 2 - .006), z - .018), 0))
        for sx in (-1, 1):                                         # bu lông góc
            for sy in (-1, 1):
                for a in (0, 1):
                    q = Tr(sx * (XW / 2 + .000), sy * (XD / 2 - t / 2), z + .004) @ Ry(90 * sx) if a == 0 else Tr(sx * (XW / 2 - t / 2), sy * (XD / 2 + .000), z + .004) @ Rx(-90 * sy)
                    ds.append((tru(.0062, .0042, 6, .001), q, 1))
    # tay đẩy ở đầu bên phải
    from do_go import vat3
    P = [(XW / 2 - t / 2, -XD / 2 + t / 2, .925), (XW / 2 + .085, -XD / 2 + t / 2, .985), (XW / 2 + .085, XD / 2 - t / 2, .985), (XW / 2 - t / 2, XD / 2 - t / 2, .925)]
    ds.append((ong('tay', vat3(P, .03), .0115, 14), Matrix(), 1))
    ds.append((tru(.0165, .24, 18, .004), Tr(XW / 2 + .085, .12, .985) @ Rx(90), 2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            ds += [(m, A, {0: 1, 1: 2}[i]) for m, A, i in banh_xe(Tr(sx * (XW / 2 - .04), sy * (XD / 2 - .04), 0) @ Rz(33 * sx + 50 * sy))]
    dat('xe-day', gop('xe-day', ds), [son, thep_, cs], XE, tron=35)


def cuon_keo(ten, M, mau, R=.066, w=.048):
    """Cuộn băng keo vải: các lớp keo ở hai mặt bên, lõi bìa, mép cuối bong ra một chút."""
    ho = [(.0385, 0), (.0405, 0), (.0405, .0006), (R - .001, .0006), (R, .0016), (R, w - .0016), (R - .001, w - .0006), (.0405, w - .0006), (.0405, w), (.0385, w), (.0385, 0)]
    ch = [1, 1, 2, 0, 0, 0, 2, 1, 1, 1]
    me = tien(ten, ho, 56, chat=ch)
    # đuôi băng bong ra
    P, F = [], []
    for i in range(9):
        a = i / 8 * .42
        r = R + .0006 + .011 * (i / 8) ** 2
        for z in (.0016, w - .0016):
            P.append((r * math.cos(a), r * math.sin(a), z))
    F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(8)]
    me = gop(ten, [(me, Matrix(), None), (luoi('d', P, F), Matrix(), 0)])
    lop = V.N('lop-keo-' + mau.strip('#'))                          # mặt bên: vân lớp đồng tâm
    o = lop.toa()
    r = lop.n('VectorMath', {0: lop.n('VectorMath', {0: o, 1: (1, 1, 0)}, operation='MULTIPLY').outputs[0]}, operation='LENGTH').outputs[1]
    v = lop.nhieu(None, 1, 2, .6, 0, '1D', lop.toan('MULTIPLY', r, 2600))
    c = lop.tron(lop.doi(v, .3, .7), V.tt(mau, 1, .45), V.tt(mau, 1, .85))
    lop = lop.xong(lop.bs(c, .6, 0, lop.go(v, .3, .0005)))
    return dat(ten, me, [V.bang_keo(mau), V.giay('#B79C74', 0), lop], M, tron=30)


def gang_tay(ten, M, trai=False, hat=1, mau='#8A5C32'):
    """Găng da lộn nằm úp, ngón theo +Y: lòng bàn, bốn ngón tách rõ, ngón cái choãi, cổ vải bạt. Hợp khối bằng lưới voxel rồi ép xẹp như găng không có tay."""
    rs = random.Random(hat)
    s = -1 if trai else 1
    khoi = []
    def nang(a, b, ra, rb):
        a, b = Vector(a), Vector(b)
        L = (b - a).length
        ho = [(ra * math.sin(t), -ra * math.cos(t)) for t in np.linspace(0, math.pi / 2, 6)]
        ho += [(rb * math.sin(t), L + rb * math.cos(t)) for t in np.linspace(math.pi / 2, 0, 6)]
        khoi.append((tien('n', [(max(r, 0), z) for r, z in ho], 16), tu_toi(a, b), 0))
    xs = (-.0335, -.0112, .0112, .0335)
    for x in xs:
        nang((x * .84, .006, 0), (x, .084, 0), .0150, .0135)
    nang((-.024, .040, 0), (.024, .040, 0), .0150, .0150)
    dai, toe = (.058, .074, .080, .070), (-10, -3.5, 1.5, 7)
    for i in range(4):                                                     # từ ngón út tới ngón trỏ (găng phải)
        x = xs[i] * s
        g = RAD(toe[i] * s + rs.uniform(-2.5, 2.5))
        h = Vector((math.sin(g), math.cos(g), 0))
        c = rs.uniform(-.002, .009)
        a = Vector((x, .090, .0))
        b = a + h * dai[i] * .50 + Vector((0, 0, c))
        g2 = g + RAD(rs.uniform(-7, 7))
        e = b + Vector((math.sin(g2), math.cos(g2), 0)) * dai[i] * .50 + Vector((0, 0, -c * .5))
        nang(a, b, .0112, .0106)
        nang(b, e, .0106, .0094)
    a = Vector((s * .030, .018, .001))
    b = a + Vector((s * .031, .030, .005))
    e = b + Vector((s * .012, .036, -.001))
    nang(a, b, .0150, .0128)
    nang(b, e, .0128, .0104)
    me = gop('gang', khoi)
    o = bpy.data.objects.new('_g', me)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .0021; m.use_smooth_shade = True
    m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 4
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = .55
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    for v in me2.vertices:
        c = v.co
        nep = max(0, math.sin((c.y - .010) * 95 + 1.2 * mn.noise(Vector((c.x * 50, 0, hat))))) ** 6       # nếp gập ngang ở khớp ngón
        c.z = c.z * .60 * (1 - .16 * nep) + .0016 * mn.noise(Vector((c.x * 42, c.y * 34, hat))) + .0088
    n, P, F = 44, [], []
    for j in range(8):
        t = j / 7
        for i in range(n):
            a = 2 * math.pi * i / n
            rx, rz = .041 + .013 * t, .0088 + .0035 * t
            P.append((rx * math.cos(a), .012 - .066 * t, max(.0006, rz * math.sin(a) + .0098 + .0014 * math.sin(5 * a + 6 * t) * t)))
    for j in range(7):
        for i in range(n):
            F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    me = gop(ten, [(me2, Matrix(), 0), (luoi('co', P, F), Matrix(), 1), (ong('vien', [Vector(P[7 * n + i]) for i in range(n)], .0016, 6, kin=True), Matrix(), 2)])
    return dat(ten, me, [V.da(mau, .78), V.vai_tho('#22364D', .0013, .3), V.vai_tho('#D8CFBC', .0012, .3)], M, tron=70)


def cuon_day(ten, M, R=.135, vong=6, r=.0042, mau='#17181A', hat=3, dai='#C6572B', duoi=None):
    """Cuộn dây gọn: nhiều vòng xô nhẹ, một đai dán buộc ngang."""
    rs = random.Random(hat)
    P = []
    n = 44
    for i in range(vong * n + 1):
        k = i / n
        a = 2 * math.pi * k
        q = R + .009 * math.sin(k * 2.1 + hat) + .005 * math.sin(2 * a + k * 1.7)
        z = r + .0125 + .0105 * math.sin(k * 2.7 + 1) + .004 * math.sin(3 * a + 2.2 * k)
        P.append(Vector((q * math.cos(a), q * math.sin(a) * .96, max(z, r + .0003))))
    if duoi:
        P += duong_cong([P[-1] + (P[-1] - P[-2]) * 3] + [Vector(p) for p in duoi], 8)
    dat(ten, ong(ten, P, r, 8), V.cao_su(mau, .48), M, tron=60)
    dg = 1.9
    c = Matrix.Rotation(dg, 4, 'Z') @ Tr(R, 0, r + .0125)
    ho = [(.0235 * math.cos(a), .0195 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 21)]
    VV, F = [], []
    for x, z in ho:
        for y in (-.0095, .0095):
            VV.append((x, y, max(z, -(r + .0125) + .0004)))
    F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(20)]
    g = len(VV)
    for i in range(6):
        for y in (-.0095, .0095):
            VV.append((.020 + .007 * i, y + .001 * i, .010 - .0016 * i + .0005 * i * i))
    F += [(g + 2 * i, g + 2 * i + 2, g + 2 * i + 3, g + 2 * i + 1) for i in range(5)]
    dat(ten + '-dai', luoi('dai', VV, F), V.vai_tho(dai, .0012, .3), M @ c, tron=60)


def hop_ke(ten, M, h, mau=('#B8956A', '#A17C50'), keo=None):
    """Hộp gỗ kê (apple box): ván ép dán, mặt trước sau khoét khe tay cầm, băng keo cũ dán vắt cạnh."""
    W, D = .508, .305
    t = .018
    go, mep = V.van_ep(*mau), V.go_sang('#A98659', '#5F4425', .6, 'x')
    ds = [(hop('m', W, D, .0125, .0022, 2), Tr(0, 0, h - .0125), 0), (hop('d', W, D, .0125, .0022, 2), Matrix(), 0)]
    a, b = h - .025, .0125
    if h < .08:
        for s in (-1, 1):
            ds.append((hop('h', W - .003, t, a, .0012, 1), Tr(0, s * (D / 2 - t / 2 - .0012), b), 0))
    else:
        kw, kh = .100, min(.032, a * .42)
        zz = h / 2 + (.018 if h > .15 else 0)
        for s in (-1, 1):
            y = s * (D / 2 - t / 2 - .0012)
            bw = W - .003
            ds += [(hop('a', bw, t, zz - kh / 2 - b, .0010, 1), Tr(0, y, b), 0), (hop('a', bw, t, h - b - zz - kh / 2, .0010, 1), Tr(0, y, zz + kh / 2), 0)]
            for q in (-1, 1):
                ds.append((hop('a', (bw - kw) / 2, t, kh, .0010, 1), Tr(q * (bw + kw) / 4, y, zz - kh / 2), 0))
    for s in (-1, 1):
        ds.append((hop('h', t, D - 2 * t - .003, a, .0008, 1), Tr(s * (W / 2 - t / 2 - .0012), 0, b), 0))
    ds.append((hop('tr', W - .05, D - .05, h - .028, 0), Tr(0, 0, .014), 1))
    dat(ten, gop(ten, ds), [go, V.son_toi('#0D0B09')], M, tron=30)
    if keo:                                                              # băng keo cũ vắt từ mặt trước lên nắp, chỉ trong hình
        x, w, m = keo
        k = [(-D / 2 - .0004, h * .35), (-D / 2 - .0006, h - .004), (-D / 2 + .003, h + .0005), (-D / 2 + .075, h + .0004)]
        P = [(xx, y, z) for y, z in k for xx in (x - w / 2, x + w / 2)]
        dat(ten + '-keo', luoi('keo', P, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)]), V.bang_keo(m, .3), M, xuat=False, tron=60)


def tam_hat(ten, M, R=.40):
    """Tấm hắt sáng tròn gấp được: vải trắng ngà căng trên vành thép bọc vải đen, hơi vênh."""
    vanh = lambda a: .010 * math.sin(2 * a + .6)
    n = 72
    P, F = [Vector((0, 0, .002))], []
    for j in range(1, 13):
        t = j / 12
        for i in range(n):
            a = 2 * math.pi * i / n
            r = (R - .006) * t
            P.append(Vector((r * math.cos(a), r * math.sin(a), vanh(a) * t * t + .0016 * math.sin(9 * a) * t ** 4 * math.sin(math.pi * t) * 3)))
    for i in range(n):
        F.append((0, 1 + i, 1 + (i + 1) % n))
    for j in range(11):
        for i in range(n):
            a, b = 1 + j * n + i, 1 + j * n + (i + 1) % n
            F.append((a, a + n, b + n, b))
    m = luoi('m', P, F)
    v = ong('v', [Vector((R * math.cos(a), R * math.sin(a), vanh(a))) for a in np.linspace(0, 2 * math.pi, 96, endpoint=False)], 1.0, kin=True, tiet=[(.0095 * math.cos(q), .0050 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 9)[:-1]])
    l = m.copy()
    me = gop(ten, [(m, Matrix(), 0), (v, Matrix(), 1), (l, Tr(0, 0, -.0025), 2)])
    dat(ten, me, [V.vai_tho('#E6E2D8', .0011, .12, .8, .1, .90), V.vai_tho('#151517', .0014, .3), V.vai_tho('#B9A27A', .0011, .2, .45, .1)], M, tron=50)


def co_den(ten, M, w=.60, h=.90):
    """Cờ đen: vải nhung căng trên khung thép tròn, chốt cầm dài."""
    n = 20
    P, F = [], []
    for j in range(n + 1):
        for i in range(13):
            u, v = i / 12, j / n
            P.append(((u - .5) * w, v * h, .0025 * mn.noise(Vector((u * 4, v * 6, 2.))) + .0035 * math.sin(math.pi * u) * math.sin(math.pi * v)))
    for j in range(n):
        for i in range(12):
            a = j * 13 + i
            F.append((a, a + 1, a + 14, a + 13))
    ds = [(luoi('v', P, F), Matrix(), 0)]
    from do_go import vat3
    k = vat3([(-w / 2, .0, 0), (-w / 2, h, 0), (w / 2, h, 0), (w / 2, 0, 0)], .02)
    ds.append((ong('k', k, .0056, 10), Matrix(), 1))
    ds.append((*ong_noi((-w / 2 - .115, 0, 0), (w / 2, 0, 0), .0056, 10), 1))
    ds.append((tru(.0062, .10, 12), Tr(-w / 2 - .115, 0, 0) @ Ry(90), 2))
    for s in (-1, 1):                                                 # nẹp vải ôm khung
        ds.append((ong('e', [Vector((s * w / 2, .02, 0)), Vector((s * w / 2, h - .02, 0))], .0072, 10), Matrix(), 0))
    dat(ten, gop(ten, ds), [V.vai_tho('#0D0D0E', .0016, .25, .95, .5), V.nhom_xuoc('#8C8C89', .3), V.nhom_xuoc('#B5B4AF', .25)], M, tron=40)


def xe_do_nghe():
    nhom('g3')
    xe_day()
    A = XE @ Tr(0, 0, Z2 + .0004)
    # băng keo: chồng ba cuộn, hai cuộn cạnh
    z = 0
    for i, m in enumerate(('#0E2338', '#C6572B', '#E8E2D2')):
        cuon_keo(f'keo-{i}', A @ Tr(-.305 + .004 * i, -.120 + .003 * (i % 2), z) @ Rz(40 + 95 * i), m)
        z += .0482
    cuon_keo('keo-3', A @ Tr(-.155, -.150, 0) @ Rz(200), '#B23F35', .060)
    cuon_keo('keo-4', A @ Tr(-.165, -.010, .0605) @ Rz(25) @ Rx(90) @ Tr(0, 0, -.024) @ Rz(120), '#17493F', .0605)
    # đôi găng vắt mép khay
    gang_tay('gang-1', A @ Tr(.118, -.172, .0004) @ Rz(84), False, 2)
    gang_tay('gang-2', A @ Tr(.104, -.092, .0062) @ Rz(104) @ Ry(3) @ Rx(-3.2), True, 5)
    # cuộn dây trên khay
    cuon_day('day-cuon', A @ Tr(.265, .020, 0), .118, 6, .0044, '#17181A', 3, '#C6572B')
    # hộp phấn, bút đánh dấu, kéo, thước cuộn
    ds = [(hop('h', .118, .078, .034, .004, 2), Tr(-.02, .150, 0) @ Rz(8), 0), (hop('n', .120, .080, .012, .004, 2), Tr(-.02, .150, .0345) @ Rz(8), 1)]
    dat('hop-thiec', gop('hop-thiec', ds), [V.sat_son('#8E2F28', .35, .1), V.sat_son('#A3382F', .35, .1)], A, tron=35)
    ds = [(tru(.031, .030, 28, .006), Tr(-.290, .085, 0), 0), (hop('m', .030, .016, .026, .003, 2), Tr(-.262, .070, .001) @ Rz(-28), 0), (tru(.020, .0012, 24, .0004), Tr(-.290, .085, .0300), 1)]
    dat('thuoc-cuon', gop('thuoc-cuon', ds), [V.nhua('#D2A33C', .4), V.nhua('#1B1C1D', .4)], A, tron=35)
    for i, (x, y, g, m) in enumerate(((.02, .045, 12, '#17181A'), (.035, .028, 5, '#B23F35'))):
        ho = vat([(0, 0), (.0065, 0), (.0070, .004), (.0070, .080), (.0080, .082), (.0080, .118), (.0060, .124), (0, .124)], [0, .001, .002, .0005, .0005, .002, .002, 0], 2)
        dat(f'but-dau-{i}', tien('b', ho, 18, chat=[1 if (a[1] + b[1]) / 2 > .081 else 0 for a, b in zip(ho, ho[1:])]), [V.nhua('#D9D4C7', .4), V.nhua(m, .4)], A @ Tr(x, y, .0081) @ Rz(g) @ Ry(90), tron=35)
    # kẹp chữ A cài thành hàng ở gờ trước và tay đẩy
    for i, (x, m) in enumerate(((.135, '#C6572B'), (.182, '#C6572B'), (.229, '#1B1C1D'), (.276, '#C6572B'))):
        kep_a(f'kep-xe-{i}', XE @ Tr(x, -XD / 2 - .0045, Z2 - .036) @ Ry(90) @ Rz(0) @ Rx(180) @ Rx(0) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ Rz(0), .100, m, 7.5) if False else \
            kep_a(f'kep-xe-{i}', XE @ Tr(x, -XD / 2 - .002, Z2 + .058) @ Rx(-90 - 6 + 3 * (i % 2)) @ Rz(180) @ Ry(90) @ Rz(180), .100, m, 7.5)
    # tầng dưới: hộp gỗ kê xếp chồng, thùng dụng cụ
    B = XE @ Tr(0, 0, Z1 + .0004)
    z = 0
    for i, (h, dx, g, m, k) in enumerate(((.203, 0, .6, ('#B8956A', '#A17C50'), (.165, .048, '#E3DDCF')), (.102, .010, -1.6, ('#A98457', '#93703F'), None), (.051, -.008, 1.3, ('#C2A077', '#AB875B'), (-.150, .048, '#C6572B')))):
        hop_ke(f'hop-ke-{i}', B @ Tr(-.165 + dx, .010, z) @ Rz(g), h, m, k)
        z += h + .0004
    cuon_day('day-cuon-2', B @ Tr(.250, -.005, 0) @ Rz(70), .150, 8, .0050, '#A9502B', 8, '#1A1B1D')
    # đèn kẹp trên trụ sau bên trái, cổ ngỗng
    P = XE @ Vector((-.335, -.215, 1.385))
    D = XE @ Vector((.060, -.140, Z2 - .10))
    Mk = den_kep('den-kep', P, D, 'den3', 60.)
    c0 = Mk @ Vector((0, 0, -.150))
    tr = XE @ Vector((-XW / 2 + .014, XD / 2 - .014, .93))
    co = duong_cong([tr + Vector((0, 0, -.02)), tr + Vector((0, 0, .14)), tr + Vector((-.004, .0, .36)), c0 + (c0 - P).normalized() * .07 + Vector((0, 0, .02)), c0], 8)
    dat('den-kep-co', ong('co', co, .0060, 10), V.cao_su('#1C1C1D', .42), tron=60)
    ds = [(hop('m', .046, .052, .034, .005, 2), Matrix.Translation(tr + Vector((0, 0, -.030))) @ Rz(-37), 0), (num_van(1.2), Matrix.Translation(tr + Vector((0, 0, -.012))) @ Rz(-37) @ Rx(-90) @ Tr(0, 0, .018), 0)]
    dat('den-kep-ma', gop('den-kep-ma', ds), V.sat_son('#1D1E20', .4), tron=35)
    d2 = [tr + Vector((0, 0, .02)) + (XE.to_3x3() @ Vector((0, .02, 0))), XE @ Vector((-XW / 2 + .02, XD / 2 + .015, .60)), XE @ Vector((-XW / 2 + .03, XD / 2 + .020, .14)), XE @ Vector((-XW / 2 + .06, XD / 2 + .09, .0054)), Vector((3.62, .98, .0054)), Vector((4.35, 1.12, .0054)), Vector((4.86, 1.06, .0054)), Vector((4.955, 1.04, .10)), Vector((4.955, .99, .52))]
    dat('den-kep-day', ong('d', nam_san(duong_cong(d2, 8), .0036), .0036, 8), V.cao_su('#141415', .5), tron=60)
    # tấm hắt sáng tròn và cờ đen dựa đầu xe bên phải
    R = .395
    # tấm hắt sáng đứng sau xe, nghiêng tựa vào trụ sau bên phải; cờ đen tựa tay đẩy
    g = 13.5
    tam_hat('tam-hat', XE @ Tr(.690, XD / 2 + .012 + (2 * R + .01) * math.sin(RAD(g)) * .97, .0055) @ Rz(-3) @ Rx(90 + g) @ Tr(0, R + .006, 0) @ Rz(17), R)
    co_den('co-den', XE @ Tr(XW / 2 + .330, -.090, .008) @ Rz(90 - 24) @ Rx(90 - 17) @ Tr(-.03, 0, 0), .60, .90)


def do_dua_tuong():
    """Ống phông giấy dự trữ dựng góc phải, thang gấp dựa tường phải, bình chữa cháy."""
    nhom('phong')
    rs = random.Random(12)
    for i, (x, y, m, h, nx, ny) in enumerate(((4.60, 3.80, '#E8E2D3', 2.72, 1.6, -1.2), (4.74, 3.70, '#C6572B', 2.72, 2.2, -.6), (4.85, 3.54, '#AAB79A', 2.72, 2.4, .9), (4.70, 3.555, '#0E2338', 1.36, 3.0, 2.2))):
        ho = [(.036, 0), (.040, 0), (.040, .02), (.0535, .02), (.0545, .021), (.0545, h - .021), (.0535, h - .02), (.040, h - .02), (.040, h), (.036, h), (.036, 0)]
        ch = [1, 1, 2, 0, 0, 0, 2, 1, 1, 1]
        dat(f'ong-phong-{i}', tien('ong-phong', ho, 32, chat=ch), [V.giay_phong(m), V.giay('#A88D68', 0), V.mep_giay(m, .4)], Tr(x, y, .0) @ Ry(nx) @ Rx(-ny), tron=35)
    # thang gấp bốn bậc dựa tường phải
    son, cs = V.nhom_xuoc('#8D8F8F', .36, 'z'), V.cao_su('#A34A27', .5)
    ds = []
    L, w = 1.62, .44
    for s in (-1, 1):
        ds.append((hop('t', .024, .060, L, .003, 2), Tr(s * w / 2, 0, 0), 0))
        ds.append((hop('t', .020, .045, L - .12, .003, 2), Tr(s * (w / 2 - .028), .062, .0), 0))
        ds.append((hop('d', .032, .070, .040, .006, 2), Tr(s * w / 2, 0, -.002), 1))
        ds.append((hop('d', .028, .054, .036, .006, 2), Tr(s * (w / 2 - .028), .062, -.002), 1))
    for i in range(5):
        ds.append((hop('b', w - .02, .085, .026, .004, 2), Tr(0, -.006, .25 + i * .29), 0))
    ds.append((hop('n', w + .03, .150, .034, .008, 3), Tr(0, .020, L - .012), 1))
    for z in (.35, .95):
        ds.append((*ong_noi((-w / 2 + .03, .062, z), (w / 2 - .03, .062, z), .0085, 10), 0))
    dat('thang-gap', gop('thang-gap', ds), [son, cs], Tr(4.70, 1.86, .003) @ Rz(-90 + 4) @ Rx(-7.2), tron=35)
    # bình chữa cháy treo tường phải
    ho = vat([(0, 0), (.066, 0), (.070, .008), (.070, .360), (.052, .410), (.022, .425), (.022, .445), (0, .445)], [0, .004, .006, .04, .02, .004, .002, 0], 4)
    ds = [(tien('b', ho, 40), Matrix(), 0), (hop('v', .040, .034, .042, .005, 2), Tr(0, 0, .445), 1), (hop('t', .018, .120, .010, .004, 2), Tr(0, -.040, .492) @ Rx(12), 1), (hop('t', .016, .100, .008, .003, 2), Tr(0, -.036, .466) @ Rx(-4), 1),
          (tru(.017, .012, 20, .002), Tr(.022, 0, .465) @ Ry(90), 2), (ong('o', duong_cong([(-.020, 0, .462), (-.075, .0, .450), (-.098, 0, .340), (-.092, 0, .200), (-.082, 0, .120)], 7), .0085, 10), Matrix(), 3),
          (tien('l', vat([(.0085, 0), (.013, .0), (.018, -.09), (.016, -.09), (.0085, -.01)], [0, .002, .002, .001, 0], 1), 16), Tr(-.080, 0, .125) @ Ry(4), 3), (tien('d', [(.0705, .10), (.0712, .101), (.0712, .235), (.0705, .236)], 40, goc=(200, 340)), Matrix(), 4),
          (hop('g', .10, .012, .05, .003, 1), Tr(0, .074, .27), 1)]
    dat('binh-chua-chay', gop('binh-chua-chay', ds), [V.son_bong('#A2261F', .28, coat=.3), V.son_bong('#1A1A1B', .4), V.dong_thau(), V.cao_su(), V.giay('#D9D3C4', 0)], Tr(X1 - .082, .10, .62) @ Rz(-90), tron=35)
