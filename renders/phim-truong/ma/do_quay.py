# -*- coding: utf-8 -*-
"""Máy quay phim trên chân ba gỗ: thân máy chép từ renders/may-quay, thêm hộp che sáng, bộ lấy nét, màn hình nhỏ, đầu dầu, chân gỗ tần bì."""
import math, random
import bpy
import numpy as np
from mathutils import Vector, Matrix
from cong_cu import *
import vat_lieu as V
from phong import Rx, Ry, Rz, Tr, tru, ong_noi, tu_toi, huong, nhom, day_san
from do_den import num_van

RAD = math.radians
CHAN = Vector((.95, -1.5, 0))                       # tâm chân ba
CAO = 1.285                                           # trục quang cách sàn
NGAM = Vector((.25, 1.9, 1.02))                      # ống kính hướng vào chỗ ngồi


def khung_may():
    """Ma trận máy quay: +X tới trước, +Y sang trái máy, +Z lên; gốc ở mặt ngàm."""
    g = Vector((CHAN.x, CHAN.y, CAO))
    f = (NGAM - g).normalized()
    y = Vector((0, 0, 1)).cross(f).normalized()
    z = f.cross(y)
    R = Matrix(((f.x, y.x, z.x, 0), (f.y, y.y, z.y, 0), (f.z, y.z, z.z, 0), (0, 0, 0, 1)))
    return Matrix.Translation(g + f * .070) @ R


def than(M):
    """Gọi mã máy quay cũ, đóng băng vát cạnh rồi gộp thành một lưới."""
    import mq_chung, mq_vat_lieu, mq_may
    mq_vat_lieu.xoa_kho()
    truoc = set(bpy.data.objects)
    goc = mq_may.dung_may()
    bpy.context.view_layer.update()
    moi = [o for o in bpy.data.objects if o not in truoc]
    dg = bpy.context.evaluated_depsgraph_get()
    chinh, nho = [], []
    vl, so = [], {}
    for o in moi:
        if o.type != 'MESH' or o.hide_render:
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        if not me.materials:
            me.materials.append(mq_vat_lieu.nhom_den())
        ds = []
        for m in me.materials:
            m = m or mq_vat_lieu.nhom_den()
            if m.name not in so:
                so[m.name] = len(vl)
                vl.append(m)
            ds.append(so[m.name])
        mi = np.zeros(len(me.polygons), np.int32)
        me.polygons.foreach_get('material_index', mi)
        me.polygons.foreach_set('material_index', np.asarray(ds)[mi])
        mat = o.matrix_world.copy()
        (nho if o.name.split('.')[0] in ('so', 'oc') else chinh).append((me, mat))
    for o in moi:
        bpy.data.objects.remove(o)
    for ten, L, x in (('may-than', chinh, True), ('may-chu', nho, False)):
        import bmesh
        bm = bmesh.new()
        for me, mat in L:
            t = bmesh.new(); t.from_mesh(me); t.transform(mat)
            tmp = bpy.data.meshes.new('_t'); t.to_mesh(tmp); t.free()
            bm.from_mesh(tmp); bpy.data.meshes.remove(tmp)
        me = bpy.data.meshes.new(ten); bm.to_mesh(me); bm.free()
        for m in vl:
            me.materials.append(m)
        dat(ten, me, None, M, xuat=x, tron=30)


def phu_kien(M):
    den, thep_, cs = V.son_toi('#121314', .82), V.nhom_xuoc('#8E8F8D', .28, 'x'), V.cao_su()
    son = V.sat_son('#191A1C', .38, .35, xuoc=.35)
    ds = []
    # hộp che sáng trước ống kính, lá che trên
    B = M @ Tr(.168, 0, 0)
    W, H, D = .150, .118, .070
    ho = [(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)]
    VV, FF = [], []
    lop = [(.0, .86, 0), (D, 1.0, 0), (D, .965, 0), (.004, .82, 0)]
    for x, k, _ in lop:
        for a, b in chu_nhat_bo(W * k, H * k, .010, 4):
            VV.append((x, a, b))
    n = len(VV) // len(lop)
    for j in range(len(lop) - 1):
        for i in range(n):
            FF.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    ds.append((luoi('hop', VV, FF), B, 0))
    ds.append((tien('vanh', vat([(.0565, -.012), (.064, -.012), (.066, .000), (.064, .008), (.0565, .008)], [0, .002, .002, .002, 0], 2), 40), B @ Ry(90), 1))
    ds.append((tam('la', [(-.070, 0), (.070, 0), (.082, .105), (-.082, .105)], .0022, .0006, 1), B @ Tr(D - .004, 0, H / 2 + .001) @ Rz(-90) @ Rx(14), 0))
    for s in (-1, 1):
        ds.append((tru(.0045, .012, 10), B @ Tr(D - .008, s * .060, H / 2 + .003) @ Rx(90 * s), 2))
    # bộ lấy nét: cầu bắt thanh 15 mm, hộp số, đĩa trắng ghi nét, bánh răng
    F = M @ Tr(.106, .0, -.085)
    ds.append((hop('cau', .022, .104, .026, .003, 2), F @ Tr(0, .012, -.013), 1))
    ds.append((hop('tay', .020, .020, .082, .003, 2), F @ Tr(0, .072, -.006), 1))
    ds.append((tru(.020, .012, 40, .001), F @ Tr(0, .058, .070) @ Rx(-90) @ Tr(0, 0, -.004), 1))
    ds.append((hop('so', .040, .034, .046, .005, 2), F @ Tr(0, .092, .044), 1))
    nm = []
    for i in range(30):
        nm.append((hop('kh', .0024, .0022, .0140, .0004, 1), Rz(12 * i) @ Tr(.0318, 0, .0110), 0))
    num = gop('num', [(tien('n', vat([(0, 0), (.0215, 0), (.0220, .006), (.0315, .008), (.0315, .027), (.0290, .030), (0, .030)], [0, .001, .001, .002, .002, .002, 0], 2), 40), Matrix(), 0)] + nm)
    ds.append((num, F @ Tr(0, .109, .066) @ Rx(-90), 1))
    ds.append((tien('dia', vat([(.0225, 0), (.0375, .0), (.0380, .003), (.0225, .0045)], [0, .0008, .0008, 0], 2), 48), F @ Tr(0, .110, .066) @ Rx(-90), 3))
    ds.append((tru(.0042, .028, 10), F @ Tr(0, .139, .066 + .022) @ Rx(-90), 1))
    # tay cầm lấy nét
    ds.append((ong('tay', [F @ Vector(p) for p in duong_cong([(0, .128, .066), (0, .150, .066), (0, .156, .060), (0, .156, .018)], 5)], .0042, 10), Matrix(), 2))
    ds.append((tien('cu', [(0, 0), (.0075, .002), (.0090, .010), (.0075, .020), (0, .022)], 16), F @ Tr(0, .156, .018) @ Rx(180), 1))
    dat('may-phu-kien', gop('may-phu-kien', ds), [den, son, thep_, V.giay('#E6E2D6', 0)], tron=35)
    # vạch bút trên đĩa trắng: chỉ trong hình
    vb = [(hop('v', .0006, .0100, .0004, 0), F @ Tr(0, .1132, .066) @ Rx(-90) @ Rz(a) @ Tr(0, .030, .0012), 0) for a in (12, 41, 58, 97, 140, 171)]
    dat('may-vach', gop('may-vach', vb), V.nhua('#1B2430', .5), xuat=False, tron=None)


def man_nho(M):
    """Màn hình 7 inch gắn tay cầm trên, quay về phía sau; tấm che nắng ba mặt."""
    P = M @ Vector((-.075, .128, .205))
    mat_ = Vector((.28, -2.95, 1.62))
    n = (mat_ - P).normalized()
    x = Vector((0, 0, 1)).cross(n).normalized()
    y = n.cross(x)
    S = Matrix(((x.x, y.x, n.x, P.x), (x.y, y.y, n.y, P.y), (x.z, y.z, n.z, P.z), (0, 0, 0, 1)))
    W, H = .184, .118
    den = V.nhua('#141517', .45)
    ds = [(tam('t', chu_nhat_bo(W, H, .009, 5), .026, .003, 2), S @ Tr(0, 0, -.026), 0),
          (tam('p', chu_nhat_bo(.092, .072, .004, 3), .020, .003, 2), S @ Tr(0, .004, -.045), 1)]
    for i in range(4):
        ds.append((tru(.0036, .0022, 12), S @ Tr(-.036 + .012 * i, -H / 2 + .0085, 0), 1))
    ds.append((tru(.0062, .005, 18), S @ Tr(.062, -H / 2 + .0095, -.001), 1))
    # tấm che: trên và hai bên
    ds.append((hop('c', W + .008, .0022, .062, .0006, 1), S @ Tr(0, H / 2 + .0035, -.012), 2))
    for s in (-1, 1):
        ds.append((tam('c', [(0, 0), (.062, 0), (.030, -.092), (0, -.092)], .0022, .0006, 1), S @ Tr(s * (W / 2 + .0035) - .0011, H / 2 + .003, -.012) @ Ry(-90) @ Rx(0), 2))
    dat('man-nho', gop('man-nho', ds), [den, V.sat_son('#25272A', .4, .3), V.vai_tho('#131415', .0012, .3)], tron=35)
    a, b = .155, .087
    ob = dat('man-nho-hinh', luoi('man-nho-hinh', [(-a / 2, -b / 2, 0), (a / 2, -b / 2, 0), (a / 2, b / 2, 0), (-a / 2, b / 2, 0)], [(0, 1, 2, 3)], uv=[(0, 0), (1, 0), (1, 1), (0, 1)]),
             V.man_xam(.36), S @ Tr(0, .006, .0010), loai='tv', tron=None)
    ob['den'] = 'den2'
    # tay đỡ khớp bi nối với ray trên tay cầm máy
    a0, b0 = M @ Vector((-.080, .006, .150)), S @ Vector((0, -.012, -.050))
    g = (a0 + b0) / 2 + Vector((-.012, 0, .020))
    ds = [(*ong_noi(a0, g, .0075, 14), 0), (*ong_noi(g, b0, .0075, 14), 0), (tien('kh', [(.017 * math.sin(t), -.017 * math.cos(t)) for t in np.linspace(0, math.pi, 13)], 20), Matrix.Translation(g), 0),
          (tien('kh', [(.0125 * math.sin(t), -.0125 * math.cos(t)) for t in np.linspace(0, math.pi, 11)], 16), Matrix.Translation(a0), 1), (tien('kh', [(.0125 * math.sin(t), -.0125 * math.cos(t)) for t in np.linspace(0, math.pi, 11)], 16), Matrix.Translation(b0), 1),
          (num_van(.8), Matrix.Translation(g) @ Rz(200) @ Ry(90) @ Tr(0, 0, .012), 0)]
    dat('man-nho-tay', gop('man-nho-tay', ds), [V.sat_son('#1A1B1D', .4, .3), V.nhom_xuoc('#8D8E8C', .3)], tron=40)
    # dây hình: từ lưng màn hình vòng xuống hông máy
    Q = [S @ Vector((.030, -.030, -.046)), S @ Vector((.045, -.090, -.070)), M @ Vector((-.150, .115, .060)), M @ Vector((-.178, .100, .000)), M @ Vector((-.150, .078, -.040))]
    dat('man-nho-day', ong('d', duong_cong(Q, 8), .0026, 8), V.cao_su('#121213', .5), tron=60)


def chan_ba(M):
    """Đầu dầu, bát đỡ, ba chân gỗ tần bì hai đoạn có đai khoá, vòng giằng sàn."""
    go = V.go_sang('#C09A68', '#8F6A40', .40, 'z')
    kl, den, cs = V.nhom_xuoc('#A3A39F', .30), V.sat_son('#1D1E20', .42, .3), V.cao_su()
    dau = CHAN + Vector((0, 0, 0))
    f = (M.to_3x3() @ Vector((1, 0, 0)))
    yaw = math.degrees(math.atan2(f.y, f.x)) - 90                 # hướng máy so với +Y
    zb = 1.030                                                     # mặt bát
    H = Tr(dau.x, dau.y, zb) @ Rz(yaw)
    zd = CAO - .104 - .003                                          # đáy đế máy
    ds = [(hop('tam', .064, .190, .016, .003, 2), M @ Tr(-.070, 0, -.104 - .0165) @ Rz(90), 0), (hop('tam2', .090, .130, .020, .004, 2), M @ Tr(-.070, 0, -.104 - .036) @ Rz(90), 1)]
    r = .052
    ds.append((tien('dau', vat([(0, .010), (.038, .010), (.046, .018), (.046, .048), (.036, .060), (0, .060)], [0, .004, .004, .006, .004, 0], 3), 40), H, 1))
    ds.append((tru(.034, .118, 36, .006), H @ Tr(-.059, 0, .074) @ Ry(90), 1))                      # trụ nghiêng nằm ngang
    for s in (-1, 1):
        ds.append((tien('nap', vat([(0, 0), (.028, 0), (.030, .004), (.024, .010), (0, .010)], [0, .002, .002, .002, 0], 2), 32), H @ Tr(s * .059, 0, .074) @ Ry(90 * s), 0))
    ds.append((num_van(1.2), H @ Tr(.046, 0, .030) @ Ry(90), 1))
    # tay lái: thanh dài chúc về sau bên phải
    a, b = H @ Vector((.062, -.030, .078)), H @ Vector((.205, -.440, -.060))
    ds.append((*ong_noi(a, b, .0085, 14), 0))
    dd = (b - a).normalized()
    ds.append((tien('cam', vat([(0, 0), (.0145, 0), (.0165, .010), (.0150, .060), (.0165, .115), (.0120, .122), (0, .122)], [0, .003, .004, .02, .004, .003, 0], 3), 20), Matrix.Translation(b - dd * .115) @ huong(dd), 3))
    ds.append((tru(.016, .024, 18, .003), H @ Tr(.056, -.028, .078) @ Ry(90), 1))
    # bát và vai chân
    ds.append((tien('bat', vat([(0, -.060), (.030, -.060), (.050, -.030), (.066, -.012), (.070, .004), (.062, .010), (0, .010)], [0, .006, .010, .006, .004, .003, 0], 3), 40), H, 0))
    ds.append((num_van(1.3), H @ Tr(0, 0, -.058) @ Rx(180), 1))
    go_ = []
    for i in range(3):
        g = 90 + 120 * i                                               # một chân về phía trước
        A = H @ Rz(g)
        p, q = A @ Vector((.062, 0, -.020)), Vector((0, 0, 0))
        c = A @ Vector((.545, 0, 0))
        q = Vector((c.x, c.y, .030))
        d = q - p
        L = d.length
        d.normalize()
        ngang = Vector((-d.y, d.x, 0)).normalized()
        u = ngang.cross(d)
        def diem(t, s=0., w=0.):
            return p + d * t + ngang * s + u * w
        def thanh(t0, t1, s, r_):
            return tru(r_, (t1 - t0), 14, .002), tu_toi(diem(t0, s), diem(t1, s))
        ds.append((hop('vai', .040, .070, .058, .006, 2), Matrix.Translation(p + d * -.010) @ huong(d, 'X'), 0))
        for s in (-.0215, .0215):                                      # hai thanh gỗ song song đoạn trên
            go_.append((*thanh(.045, L * .60, s, .0125), 0))
        go_.append((*thanh(L * .30, L - .040, 0, .0135), 0))            # thanh đơn đoạn dưới
        def khung_ngang(t, w, h, day):                                 # đai kim loại
            x_, z_ = ngang, d
            y_ = z_.cross(x_)
            o_ = diem(t)
            return hop('dai', w, h, day, .004, 2), Matrix(((x_.x, y_.x, z_.x, o_.x), (x_.y, y_.y, z_.y, o_.y), (x_.z, y_.z, z_.z, o_.z), (0, 0, 0, 1)))
        ds.append((*khung_ngang(.040, .072, .032, .026), 0))
        ds.append((*khung_ngang(L * .285, .074, .034, .030), 0))
        ds.append((*khung_ngang(L * .595, .076, .036, .040), 0))
        o_ = diem(L * .615) + u * (-.018 if u.z > 0 else .018)
        ds.append((num_van(1.2), Matrix.Translation(diem(L * .61, .038)) @ huong(ngang), 1))
        ds.append((tien('mui', vat([(0, 0), (.0165, 0), (.0165, .046), (.012, .056), (.006, .070), (0, .078)], [0, .002, .003, .002, .002, 0], 2), 16), tu_toi(diem(L - .048), diem(L)), 0))
        ds.append((tien('de', vat([(0, 0), (.030, 0), (.032, .008), (.022, .020), (0, .024)], [0, .003, .004, .004, 0], 2), 24), Matrix.Translation(Vector((c.x, c.y, .0002))), 2))
        # tay giằng sàn từ tâm ra chân
        ds.append((*ong_noi((dau.x, dau.y, .058), (dau.x + (c.x - dau.x) * .94, dau.y + (c.y - dau.y) * .94, .040), .0075, 12), 0))
    ds.append((tien('tam', vat([(0, .045), (.030, .045), (.034, .052), (.034, .066), (.028, .072), (0, .072)], [0, .003, .003, .003, .003, 0], 2), 24), Tr(dau.x, dau.y, 0), 1))
    dat('chan-ba-kl', gop('chan-ba-kl', ds), [kl, den, cs, V.cao_su('#1B1B1C', .55)], tron=38)
    # mỗi thanh gỗ một vật để vân chạy dọc thân
    for i, (m, A, _) in enumerate(go_):
        dat(f'chan-ba-go-{i}', m, go, A, tron=40)


def may_quay():
    nhom('may-quay')
    M = khung_may()
    than(M)
    phu_kien(M)
    man_nho(M)
    chan_ba(M)
    # dây nguồn từ hông máy thả xuống sàn, chạy về nẹp
    Q = [M @ Vector((-.190, -.060, -.030)), M @ Vector((-.255, -.090, -.090)), Vector((1.10, -1.86, .62)), Vector((1.12, -1.92, .16)), Vector((1.20, -1.90, .0062)), Vector((1.36, -1.66, .0062)), Vector((1.60, -1.36, .0062)), Vector((1.92, -1.16, .0062))]
    dat('may-day', ong('may-day', nam_san(duong_cong(Q, 9), .0042), .0042, 8), V.cao_su('#131314', .5), tron=60)
