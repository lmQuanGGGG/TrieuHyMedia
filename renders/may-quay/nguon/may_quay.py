# -*- coding: utf-8 -*-
"""Máy quay phim tự nghĩ (không thương hiệu). Toạ độ riêng, mm:
x = dọc trục quang học về phía trước (0 = mặt ngàm), y = trái máy, z = lên. Trục quang ở y=z=0, mặt bàn z=-104."""
import math

import numpy as np

import vat_lieu as vl
from chung import bo_goc, dun, hop, khoet, luoi, rong, tam_phay, tien, tru_tron

BAN = -104.0
VONG_TRUOC_X, VONG_TRUOC_R = 165.0, 57.0        # vòng trước 114 mm


def oc(cha, x, y, z, huong, r=2.75, cao=1.6, ten="oc"):
    """Ốc lục giác chìm đầu trụ, trục theo huong ('y+','y-','z+','x+')."""
    m = vl.thep(0.16, 0.33)
    truc, dau = huong[0], 1 if huong[1] == "+" else -1
    pts = [(0, r, 0), (cao, r, 0.35), (cao, r * 0.56, 0.12), (cao - 1.25, r * 0.56, 0), (cao - 1.25, 0.01, 0)]
    o = tien(ten, pts, m, cha, doan=30, n=2)
    M = o.data
    co = np.empty(len(M.vertices) * 3); M.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    # lòng ốc sáu cạnh
    q = np.arctan2(co[:, 2], co[:, 1]); rr = np.hypot(co[:, 1], co[:, 2])
    trong = rr < r * 0.60 * 0.001
    k = np.cos(math.pi / 6) / np.cos((q % (math.pi / 3)) - math.pi / 6)
    co[trong, 1] *= k[trong]; co[trong, 2] *= k[trong]
    a = co.copy()
    if truc == "y":
        co = np.stack([a[:, 1], dau * a[:, 0], a[:, 2] * dau], 1)
    elif truc == "z":
        co = np.stack([a[:, 1], a[:, 2] * dau, dau * a[:, 0]], 1)
    elif dau < 0:
        co = np.stack([-a[:, 0], -a[:, 1], a[:, 2]], 1)
    M.vertices.foreach_set("co", co.ravel())
    M.normals_split_custom_set([(0, 0, 0)] * len(M.loops))
    M.set_sharp_from_angle(angle=math.radians(32)); M.update()
    if truc != "x":
        M.flip_normals() if False else None
    o.location = (x * 0.001, y * 0.001, z * 0.001)
    return o


def banh_rang(ten, x0, x1, z, mo_dun, r_trong, mat, cha):
    """Vành răng thẳng: z răng, vát hai đầu răng."""
    rp = z * mo_dun / 2; ro, rr = rp + mo_dun * 0.95, rp - mo_dun * 1.1
    a = 2 * math.pi / z
    dang = [(0.00, rr), (0.17, rr), (0.215, rr + 0.12), (0.335, ro - 0.10), (0.365, ro), (0.635, ro), (0.665, ro - 0.10), (0.785, rr + 0.12), (0.83, rr)]
    mat_cat = [((i + t) * a, r) for i in range(z) for t, r in dang]
    n = len(mat_cat); V, F = [], []
    lop = [(x0, -0.55), (x0 + 0.5, 0.0), (x1 - 0.5, 0.0), (x1, -0.55)]
    for (x, d) in lop:
        V += [(x, (max(r + d, rr - 0.3)) * math.cos(q), (max(r + d, rr - 0.3)) * math.sin(q)) for q, r in mat_cat]
    for k in range(3):
        F += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    b = len(V)
    for x in (x0, x1):
        V += [(x, r_trong * math.cos(q), r_trong * math.sin(q)) for q, r in mat_cat]
    F += [((i + 1) % n, i, b + i, b + (i + 1) % n) for i in range(n)]
    F += [(3 * n + i, 3 * n + (i + 1) % n, b + n + (i + 1) % n, b + n + i) for i in range(n)]
    return luoi(ten, V, F, mat, cha, goc=24)


def khia(ten, x0, x1, r, sau, so, mat, cha, tam=(0, 0)):
    """Vành khía nhám dọc (núm vặn)."""
    pts = []
    for i in range(so):
        for t, d in ((0.0, 0), (0.30, sau), (0.55, sau), (0.85, 0)):
            pts.append(((i + t) * 2 * math.pi / so, r - sau + d))
    n = len(pts); V, F = [], []
    for x, d in ((x0, -0.5), (x0 + 0.45, 0), (x1 - 0.45, 0), (x1, -0.5)):
        V += [(x, tam[0] + (q[1] + d) * math.cos(q[0]), tam[1] + (q[1] + d) * math.sin(q[0])) for q in pts]
    for k in range(3):
        F += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    F.append(tuple(range(n))[::-1]); F.append(tuple(range(3 * n, 4 * n)))
    return luoi(ten, V, F, mat, cha, goc=26)


def than_may(cha):
    den, canh = vl.nhom_den(), vl.canh_mon()
    hai = [den, canh]
    trong = vl.den_nham()
    # lõi thân: tiết diện tám cạnh, vát lớn ở hai vai
    tiet = [(-61, -72), (61, -72), (64, -69), (64, 52), (52, 64), (-52, 64), (-64, 52), (-64, -69)]
    dun("loi_than", tiet, -176, -15, "x", hai, cha, bo=0.7, doan=3, mat_canh=1)
    # mặt trước mang ngàm
    mt = [(-54, -66), (54, -66), (66, -54), (66, 50), (50, 66), (-50, 66), (-66, 50), (-66, -54)]
    dun("mat_ngam", mt, -14.4, 0, "x", hai, cha, bo=0.9, doan=3, mat_canh=1)
    for y, z in ((49, 51), (-49, 51), (54, -48), (-54, -48)):
        oc(cha, 0.0, y, z, "x+", 2.75)

    # ---- hông trái (phía người xem): khe tản nhiệt + ô phím
    khe = [(-164, -62, 8 + i * 5.6, 8 + i * 5.6 + 2.9, 7.0) for i in range(7)]
    o_man = [(-54, -26, 18, 46, 1.6)]
    o_phim = [(-164, -100, -56, -30, 1.3), (-90, -26, -56, -2, 1.3)]
    tam_phay("hong_trai", -170, -20, -62, 53, 60, 71, khe + o_man + o_phim, lambda u, v, w: (u, w, v), hai, cha, bo=0.42, doan=2, mat_canh=1)
    hop("man_nho", (-40, 69.9, 32), (30.6, 1.0, 26.6), 0.3, 2, vl.kinh_den(), cha)
    for i in range(3):                                           # ba phím tròn cao su dưới màn
        x = -82 + 0 * i
    for (x, z, r) in ((-80, -12, 4.2), (-66, -12, 4.2), (-52, -12, 4.2), (-36, -12, 5.6), (-80, -27, 4.2), (-66, -27, 4.2), (-52, -27, 4.2)):
        nut_tron(cha, x, 69.7, z, r)
    for s_, x, z, co in (("1", -80, -18.6, 2.3), ("2", -66, -18.6, 2.3), ("3", -52, -18.6, 2.3), ("4", -80, -33.6, 2.3), ("5", -66, -33.6, 2.3), ("6", -52, -33.6, 2.3),
                        ("12", -150, -52.6, 2.0), ("24", -132, -52.6, 2.0), ("3.5", -114, -52.6, 2.0)):
        chu_so(cha, s_, x, z, 69.78, co)
    num = khia("num_xoay", 69.7, 78.5, 8.6, 0.55, 44, hai[0], cha)
    xoay_y(num, -38, -38)
    d = tien("num_xoay_mat", [(78.0, 8.0, 0), (79.2, 7.6, 0.5), (79.2, 5.6, 0.3), (78.7, 5.2, 0.2), (78.7, 0.01, 0)], den, cha, doan=64, n=3)
    xoay_y(d, -38, -38)
    for (x, r) in ((-150, 6.6), (-132, 6.6), (-114, 5.2)):        # ba cổng tròn có nắp vặn
        o = khia("cong", 69.6, 75.8, r, 0.45, 30, vl.thep(0.20, 0.34), cha); xoay_y(o, x, -43)
        o = tien("cong_mat", [(75.6, r - 0.8, 0), (76.3, r - 1.2, 0.3), (76.3, r * 0.42, 0.2), (75.5, r * 0.36, 0.1), (75.5, 0.01, 0)], vl.nhom_den(1.0, 0.36), cha, doan=48, n=2)
        xoay_y(o, x, -43)
    for x in (-166, -24):
        for z in (-58.5, 49):
            oc(cha, x, 71.0, z, "y+", 2.2, 1.0)

    # ---- hông phải (chỉ thấy lướt qua)
    khe2 = [(-160, -40, -40 + i * 5.6, -40 + i * 5.6 + 2.9, 6.0) for i in range(14)]
    tam_phay("hong_phai", -170, -20, -62, 53, 60, 70, khe2, lambda u, v, w: (u, -w, v), hai, cha, bo=0.42, doan=2, mat_canh=1)

    # ---- nắp trên có hàng lỗ ren
    nap = hop("nap_tren", (-95, 0, 67.5), (146, 96, 8), 0.8, 3, hai, cha, mat_canh=1)
    lo = [(-160 + i * 13, y, 70, 2.6, 6) for i in range(11) for y in (-36, 36)] + [(-95 + i * 13, 0, 70, 3.4, 6) for i in (-3, 3)]
    khoet(nap, tru_tron("tru_lo", lo, "z", cha))
    for x in (-150, -40):
        for y in (-22, 22):
            oc(cha, x, y, 71.5, "z+", 2.75)

    # ---- pin sau lưng
    dun("de_pin", [(-52, -60), (52, -60), (56, -56), (56, 50), (50, 56), (-50, 56), (-56, 50), (-56, -56)], -184, -177, "x", hai, cha, bo=0.6, mat_canh=1)
    pin = [(-45, -56), (45, -56), (49, -52), (49, 44), (43, 50), (-43, 50), (-49, 44), (-49, -52)]
    dun("pin", pin, -230, -185, "x", [vl.nhom_den(0.8, 0.52), canh], cha, bo=2.2, doan=5)
    for i in range(4):
        hop("gan_pin", (-196 - i * 8, 49.2, -4), (3.0, 1.6, 74), 0.5, 2, vl.nhom_den(0.8, 0.52), cha)

    # ---- tay cầm trên: cầu liền khối + ốp cao su + ray phụ kiện
    cau = bo_goc([(-158, 71, 0), (-163, 104, 9), (-160, 137, 13), (-20, 141, 12), (6, 134, 10), (2, 118, 7), (-14, 116, 7), (-18, 71, 0),
                  (-46, 71, 0), (-42, 112, 11), (-128, 109, 12), (-126, 71, 0)], kin=False, n=6)[0]
    dun("tay_cam", cau, -12.5, 12.5, "y", hai, cha, bo=4.2, doan=5, goc=40)
    for s in (-1, 1):
        op = bo_goc([(-146, 113, 5), (-148, 131, 5), (-30, 134.5, 5), (-26, 117.5, 5)], kin=True, n=5)[0]
        dun("op_tay", op, s * 12.0, s * 14.2, "y", vl.cao_su(), cha, bo=0.9, doan=3)
        for i in range(17):
            hop("gan_tay", (-137 + i * 6.2, s * 14.3, 123.6 + i * 0.09), (2.0, 1.3, 11.5), 0.5, 2, vl.cao_su(), cha)
    ray = tam_phay("ray", -140, -30, -9.5, 9.5, 137.5, 143.5, [(-134 + i * 12, -128 + i * 12, -12, 12, 1.6) for i in range(9)], lambda u, v, w: (u, v, w + (u + 95) * 0.0265 + 0.8), hai, cha, bo=0.45, mat_canh=1)
    khoet(ray, tru_tron("tru_ray", [(-125 + i * 24, 0, 140, 3.0, 9) for i in range(4)], "z", cha))
    for x in (-142, -32):
        for y in (-7.5, 7.5):
            oc(cha, x + (4 if x < -100 else -4), y, 71.5, "z+", 2.6)

    # ---- đế, kẹp thanh, thanh đỡ 15 mm
    de = [(-46, -72), (46, -72), (50, -76), (50, -96), (46, -100), (-46, -100), (-50, -96), (-50, -76)]
    dun("de", de, -168, -8, "x", hai, cha, bo=0.8, mat_canh=1)
    dun("kep_truoc", [(-48, -70), (48, -70), (52, -74), (52, -95), (48, -99), (-48, -99), (-52, -95), (-52, -74)], -7.2, 12, "x", hai, cha, bo=0.8, mat_canh=1)
    for y in (-30, 30):
        tien("thanh", [(-150, 0.01, 0), (-150, 7.5, 0.6), (150, 7.5, 0.9), (150, 4.2, 0.35), (143, 4.0, 0), (143, 0.01, 0)], vl.thep(0.42, 0.24), cha, doan=96, n=4, tam=(y, -85))
    nk = khia("num_kep", 52.4, 62, 8.2, 0.6, 26, den, cha); xoay_y(nk, 2.5, -85)
    nk = tien("num_kep_mat", [(61.6, 7.4, 0), (62.6, 6.8, 0.5), (62.6, 0.01, 0)], den, cha, doan=48, n=3); xoay_y(nk, 2.5, -85)
    # giá đỡ bụng ống kính
    dun("gia_ong", [(-44, -76), (44, -76), (46, -78), (46, -92), (44, -94), (-44, -94), (-46, -92), (-46, -78)], 116, 130, "x", hai, cha, bo=0.7, mat_canh=1)
    long_ = [(12.0 - 24.0 * i / 16, -math.sqrt(54.9 ** 2 - (12.0 - 24.0 * i / 16) ** 2)) for i in range(17)]
    dun("yen_ong", [(-12, -77), (12, -77), *long_], 118.6, 127.4, "x", hai, cha, bo=0.45, mat_canh=1)
    for x in (-155, -22):
        for y in (-38, 38):
            tien("chan", [(BAN, 6.5, 0.4), (BAN + 4.4, 6.5, 0.2)], vl.cao_su(), cha, doan=40, n=2) if False else chan(cha, x, y)


def chan(cha, x, y):
    o = tien("chan", [(-104, 0.01, 0), (-104, 7.0, 0.8), (-99.5, 7.4, 0)][::-1], vl.cao_su(), cha, doan=40, n=3)
    dung_z(o, x, y)


def chu_so(cha, s, x, z, y, co):
    """Số in sơn trắng xám trên hông trái (đọc xuôi khi nhìn từ hông trái)."""
    import glob
    import os
    import bpy
    from chung import TAM
    p = os.path.join(TAM, "barlow-latin-500-normal.ttf")
    c = bpy.data.curves.new("so", "FONT"); c.body = s; c.size = co * 1.4 * 0.001; c.align_x = "CENTER"; c.align_y = "CENTER"; c.resolution_u = 3
    if os.path.exists(p):
        c.font = bpy.data.fonts.get("Barlow Medium") or bpy.data.fonts.load(p)
    t = bpy.data.objects.new("so_tam", c); bpy.context.scene.collection.objects.link(t)
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(t)
    me.materials.clear(); me.materials.append(vl.don("muc_in", 0.36, 0.355, 0.34, 0.55, 0.0))
    o = bpy.data.objects.new("so", me); bpy.context.scene.collection.objects.link(o); o.parent = cha
    # hông trái nhìn vào: phải của người xem = lùi về sau máy (-x), lên = +z
    o.matrix_local = __import__("mathutils").Matrix(((-1, 0, 0, x * 0.001), (0, 0, 1, y * 0.001), (0, 1, 0, z * 0.001), (0, 0, 0, 1)))


def nut_tron(cha, x, y, z, r):
    o = tien("nut", [(0, r + 0.9, 0), (0.7, r + 0.9, 0.25), (0.7, r + 0.15, 0.1), (0.1, r + 0.1, 0), (0.1, r, 0), (1.5, r - 0.1, 0.45), (1.2, r * 0.5, 2.0), (1.1, 0.01, 0)], vl.cao_su(), cha, doan=48, n=3)
    xoay_y(o, x, z); o.location.y += y * 0.001


def _doi(o, f):
    M = o.data
    co = np.empty(len(M.vertices) * 3); M.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    nn = np.empty(len(M.loops) * 3, np.float32); M.corner_normals.foreach_get("vector", nn); nn = nn.reshape(-1, 3)
    M.vertices.foreach_set("co", f(co).ravel()); M.update()
    M.normals_split_custom_set(f(nn).tolist()); M.update()


def xoay_y(o, x, z):
    """Trục tiện X -> trục +Y (ra hông trái), đặt tại (x, z) mm."""
    _doi(o, lambda c: np.stack([-c[:, 1], c[:, 0], c[:, 2]], 1))
    o.location.x += x * 0.001; o.location.z += z * 0.001


def dung_z(o, x, y):
    _doi(o, lambda c: np.stack([-c[:, 2], c[:, 1], c[:, 0]], 1))
    o.location.x += x * 0.001; o.location.y += y * 0.001


# ------------------------------------------------------------------------- ống kính
KINH = dict(
    # mặt cầu: đỉnh x, bán kính cong (+ = lồi về phía người xem), nửa khẩu
    S1=(160.0, 108.0, 48.0), S2=(147.5, 340.0, 46.0), S3=(144.0, 92.0, 41.0), S4=(131.0, -330.0, 39.5),
    n1=1.62, n2=1.67, la=104.0)
R_LA, SO_LA = 28.0, 11          # bán kính mở hết và số lá


def cau(xd, R, r):
    """Toạ độ x trên mặt cầu tại bán kính r (đỉnh xd, R>0 thì lồi ra trước)."""
    return xd - (R - math.copysign(math.sqrt(R * R - r * r), R))


def thau_kinh(ten, a, b, r, mat, cha, vong=90, doan=384):
    """Khối thấu kính kín giữa mặt trước a và mặt sau b."""
    pts, nn = [], []
    for i in range(vong + 1):                         # mặt trước, từ mép vào tâm
        q = r * (1 - i / vong)
        q = max(q, 1e-3)
        R = a[1]; x = cau(a[0], R, q)
        n = np.array([math.copysign(math.sqrt(R * R - q * q), R), q]) / R
        pts.append((x, q)); nn.append(n if n[0] > 0 else -n)
    k = len(pts)
    for i in range(vong + 1):                         # mặt sau, từ tâm ra mép
        q = max(r * i / vong, 1e-3)
        R = b[1]; x = cau(b[0], R, q)
        n = np.array([math.copysign(math.sqrt(R * R - q * q), R), q]) / R
        n = n if n[0] > 0 else -n
        pts.append((x, q)); nn.append(-n)
    q = np.arange(doan) * 2 * math.pi / doan; c, s = np.cos(q), np.sin(q)
    V = np.vstack([np.stack([np.full(doan, x), y * c, y * s], 1) for x, y in pts])
    N = np.vstack([np.stack([np.full(doan, m[0]), m[1] * c, m[1] * s], 1) for m in nn])
    F = []
    for i in range(len(pts) - 1):
        if i == k - 1:
            continue
        for j in range(doan):
            F.append((i * doan + j, (i + 1) * doan + j, (i + 1) * doan + (j + 1) % doan, i * doan + (j + 1) % doan)[::-1])
    o = luoi(ten, V, F, mat, cha, goc=None, phap=N)
    return o


def ong_kinh(cha):
    den, canh, den_t = vl.nhom_den(1.0, 0.36), vl.canh_mon(), vl.den_nham()
    # ngàm thép + tai khoá
    tien("ngam", [(0, 45, 0), (6.5, 45, 0.8), (6.5, 41, 0.4), (12, 41, 0)], vl.thep(0.40, 0.28), cha, doan=192)
    for q in (45, 135, 225, 315):
        a = math.radians(q)
        o = hop("tai", (0, 0, 0), (5.6, 8, 9), 0.8, 3, vl.don("tai_ngam", 0.105, 0.103, 0.100, 0.46, 0.35), cha)   # phun cát xám để không chìm vào thân đen
        o.location = (0.0033, 0.0472 * math.cos(a), 0.0472 * math.sin(a)); o.rotation_euler = (a, 0, 0)
    # ống sau
    tien("ong_sau", [(6.6, 40.5, 0), (13, 40.5, 0.4), (15, 43.0, 0.6), (31.0, 44.2, 0.5), (33.0, 46.2, 0.6), (35.2, 46.2, 0.4), (35.2, 44.0, 0)], den, cha)
    banh_rang("rang_khau", 36.0, 47.0, 116, 0.8, 40, den, cha)
    tien("vong_khau", [(47.4, 44.0, 0), (47.4, 47.4, 0.4), (48.4, 47.9, 0.3)], den, cha)
    tien("thang_khau", [(48.4, 47.9, 0), (62.4, 49.6, 0)], vl.khac("thang_khau.png", 1.0, 0.18), cha, doan=384)
    tien("vong_khau2", [(62.4, 49.6, 0), (63.0, 49.7, 0.3), (63.0, 47.5, 0)], den, cha)
    tien("vach", [(63.6, 47.5, 0), (63.6, 50.6, 0.4), (64.2, 50.8, 0.1)], den, cha)
    tien("vach_so", [(64.2, 50.8, 0), (73.2, 50.8, 0)], vl.khac("vach_chuan.png", 1.0, 0.28), cha, doan=384)
    tien("vach2", [(73.2, 50.8, 0), (73.8, 50.7, 0.4), (73.8, 48, 0)], den, cha)
    tien("vong_net", [(74.4, 48, 0), (74.4, 51.0, 0.4), (75.0, 51.2, 0.1)], den, cha)
    tien("thang_net", [(75.0, 51.2, 0), (99.0, 53.2, 0)], vl.khac("thang_net.png", 1.0, 0.09), cha, doan=384)
    tien("vong_net2", [(99.0, 53.2, 0), (99.8, 53.2, 0.4), (99.8, 50, 0)], den, cha)
    banh_rang("rang_net", 100.2, 113.6, 136, 0.8, 47, den, cha)
    tien("ranh_cam", [(113.9, 50, 0), (113.9, 53.6, 0.3), (116.2, 53.6, 0.2), (116.2, 52.4, 0.2), (120.6, 52.4, 0.2), (120.6, 53.8, 0.3)], den, cha)
    tien("vong_cam", [(117.0, 52.0, 0), (117.0, 54.3, 0.45), (119.8, 54.3, 0.45), (119.8, 52.0, 0)], vl.cam_dat(), cha, doan=320)
    tien("ong_truoc", [(120.6, 53.8, 0), (121.4, 54.2, 0.3), (133.0, 54.2, 0.5), (134.2, 53.0, 0.4), (136.2, 53.0, 0.4), (137.4, 54.4, 0.5), (147.2, 54.9, 0.5), (148.0, 54.0, 0.3), (149.2, 54.0, 0.3)], den, cha)
    # vòng trước 114 mm: mép vát sáng, ren lọc bên trong
    ren = []
    for i in range(9):
        ren += [(161.2 - i * 0.95, 50.55, 0.05), (160.72 - i * 0.95, 50.05, 0.05)]
    R = VONG_TRUOC_R; X = VONG_TRUOC_X
    tien("vong_truoc", [(149.2, 54.0, 0), (149.2, R - 0.8, 0.3), (150.2, R, 0.5), (X - 1.6, R, 0.5), (X, R - 1.6, 0.35)], [den], cha, doan=384)
    tien("vat_truoc", [(X - 0.02, R - 1.58, 0), (X, R - 1.7, 0)], canh, cha, doan=384)
    mat_ngoai = tien("mat_so", [(X, R - 1.6, 0), (X, 51.6, 0)], vl.khac("mat_truoc.png", 1.0, 0.0), cha, doan=384)
    uv_phang(mat_ngoai, 116.0)
    tien("long_truoc", [(X, 51.6, 0), (X, 51.5, 0.02), (X - 1.4, 50.6, 0.3), (161.4, 50.6, 0.05), *ren, (152.4, 50.2, 0.1), (152.0, 48.9, 0.4), (149.6, 48.2, 0.3), (148.4, 48.2, 0)], den, cha, doan=384, n=3)
    # lòng ống: bậc sau thấu kính trước, vành chắn sáng có gờ
    go = []
    for i in range(9):
        x = 127.0 - i * 2.05; r0 = 39.8 - i * 1.02
        go += [(x, r0, 0.08), (x - 0.35, r0 - 1.5, 0.12), (x - 0.75, r0 - 1.5, 0.12), (x - 1.0, r0 - 0.5, 0.08)]
    tien("long_ong", [(148.4, 48.2, 0), (143.5, 47.6, 0.3), (141.8, 43.0, 0.5), (138, 42.0, 0.3), (128.6, 41.0, 0.3), *go, (108.6, 30.8, 0.3), (107.2, 29.6, 0.25), (105.6, 29.4, 0)], den_t, cha, doan=320, n=3)
    tien("vanh_la", [(107.4, 33, 0), (107.4, 29.2, 0.25), (105.9, 28.9, 0.2), (105.7, 34.0, 0)], den_t, cha, doan=256)
    thau_kinh("kinh_1", KINH["S1"], KINH["S2"], 48.0, vl.thuy_tinh(KINH["n1"], 0.985, 0.990, 0.985), cha)
    thau_kinh("kinh_2", KINH["S3"], KINH["S4"], 41.0, vl.thuy_tinh(KINH["n2"], 0.985, 0.985, 0.975), cha)
    for t, r, x0, x1 in (("vanh_kinh_1", 47.98, cau(*KINH["S2"][:2], 46.0) - 1.0, cau(*KINH["S1"][:2], 48.0) + 0.02), ("vanh_kinh_2", 40.98, cau(*KINH["S4"][:2], 39.5) - 1.0, cau(*KINH["S3"][:2], 41.0) + 0.02)):
        tien(t, [(x1, r, 0), (x0, r, 0)], den_t, cha, doan=256)
    import bpy
    for t in ("kinh_1", "kinh_2"):                       # chỉ tia nhìn mới khúc xạ; tia phụ bỏ qua kính cho nhanh và sạch
        o = bpy.data.objects[t]
        o.visible_diffuse = o.visible_glossy = o.visible_shadow = False


def uv_phang(o, phu):
    """UV chiếu thẳng theo (y, z), phủ `phu` mm; nhìn từ trước thì đọc xuôi."""
    M = o.data; uv = M.uv_layers[0].data
    for lp in M.loops:
        c = M.vertices[lp.vertex_index].co
        uv[lp.index].uv = (0.5 + c.y / (phu * 0.001), 0.5 + c.z / (phu * 0.001))


# ------------------------------------------------------------------------- lá khẩu
def x0lung(x, v):
    """Mặt lưng lá phẳng: bỏ phần hạ mép vát ở mặt trước."""
    y = x.copy(); y[:, 0] += v * 0.75; y[:, -1] += v * 0.75
    return y


class LaKhau:
    """11 lá hình cung quay quanh chốt. Mở hết: lỗ bán kính R_LA. Lưới được tính lại từng khung,
    độ cao mỗi điểm là hàm của góc cực nên lá xếp vòng đè nhau mà không cắt nhau."""

    RONG, DAI, DAY, BUOC, VAT = 31.0, math.radians(172), 0.16, 0.34, 0.11      # rộng 31: khi khép mép ngoài vẫn nấp sau vành giữ

    def __init__(self, cha, mat):
        self.x0 = KINH["la"]
        self.Rp = R_LA + 4.0                       # bán kính vòng chốt
        self.nu, self.nv = 170, 12
        self.o = None
        self.cha, self.mat = cha, mat

    def ban_kinh(self, phi):
        """Bán kính vòng tròn nội tiếp lỗ khi lá quay góc phi."""
        return R_LA - 2 * self.Rp * math.sin(phi / 2)

    def goc(self, r):
        return 2 * math.asin((R_LA - r) / (2 * self.Rp))

    def luoi(self, phi):
        """Đỉnh của một lá (nu × nv) trong mặt phẳng (y,z), đơn vị mm, chốt ở góc 0."""
        u = np.linspace(0, 1, self.nu)
        e = self.VAT / self.RONG                                   # dải vát mảnh ở hai mép dài
        v = np.r_[0, e, np.linspace(e, 1 - e, self.nv - 2)[1:-1], 1 - e, 1]
        q = u * self.DAI - math.radians(7)
        dau = np.clip(np.minimum(u, 1 - u) / 0.055, 0, 1)          # bo tròn hai đầu lá
        bop = np.sqrt(1 - (1 - dau) ** 2)
        U, V = np.meshgrid(q, v, indexing="ij")
        giua = R_LA + self.RONG * 0.5
        r = np.where(True, giua + (V - 0.5) * self.RONG * bop[:, None], 0)
        # mép trong luôn đúng cung R_LA (đường tạo lỗ), chỉ thu ở đầu lá
        r = R_LA + (r - R_LA)
        X, Y = r * np.cos(U), r * np.sin(U)
        P = np.array([self.Rp, 0.0]); c, s = math.cos(phi), math.sin(phi)
        x, y = X - P[0], Y - P[1]
        return np.stack([P[0] + c * x - s * y, P[1] + s * x + c * y], -1), U, V

    def dat(self, phi, noi=1.0):
        """Đặt góc lá. noi = 0..1: độ sâu mép vát. Nhìn chéo qua kính, mép vát sáng bị phóng to thành một vòng lạ nên các khung đó để phẳng."""
        p, U, V = self.luoi(phi); vat_ = self.VAT * noi
        nu, nv = self.nu, self.nv
        rr = np.hypot(p[..., 0], p[..., 1])                         # phần lá khuất sau vành giữ: ép vào trong vỏ ống
        p = p * np.minimum(1.0, 45.5 / rr)[..., None]
        goc = np.arctan2(p[..., 1], p[..., 0])
        goc = np.unwrap(np.unwrap(goc, axis=0), axis=1)
        goc -= goc[0, 0]
        h = self.BUOC / (2 * math.pi / SO_LA)                      # mm mỗi radian
        Vt, Ft, UV = [], [], []
        for i in range(SO_LA):
            a = 2 * math.pi * i / SO_LA; c, s = math.cos(a), math.sin(a)
            y, z = c * p[..., 0] - s * p[..., 1], s * p[..., 0] + c * p[..., 1]
            x = self.x0 - h * goc
            x[:, 0] -= vat_ * 0.75; x[:, -1] -= vat_ * 0.75                # mép vát 37 độ bắt sáng
            b = len(Vt)
            for k, dx in ((0, 0.0), (1, -self.DAY)):
                x2 = x + dx if k == 0 else np.minimum(x + dx, x0lung(x, vat_) + dx)
                Vt += np.stack([x2, y, z], -1).reshape(-1, 3).tolist()
            m = nu * nv
            iu, iv = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing="ij")
            a0 = (iu * nv + iv).ravel() + b
            tren = np.stack([a0, a0 + 1, a0 + nv + 1, a0 + nv], 1)
            Ft += tren.tolist(); Ft += (tren[:, ::-1] + m).tolist()
            vien = [(j * nv, (j + 1) * nv) for j in range(nu - 1)]
            vien += [((nu - 1) * nv + j, (nu - 1) * nv + j + 1) for j in range(nv - 1)]
            vien += [((j + 1) * nv + nv - 1, j * nv + nv - 1) for j in range(nu - 2, -1, -1)]
            vien += [(j + 1, j) for j in range(nv - 2, -1, -1)]
            Ft += [(b + s0, b + s1, b + s1 + m, b + s0 + m)[::-1] for s0, s1 in vien]
        if self.o is None:
            uu = np.stack([(U + math.radians(7)) / self.DAI, V * self.RONG / (R_LA * self.DAI)], -1).reshape(-1, 2)
            uu = np.tile(np.vstack([uu, uu]), (SO_LA, 1)); lech = np.repeat(np.arange(SO_LA), 2 * nu * nv)
            uu = uu + np.stack([lech * 0.0, lech * 1.37], 1)
            idx = np.concatenate([np.asarray(f) for f in Ft])
            self.o = luoi("la_khau", Vt, Ft, self.mat, self.cha, goc=20, uv=uu[idx])
        else:
            self.o.data.vertices.foreach_set("co", (np.asarray(Vt) * 0.001).ravel()); self.o.data.update()
        return self.ban_kinh(phi)


def dung_may(cha=None):
    goc = rong("MAY_QUAY", cha)
    than_may(goc)
    ong_kinh(goc)
    la = LaKhau(goc, vl.la_khau())
    la.dat(la.goc(1.5))
    return goc, la
