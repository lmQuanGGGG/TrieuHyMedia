# -*- coding: utf-8 -*-
"""Đồ gỗ, đồ bọc và đồ trên bàn: ghế bành, bàn nhỏ, chậu cây, ly nước; ghế gỗ lưng cong, bàn tròn, cà phê, sổ tay; bàn dựng tại chỗ."""
import math, random, os
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils import noise as mn
from cong_cu import *
import vat_lieu as V
from phong import Rx, Ry, Rz, Tr, tru, ong_noi, tu_toi, huong, nhom, day_san

RAD = math.radians


def se(a, n):
    """Luỹ thừa giữ dấu, dùng cho mặt siêu bầu dục."""
    return math.copysign(abs(a) ** n, a)


def ong_day(ten, duong, ban_kinh, n=12):
    """Ống tiết diện đổi theo danh sách bán kính từng điểm."""
    m = len(duong)
    f = lambda t: ban_kinh[min(m - 1, int(round(t * (m - 1))))]
    return ong(ten, duong, f, n)


# ------------------------------------------------------------------ ghế bành
def mat_vo_ghe(nu=140, nv=60):
    """Vỏ ghế ôm lưng: quét một tiết diện dày dọc đường chữ U nhìn từ trên. Trả đỉnh, mặt, và hai đường viền may."""
    W, S, R = .350, .345, .285                              # nửa rộng, nửa sâu tính tới tim vỏ, bán kính góc sau
    # đường chữ U: từ mũi tay phải vòng ra sau tới mũi tay trái
    P = [Vector((W + .012, -S + .02, 0)), Vector((W + .006, -.12, 0)), Vector((W, S - R - .05, 0))]
    for i in range(1, 12):
        a = RAD(90 * i / 12)
        P.append(Vector((W - R + R * math.cos(a), S - R + R * math.sin(a), 0)))
    P += [Vector((0, S + .006, 0))]
    Q = [Vector((-p.x, p.y, 0)) for p in reversed(P[:-1])]
    D = duong_cong(P + Q, 8)
    d = [0.]
    for a, b in zip(D, D[1:]):
        d.append(d[-1] + (b - a).length)
    T = d[-1]
    def tai(s):
        s = min(max(s, 0), T)
        i = min(len(d) - 2, max(0, int(np.searchsorted(d, s) - 1)))
        f = (s - d[i]) / max(1e-9, d[i + 1] - d[i])
        p = D[i].lerp(D[i + 1], f)
        t = (D[min(i + 2, len(D) - 1)] - D[max(i - 1, 0)]).normalized()
        return p, t
    V_, F, vien = [], [], [[], []]
    for i in range(nu + 1):
        u = i / nu
        s = T * u
        p, t = tai(s)
        n = Vector((t.y, -t.x, 0))                             # hướng ra ngoài
        if n.dot(Vector((p.x, p.y - .02, 0))) < 0:
            n = -n
        e = min(s, T - s)                                       # khoảng cách tới mũi tay
        cuoi = (1 - max(0, 1 - e / .046) ** 2.0) ** .5            # bo tròn mũi tay
        lung = .5 - .5 * math.cos(math.pi * min(1, max(0, (e - .34) / .46)))
        z0, z1 = .165, .565 + .185 * lung
        day = .050 + .006 * lung
        nga = .085 * lung                                       # lưng ngả ra sau
        for j in range(nv):
            a = 2 * math.pi * j / nv
            c, q = (se(math.cos(a), .62), se(math.sin(a), .42)) if math.sin(a) > 0 else (se(math.cos(a), .30), se(math.sin(a), .30))
            zz = (z0 + z1) / 2 + (z1 - z0) / 2 * q * (1 - .028 * (1 - cuoi) * (1 if q > 0 else 0))
            h = (zz - z0) / (z1 - z0)
            o = c * day * cuoi
            if c < 0:                                          # mặt trong đệm phồng, lõm xuống ở chân lưng
                o *= 1 + .26 * math.sin(math.pi * min(1, max(0, (h - .30) / .66))) - .06 * (h < .3)
            else:
                o *= 1 + .05 * math.sin(math.pi * h)
            w = p + n * (o + nga * h ** 1.5) + Vector((0, 0, zz))
            nh = .0042 * mn.noise(w * 6.5) + .0022 * mn.noise(w * 17) * (1 if c < 0 else .5)
            # nếp nhăn ngang ở mặt trong chỗ góc lưng uốn
            goc_ = max(0, 1 - abs(e - .60) / .24)
            nh += -.0030 * goc_ * max(0, math.sin(38 * h + 5 * u)) ** 3 * (c < 0) * math.sin(math.pi * h)
            w += n * nh * (1 if c > 0 else -1)
            V_.append(w)
        for k, (aa, le) in enumerate(((.30, 1), (math.pi - .30, 1))):
            c, q = se(math.cos(aa), .62), se(math.sin(aa), .42)
    for i in range(nu):
        for j in range(nv):
            k = (j + 1) % nv
            F.append((i * nv + j, i * nv + k, (i + 1) * nv + k, (i + 1) * nv + j))
    # viền may chạy giữa đỉnh vỏ (ngoài) và quanh mũi tay
    j0 = int(round(nv * (.25 - .068)))
    vm = [V_[i * nv + j0] for i in range(nu + 1)]
    return V_, F, vm


def dem_vuong(w, d, h, hat=1, phong_=1., n=40, vm=True):
    """Đệm rời: mặt trên phồng, hông có viền may hai mép, nếp nhăn toả từ góc. Tâm đáy ở gốc, trước là -Y."""
    rs = random.Random(hat)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=n, use_grid_fill=True)
    ph = [rs.uniform(0, 6.28) for _ in range(8)]
    kn = 5.5
    for v in bm.verts:
        x, y, z = v.co
        r = (abs(x) ** kn + abs(y) ** kn) ** (1 / kn)
        q = max(abs(x), abs(y))
        k = q / r if r > 1e-6 else 1                             # bo góc mặt bằng
        X, Y = x * k, y * k
        rr = min(1, (abs(X) ** kn + abs(Y) ** kn) ** (1 / kn))
        vom = (1 - rr ** 2.6) ** .55 if rr < 1 else 0           # mặt phồng
        hb = h * .30                                            # nửa cao hông
        hong = .010 * (1 - z * z) * (rr > .98)
        zz = z * hb + (se(z, 1) * (h / 2 - hb) * vom * phong_)
        g = math.atan2(Y, X)
        # nếp nhăn: toả từ bốn góc vào giữa, chỉ ở vùng gần mép
        gan = max(0, 1 - abs(rr - .80) / .22)
        goc_ = abs(math.sin(2 * g)) ** 3
        nh = .0040 * gan * goc_ * math.sin(26 * g + ph[0] + 2.2 * z) + .0045 * mn.noise(Vector((X * 2.1 + ph[1], Y * 2.1, z))) * vom + .0020 * mn.noise(Vector((X * 6 + ph[2], Y * 6, z * 2)))
        lom = -.010 * math.exp(-((X - .05) ** 2 / .22 + (Y - .12) ** 2 / .16)) * (z > 0)       # chỗ hay ngồi lún nhẹ
        v.co = Vector((X * (w / 2 + hong), Y * (d / 2 + hong), h / 2 + zz + (nh + lom) * (1 if abs(z) > .5 else 0) * (1 if z > 0 else -1)))
    me = tu_bm('dem', bm)
    vien = []
    if vm:
        for z in (-1, 1):
            P = []
            for a in np.linspace(0, 2 * math.pi, 96, endpoint=False):
                x, y = math.cos(a), math.sin(a)
                r = (abs(x) ** kn + abs(y) ** kn) ** (1 / kn)
                P.append(Vector((x / r * (w / 2 + .0035), y / r * (d / 2 + .0035), h / 2 + z * h * .30 + .0016 * math.sin(7 * a + ph[4 + (z > 0)]))))
            vien.append(ong('vien', P, .0046, 8, kin=True))
    return me, vien


def ghe_banh(x, y, xoay):
    nhom('ghe-banh')
    M = Tr(x, y, .0045) @ Rz(xoay)
    vai, vien, go = V.vai_boc(), V.vai_boc('#A8451F', .0016), V.go_sang('#6B4327', '#3E2415', .36, 'z')
    VV, F, vm = mat_vo_ghe()
    me = luoi('vo-ghe', VV, F)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    dat('ghe-vo', me, vai, M, tron=60)
    dat('ghe-vien', ong('ghe-vien', vm, .0046, 8), vien, M, tron=60)
    # khung ngồi bọc vải
    k = hop('khung', .600, .600, .135, .022, 4)
    for v in k.vertices:
        v.co += Vector((0, 0, .003 * mn.noise(v.co * 9)))
    dat('ghe-khung', k, vai, M @ Tr(0, -.030, .168), tron=60)
    me, vs = dem_vuong(.588, .610, .165, 3)
    dat('ghe-dem', me, vai, M @ Tr(0, -.052, .292), tron=70)
    dat('ghe-dem-vien', gop('ghe-dem-vien', [(q, Matrix(), 0) for q in vs]), vien, M @ Tr(0, -.052, .292), tron=60)
    # gối lưng
    me, vs = dem_vuong(.500, .345, .150, 9, 1.05, 34)
    A = M @ Tr(.010, .185, .425) @ Rx(74) @ Rz(-1.5) @ Tr(0, .165, -.02)
    dat('ghe-goi', me, vai, A, tron=70)
    dat('ghe-goi-vien', gop('ghe-goi-vien', [(q, Matrix(), 0) for q in vs]), vien, A, tron=60)
    ch = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            t = tien('chan', vat([(0, 0), (.0115, 0), (.0125, .004), (.0205, .168), (0, .168)], [0, .001, .001, .002, 0], 2), 20)
            ch.append((t, tu_toi((sx * .292, sy * .272 + .0, 0), (sx * .255, sy * .240, .170)), 0))
    dat('ghe-chan', gop('ghe-chan', ch), go, M, tron=40)


def thuan(me):
    """Quay pháp tuyến ra ngoài cho khối kín (kính cần đúng chiều mới khúc xạ đúng)."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return me


def ly(ten, M, r=.0335, h=.118, t=.0021):
    ho = vat([(0, 0), (r * .86, 0), (r, h), (r - t, h), (r * .86 - t, .011), (0, .009)], [0, .004, .0009, .0009, .004, 0], 3)
    ob = dat(ten, thuan(tien(ten, ho, 40)), V.kinh_mong(), M, loai='glass', tron=50)
    ob.visible_shadow = True
    a, b = r * .86 - t - .00005, r - t - .00005
    q = .66
    nuoc = tien('nuoc', [(0, .0092), (a * .93, .0095), (a, .0135), (a + (b - a) * q, .011 + (h - .011) * q), (0, .0108 + (h - .011) * q)], 36)
    s = V.N('nuoc')
    s.xong(s.n('BsdfGlass', {'Color': (.97, .99, .99, 1), 'IOR': 1.33}).outputs[0]) if False else None
    dat(ten + '-nuoc', thuan(nuoc), V.kinh('#F6FAF8', 0., 1.33, .90), M, loai='glass', tron=40)


def ban_nho(x, y):
    """Bàn gỗ ba chân cạnh ghế bành: mặt tròn vát dưới, chân choãi; trên có chậu cây và ly nước."""
    nhom('ghe-banh')
    go, go2 = V.go_sang('#9B6B41', '#6A4426', .38, 'x'), V.go_sang('#8F6139', '#5E3B20', .4, 'z')
    h, r = .485, .205
    ds = [(tien('mat', vat([(0, 0), (r - .030, 0), (r, .016), (r, .026), (0, .026)], [0, .004, .004, .004, 0], 3), 64), Tr(0, 0, h - .026), 0),
          (tien('go', [(0, 0), (.075, 0), (.075, .018), (0, .018)], 32), Tr(0, 0, h - .044), 1)]
    for i in range(3):
        a = RAD(120 * i + 25)
        c, s = math.cos(a), math.sin(a)
        t = tien('chan', vat([(0, 0), (.0095, 0), (.0105, .004), (.0165, .28), (.0140, .462), (0, .462)], [0, .001, .001, .02, .002, 0], 3), 18)
        ds.append((t, tu_toi((.185 * c, .185 * s, 0), (.062 * c, .062 * s, h - .03)), 1))
    dat('ban-nho', gop('ban-nho', ds), [go, go2], Tr(x, y, .0045), tron=38)
    z = h + .0045
    chau_cay(x - .055, y + .045, z + .0002, 1.28)
    ly('ly-nuoc', Tr(x + .092, y - .070, z + .0003))


# ------------------------------------------------------------------ góc trò chuyện
def ghe_cong(ten, x, y, xoay, me=[None]):
    """Ghế gỗ uốn: hai chân sau và lưng là một thanh cong liền, vòng lưng trong, mặt ngồi tròn, vòng giằng chân."""
    M = Tr(x, y, 0) @ Rz(xoay)                                 # trước mặt là -Y
    if me[0] is None:
        zs = .455
        ds = []
        # chân sau + lưng cong
        T = [(-.185, .225, 0), (-.180, .196, .20), (-.176, .180, .44), (-.180, .200, .58), (-.176, .232, .72), (-.128, .262, .835), (0, .276, .885)]
        P = [Vector(p) for p in T] + [Vector((-p[0], p[1], p[2])) for p in reversed(T[:-1])]
        D = duong_cong(P, 9)
        m = len(D)
        ds.append((ong_day('l', D, [.0135 + .0035 * math.sin(math.pi * min(1, 1.7 * min(i, m - 1 - i) / (m / 2))) for i in range(m)], 14), Matrix(), 0))
        T = [(-.108, .172, zs + .005), (-.112, .190, .57), (-.108, .218, .69), (-.066, .243, .775), (0, .250, .800)]
        P = [Vector(p) for p in T] + [Vector((-p[0], p[1], p[2])) for p in reversed(T[:-1])]
        ds.append((ong('l2', duong_cong(P, 8), .0098, 12), Matrix(), 0))
        for s in (-1, 1):                                          # chân trước
            D = duong_cong([(s * .188, -.190, 0), (s * .176, -.176, .22), (s * .160, -.158, zs - .012)], 8)
            ds.append((ong_day('c', D, [.0125 + .0055 * i / (len(D) - 1) for i in range(len(D))], 14), Matrix(), 0))
        # mặt ngồi: vành uốn và mặt ván lõm nhẹ
        n = 60
        hs = []
        for i in range(n):
            a = 2 * math.pi * i / n
            hs.append((.205 * se(math.cos(a), .92), .200 * se(math.sin(a), .92) * (1.0 if math.sin(a) > 0 else 1.04)))
        ds.append((ong('v', [(x_, y_, zs - .002) for x_, y_ in hs], 1.0, kin=True, tiet=[(.0105 * a, .0165 * b) for a, b in ((-.7, -1), (.7, -1), (1, -.6), (1, .6), (.7, 1), (-.7, 1), (-1, .6), (-1, -.6))]), Matrix(), 0))
        VV, FF = [Vector((0, .01, zs + .004))], []
        for j in range(1, 11):
            for x_, y_ in hs:
                t = j / 10
                VV.append(Vector((x_ * t * .985, y_ * t * .985, zs + .004 + .0085 * t ** 3 + (.0 if t < 1 else 0))))
        for i in range(n):
            FF.append((0, 1 + i, 1 + (i + 1) % n))
        for j in range(9):
            for i in range(n):
                a, b = 1 + j * n + i, 1 + j * n + (i + 1) % n
                FF.append((a, a + n, b + n, b))
        ds.append((luoi('n', VV, FF), Matrix(), 1))
        ds.append((tien('d', [(0, 0), (.195, 0), (.197, .006)], n), Tr(0, 0, zs - .012), 1))
        ds.append((ong('g', [(.150 * math.cos(a), .150 * math.sin(a) - .002, .250) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], .0085, 10, kin=True), Matrix(), 0))
        for s in (-1, 1):                                          # ốc đồng ở chỗ lưng gặp mặt ngồi
            ds.append((tru(.0065, .004, 12, .0015), Tr(s * .196, .176, zs - .004) @ Ry(90 * s), 2))
        me[0] = gop('ghe-cong', ds)
        for v in (V.go_sang('#8C5A34', '#55341D', .30, 'z'), V.go_sang('#93613A', '#5C3A21', .33, 'x'), V.dong_thau()):
            me[0].materials.append(v)
    return dat(ten, me[0], None, M, tron=40)


def tach(ten, M):
    ho = vat([(0, 0), (.022, 0), (.024, .003), (.036, .030), (.0385, .056), (.0365, .0565), (.0340, .030), (.0205, .0065), (0, .0055)], [0, .001, .004, .012, .0009, .0009, .012, .004, 0], 3)
    t = tien('t', ho, 40)
    q = ong('q', duong_cong([(.0350, 0, .046), (.0500, 0, .049), (.0570, 0, .036), (.0480, 0, .021), (.0330, 0, .020)], 6), 1.0, tiet=[(.0030 * math.cos(a), .0048 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]])
    d = tien('d', vat([(0, .0012), (.026, .0012), (.030, 0), (.034, .0014), (.066, .0095), (.0665, .0115), (.0640, .0118), (.034, .0052), (.026, .0050), (0, .0050)], [0, .002, .002, .004, .001, .001, .003, .003, .001, 0], 2), 48)
    c = tien('c', [(0, .0460), (.0352, .0460), (.0364, .0466)], 40)
    dat(ten, gop(ten, [(d, Matrix(), 0), (t, Tr(0, 0, .0052), 0), (q, Tr(0, 0, .0052) @ Rz(35), 0), (c, Tr(0, 0, .0052), 1)]), [V.men_su(), V.ca_phe()], M, tron=40)


def so_tay(ten, M, w=.148, h=.205, hinh='so-tay.png', bia='#123A32'):
    """Sổ mở nằm trên bàn: hai chồng trang cong từ gáy, bìa cứng ló ra, dây đánh dấu."""
    nx, ny = 34, 4
    VV, FF, U, ch = [], [], [], []
    def cao(u):                                                    # u: -1..1
        a = abs(u)
        return .0095 * (1 - math.exp(-a * 16)) * (1 - .28 * a) + .0005
    for j in range(ny + 1):
        for i in range(nx + 1):
            u = i / nx * 2 - 1
            VV.append((u * w * .985, (j / ny - .5) * h, .0022 + cao(u)))
            U.append((i / nx, j / ny))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            FF.append((a, a + 1, a + nx + 2, a + nx + 1)); ch.append(0)
    g = len(VV)
    vien = [i for i in range(nx + 1)] + [j * (nx + 1) + nx for j in range(1, ny + 1)] + [ny * (nx + 1) + i for i in range(nx - 1, -1, -1)] + [j * (nx + 1) for j in range(ny - 1, 0, -1)]
    for i in vien:
        VV.append((VV[i][0], VV[i][1], .0022)); U.append(U[i])
    k = len(vien)
    for i in range(k):
        FF.append((vien[i], g + i, g + (i + 1) % k, vien[(i + 1) % k])); ch.append(1)
    t = luoi('t', VV, FF, uv=U, chat=ch)
    b = hop('b', 2 * w + .008, h + .008, .0022, .0007, 1)
    ds = [(t, Matrix(), None), (b, Matrix(), 2)]
    dat(ten, gop(ten, ds), [V.giay_in(hinh, .04), V.mep_giay(), V.vai_tho(bia, .0012, .3)], M, tron=35)


def but(ten, M, mau='#1A1B1D'):
    ho = vat([(0, 0), (.0008, 0), (.0022, .008), (.0043, .016), (.0045, .095), (.0040, .132), (.0032, .1345), (0, .1345)], [0, .0002, .001, .002, .002, .001, .001, 0], 2)
    c = [1 if (a[1] + b[1]) / 2 < .013 else 0 for a, b in zip(ho, ho[1:])]
    dat(ten, gop(ten, [(tien('b', ho, 16, chat=c), Matrix(), None), (hop('g', .0026, .0012, .036, .0004, 1), Tr(0, .0052, .092), 1)]), [V.nhua(mau, .28), V.thep()], M @ Ry(90), tron=35)


def goc_tro_chuyen():
    nhom('g1')
    # thảm dệt mỏng
    w, d = 1.92, 1.50
    nx, ny = 40, 30
    P = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = (i / nx - .5) * w, (j / ny - .5) * d
            z = .0062 + .0012 * mn.noise(Vector((x * 2.3, y * 2.3, 1.))) + .010 * max(0, (abs(x) / w * 2 - .955) / .045) ** 2 * max(0, mn.noise(Vector((y * 3, x, 4.))))
            P.append((x, y + .004 * math.sin(3 * x), z))
    k = nx + 1
    F = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(ny) for i in range(nx)]
    ria = list(range(nx + 1)) + [j * k + nx for j in range(1, ny + 1)] + [ny * k + i for i in range(nx - 1, -1, -1)] + [j * k for j in range(ny - 1, 0, -1)]
    g = len(P)
    P += [(P[i][0], P[i][1], 0) for i in ria]
    F += [(ria[i], g + i, g + (i + 1) % len(ria), ria[(i + 1) % len(ria)]) for i in range(len(ria))]
    Mt = Tr(-3.10, 1.98, 0) @ Rz(12)
    dat('tham', luoi('tham', P, F), V.tham(), Mt, tron=50)
    rs = random.Random(6)
    tua = []
    for s in (-1, 1):
        for i in range(74):
            y = (i + .5) / 74 * d - d / 2
            a = rs.uniform(-.012, .012)
            tua.append((ong('t', [(s * w / 2, y, .005), (s * (w / 2 + .022), y + a * .5, .0035), (s * (w / 2 + .046), y + a, .0022)], .0019, 5), Matrix(), 0))
    dat('tham-tua', gop('tham-tua', tua), V.tham('#CFC7AE'), Mt, xuat=False, tron=60)
    ghe_cong('ghe-cong-1', -3.66, 1.80, 98)
    ghe_cong('ghe-cong-2', -2.60, 2.30, -68)
    # bàn tròn
    go = V.go_sang('#7B4F2E', '#4A2D19', .26, 'x')
    ds = [(tien('m', vat([(0, 0), (.262, 0), (.300, .012), (.300, .024), (0, .024)], [0, .004, .004, .005, 0], 3), 80), Tr(0, 0, .700), 0),
          (tien('t', vat([(0, 0), (.180, 0), (.182, .008), (.176, .014), (.030, .024), (.021, .050), (.021, .660), (.034, .690), (.100, .694), (.100, .700), (0, .700)], [0, .002, .003, .004, .010, .020, .020, .006, .002, .001, 0], 3), 48), Matrix(), 1)]
    M = Tr(-3.12, 2.02, .0062) @ Rz(20)
    dat('ban-tron', gop('ban-tron', ds), [go, V.sat_son('#1D1E1F', .38, .3)], M, tron=38)
    z = .7305
    tach('tach-1', Tr(-3.285, 1.93, z) @ Rz(200))
    tach('tach-2', Tr(-2.965, 2.165, z) @ Rz(20))
    so_tay('so-tay', Tr(-3.080, 1.900, z) @ Rz(-24))
    but('but-tay', Tr(-3.115, 1.875, z + .0165) @ Rz(38) @ Ry(-2), '#B23F35')


# ------------------------------------------------------------------ bàn dựng tại chỗ
def ban_dung():
    nhom('ban-dung')
    M = Tr(3.60, 2.62, 0)
    W, D, H = 1.38, .66, .74
    den, go = V.sat_son('#1B1C1E', .42, .2), V.go_sang('#A9845A', '#80603C', .42, 'x')
    ds = [(hop('mat', W, D, .024, .003, 2), Tr(0, 0, H - .024), 0), (hop('nep', W + .002, D + .002, .006, .001, 1), Tr(0, 0, H - .016), 2)]
    for sx in (-1, 1):                                              # hai cặp chân chữ U gập được
        x = sx * (W / 2 - .15)
        P = [(x, -D / 2 + .055, .012), (x, -D / 2 + .055, H - .075), (x, -D / 2 + .075, H - .045), (x, D / 2 - .075, H - .045), (x, D / 2 - .055, H - .075), (x, D / 2 - .055, .012)]
        ds.append((ong('u', [Vector(p) for p in vat3(P, .035)], .0125, 12), Matrix(), 1))
        ds.append((*ong_noi((x, -D / 2 + .055, .17), (x, D / 2 - .055, .17), .0095, 12), 1))
        ds.append((*ong_noi((x, 0, H - .05), (x - sx * .30, 0, H - .032), .0065, 10), 1))
        for sy in (-1, 1):
            ds.append((tru(.0155, .030, 14, .003), Tr(x, sy * (D / 2 - .055), 0), 3))
    dat('ban-xep', gop('ban-xep', ds), [go, den, V.go_sang('#C49C6B', '#5A3E24', .6, 'x'), V.cao_su()], M, tron=35)
    z = H + .0002
    # màn hình 24 inch, xoay về phía máy
    ma = Tr(3.500, 2.700, z) @ Rz(-27)
    Wm, Hm = .554, .328
    nhua_ = V.nhua('#141517', .42)
    than = tam('than', chu_nhat_bo(Wm, Hm, .008, 4), .022, .003, 2)
    lung = tam('lung', chu_nhat_bo(Wm * .70, Hm * .66, .03, 5), .030, .010, 3)
    zc = .295
    S = ma @ Tr(0, 0, zc) @ Rx(90 - 5)
    ds = [(than, S @ Tr(0, 0, -.022), 0), (lung, S @ Tr(0, -.01, -.050), 0),
          (hop('co', .062, .022, .260, .006, 2), ma @ Tr(0, .052, .012) @ Rx(-3), 1), (hop('de', .235, .190, .012, .004, 2), ma @ Tr(0, .030, 0), 1)]
    dat('man-24', gop('man-24', ds), [nhua_, V.sat_son('#2A2C2E', .4, .4)], tron=35)
    a, b = .53, .30
    dat('man-24-hinh', luoi('man-24-hinh', [(-a / 2, -b / 2, 0), (a / 2, -b / 2, 0), (a / 2, b / 2, 0), (-a / 2, b / 2, 0)], [(0, 1, 2, 3)], uv=[(0, 0), (1, 0), (1, 1), (0, 1)]),
        V.man_xam(.31), S @ Tr(0, .004, .0012), loai='tv', tron=None)['den'] = 'den5'
    # máy tính xách tay mở
    L = Tr(3.985, 2.560, z) @ Rz(-38)
    vo = V.nhom_xuoc('#77797B', .38, 'x')
    ds = [(tam('de', chu_nhat_bo(.322, .222, .012, 5), .0135, .003, 2), Tr(0, 0, .0015), 0)]
    for i in range(5):
        for j in range(13):
            ds.append((hop('p', .0178, .0165, .0014, .0006, 1), Tr(-.126 + j * .021, .078 - i * .0195, .0148), 1))
    ds.append((hop('p', .108, .0165, .0014, .0006, 1), Tr(-.004, -.0195, .0148), 1))
    ds.append((hop('t', .112, .066, .0006, .0002, 1), Tr(0, -.066, .0149), 2))
    N_ = Tr(0, .108, .0145) @ Rx(-18)                              # nắp ngả ra sau 108 độ
    ds.append((tam('nap', chu_nhat_bo(.322, .222, .010, 5), .0055, .0015, 1), N_ @ Rx(90) @ Tr(0, .111, -.0055), 0))
    ds.append((tam('man', chu_nhat_bo(.312, .208, .006, 4), .0006, .0002, 1), N_ @ Rx(90) @ Tr(0, .112, .0000), 3))
    ds.append((tru(.0052, .250, 12), Tr(-.125, .108, .0125) @ Ry(90), 1))
    dat('may-tinh', gop('may-tinh', ds), [vo, V.nhua('#101011', .5), V.nhom_xuoc('#5E6062', .3, 'x'), V.son_bong('#07080A', .10, coat=.5)], L, tron=30)
    tai_nghe('tai-nghe', Tr(3.150, 2.470, z) @ Rz(32))
    # sổ cảnh kẹp bìa cứng, bút, hộp thẻ nhớ
    Q = Tr(3.555, 2.395, z) @ Rz(9)
    bia = hop('bia', .232, .325, .003, .001, 1)
    from phong import kep_a
    ds = [(bia, Matrix(), 0), (hop('kep', .110, .034, .010, .004, 2), Tr(0, .142, .003), 1), (hop('kep2', .070, .020, .016, .006, 2), Tr(0, .150, .004), 1)]
    dat('so-canh-bia', gop('so-canh-bia', ds), [V.go_sang('#6E4C30', '#4A321E', .5, 'y'), V.thep('#A8A7A2', .25)], Q, tron=35)
    to = to_giay('to', .205, .290, 14, 18, lambda u, v: .0012 + .010 * max(0, (u - .70) / .30) ** 2 * max(0, (.35 - v) / .35) ** 1.5)
    dat('so-canh-to', to, V.giay_in('so-canh.png', .03), Q @ Tr(0, -.008, .0032), tron=60)
    but('but-2', Tr(3.640, 2.345, z + .0100) @ Rz(118), '#0E2338')
    # đầu đọc thẻ và thẻ nhớ
    R = Tr(3.850, 2.395, z) @ Rz(-14)
    ds = [(hop('d', .078, .060, .020, .004, 2), Matrix(), 0), (hop('k', .030, .003, .004, 0, 1), Tr(-.014, -.0302, .009), 2), (hop('k', .024, .003, .004, 0, 1), Tr(.020, -.0302, .009), 2),
          (hop('t', .024, .026, .0021, .0004, 1), Tr(-.014, -.036, .0098), 1)]
    dat('doc-the', gop('doc-the', ds), [V.sat_son('#2B2D30', .35, .4), V.nhua('#0E2338', .4), V.son_toi('#040405')], R, tron=30)
    the = []
    for i, (dx, dy, g) in enumerate(((-.085, -.010, 12), (-.098, .030, -20), (-.060, -.045, 40))):
        the.append((hop('t', .024, .032, .0021, .0005, 1), Tr(dx, dy, .0001) @ Rz(g), i % 3))
    dat('the-nho', gop('the-nho', the), [V.nhua('#0E2338', .4), V.nhua('#C6572B', .4), V.nhua('#1A1A1B', .4)], R, xuat=False, tron=30)


def vat3(P, r, n=5):
    """Bo góc đường gãy khúc 3D."""
    P = [Vector(p) for p in P]
    ra = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, w = (a - b), (c - b)
        t = min(r, u.length * .49, w.length * .49)
        A, B = b + u.normalized() * t, b + w.normalized() * t
        for k in range(n + 1):
            s = k / n
            ra.append((1 - s) ** 2 * A + 2 * s * (1 - s) * b + s * s * B)
    return ra + [P[-1]]


def tai_nghe(ten, M):
    """Tai nghe kiểm âm nằm trên bàn, quai ngả."""
    ds = []
    R = .078
    A = Tr(0, 0, .042) @ Rx(-62)                                       # quai nằm ngả
    P = [(R * math.cos(a), 0, R * math.sin(a) * 1.06 + .020) for a in np.linspace(RAD(-6), RAD(186), 25)]
    ds.append((ong('q', [Vector(p) for p in P], 1.0, tiet=[(.0062 * se(math.cos(a), .7), .0165 * se(math.sin(a), .7)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]), A, 1))
    for s in (-1, 1):
        ds.append((hop('n', .004, .012, .056, .0015, 1), A @ Tr(s * (R + .002), 0, -.026), 2))
        C = A @ Tr(s * (R - .004), 0, -.030) @ Ry(-90 * s) @ Rz(0)
        ds.append((tien('c', vat([(0, -.026), (.030, -.026), (.0385, -.018), (.0390, -.002), (0, -.002)], [0, .006, .006, .002, 0], 3), 36), C, 0))
        ds.append((tien('d', vat([(.0, .000), (.036, .000), (.0400, .006), (.0370, .018), (.027, .020), (.022, .012), (0, .010)], [0, .002, .006, .006, .005, .004, 0], 3), 36), C, 1))
    dat(ten, gop(ten, ds), [V.nhua('#1B1C1E', .4), V.da('#1C1B1A', .5), V.thep('#8F8E8A', .3)], M, tron=40)
    day_san(ten + '-day', [M @ Vector((-.080, -.030, .012)), M @ Vector((-.12, -.09, .0045)), M @ Vector((-.02, -.135, .0045)), M @ Vector((.11, -.10, .0045)), M @ Vector((.18, .02, .0045)), M @ Vector((.24, .16, .0045))], .0020, lech=0)


def la(ten, cuong, dai, W, g0, g1, g2, lan=0., gon=1., pha=0., nu=24, nv=8):
    """Một chiếc lá liền cuống, vươn theo +X từ gốc toạ độ: cả thân lá nằm trên một đường cong uốn đều.
    cuong, dai: chiều dài cuống và phiến; g0 g1 g2: góc ngả (độ, tính từ phương đứng) ở gốc, cuối cuống, mũi lá."""
    def huong(g): return Vector((math.sin(RAD(g)), 0, math.cos(RAD(g))))
    nc = 14
    P, G = [Vector((0, 0, 0))], [g0]
    for i in range(1, nc + 1):
        t = i / nc
        g = g0 + (g1 - g0) * t ** 1.7
        P.append(P[-1] + huong((g + G[-1]) / 2) * cuong / nc)
        G.append(g)
    Q, GQ = [P[-1].copy()], [g1]
    for i in range(1, nu + 1):
        u = i / nu
        g = g1 + (g2 - g1) * (1 - (1 - u) ** 1.35)
        Q.append(Q[-1] + huong((g + GQ[-1]) / 2) * dai / nu)
        GQ.append(g)
    VV, U, F, ch = [], [], [], []
    for i, (p, g) in enumerate(zip(Q, GQ)):
        u = i / nu
        w = W / 2 * 2.68 * max(u, 1e-4) ** .55 * (1 - u) ** .95 * (1 - .30 * max(0, (u - .80) / .20) ** 2)
        w = max(w, .0007 * (1 - u) + .0002)
        t = huong(g)
        ng = Vector((-t.z, 0, t.x)) if t.z < 0 else Vector((-t.z, 0, t.x))           # pháp tuyến mặt trên lá
        ng = ng if ng.z > 0 or g > 90 else -ng
        bx = Vector((0, 1, 0))
        q = Matrix.Rotation(RAD(lan * min(1, u * 1.6)), 3, t)
        ng, bx = q @ ng, q @ bx
        gap = RAD(30 - 20 * u)
        for k in range(nv + 1):
            s_ = (k / nv - .5) * 2
            cao_ = w * (math.sin(gap) * abs(s_) ** 1.15 - .16 * s_ * s_) + gon * .0021 * abs(s_) ** 2.2 * math.sin(u * 15 + (1.7 if s_ > 0 else 0) + pha) * min(1, 6 * u * (1 - u))
            VV.append(p + bx * (s_ * w * math.cos(gap)) + ng * cao_)
            U.append((u, k / nv))
    for i in range(nu):
        for k in range(nv):
            a = i * (nv + 1) + k
            F.append((a, a + nv + 1, a + nv + 2, a + 1))
            ch.append(0)
    # cuống tròn thon, gốc bẹ rộng, chạy tiếp dưới gân giữa một đoạn
    nl = 5
    tim = P + [Q[i] - Vector((0, 0, .0004)) for i in range(1, nl + 1)]
    gg = G + GQ[1:nl + 1]
    n0 = len(VV)
    for i, (p, g) in enumerate(zip(tim, gg)):
        v = i / nc
        r = (.0034 * max(0, 1 - v * 3.2) ** 1.5 + .0019 - .0006 * min(1, v)) * (1 if i <= nc else max(.08, 1 - (i - nc) / nl))
        t = huong(g)
        n1 = Vector((-t.z, 0, t.x))
        for k in range(8):
            z = 2 * math.pi * k / 8
            VV.append(p + n1 * (math.cos(z) * r) + Vector((0, 1, 0)) * (math.sin(z) * r))
            U.append((min(1, v), k / 8))
    for i in range(len(tim) - 1):
        for k in range(8):
            a, b_ = n0 + i * 8 + k, n0 + i * 8 + (k + 1) % 8
            F.append((a, b_, b_ + 8, a + 8))
            ch.append(1)
    return luoi(ten, VV, F, uv=U, chat=ch)


def chau_cay(X, Y, ZK, k=1.2):
    rs = random.Random(23)
    ho = vat([(0, 0), (.0430, 0), (.0465, .003), (.0560, .0980), (.0565, .1040), (.0535, .1045), (.0520, .1030), (.0500, .0880), (0, .0880)], [0, .002, .003, .004, .0015, .0012, .002, 0, 0], 3)
    ch = [1 if a[1] <= .0885 and b[1] <= .0885 and a[1] > .05 and max(a[0], b[0]) <= .0502 else 0 for a, b in zip(ho, ho[1:])]
    dat('chau', tien('chau', ho, 56, chat=ch), [V.gom('#AAB79A', .6), V.dat_trong()], Tr(X, Y, ZK) @ Matrix.Scale(k, 4), tron=35)
    # bảy dáng lá dùng chung lưới: từ lá non đứng thẳng tới lá già rủ ra ngoài
    DL = [('la-a', .175, .125, .046, 2, 14, 74, 10, .6, 0.), ('la-b', .190, .140, .054, 4, 24, 98, -14, .9, 1.), ('la-c', .150, .135, .056, 7, 36, 112, 18, 1., 2.),
          ('la-d', .125, .128, .054, 10, 46, 120, -20, 1.1, 3.), ('la-e', .098, .118, .050, 14, 56, 128, 14, 1., 4.), ('la-f', .110, .092, .036, 3, 18, 66, -8, .5, 5.), ('la-g', .070, .100, .044, 18, 64, 126, -12, 1., 6.)]
    lm = [la(*d) for d in DL]
    vl = [V.la_cay(), V.cuong_la()]
    z0 = ZK + .0865 * k
    # (dáng, hướng độ, cách tâm, tỉ lệ, nghiêng thêm)
    BO = [(0, 250, .004, 1.00, 0), (1, 158, .007, 1.00, 0), (1, 20, .007, .96, 0), (0, 80, .006, .92, -2), (2, 205, .011, 1.00, 0), (2, 322, .011, .98, 0), (1, 285, .010, .90, 3),
          (3, 176, .015, 1.00, 0), (3, 352, .015, .96, 0), (2, 248, .013, .86, 6), (3, 232, .016, .92, 0), (3, 300, .016, .95, 0), (5, 120, .008, 1.05, 0), (5, 50, .009, 1.00, 0),
          (4, 196, .020, 1.00, 0), (4, 338, .020, .92, 0), (6, 262, .021, .96, 0), (4, 218, .021, .88, 4), (6, 312, .021, .90, 0), (5, 330, .010, .95, 4), (5, 214, .010, .98, 2), (0, 132, .008, .84, 2), (0, 8, .009, .82, 4)]
    for n, (d, g, r, tl, ng) in enumerate(BO):
        g += rs.uniform(-6, 6)
        M = Tr(X, Y, z0) @ Rz(g) @ Tr(r * k, 0, 0) @ Ry(ng) @ Rx(rs.uniform(-5, 5)) @ Matrix.Diagonal((k * tl, k * tl * rs.uniform(.94, 1.06), k * tl * rs.uniform(.96, 1.04), 1))
        dat(f'la-{n:02d}', lm[d], vl, M, tron=70)
