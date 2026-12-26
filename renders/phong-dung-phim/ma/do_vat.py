# -*- coding: utf-8 -*-
"""Đồ trong phòng dựng: màn hình, loa, đèn bàn, kịch bản, phân cảnh, bảng điều khiển, bàn phím, tai nghe, máy thu, micro,
bảng lắp, hộp thiếc, kệ, cây rủ, ghế, dây. Kích thước đời thật, đơn vị mét."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix
from cong_cu import *
import vat_lieu as V
import bo_phim

ZB = .74
sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians


def tam_lo(ten, ngoai, lo, day, vat_=.0008, n=2):
    """Tấm phẳng XY có lỗ, dày theo Z 0..day, vát hai mặt. ngoai, lo: danh sách đa giác."""
    cu = bpy.data.curves.new(ten, 'CURVE')
    cu.dimensions, cu.fill_mode = '2D', 'BOTH'
    cu.extrude, cu.bevel_depth, cu.bevel_resolution = day / 2 - vat_, vat_, n - 1
    cu.offset = -vat_
    for P in [ngoai, *lo]:
        s = cu.splines.new('POLY')
        s.points.add(len(P) - 1)
        for q, (x, y) in zip(s.points, P):
            q.co = (x, y, 0, 1)
        s.use_cyclic_u = True
    o = bpy.data.objects.new(ten, cu)
    bpy.context.scene.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.name = ten
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    me.materials.clear()
    me.transform(Tr(0, 0, day / 2))
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return me


def tron_(r, n=48, tam_=(0, 0)):
    return [(tam_[0] + r * cos(2 * pi * i / n), tam_[1] + r * sin(2 * pi * i / n)) for i in range(n)]


def vien_khung(ten, w, h, ho, n=4):
    """Khung chữ nhật quét theo hồ sơ [(ra ngoài, sâu)] quanh ô w x h trên mặt XZ, sâu theo +Y. Góc ngoài bo tròn theo bề rộng khung."""
    P = []
    for cx, cz, a0 in ((w / 2, h / 2, 0), (-w / 2, h / 2, 90), (-w / 2, -h / 2, 180), (w / 2, -h / 2, 270)):
        for k in range(n + 1):
            a = rad(a0 + 90 * k / n)
            P.append((cx, cz, cos(a), sin(a)))
    VV = [(cx + o * c, y, cz + o * s) for cx, cz, c, s in P for o, y in ho]
    m, N = len(ho), len(P)
    FF = [(i * m + j, i * m + j + 1, ((i + 1) % N) * m + j + 1, ((i + 1) % N) * m + j) for i in range(N) for j in range(m - 1)]
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in VV]
    for f in FF:
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-8, edges=bm.edges)
    return tu_bm(ten, bm)


def vien_thuoc(R, L, n=28, m=6):
    """Hồ sơ viên thuốc cho thân micro."""
    return [(R * sin(pi / 2 * i / m), -R * cos(pi / 2 * i / m)) for i in range(m + 1)] + [(R * cos(pi / 2 * i / m), L + R * sin(pi / 2 * i / m)) for i in range(m + 1)]


# ================================================================= màn hình
def man_hinh():
    cx, y, cz, w, h = .22, .72, 1.20, 1.0, .5625
    P = [(cx - w / 2, y, cz - h / 2), (cx + w / 2, y, cz - h / 2), (cx + w / 2, y, cz + h / 2), (cx - w / 2, y, cz + h / 2)]
    dat('man-hinh', luoi('man-hinh', P, [(0, 1, 2, 3)], uv=[(0, 0), (1, 0), (1, 1), (0, 1)]), V.kinh_man(), loai='tv', den='man', tron=None)
    nd = V.nhom_den()
    ho = [(0, .0035), (0, -.0012), (.0005, -.0018), (.0072, -.0018), (.0080, -.0010), (.0080, .0200), (.0060, .0230), (-.004, .0235)]
    M = Tr(cx, y, cz)
    dat('vien-man', vien_khung('vien-man', w, h, ho, 5), nd, M, tron=35)
    ds = [(hop('l', w + .010, .004, h + .010, .001), Tr(0, .0245, -h / 2 - .005), None),
          (hop('h', .46, .034, .30, .010, 3), Tr(0, .0420, -.15), None),
          (hop('k', .11, .030, .11, .006, 2), Tr(0, .0700, -.055), None)]
    dat('lung-man', gop('lung-man', ds), nd, M, tron=35)
    # chân trụ: đế phẳng bo góc, cột tròn, khớp
    de = tam('de', chu_nhat_bo(.32, .215, .018, 6), .0085, .0012, 2)
    cot = tien('cot', vat([(.0245, .0085), (.0245, .0115), (.0205, .0125), (.0205, .475), (.0185, .4785), (0, .4785)], [0, .0008, .0006, .0025, .002, 0], 3), 40)
    dat('chan-man', gop('chan-man', [(de, Tr(0, -.015, 0), None), (cot, Matrix(), None), (hop('n', .060, .050, .075, .005, 3), Tr(0, -.022, .425), None)]), nd, Tr(cx, .822, ZB), tron=35)


# ================================================================= loa kiểm âm vỏ gỗ
def loa():
    w, h, d = .190, .300, .245
    iw, ih, b = w - .018, h - .018, .009
    ho = [(0, .012), (0, .0010), (.0007, .0002), (.0068, 0), (.0090, .0020), (.0090, d - .003), (.0070, d), (-.01, d)]
    vo = vien_khung('vo-loa', iw, ih, ho, 3)
    lay = vo.uv_layers.new(name='UV')
    for p in vo.polygons:
        n = p.normal
        for l in p.loop_indices:
            c = vo.vertices[vo.loops[l].vertex_index].co
            if abs(n.z) > .7:
                q = (c.y + .3, c.x + .10)
            elif abs(n.x) > .7:
                q = (c.z + .2, c.y + .01)
            else:
                q = ((c.z + .2, c.x + .10) if abs(c.x) > iw / 2 else (c.x + .3, c.z + .2))
            lay.data[l].uv = (q[0] / 2.048 + .13, q[1] / 1.024 + .02)
    lung = hop('lung', iw + .012, .006, ih + .012, .001)
    # mặt trước đen mờ khoét lỗ
    Rl, Rt, zl, zt = .0660, .0405, -.046, .078
    mat = tam_lo('mat', chu_nhat_bo(iw - .0006, ih - .0006, .001, 1), [tron_(Rl, 48, (0, zl)), tron_(Rt, 40, (0, zt)), [(x, y - .1270) for x, y in chu_nhat_bo(.092, .0085, .0040, 4)]], .006, .0004, 1)
    Rm = Rx(90)                                               # Z của khối tiện quay về phía -Y (người ngồi)
    # củ trầm
    tram = [(.0560, -.0040), (.0560, .0002)]
    vanh = vat([(.0660, -.003), (.0745, -.003), (.0745, .0030), (.0655, .0036), (.0650, .0018)], [0, 0, .0010, .0006, 0], 2)
    gan = [(.0592 + .0062 * cos(a), .0012 + .0050 * sin(a)) for a in np.linspace(0, pi, 11)]
    nonl = [(.0525, .0006), (.0470, -.0030), (.0400, -.0078), (.0320, -.0128), (.0245, -.0168), (.0212, -.0182)]
    chup = [(.0212, -.0182), (.0205, -.0150), (.0180, -.0118), (.0135, -.0092), (.0080, -.0078), (0, -.0073)]
    cu = []
    cu.append((tien('vanh', [(.0650, .0018), *reversed(vanh)][:0] or list(reversed(vanh)), 56), Rm @ Tr(0, 0, 0), 2))
    cu.append((tien('gan', gan, 56), Rm, 3))
    cu.append((tien('non', nonl, 56), Rm, 4))
    cu.append((tien('chup', chup, 56), Rm, 4))
    cu.append((tien('chan', [(.0672, -.0012), (.0510, -.0012)], 56), Rm, 1))       # vành chặn khuất sau viền cao su, để qua kẽ nối không nhìn thấu vào thùng loa
    # củ cao: phễu dẫn sóng, vòm lụa
    pheu = vat([(.0480, -.002), (.0480, .0018), (.0465, .0030), (.0405, .0032), (.0330, -.0022), (.0230, -.0088), (.0172, -.0112), (.0158, -.0112)], [0, .0006, .0006, .0015, .003, .002, .0004, 0], 3)
    vom = [(.0158, -.0112), (.0150, -.0098), (.0140, -.0100)] + [(.0140 * cos(a), -.0100 + .0072 * sin(a)) for a in np.linspace(.1, pi / 2, 8)]
    vom[-1] = (0, vom[-1][1])
    ca = [(tien('pheu', pheu, 48), Rm, 2), (tien('vom', vom, 48), Rm, 5)]
    khe = hop('khe', .100, .06, .016, 0)
    bmk = bmesh.new(); bmk.from_mesh(khe)
    bmesh.ops.delete(bmk, geom=[f for f in bmk.faces if f.normal.y < -.9], context='FACES')
    bmk.to_mesh(khe); bmk.free()
    ds = [(vo, Matrix(), 0), (lung, Tr(0, d - .006, -ih / 2 - .006), 1), (mat, Tr(0, .0066, 0) @ Rx(90), 1), (khe, Tr(0, .0375, -.1350), 6)]
    ds += [(m, Tr(0, .0020, zl) @ M, i) for m, M, i in cu] + [(m, Tr(0, .0020, zt) @ M, i) for m, M, i in ca]
    me = gop('loa', ds)
    vl = [V.go('go-oc', .92, -.02, .42, '#4E382A', .3, .10), V.son_den(.52, '#171716', .14), V.nhom_den(.36, '#1C1C1D'), V.cao_su('#101010', .42), V.mang_loa(), V.vai('#121212', .6, 2400), V.nen_toi()]
    oc = gop('oc-loa', [(tien('oc', vat([(0, .0012), (.0030, .0012), (.0036, 0)], [0, .0006, 0], 2), 12), Tr(r * cos(a), .0020 - (.0036 if r > .06 else .0030), z + r * sin(a)) @ Rx(90), None) for r, z, k in ((.0702, zl, 6), (.0443, zt, 4)) for a in [2 * pi * i / k + pi / 4 for i in range(k)]])
    dem = hop('dem-loa', .165, .200, .030, .003, 2)
    for i, (x, g) in enumerate(((-.53, 17), (.97, -17))):
        M = Tr(x, .615, ZB + .030 + h / 2) @ Rz(g)
        dat(f'loa-{i}', me, vl if i == 0 else None, M, tron=32 if i == 0 else None)
        dat(f'oc-loa-{i}', oc, V.thep_mai('#4A4A4A', .35) if i == 0 else None, M, xuat=False, tron=30 if i == 0 else None)
        dat(f'dem-loa-{i}', dem, V.cao_su('#171716', .8) if i == 0 else None, Tr(x, .615, ZB) @ Rz(g) @ Tr(0, d / 2, 0), tron=35 if i == 0 else None)


# ================================================================= đèn bàn đồng thau
DEN = dict(goc=(-1.165, .500), dau=(-.990, .310), cao=1.205)


def den_ban():
    dg = V.dong_thau()
    gx, gy = DEN['goc']
    hx, hy = DEN['dau']
    zc = DEN['cao']                                              # mép chao
    M = Tr(gx, gy, ZB)
    de = tien('de', vat([(0, .0205), (.0115, .0205), (.0125, .0165), (.0300, .0150), (.0780, .0125), (.0850, .0080), (.0850, .0025), (.0830, 0), (0, 0)], [0, .001, .002, .010, .004, .003, .0015, .0005, 0], 4), 72)
    zk = zc + .092 - ZB                                          # tầm khớp trên so với mặt bàn
    cot = tien('cot', vat([(.0088, .0195), (.0088, .030), (.0056, .033), (.0056, zk - .020), (.0080, zk - .017), (.0080, zk - .012), (0, zk - .012)], [0, .001, .001, .0005, .001, .001, 0], 2), 24)
    cau = tien('cau', [(.0118 * cos(a), .0118 * sin(a)) for a in np.linspace(-pi / 2, pi / 2, 14)], 28)
    ds = [(de, Matrix(), None), (cot, Matrix(), None), (cau, Tr(0, 0, zk), None)]
    # tay ngang hơi chúc, đối trọng, núm vặn
    a = Vector((gx, gy, ZB + zk))
    h = Vector((hx, hy, zc + .092))
    u = (h - a).normalized()
    b0 = a - u * .055
    dat('den-ban', gop('den-ban', ds), dg, M, tron=35)
    L = (h - b0).length
    tay = [(tien('tay', vat([(0, 0), (.0043, 0), (.0043, L - .006), (0, L - .006)], [0, .0006, .0006, 0], 2), 18), huong_theo(b0, h), None),
           (tien('doi', vat([(0, 0), (.0105, 0), (.0115, .002), (.0115, .024), (.0085, .029), (.0044, .029)], [0, .0008, .001, .002, .002, 0], 3), 28), huong_theo(b0 - u * .012, h), None),
           (tien('num', vat([(0, .012), (.0065, .012), (.0075, .010), (.0075, .002), (.004, 0)], [0, .001, .001, .001, 0], 2), 20), Matrix.Translation(a) @ Rz(math.degrees(math.atan2(u.y, u.x)) + 90) @ Ry(90) @ Tr(0, 0, .010), None)]
    dat('tay-den', gop('tay-den', tay), dg, tron=35)
    # chao: vòm dày 1 mm, ngoài đồng, trong men trắng ngà; nghiêng nhẹ về phía giấy
    R, H = .0860, .080
    ngoai = [(R * sin(t) ** .92, H * cos(t) ** .86) for t in np.linspace(0.30, pi / 2, 16)]
    ngoai = [(.0170, .0905), (.0170, H * cos(.30) ** .86 + .0035), (.0195, H * cos(.30) ** .86 + .0005)] + ngoai[1:]
    mieng = [(R + .0012, -.0006), (R + .0014, -.0022), (R + .0002, -.0032), (R - .0012, -.0026)]
    trong = [(max(.012, r - .0012), z - .0014) for r, z in reversed(ngoai[2:])]
    trong[0] = (R - .0014, -.0004)
    co_ = vat([(.0172, .0855), (.0172, .0905), (.0125, .0935), (.0125, .1050), (.0085, .1090), (0, .1090)], [0, .001, .001, .0015, .002, 0], 3)
    ho = ngoai + mieng + trong + [(0, trong[-1][1])]
    no = len(ngoai) + len(mieng) - 1
    chao = tien('chao', ho, 72, chat=[0 if i < no else 1 for i in range(len(ho) - 1)])
    Mc = Tr(hx, hy, zc) @ Rz(math.degrees(math.atan2(u.y, u.x))) @ Ry(7)
    kh = tien('kh', [(.0095 * cos(a), .0095 * sin(a)) for a in np.linspace(-pi / 2, pi / 2, 12)], 24)
    dat('chao-den', gop('chao-den', [(chao, Matrix(), None), (tien('co', co_, 32), Matrix(), 0), (kh, Tr(0, 0, .1035), 0)]), [dg, V.son_mau('#EDE4D2', .55, .05)], Mc, den='ban', tron=40)
    bong = tien('bong', [(.0225 * cos(a), .0225 * sin(a)) for a in np.linspace(-pi / 2, 1.05, 16)] + [(.0125, .030), (.0125, .046), (0, .046)], 28)
    o = dat('bong-den-ban', bong, V.phat((1, .79, .56), 60.), Mc @ Tr(0, 0, .034), den='ban', tron=60)
    o.visible_shadow = False
    o.visible_diffuse = False
    A = bpy.data.lights.new('den-ban', 'POINT')
    A.energy, A.color, A.shadow_soft_size = 22., (1.0, .79, .56), .0215
    q = bpy.data.objects.new('den-ban-sang', A)
    q.matrix_world = Mc @ Tr(0, 0, .034)
    q.lightgroup = 'ban'
    q.visible_camera = False
    bo_suu_tap('den').objects.link(q)
    # dây bọc vải chạy ra mép sau bàn
    P = [(gx - .02, gy + .083, ZB + .008), (gx - .04, gy + .13, ZB + .0030), (gx - .02, gy + .22, ZB + .0028), (gx + .05, gy + .33, ZB + .0028), (gx + .07, gy + .42, ZB + .0030), (gx + .072, gy + .462, ZB - .002), (gx + .072, gy + .470, ZB - .05), (gx + .06, gy + .474, .30), (gx + .10, gy + .50, .02), (gx + .3, gy + .62, .008)]
    dat('day-den-ban', ong('day-den-ban', duong_cong(P, 8), .0026, 8), V.vai('#1D1611', .85, 1600), tron=60)


# ================================================================= kịch bản, cốc, bút chì
def but_chi(ten, M, mau='#123A32', dai=.172):
    r = .0036
    lg = [(cos(rad(60 * i + 30)), sin(rad(60 * i + 30))) for i in range(6)]
    than = ong('t', [(0, 0, 0), (dai - .022, 0, 0)], r, tiet=lg)
    VV, FF = [], []
    for x, rr in ((dai - .022, r), (dai - .0065, r * .36), (dai, .0003)):
        for a, b in lg:
            VV.append((x, a * rr, b * rr))
    for j in range(2):
        for i in range(6):
            FF.append((j * 6 + i, j * 6 + (i + 1) % 6, (j + 1) * 6 + (i + 1) % 6, (j + 1) * 6 + i))
    dau = luoi('d', VV, FF, chat=[1] * 6 + [2] * 6)
    dit = tien('e', [(0, 0), (r * .92, 0)], 6)
    me = gop(ten, [(than, Matrix(), 0), (dau, Matrix(), None), (dit, Tr(-.0002, 0, 0) @ Ry(-90), 1)])
    return dat(ten, me, [V.son_mau(mau, .26, .02), V.go_but(), V.son_mau('#2B2A2A', .35)], M, tron=20)


KB = dict(x=-.955, y=.265, xoay=5.5)


def kich_ban():
    """Bìa da mở, xấp kịch bản kẹp bằng kẹp đồng; vài tờ trên cùng hơi vênh."""
    M = Tr(KB['x'], KB['y'], ZB + .0004) @ Rz(KB['xoay'])
    da = V.da_thuoc('#4A2A18', .42, 760., .5, 1.35)
    W, H = .236, .322
    # tấm bìa phải nằm phẳng, bìa trái mở, gáy lượn
    ho = []
    for i in range(25):
        t = i / 24
        x = W / 2 - t * (2 * W + .016)
        g = max(0, 1 - abs(x + W / 2 + .008) / .020)
        z = .0002 + .0052 * g * g * (3 - 2 * g) + .0022 * max(0, (-x - W * 1.15) / (W * .4)) ** 2
        ho.append((x, z))
    ny = 14
    VV, FF = [], []
    for s in (0, 1):
        for j in range(ny + 1):
            for x, z in ho:
                y = (j / ny - .5) * H
                VV.append((x, y, z + (.0030 if s == 0 else 0)))
    n = len(ho)
    q = lambda s, j, i: s * (ny + 1) * n + j * n + i
    for j in range(ny):
        for i in range(n - 1):
            FF.append((q(0, j, i), q(0, j + 1, i), q(0, j + 1, i + 1), q(0, j, i + 1)))
            FF.append((q(1, j, i), q(1, j, i + 1), q(1, j + 1, i + 1), q(1, j + 1, i)))
    for i in range(n - 1):
        FF += [(q(0, 0, i), q(0, 0, i + 1), q(1, 0, i + 1), q(1, 0, i)), (q(0, ny, i), q(1, ny, i), q(1, ny, i + 1), q(0, ny, i + 1))]
    for j in range(ny):
        FF += [(q(0, j, 0), q(1, j, 0), q(1, j + 1, 0), q(0, j + 1, 0)), (q(0, j, n - 1), q(0, j + 1, n - 1), q(1, j + 1, n - 1), q(1, j, n - 1))]
    dat('bia-da', luoi('bia-da', VV, FF), da, M, tron=40)
    # đường chỉ may quanh mép bìa: chỉ nằm trong hình
    ds = []
    mui = hop('m', .0042, .0007, .0005, .0002, 1)
    for x0_, x1_ in ((W / 2 - .006, -W / 2 + .010), (-W / 2 - .028, -W * 1.5 - .008)):
        L = x0_ - x1_
        zz = lambda x: float(np.interp(-x, [-p[0] for p in ho], [p[1] for p in ho])) + .0030
        for y in (-H / 2 + .005, H / 2 - .005):
            for i in range(int(L / .0060)):
                x = x0_ - .003 - i * .0060
                ds.append((mui, Tr(x, y, zz(x)), None))
        for x in (x0_, x1_):
            for i in range(int((H - .010) / .0060)):
                ds.append((mui, Tr(x, -H / 2 + .008 + i * .0060, zz(x)) @ Rz(90), None))
    dat('chi-bia', gop('chi-bia', ds), V.chi_may(), M, xuat=False, tron=None)
    # xấp giấy: khối dày, vài tờ trên cùng lệch nhau
    rs = random.Random(4)
    day = .0088
    than = hop('xap-giay', .210, .297, day, .0002, 1)
    dat('xap-giay', than, V.mep_giay(), M @ Tr(.002, -.004, .0034), tron=None)
    for i in range(4):
        cuoi = i == 3
        a, dx, dy = [(-.8, -.0016, .0010), (.7, .0022, -.0014), (-.4, .0004, -.0026), (.25, .0010, -.0008)][i]
        venh = .0045 + .002 * i
        def f(u, v, venh=venh):
            g = max(0, (.42 - v) / .42) ** 2 * (.35 + .65 * max(0, u - .2) / .8)       # góc dưới phải vênh lên
            return .0004 + venh * g + .0010 * sin(u * 5 + i) * (1 - v) * .5
        me = to_giay(f'to-kb-{i}', .210, .297, 12, 16, f)
        dat(f'to-kb-{i}', me, V.giay_in('kb-trang.png' if cuoi else 'kb-trang2.png', .04, toi=.46), M @ Tr(.002 + dx, -.004 + dy, .0034 + day + i * .0005) @ Rz(a), tron=60)
    # kẹp giấy thép đen, càng dây mạ
    dg = V.son_den(.32, '#161616', .04)
    zk = .0034 + day / 2
    ho = vat([(-.0125, .0072), (.0095, .0125), (.0112, .0085), (.0112, -.0085), (.0095, -.0125), (-.0125, -.0072)], [0, .0012, .002, .002, .0012, 0], 3)
    than = []
    VV = [(x, p, z) for x in (-.036, .036) for p, z in ho] + [(x, p + (.0006 if p > .005 else 0) - .0006 * 0, z * .90) for x in (-.036, .036) for p, z in ho]
    k = len(ho)
    FF = [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)] + [(2 * k + i, 3 * k + i, 3 * k + i + 1, 2 * k + i + 1) for i in range(k - 1)]
    kep = luoi('kep', VV, FF)
    vong = []
    for s in (1, -1):
        vong.append((ong('v', duong_cong([(-.013, -.0115, .0073 * s), (-.0155, .006, .0140 * s), (-.0125, .034, .0100 * s), (0, .040, .0085 * s), (.0125, .034, .0100 * s), (.0155, .006, .0140 * s), (.013, -.0115, .0073 * s)], 6), .0013, 8), Matrix(), None))
    Mk = M @ Tr(.002, .1475, zk + .0008)
    dat('kep', kep, dg, Mk, tron=35)
    dat('kep-vong', gop('kep-vong', vong), V.thep_mai('#A9A294', .25), Mk, xuat=False, tron=60)
    but_chi('but-chi-1', M @ Tr(-.060, -.062, .0034 + day + .0058) @ Rz(24) @ Rx(14) @ Ry(-.6), '#C6572B')


def coc():
    """Cốc sứ xanh rêu: thành dày 4 mm, quai chữ D, cà phê còn hơn nửa."""
    x, y = -.742, .492
    ho = vat([(0, .0032), (.0270, .0032), (.0285, 0), (.0325, 0), (.0345, .0030), (.0392, .0140), (.0412, .0400), (.0418, .0900), (.0400, .0922), (.0378, .0900), (.0372, .0400), (.0345, .0130), (.0290, .0085), (0, .0085)],
             [0, .001, .0008, .001, .002, .010, .015, .0018, .0014, .0018, .015, .010, .004, 0], 4)
    than = tien('coc', ho, 64)
    P = [(.0400, 0, .0760), (.0530, 0, .0785), (.0680, 0, .0700), (.0725, 0, .0520), (.0660, 0, .0340), (.0530, 0, .0235), (.0395, 0, .0240)]
    quai = ong('quai', duong_cong(P, 6), .0052, 14, tiet=[(1.05 * cos(t), 1.45 * sin(t)) if False else (.78 * cos(t), 1.25 * sin(t)) for t in np.linspace(0, 2 * pi, 14, endpoint=False)])
    M = Tr(x, y, ZB) @ Rz(-38)
    dat('coc', gop('coc', [(than, Matrix(), None), (quai, Matrix(), None)]), V.su_men(), M, tron=50)
    ca = tien('ca', [(0, .0640), (.0355, .0640), (.0374, .0655)], 48)
    dat('ca-phe', ca, V.ca_phe(), M, tron=60)


# ================================================================= phân cảnh và dải thẻ màu
def phan_canh():
    cho = [  # (tờ, x, y, xoay)  từ dưới lên trên
        (4, -.527, .372, 5.0), (2, -.300, .384, -4.2), (5, -.498, .258, -3.4), (1, -.262, .262, 5.6), (0, -.523, .133, 3.2), (3, -.285, .136, -3.0)]
    rs = random.Random(9)
    z = ZB + .0006
    for i, (t, x, y, a) in enumerate(cho):
        c = [rs.uniform(.6, 1.0) * k for k in (.0028, .0060, .0036, .0075)]
        s = rs.uniform(-.0006, .0006)
        def f(u, v, c=c, s=s):
            g = lambda d: max(0, 1 - d / .33) ** 2
            q = c[0] * g(math.hypot(u, v)) + c[1] * g(math.hypot(1 - u, v)) + c[2] * g(math.hypot(u, 1 - v)) + c[3] * g(math.hypot(1 - u, 1 - v))
            return .0002 + q * .55 + (.0007 + s) * (1 - cos(2 * pi * u)) * .5
        me = to_giay(f'phan-canh-{t}', .200, .140, 16, 12, f)
        dat(f'phan-canh-{t}', me, V.giay_in(f'phan-canh-{t}.png', .04), Tr(x, y, z) @ Rz(a), tron=60)
        z += .0011
    but_chi('but-chi-2', Tr(-.232, .070, z + .0042) @ Rz(163) @ Rx(8) @ Ry(1.0), '#123A32', .158)


def the_mau():
    """Sáu thẻ màu công ty xếp thành dải, thẻ sau gối thẻ trước như lá bài."""
    M = Tr(-.215, .505, ZB + .0005) @ Rz(-5.5)
    vl = [V.giay_in('the-mau.png', 0., .62, .35, 1.0), V.giay('#E9E2D2', 0)]
    rs = random.Random(2)
    ds = []
    for i in range(6):
        w, h, t = .044, .074, .0007
        me = hop('the', w, h, t, .0002, 1)
        lay = me.uv_layers.new(name='UV')
        for p in me.polygons:
            p.material_index = 0 if p.normal.z > .9 else 1
            for l in p.loop_indices:
                c = me.vertices[me.loops[l].vertex_index].co
                lay.data[l].uv = ((i + min(max(c.x / w + .5, .004), .996)) / 6, c.y / h + .5)
        ds.append((me, Tr((i - 2.5) * .0415, rs.uniform(-.0016, .0016), i * .0008) @ Rz(rs.uniform(-1.6, 1.6)) @ Ry(-.7), None))
    dat('the-mau', gop('the-mau', ds), vl, M, tron=None)


# ================================================================= bảng điều khiển, núm xoay, bàn phím
BANG = Tr(.250, .276, ZB + .0290) @ Rx(3.4)


def bang_dieu_khien():
    M = BANG
    nd = V.nhom_den(.42)
    w, d = .46, .26
    ds = [(tam('b', chu_nhat_bo(w, d, .007, 5), .014, .0011, 3), Tr(0, 0, -.014), None)]
    dat('bang', gop('bang', ds), nd, M, tron=35)
    # đế lùi vào, chân cao su
    VV = [(x, y, 0) for x, y in chu_nhat_bo(w - .024, d - .024, .006, 3)]
    n = len(VV)
    Mi = M.inverted()
    tr = [Mi.inverted() @ Vector((x, y, -.0135)) for x, y, _ in VV]
    VV = tr + [Vector((p.x, p.y, ZB + .0014)) for p in tr]
    dat('bang-de', luoi('bang-de', VV, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))]), V.cao_su('#0E0E0E', .7), tron=30)
    # phím hai hàng: rãnh đen quanh phím chỉ nằm trong hình
    ph, ran = [], []
    phim_ = V.nhua('#232222', .46, .12)
    for h, y in enumerate((-.040, -.079)):
        for c in range(8):
            x = -.196 + c * .0300
            mi = 1 if (h, c) == (1, 7) else 2 if (h, c) in ((0, 0), (0, 1)) else 0
            ph.append((hop('p', .0262, .0190 if h else .0190, .0046, .0014, 2), Tr(x, y, -.0004), mi))
            ran.append((tam('r', chu_nhat_bo(.0285, .0213, .0020, 3), .0002, 0), Tr(x, y, 0), None))
    dat('bang-phim', gop('bang-phim', ph), [phim_, V.nhua('#5E2620', .5, .12), V.nhua('#4B4B45', .5, .12)], M, tron=35)
    dat('bang-ranh', gop('bang-ranh', ran), V.son_mau('#050505', .8), M, xuat=False, tron=None)
    # ba con lăn chỉnh màu nhỏ: vòng khía nhôm sẫm, bi xám
    vong_ = vat([(.0345, 0), (.0345, .0066), (.0330, .0080), (.0262, .0080), (.0240, .0058), (.0236, .0020)], [0, .0010, .0010, .0010, .0008, 0], 2)
    bi = [(.0228 * cos(a), -.0085 + .0228 * sin(a)) for a in np.linspace(.42, pi / 2, 12)]
    bi[-1] = (0, bi[-1][1])
    kh = hop('k', .00055, .0011, .0050, .0001, 1)
    ds, ks, vc = [], [], []
    for i in range(3):
        x = -.176 + .0905 * i
        ds += [(tien('v', vong_, 56), Tr(x, .062, 0), 0), (tien('b', bi, 40), Tr(x, .062, 0), 1), (tien('d', [(.0236, .0022), (.0200, .0004), (.0200, -.001)], 40), Tr(x, .062, 0), 2)]
        ks += [(kh, Tr(x, .062, .0009) @ Rz(a) @ Tr(.0346, 0, 0), None) for a in np.arange(0, 360, 5)]
        for k in range(11):                                       # vạch số quanh vòng, chỉ trong hình
            a = -140 + k * 28 + 90
            vc.append((hop('v', .0030 if k % 5 else .0046, .00035, .00012, 0), Tr(x, .062, .00005) @ Rz(a) @ Tr(.0385, 0, 0), None))
    dat('con-lan', gop('con-lan', ds), [V.nhom_den(.30, '#2A2A2B'), V.nhua('#3A3936', .22, .02, .55), V.son_mau('#060606', .8)], M, tron=35)
    dat('con-lan-khia', gop('con-lan-khia', ks), V.nhom_den(.30, '#323233'), M, xuat=False, tron=None)
    vc += [(hop('v', .0052, .0003, .00012, 0), Tr(-.196 + c * .03, -.0238, .00005), None) for c in range(8)]
    vc += [(hop('v', .00035, .0050, .00012, 0), Tr(.140, -.004, .00005) @ Rz(a) @ Tr(0, .0715, 0), None) for a in range(-150, 151, 15)]
    dat('bang-vach', gop('bang-vach', vc), V.son_mau('#A7A49B', .6), M, xuat=False, tron=None)
    # hốc quanh núm
    ho = tien('ho', [(.0680, .0002), (.0668, .0001), (.0600, .0001)], 72)
    dat('hoc-num', ho, V.son_mau('#060606', .7), M @ Tr(.140, -.004, 0), xuat=False, tron=None)


def num_xoay():
    """Núm xoay nhôm phay: nút riêng tên 'num', gốc ở tâm đáy, trục Z là trục quay. Hõm đặt ngón tay sâu 2,6 mm."""
    n = 120
    VV, FF = [(0, 0, .0245)], []
    r_ = list(np.linspace(.004, .050, 18)) + [.0520, .0545, .0575, .0605]
    zt = lambda r: .0245 + (.0013 * min(1, max(0, (r - .050) / .0075)) ** 2)
    hx, hr = .0345, .0112
    for r in r_:
        for i in range(n):
            t = 2 * pi * i / n
            x, y = r * cos(t), r * sin(t)
            d = math.hypot(x - hx, y) / hr
            z = zt(r) - (.0030 * (1 - d * d) ** 1.0 if d < 1 else 0) + (.0003 * math.exp(-((d - 1.06) / .09) ** 2) if .85 < d < 1.4 else 0)
            VV.append((x, y, z))
    vien = vat([(.0605, zt(.0605)), (.0650, .0260), (.0650, .0042), (.0636, .0030), (.0622, .0030), (.0622, .0002)], [0, .0014, .0010, .0004, 0, 0], 4)[1:]
    for r, z in vien:
        for i in range(n):
            t = 2 * pi * i / n
            VV.append((r * cos(t), r * sin(t), z))
    FF += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    tong = len(r_) + len(vien)
    ch = [0] * n
    for k in range(tong - 1):
        for i in range(n):
            a, b = 1 + k * n + i, 1 + k * n + (i + 1) % n
            FF.append((a, a + n, b + n, b))
            ch.append(1 if k >= len(r_) + 3 else 0)
    me = luoi('num', VV, FF, chat=ch)
    M = BANG @ Tr(.140, -.004, .0002)
    dat('num', me, [V.nhom_phay(), V.nhom_phay('#BEBEBB', .36)], M @ Rz(118), tron=32)
    kh = hop('k', .0005, .00095, .0165, .0001, 1)
    dat('num-khia', gop('num-khia', [(kh, Rz(a) @ Tr(.0650, 0, .0062), None) for a in np.arange(0, 360, 2.)]), V.nhom_phay('#C6C6C3', .34), M, xuat=False, tron=None)


def ban_phim():
    w, d = .4300, .1130
    M = Tr(.250, .0770, ZB + .0098) @ Rx(2.1)
    khung = tam('kp', chu_nhat_bo(w, d, .008, 5), .0062, .0010, 3)
    dat('phim-khung', khung, V.nhom_den(.38, '#3B3A38'), M @ Tr(0, 0, -.0062), tron=35)
    dat('phim-chan', gop('phim-chan', [(hop('c', .38, .012, .0060, .001), Tr(.250, .0770 + .044, ZB), None), (hop('c', .38, .010, .0022, .0008), Tr(.250, .0770 - .046, ZB), None)]), V.cao_su('#101010', .7), tron=35)
    x0, y0 = -bo_phim.RONG / 2000, -bo_phim.SAU / 2000
    ds = []
    for t, x, y, rw, rs_ in bo_phim.phim():
        rw, rs_ = rw / 1000, rs_ / 1000
        me = hop('p', rw, rs_, .0034, .0011, 2)
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.9], context='FACES')
        bm.to_mesh(me); bm.free()
        ds.append((me, Tr(x0 + x / 1000 + rw / 2, y0 + y / 1000 + rs_ / 2, -.0004), None))
    me = gop('phim', ds)
    lay = me.uv_layers.new(name='UV')
    for p in me.polygons:
        for l in p.loop_indices:
            c = me.vertices[me.loops[l].vertex_index].co
            lay.data[l].uv = ((c.x - x0) * 1000 / bo_phim.RONG, (c.y - y0) * 1000 / bo_phim.SAU) if p.normal.z > .9 else (0, 0)
    dat('phim', me, V.phim_chu(), M, tron=35)


# ================================================================= tai nghe, máy thu, micro
def tai_nghe():
    M0 = Tr(.722, .372, ZB) @ Rz(-24)
    oc = V.go('go-oc', 1.0, -.03, .42, '#4E382A', .3, .10)
    de = tien('de', vat([(0, 0), (.060, 0), (.0620, .0020), (.0620, .0125), (.0590, .0155), (0, .0155)], [0, .001, .001, .003, .003, 0], 4), 56)
    cot = tien('cot', vat([(.0095, .0150), (.0085, .020), (.0075, .120), (.0085, .224), (.0125, .2465)], [0, .003, .03, .02, 0], 5), 28)
    yen = []                                                    # yên cong đỡ quai
    a_ = np.linspace(-62, 62, 17)
    VV, FF = [], []
    for a in a_:
        for (rr, b) in ((.0560, -.017), (.0560, .017), (.0500, .0195), (.0445, .017), (.0445, -.017), (.0500, -.0195)):
            VV.append((rr * sin(rad(a)), b, .2010 + rr * cos(rad(a))))
    m = 6
    FF = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(len(a_) - 1) for j in range(m)] + [tuple(range(m)), tuple((len(a_) - 1) * m + j for j in reversed(range(m)))]
    gia = gop('gia-tai-nghe', [(de, Matrix(), None), (cot, Matrix(), None), (luoi('yen', VV, FF), Matrix(), None)])
    uv_dai(gia, 2, (.31, .28))
    dat('gia-tai-nghe', gia, oc, M0, tron=40)
    M = M0 @ Tr(0, 0, .1010)
    den, da = V.nhua('#151515', .42, .10), V.da_thuoc('#1D1A18', .46, 900., .6, 1.8)
    # quai: đệm da phồng, nẹp thép ngoài
    def quai(rx, rz, z0, w, t, a0, n=30, phong=0.):
        VV, FF = [], []
        td = [(cos(k), sin(k)) for k in np.linspace(0, 2 * pi, 14, endpoint=False)]
        q = lambda c: math.copysign(abs(c) ** .55, c)
        for a in np.linspace(-a0, a0, n):
            r = rad(a)
            c = Vector((rx * sin(r), 0, z0 + rz * cos(r)))
            nn = Vector((sin(r) / rx, 0, cos(r) / rz)).normalized()
            f = 1 - phong * abs(a / a0) ** 6
            for u, v in td:
                VV.append(c + Vector((0, 1, 0)) * (q(u) * w / 2 * f) + nn * (q(v) * t / 2 * f))
        m = len(td)
        FF = [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n - 1) for j in range(m)] + [tuple(range(m)), tuple((n - 1) * m + j for j in reversed(range(m)))]
        return luoi('q', VV, FF)
    dat('tai-quai', gop('tai-quai', [(quai(.0820, .1050, .0540, .036, .0130, 62, 32, .30), Matrix(), 0), (quai(.0905, .1130, .0540, .026, .0022, 80, 36), Matrix(), 1)]), [da, V.thep_mai('#6B6A67', .30, (900, 14, 14))], M, tron=50)
    vo = vat([(0, .0250), (.0230, .0246), (.0315, .0215), (.0400, .0135), (.0440, .0050), (.0440, -.0010), (.0415, -.0030)], [0, .004, .006, .006, .004, .0015, 0], 4)
    dem = [(.0415, -.0030), (.0445, -.0060), (.0455, -.0120), (.0435, -.0190), (.0380, -.0240), (.0310, -.0250), (.0245, -.0225), (.0208, -.0160), (.0205, -.0080), (.0205, -.0040)]
    luoi_ = [(.0205, -.0055), (0, -.0055)]
    vanh = vat([(.0285, .0242), (.0285, .0258), (.0262, .0262), (.0245, .0250)], [0, .0005, .0004, 0], 2)
    cup = [(tien('vo', vo, 48), Sc(1, 1.14, 1), 0), (tien('dem', duong2(dem, 3), 48), Sc(1, 1.14, 1), 1), (tien('lu', luoi_, 32), Sc(1, 1.14, 1), 2), (tien('va', vanh, 48), Sc(1, 1.14, 1), 3)]
    cup = gop('cup', cup)
    ds, ng = [], []
    for s in (1, -1):
        R = Matrix.Translation((s * .0790, 0, .0200)) @ Rz(0 if s > 0 else 180) @ Ry(90 - 4) @ Rz(90)
        ds.append((cup, R, None))
        for b in (1, -1):                                      # càng thép ôm chụp tai
            P = [(s * .0880, 0, .0880), (s * .0930, b * .018, .0800), (s * .0955, b * .0440, .0560), (s * .0920, b * .0520, .0260), (s * .0880, b * .0510, .0200)]
            ng.append((ong('c', duong_cong(P, 5), .0024, 8), Matrix(), None))
        ng.append((tien('n', vat([(0, 0), (.0065, 0), (.0065, .030), (.0045, .034), (0, .034)], [0, .001, .001, .001, 0], 2), 16), Tr(s * .0880, 0, .0700), None))
    dat('tai-cup', gop('tai-cup', ds), [den, da, V.vai('#101010', .9, 1800), V.nhom_den(.28, '#3A3A3B')], M, tron=45)
    dat('tai-cang', gop('tai-cang', ng), V.thep_mai('#6B6A67', .30), M, tron=60)
    # dây xoắn rủ xuống mặt bàn rồi chạy ra sau
    Q = M @ Vector((.0790, -.010, -.028))
    P = [Q, Q + Vector((.004, -.012, -.030)), Vector((.812, .300, ZB + .010)), Vector((.850, .270, ZB + .0028)), Vector((.905, .330, ZB + .0028)), Vector((.900, .430, ZB + .0028)), Vector((.830, .500, ZB + .0028)), Vector((.800, .640, ZB + .0028)), Vector((.800, .900, ZB + .0028)), Vector((.800, .957, ZB - .004)), Vector((.800, .964, ZB - .10))]
    dat('tai-day', ong('tai-day', duong_cong(P, 9), .0024, 8), V.cao_su('#141414', .5), tron=60)


def duong2(P, n):
    return [(p.x, p.y) for p in duong_cong([(a, b, 0) for a, b in P], n)]


def may_thu():
    """Máy thu âm cầm tay đặt nằm: thân đen, màn nhỏ tắt, núm, hai micro chéo có rọ thép."""
    M = Tr(1.005, .205, ZB + .0012) @ Rz(16)
    than = tam('than', chu_nhat_bo(.068, .128, .010, 5), .030, .004, 4)
    den = V.nhua('#1A1A1A', .44, .14)
    ds = [(than, Matrix(), 0)]
    ds += [(tam('man', chu_nhat_bo(.046, .034, .002, 3), .0010, .0003), Tr(0, .018, .0297), 1)]
    ds += [(tien('n', vat([(0, .0052), (.0085, .0052), (.0090, .0045), (.0090, 0)], [0, .0006, .0004, 0], 2), 28), Tr(x, -.036, .0298), 2) for x in (-.0195, 0, .0195)]
    ds += [(hop('p', .0090, .0050, .0016, .0005), Tr(x, -.012, .0296), 3 if x > .015 else 0) for x in (-.018, -.006, .006, .018)]
    ds += [(hop('m', .044, .016, .020, .003, 2), Tr(0, .0700, .006), 0)]
    dat('may-thu', gop('may-thu', ds), [den, V.kinh_den(), V.nhom_den(.32, '#2C2C2D'), V.nhua('#7C2F27', .4)], M, tron=35)
    vo = tien('mic', vat([(0, 0), (.0082, 0), (.0082, .0140), (.0090, .0150), (.0090, .0290), (.0070, .0325), (0, .0335)], [0, .001, .0004, .001, .003, .003, 0], 3), 24)
    dat('may-thu-mic', gop('may-thu-mic', [(vo, Tr(s * .0125, .074, .017 + .0045 * s) @ Rz(s * 45) @ Rx(-90), None) for s in (1, -1)]), V.thep_mai('#8E8D88', .3), M, tron=40)


def micro():
    """Micro để bàn: đế gang tròn, cần ngắn, thân đen, rọ lưới thép đan, lưới lọc hơi tròn phía trước."""
    M = Tr(1.215, .330, ZB) @ Rz(12)
    den, de_ = V.nhom_den(.34, '#1B1B1C'), V.son_den(.5, '#161616', .16)
    de = tien('de', vat([(0, 0), (.0620, 0), (.0650, .0025), (.0640, .0100), (.0200, .0175), (.0110, .0190), (.0110, .0240), (0, .0240)], [0, .001, .002, .004, .010, .002, .001, 0], 4), 56)
    can = tien('can', [(.0060, .022), (.0060, .092), (0, .092)], 20)
    ong_ = tien('ongg', vat([(.0088, .040), (.0098, .042), (.0098, .062), (.0088, .064)], [0, .001, .001, 0], 2), 24)
    dat('micro-de', gop('micro-de', [(de, Matrix(), 0), (can, Matrix(), 1), (ong_, Matrix(), 0)]), [de_, V.thep_mai('#7B7A76', .25)], M, tron=35)
    Mt = M @ Tr(0, 0, .098) @ Rx(-6)
    than = tien('thanm', vat([(0, 0), (.0195, 0), (.0225, .003), (.0225, .072), (.0238, .074), (.0238, .080), (.0225, .082)], [0, .001, .002, .001, .0008, .0008, 0], 3), 40)
    vong_ = tien('vg', vat([(.0243, .0990), (.0252, .1000), (.0252, .1035), (.0243, .1045)], [0, .0005, .0005, 0], 2), 40)
    dat('micro-than', gop('micro-than', [(than, Matrix(), None), (vong_, Matrix(), None)]), den, Mt, tron=35)
    ro = duong2([(.0232, .080), (.0240, .095), (.0240, .125), (.0225, .1375), (.0175, .1465), (.0095, .1510), (0, .1522)], 4)
    VV, FF, UV = [], [], []
    n = 40
    s = 0
    for k, (r, z) in enumerate(ro):
        s += math.hypot(r - ro[k - 1][0], z - ro[k - 1][1]) if k else 0
        for i in range(n + 1):
            t = 2 * pi * i / n
            VV.append((r * cos(t), r * sin(t), z)); UV.append((i / n * .1501, s))
    FF = [(k * (n + 1) + i, k * (n + 1) + i + 1, (k + 1) * (n + 1) + i + 1, (k + 1) * (n + 1) + i) for k in range(len(ro) - 1) for i in range(n)]
    dat('micro-ro', luoi('micro-ro', VV, FF, uv=UV), V.luoi_kim('#9A9993', 1.876), Mt, tron=60)
    trong = tien('tr', [(max(0, r - .0022), z) for r, z in ro[:-1]] + [(0, .1495)], 28)
    dat('micro-mut', trong, V.vai('#0E0E0E', .95, 700), Mt, xuat=False, tron=60)
    # lưới lọc hơi: vòng thép căng vải mỏng, cổ ngỗng
    Ml = M @ Tr(0, -.085, .205) @ Rx(82)
    vg = ong('v', [(.0620 * cos(t), .0620 * sin(t), 0) for t in np.linspace(0, 2 * pi, 56, endpoint=False)], .0034, 10, kin=True)
    dat('loc-vong', vg, den, Ml, tron=60)
    dat('loc-vai', tien('lv', [(.0620, .0002), (0, .0022)], 48), V.vai_mong(), Ml, tron=60)
    a, b = M @ Vector((.0100, -.004, .052)), Ml @ Vector((0, -.0645, 0))
    dat('loc-can', ong('lc', duong_cong([a, a + Vector((.022, -.030, .004)), b + Vector((.012, .012, -.035)), b], 10), .0030, 10), den, tron=60)


# ================================================================= bảng lắp và hộp phim thiếc
def bang_lap():
    """Bảng lắp dựng nghiêng trên đế gỗ có rãnh, thanh trên hé 13 độ."""
    M = Tr(1.150, .655, ZB) @ Rz(-9)
    de = hop('de', .170, .072, .020, .002, 2)
    uv_dai(de, 0, (.7, .15))
    dat('bang-lap-de', de, V.go('go-oc', .95, 0, .42, '#4E382A', .3), M, tron=35)
    G = M @ Tr(0, -.006, .0120) @ Rx(90 - 13)
    w, h, t = .272, .196, .0052
    bang = hop('bl', w, h, t, .0008, 2)
    lay = bang.uv_layers.new(name='UV')
    for p in bang.polygons:
        p.material_index = 0 if p.normal.z > .9 else 1
        for l in p.loop_indices:
            c = bang.vertices[bang.loops[l].vertex_index].co
            lay.data[l].uv = (c.x / w + .5, c.y / h + .5)
    dat('bang-lap', bang, [V.giay_in('bang-lap.png', 0., .55, .4, 1.0), V.son_den(.5)], G @ Tr(0, h / 2, 0), tron=30)
    th = hop('th', .290, .026, .0095, .0012, 2)
    dat('bang-thanh-duoi', th, V.soc_cheo(), G @ Tr(0, h + .0135, -.0022), tron=30)
    dat('bang-thanh-tren', th, None, G @ Tr(-.138, h + .0285, -.0022) @ Rz(13) @ Tr(.138, .0135, 0), tron=None)
    ds = [(hop('bl', .036, .050, .0020, .0004), Tr(-.126, h + .024, .0076), None)] + [(tien('v', vat([(0, .0022), (.0040, .0022), (.0046, 0)], [0, .001, 0], 2), 14), Tr(x, y, .0095), None) for x, y in ((-.136, h + .012), (-.118, h + .012), (-.136, h + .032))]
    dat('bang-ban-le', gop('bang-ban-le', ds), V.thep_mai('#8D8B85', .34), G, tron=35)


def hop_thiec():
    """Hai hộp phim thiếc tròn chồng lệch nhau, nắp dập gờ, nhãn giấy cũ."""
    R, H = .1320, .0400
    nap = vat([(0, H - .0012), (.040, H - .0012), (.0430, H + .0004), (.0470, H + .0004), (.0500, H - .0012), (.1080, H - .0012), (.1120, H + .0012), (.1290, H + .0012), (.1335, H - .0010), (.1335, H - .0170), (.1320, H - .0175), (.1318, .0020), (.1290, 0), (0, 0)],
              [0, .002, .0015, .0015, .002, .003, .002, .003, .003, .0006, .0006, .0015, .001, 0], 3)
    me = tien('hop-thiec', nap, 72)
    for i, (x, y, z, a) in enumerate(((1.332, .742, ZB, 20), (1.318, .728, ZB + H + .0014, 74))):
        dat(f'hop-thiec-{i}', me, V.thiec() if i == 0 else None, Tr(x, y, z) @ Rz(a), tron=35 if i == 0 else None)
    nh = to_giay('nhan-thiec', .078, .052, 4, 3, None)
    dat('nhan-thiec', nh, V.giay_in('nhan-0.png', 0., .7), Tr(1.314, .690, ZB + 2 * H + .0006) @ Rz(-8) @ Tr(0, .010, 0), xuat=False, tron=None)


# ================================================================= kệ, sách, hộp phim, cây rủ
KE = dict(x0=-.95, x1=1.30, y0=1.060, y1=1.272, z=1.85, day=.036)


def ke():
    x0, x1, y0, y1, z, t = (KE[k] for k in ('x0', 'x1', 'y0', 'y1', 'z', 'day'))
    me = hop('ke', x1 - x0, y1 - y0, t, .0022, 3)
    uv_dai(me, 0, (.90, .39))
    dat('ke', me, V.go('go-oc', 1.0, -.02, .42, '#4E382A', .32, .08), Tr((x0 + x1) / 2, (y0 + y1) / 2, z - t), tron=40)
    ds = []
    for x in (x0 + .22, (x0 + x1) / 2, x1 - .22):                 # tay đỡ thép chìm, thò ra sát tường
        ds.append((hop('a', .040, 1.3 - y0 - .060, .006, .001), Tr(x, (1.3 + y0 + .060) / 2, z - t - .006), None))
        ds.append((hop('b', .040, .006, .080, .001), Tr(x, 1.2965, z - t - .080), None))
    dat('ke-do', gop('ke-do', ds), V.son_den(.5), tron=30)
    # máng đèn hắt giấu sau mép kệ
    dat('ke-mang', hop('ke-mang', x1 - x0 - .06, .012, .014, .001), V.son_den(.5), Tr((x0 + x1) / 2, y1 + .006, z - t - .001), tron=30)
    import canh
    w = x1 - x0 - .08
    for ten, zz, hu, wa in (('hat-duoi', z - t - .004, (0, .34, -1), 6.6), ('hat-tren', z - .012, (0, .22, 1), 4.2)):
        M = Matrix.Translation(((x0 + x1) / 2, y1 + .015, zz)) @ Vector(hu).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
        canh.den_dien_tich(ten, M, w, .010, wa, (1.0, .73, .47), 'ke', 170)
    do_tren_ke()
    cay_ru(Tr(1.085, 1.158, z))


def quyen(w, h, d, mau, nghieng=0., cong=True):
    """Một cuốn sách đứng: bìa vải, gáy cong, ruột giấy thụt vào. Gốc giữa cạnh đáy, gáy quay về -Y."""
    t = .0028
    g = .0035 if cong else .0005
    ho = [(-w / 2, d / 2)] + [(-w / 2 + w * i / 8, -d / 2 - g * sin(pi * i / 8)) for i in range(9)] + [(w / 2, d / 2)]
    tr = [(w / 2 - t, d / 2), (w / 2 - t, -d / 2 + t)] + [(-w / 2 + t, -d / 2 + t), (-w / 2 + t, d / 2)]
    da = ho + tr
    n = len(da)
    VV = [(x, y, z) for z in (0, h) for x, y in da]
    FF = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in VV]
    for f in FF:
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bia = tu_bm('bia', bm)
    ruot = hop('ruot', w - 2 * t + .0002, d - .008, h - .007, .0003, 1)
    return gop('sach', [(bia, Matrix(), 0), (ruot, Tr(0, .002, .0035), 1)])


def do_tren_ke():
    z = KE['z']
    rs = random.Random(17)
    giay_ = V.mep_giay('#DDD2BB', .4)
    # ba hộp phim giấy bồi đứng cạnh nhau, nhãn trên gáy
    x = -.885
    for i, (w, h, d, m) in enumerate(((.074, .262, .190, '#3B4A42'), (.074, .262, .190, '#8E8470'), (.058, .236, .182, '#5A3A2C'))):
        me = hop('hop-phim', w, d, h, .0016, 2)
        M = Tr(x + w / 2, 1.150 + rs.uniform(-.006, .008), z) @ Rz(rs.uniform(-1.6, 1.6))
        dat(f'hop-phim-{i}', me, V.bia_vai(m, .85), M, tron=35)
        nh = to_giay('nh', w * .74, w * .50, 2, 2, None)
        dat(f'nhan-phim-{i}', nh, V.giay_in(f'nhan-{i}.png', 0., .75, .25, .85), M @ Tr(0, -d / 2 - .0004, h * .70) @ Rx(90), xuat=False, tron=None)
        kh = ong('kh', [(.0085 * cos(t), 0, .0085 * sin(t)) for t in np.linspace(0, 2 * pi, 24, endpoint=False)], .0016, 8, kin=True)
        dat(f'khoen-{i}', kh, V.dong_thau(.3, .4), M @ Tr(0, -d / 2 - .0006, h * .28), xuat=False, tron=60)
        x += w + .0035
    # sách đứng, cuốn cuối ngả
    x = -.445
    ds = [(.030, .232, .160, '#2A3A46'), (.022, .214, .150, '#B9AD93'), (.036, .246, .168, '#1E3A33'), (.018, .208, .148, '#8A4A30'), (.028, .236, .165, '#6B6A60'), (.024, .220, .155, '#C9BFA8'), (.034, .240, .170, '#3A2A22'), (.020, .212, .150, '#7E3A32')]
    for i, (w, h, d, m) in enumerate(ds):
        me = quyen(w, h, d, m)
        cuoi = i == len(ds) - 1
        a = 13.5 if cuoi else rs.uniform(-.25, .25)
        M = Tr(x + w / 2 + (.020 if cuoi else 0), 1.060 + .012 + d / 2 + rs.uniform(0, .012), z + (.0024 if cuoi else 0)) @ (Tr(w / 2, 0, 0) @ Ry(-a) @ Tr(-w / 2, 0, 0) if cuoi else Ry(a))
        dat(f'sach-{i}', me, [V.bia_vai(m), giay_], M, tron=30)
        gy = [(hop('v', w * .62, .0003, .0012, 0), Tr(0, -d / 2 - .0036, h * q), None) for q in (.86, .84, .16)] + [(hop('v', w * .34, .0003, h * .22, 0), Tr(0, -d / 2 - .0037, h * .50), None)]
        dat(f'sach-vach-{i}', gop('gy', gy), V.dong_thau(.35, .3) if i % 3 != 1 else V.son_mau('#3A342C', .7), M, xuat=False, tron=None)
        x += w + .0012
    # chồng sách nằm và một lõi phim gỗ
    zz = z
    for i, (w, h, d, m, a) in enumerate(((.030, .255, .185, '#0E2338', 3), (.024, .235, .170, '#9C5237', -4), (.020, .215, .150, '#AAA489', 6))):
        me = quyen(w, h, d, m)
        M = Tr(.330, 1.158, zz + w / 2) @ Rz(a) @ Ry(90) @ Tr(0, 0, -h / 2)
        dat(f'sach-nam-{i}', me, [V.bia_vai(m), giay_], M, tron=30)
        zz += w + .0004
    cu = tien('cuon', vat([(.012, 0), (.047, 0), (.047, .0022), (.0175, .0022), (.0175, .0158), (.047, .0158), (.047, .0180), (.012, .0180)], [0, .0006, .0006, .0004, .0004, .0006, .0006, 0], 2), 44)
    dat('cuon-phim', cu, V.thep_mai('#8B8A85', .34), Tr(.332, 1.150, zz), tron=35)
    dat('phim-cuon', tien('pc', vat([(.0176, .0026), (.0400, .0026), (.0400, .0154), (.0176, .0154)], [0, .0004, .0004, 0], 2), 44), V.nhua('#1B1310', .28, .02), Tr(.332, 1.150, zz), tron=35)
    # hộp phim gỗ nhỏ có khoá
    me = hop('ruong', .185, .150, .112, .002, 2)
    uv_dai(me, 0, (.9, .77))
    dat('ruong', me, V.go('go-oc', 1.05, 0, .4, '#4E382A', .35), Tr(.660, 1.160, z) @ Rz(-3), tron=35)
    ds = [(hop('n', .1856, .1506, .0014, 0), Tr(0, 0, .076), 0), (hop('k', .020, .003, .026, .0008), Tr(0, -.0755, .064), 1)] + [(hop('g', .016, .004, .016, .0006), Tr(sx * .0865, -.0745, zz_), 1) for sx in (1, -1) for zz_ in (.004, .092)]
    dat('ruong-khoa', gop('ruong-khoa', ds), [V.son_mau('#120C08', .8), V.dong_thau(.3, .5)], Tr(.660, 1.160, z) @ Rz(-3), xuat=False, tron=30)


def la(ten, L, W, cong, gap, n=8, m=4):
    """Lá trầu bà hình tim: gốc ở (0,0,0) mọc theo +X, mặt trên +Z."""
    VV, UV, FF = [], [], []
    for i in range(n + 1):
        u = i / n
        b = (sin(pi * min(1, u * 1.0) ** .62) ** .82) * W / 2 * (1.10 - .25 * u)
        x = L * u
        lui = -.16 * L * max(0, 1 - u / .22) ** 1.5                       # thuỳ tim lùi về sau
        for j in range(-m, m + 1):
            v = j / m
            z = -cong * L * u * u + gap * abs(v) ** 1.3 * b - .05 * L * (1 - abs(v)) * 0 + .012 * L * sin(u * 9 + v * 3) * abs(v)
            VV.append((x + lui * abs(v) ** 1.5, v * b, z))
            UV.append((u, .5 + v / 2))
    s = 2 * m + 1
    for i in range(n):
        for j in range(2 * m):
            FF.append((i * s + j, (i + 1) * s + j, (i + 1) * s + j + 1, i * s + j + 1))
    return luoi(ten, VV, FF, uv=UV)


def cay_ru(M):
    """Chậu gốm mộc trồng trầu bà, dây rủ qua mép kệ."""
    chau = tien('chau', vat([(0, .004), (.046, .004), (.050, 0), (.056, .0015), (.0720, .1160), (.0745, .1200), (.0730, .1245), (.0690, .1245), (.0670, .1180), (.0655, .1040), (0, .1040)], [0, .001, .001, .003, .004, .002, .002, .002, .002, .001, 0], 3), 56, chat=None)
    dat('chau', chau, V.gom_tho('#7F6B57'), M, tron=40)
    dat('dat-chau', tien('dc', [(0, .1085), (.035, .1075), (.0662, .1055)], 28), V.dat_trong(), M, tron=60)
    rs = random.Random(23)
    LL, TT, day = [], [], []
    goc = M @ Vector((0, 0, .110))
    def them(p, huong, L, ngua):
        h = Vector(huong).normalized()
        W = L * rs.uniform(.72, .86)
        me = la('la', L, W, rs.uniform(.10, .30), rs.uniform(.15, .40))
        z = Vector(ngua) - h * Vector(ngua).dot(h)
        z = z.normalized() if z.length > .05 else Vector((0, 0, 1))
        y = z.cross(h)
        R = Matrix((h, y, z)).transposed().to_4x4()
        LL.append((me, Matrix.Translation(p) @ R, None))
        TT.append((rs.random(), rs.random(), rs.random()))
    # tán trên chậu
    for i in range(22):
        a, b = rs.uniform(0, 2 * pi), rs.uniform(.25, 1.1)
        r = rs.uniform(.01, .045)
        p0 = goc + Vector((r * cos(a), r * sin(a) * .8, 0))
        d = Vector((cos(a) * cos(b), sin(a) * cos(b) * .75, sin(b)))
        l = rs.uniform(.045, .115)
        p1 = p0 + d * l
        if p1.y > 1.262: p1.y = 1.262
        day.append((ong('c', duong_cong([p0, p0.lerp(p1, .55) + Vector((0, 0, .010)), p1], 4), .0013, 6), Matrix(), None))
        h = Vector((d.x, d.y, -.15 - .3 * rs.random()))
        if p1.y + h.normalized().y * .07 > 1.275: h.y = -abs(h.y) * .3
        them(p1, h, rs.uniform(.058, .088), (d.x * .3, d.y * .3 - .25, 1))
    # dây rủ: vắt qua mép trước hoặc đầu kệ rồi buông
    yk = KE['y0']
    for i, (xa, dai, lech) in enumerate(((-.060, .34, -.030), (-.020, .56, -.012), (.030, .44, .020), (.075, .66, .030), (.110, .30, .040))):
        x0 = goc.x + xa
        P = [goc + Vector((xa * .45, -.030, .002)), Vector((x0 * .5 + (goc.x + xa * .7) * .5, goc.y - .072, goc.z + .012)), Vector((x0, yk + .004, KE['z'] + .030)), Vector((x0 + lech * .2, yk - .020, KE['z'] - .030))]
        n = max(2, int(dai / .11))
        for k in range(1, n + 1):
            t = k / n
            P.append(Vector((x0 + lech * (.2 + .8 * t) + rs.uniform(-.010, .010), yk - .020 + rs.uniform(-.010, .012), KE['z'] - .030 - dai * t)))
        C = duong_cong(P, 7)
        day.append((ong('c', C, lambda t: .0021 - .0009 * t, 7), Matrix(), None))
        s, buoc, ben = 0, .030, 1
        for a, b in zip(C, C[1:]):
            s += (b - a).length
            if s > buoc:
                s, ben = 0, -ben
                buoc = rs.uniform(.034, .052)
                t = (KE['z'] - b.z) / max(dai, .1)
                T = (b - a).normalized()
                ng = Vector((ben * rs.uniform(.65, 1.0), -rs.uniform(.25, .75), -.35 - .5 * rs.random())) + T * .5
                cu = b + ng.normalized() * rs.uniform(.014, .026)
                day.append((ong('c', [b, b.lerp(cu, .5) + Vector((0, 0, .004)), cu], .0011, 6), Matrix(), None))
                them(cu, ng + Vector((0, 0, -.45)), rs.uniform(.052, .084) * (1 - .35 * max(0, t - .4)), (ben * .25, -1.0, .75))
    so = [len(m.vertices) for m, _, _ in LL]
    me = gop('la-cay', LL)
    thuoc_tinh(me, 'la', np.repeat(np.array(TT), so, 0), 'FLOAT_VECTOR')
    dat('la-cay', me, V.la_cay(), tron=80)
    dat('cuong', gop('cuong', day), V.son_mau('#4A5E33', .5, .05), xuat=False, tron=60)


# ================================================================= ghế xoay bọc da
def ghe():
    M = Tr(-1.86, -.66, 0) @ Rz(50)
    da = V.da_thuoc('#3A2114', .40, 420., 1., 1.5)
    nd = V.nhom_den(.32, '#1E1E1F')
    # đường cong mặt ngồi - lưng nhìn từ bên (y, z); người ngồi quay về +Y
    K = duong_cong([(0, .262, .432), (0, .235, .462), (0, .150, .470), (0, 0, .458), (0, -.120, .446), (0, -.190, .455), (0, -.232, .500), (0, -.262, .590), (0, -.292, .740), (0, -.318, .900), (0, -.336, 1.030), (0, -.352, 1.085)], 14)
    L = [0]
    for a, b in zip(K, K[1:]):
        L.append(L[-1] + (b - a).length)
    T = L[-1]
    def tai(s):
        s = min(max(s, 0), T)
        i = min(int(np.searchsorted(L, s, 'right')) - 1, len(K) - 2)
        f = (s - L[i]) / max(1e-9, L[i + 1] - L[i])
        p = K[i].lerp(K[i + 1], f)
        a, b = K[max(0, i - 2)], K[min(len(K) - 1, i + 3)]
        t = (b - a).normalized()
        return p, Vector((0, -t.z, t.y)) * (1 if True else -1)
    moc = [0, .135, .265, .395, .545, .680, .805, .930, T]           # đường may ngang chia đệm
    rong = lambda s: .250 - .012 * abs(s / T - .45) - .020 * max(0, (s - .95 * T) / (.05 * T)) ** 2
    nu, nv = 26, 104
    ss = []
    for a, b in zip(moc, moc[1:]):
        ss += list(a + (b - a) * (.5 - .5 * np.cos(np.linspace(0, pi, 14))))[:-1]
    ss.append(T)
    us = np.sin(np.linspace(-pi / 2, pi / 2, nu + 1))
    day = .050
    VV, FF = [], []
    for s in ss:
        p, n = tai(s)
        if n.z < 0 and s < .5:
            n = -n
        k = max(0, np.searchsorted(moc, s, 'right') - 1)
        k = min(k, len(moc) - 2)
        f = (s - moc[k]) / (moc[k + 1] - moc[k])
        ph = (max(0, 1 - abs(2 * f - 1) ** 2.6)) ** .55
        w = rong(s)
        for u in us:
            eu = max(0, 1 - abs(u) ** 7) ** .5
            nh = .0016 * math.sin(38 * u + 9 * s) * (1 - ph) * eu + .0022 * nhieu((u * 3, s * 9, 1.7), 1.3)
            h = .012 + (day - .012) * (.34 + .66 * ph) * eu + nh
            VV.append(Vector((u * w, 0, 0)) + p + n * h)
    a = len(us)
    tr = len(VV)
    for s in ss:
        p, n = tai(s)
        if n.z < 0 and s < .5:
            n = -n
        for u in us:
            VV.append(Vector((u * (rong(s) - .004), 0, 0)) + p - n * .004)
    m = len(ss)
    for i in range(m - 1):
        for j in range(a - 1):
            FF.append((i * a + j, i * a + j + 1, (i + 1) * a + j + 1, (i + 1) * a + j))
            FF.append((tr + i * a + j, tr + (i + 1) * a + j, tr + (i + 1) * a + j + 1, tr + i * a + j + 1))
        FF += [(i * a, (i + 1) * a, tr + (i + 1) * a, tr + i * a), (i * a + a - 1, tr + i * a + a - 1, tr + (i + 1) * a + a - 1, (i + 1) * a + a - 1)]
    for j in range(a - 1):
        FF += [(j, tr + j, tr + j + 1, j + 1), ((m - 1) * a + j, (m - 1) * a + j + 1, tr + (m - 1) * a + j + 1, tr + (m - 1) * a + j)]
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in VV]
    for f in FF:
        bm.faces.new([vs[i] for i in f])
    me = tu_bm('ghe-dem', bm)
    dat('ghe-dem', me, da, M, tron=70)
    # đường chỉ hai bên rãnh may: chỉ trong hình
    mui = hop('m', .0060, .0008, .0006, .0002, 1)
    ds = []
    for b in moc[1:-1]:
        for le in (-.0065, .0065):
            p, n = tai(b + le)
            if n.z < 0 and b < .5: n = -n
            hh = .012 + (day - .012) * (.34 + .66 * max(0, 1 - abs(2 * (abs(le) / .13) - 1) ** 2.6) ** .55)
            for i in range(54):
                x = -.232 + i * .0087
                eu = max(0, 1 - abs(x / rong(b)) ** 7) ** .5
                h = .012 + (hh - .012) * eu
                R = Matrix((Vector((1, 0, 0)), n.cross(Vector((1, 0, 0))), n)).transposed().to_4x4()
                ds.append((mui, Matrix.Translation(Vector((x, 0, 0)) + p + n * (h + .0004)) @ R, None))
    dat('ghe-chi', gop('ghe-chi', ds), V.chi_may('#7A5A3A'), M, xuat=False, tron=None)
    # hai sườn nhôm, tay ghế
    ds = []
    td = [(cos(t) * .5, sin(t) * 1.5) for t in np.linspace(0, 2 * pi, 12, endpoint=False)]
    for s in (1, -1):
        P = []
        for q in np.linspace(.012, T - .012, 44):
            p, n = tai(q)
            if n.z < 0 and q < .5: n = -n
            P.append(Vector((s * (rong(q) + .006), 0, 0)) + p + n * .008)
        ds.append((ong('suon', P, .0085, 12, tiet=td), Matrix(), 0))
        A = duong_cong([(s * .262, .060, .452), (s * .300, .064, .480), (s * .318, .070, .580), (s * .318, .060, .650), (s * .318, .000, .668), (s * .318, -.140, .664), (s * .316, -.235, .655), (s * .290, -.285, .648), (s * .262, -.283, .645)], 8)
        ds.append((ong('tay', A, .0080, 12, tiet=td), Matrix(), 0))
        dem = hop('dt', .046, .230, .024, .010, 4)
        ds.append((dem, Tr(s * .318, -.085, .668), 1))
    for y, z in ((.10, .452), (-.10, .436)):
        ds.append((hop('ng', .50, .030, .010, .002), Tr(0, y, z - .012), 0))
    dat('ghe-khung', gop('ghe-khung', ds), [nd, da], M, tron=45)
    # cụm nghiêng, trụ hơi, chân năm cánh, bánh xe
    ds = [(hop('cum', .20, .24, .045, .008, 3), Tr(0, .0, .392), None),
          (tien('tru', vat([(.0140, .20), (.0140, .395), (0, .395)], [0, 0, 0], 1), 24), Matrix(), None),
          (tien('vo', vat([(.0255, .115), (.0255, .235), (.0225, .240), (.0140, .240)], [0, .001, .002, 0], 2), 28), Matrix(), None),
          (tien('moay', vat([(0, .070), (.040, .070), (.046, .076), (.046, .118), (.038, .126), (.0255, .128)], [0, .002, .003, .004, .003, 0], 3), 32), Matrix(), None),
          (ong('can', [(.085, .03, .412), (.150, .035, .410), (.215, .04, .402)], .0050, 10), Matrix(), None)]
    for i in range(5):
        VV, FF = [], []
        for x, w, z0, z1 in ((.030, .024, .074, .118), (.120, .021, .074, .112), (.220, .018, .070, .098), (.290, .016, .066, .086), (.312, .013, .068, .084)):
            VV += [(x, -w, z0), (x, w, z0), (x, w * .86, z1 - .003), (x, w * .55, z1), (x, -w * .55, z1), (x, -w * .86, z1 - .003)]
        for k in range(4):
            FF += [(k * 6 + j, k * 6 + (j + 1) % 6, (k + 1) * 6 + (j + 1) % 6, (k + 1) * 6 + j) for j in range(6)]
        FF += [tuple(range(6)), tuple(24 + j for j in reversed(range(6)))]
        bm = bmesh.new(); bm.from_mesh(luoi('canh', VV, FF)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        cn = bpy.data.meshes.new('canh'); bm.to_mesh(cn); bm.free()
        ds.append((cn, Rz(72 * i + 12), None))
    dat('ghe-chan', gop('ghe-chan', ds), nd, M, tron=35)
    bx = tien('bx', vat([(0, 0), (.0240, 0), (.0265, .003), (.0265, .0155), (.0240, .0185), (0, .0185)], [0, .001, .002, .002, .001, 0], 3), 28)
    ds = []
    for i in range(5):
        B = Rz(72 * i + 12) @ Tr(.292, 0, 0) @ Rz(40 + 61 * i)
        ds += [(bx, B @ Tr(0, .0030, .0265) @ Rx(-90), None), (bx, B @ Tr(0, -.0030, .0265) @ Rx(90), None), (hop('ch', .046, .013, .036, .004, 2), B @ Tr(.006, 0, .026), None), (tien('tr', [(.0055, .05), (.0055, .072)], 12), Rz(72 * i + 12) @ Tr(.292, 0, 0), None)]
    dat('ghe-banh', gop('ghe-banh', ds), V.nhua('#141414', .45), M, tron=40)


# ================================================================= dây điện sau bàn
def day_dien():
    cs = V.cao_su('#121212', .55)
    ds = []
    def d(P, r=.0030):
        ds.append((ong('d', duong_cong(P, 8), r, 8), Matrix(), None))
    d([(.22, .800, 1.05), (.215, .850, .98), (.17, .872, .86), (.02, .868, ZB + .02), (-.09, .852, ZB + .012), (-.115, .845, ZB - .01), (-.115, .84, .62)], .0032)
    d([(-.565, .840, .84), (-.565, .880, .80), (-.48, .895, ZB + .004), (-.30, .880, ZB + .0032), (-.14, .858, ZB + .008), (-.118, .846, ZB - .008), (-.118, .84, .62)], .0030)
    d([(1.005, .840, .84), (1.01, .885, .80), (.96, .905, ZB + .004), (.70, .912, ZB + .0032), (.20, .915, ZB + .0032), (-.03, .895, ZB + .0032), (-.108, .852, ZB + .008), (-.112, .844, ZB - .008), (-.112, .84, .62)], .0030)
    d([(.250, .134, ZB + .004), (.250, .150, ZB + .0024), (.20, .400, ZB + .0024), (.06, .47, ZB + .0024), (-.03, .60, ZB + .0024), (-.05, .78, ZB + .0024), (-.112, .842, ZB + .004), (-.116, .846, ZB - .02)], .0018)
    d([(.38, .400, ZB + .012), (.40, .440, ZB + .0026), (.47, .52, ZB + .0024), (.52, .68, ZB + .0024), (.40, .905, ZB + .0024), (.0, .902, ZB + .0024), (-.108, .848, ZB + .006), (-.113, .845, ZB - .02)], .0022)
    dat('day-dien', gop('day-dien', ds), cs, tron=60)


def tat_ca():
    man_hinh()
    loa()
    den_ban()
    kich_ban()
    coc()
    phan_canh()
    the_mau()
    bang_dieu_khien()
    num_xoay()
    ban_phim()
    tai_nghe()
    may_thu()
    micro()
    bang_lap()
    hop_thiec()
    ke()
    ghe()
    day_dien()
