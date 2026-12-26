# -*- coding: utf-8 -*-
"""Cảnh kệ đồ nghề TRIEU HY MEDIA: phòng, kệ, nắng qua song cửa, tám trạm. Mọi khối dựng bằng mã."""
import bpy, bmesh, math, random, os
import numpy as np
from mathutils import Vector, Matrix, Euler
from cong_cu import *
import vat_lieu as V

ZK = 0.95            # mặt trên kệ
RAD = math.radians
NANG_AZ, NANG_CAO = 47.0, 33.0        # nắng từ trái: phương vị so với pháp tuyến tường, độ cao
D_NANG = Vector((math.sin(RAD(NANG_AZ)) * math.cos(RAD(NANG_CAO)), math.cos(RAD(NANG_AZ)) * math.cos(RAD(NANG_CAO)), -math.sin(RAD(NANG_CAO))))


def Rx(a): return Matrix.Rotation(RAD(a), 4, 'X')
def Ry(a): return Matrix.Rotation(RAD(a), 4, 'Y')
def Rz(a): return Matrix.Rotation(RAD(a), 4, 'Z')
def Tr(x, y, z): return Matrix.Translation((x, y, z))


def tua(x, y, nghieng, xoay=0, w=0, z=ZK, lech=0):
    """Tấm phẳng (gốc giữa cạnh đáy, XY, mặt trước +Z) dựng tựa tường: ngả về tường 'nghieng' độ, xoay trong mặt phẳng tấm."""
    return Tr(x, y, z + abs(math.sin(RAD(xoay))) * w / 2) @ Rz(lech) @ Rx(90 - nghieng) @ Rz(xoay)


def thuoc_tinh(me, ten, gia, kieu='FLOAT'):
    a = me.attributes.new(ten, kieu, 'POINT')
    g = np.asarray(gia, np.float32).ravel()
    a.data.foreach_set('value' if kieu == 'FLOAT' else 'vector', g)


def tam_anh(ten, w, h, day=.0016, r=.0004, day_o_day=True):
    """Tấm bìa có hình ở mặt trước (chất 0), cạnh và lưng (chất 1). Gốc giữa cạnh đáy, mặt trước ở z=0."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * w, (v.co.y + .5) * h, (v.co.z - .5) * day))
    if r:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(r, day * .4), segments=1, affect='EDGES')
    uv = bm.loops.layers.uv.new('UV')
    bm.normal_update()
    for f in bm.faces:
        f.material_index = 0 if f.normal.z > .9 else 1
        for l in f.loops:
            l[uv].uv = (l.vert.co.x / w + .5, l.vert.co.y / h)
    return tu_bm(ten, bm)


# ================================================================= phòng
def phong():
    TRAM_HIEN[0] = None
    q = lambda ten, P: luoi(ten, P, [(0, 1, 2, 3)])
    dat('tuong', q('tuong', [(-2, 0, 0), (17, 0, 0), (17, 0, 3.4), (-2, 0, 3.4)]), V.tuong_vua(), tron=None)
    dat('tuong-trai', q('tuong-trai', [(-2, -6, 0), (-2, 0, 0), (-2, 0, 3.4), (-2, -6, 3.4)]), V.tuong_vua(), tron=None)
    dat('tuong-phai', q('tuong-phai', [(17, 0, 0), (17, -6, 0), (17, -6, 3.4), (17, 0, 3.4)]), V.tuong_vua(), tron=None)
    dat('san', q('san', [(-2, -6, 0), (17, -6, 0), (17, 0, 0), (-2, 0, 0)]), V.san_xuong_ca(), tron=None)
    dat('tran', q('tran', [(-2, 0, 3.4), (17, 0, 3.4), (17, -6, 3.4), (-2, -6, 3.4)]), V.son_tuong('#EFEBE1', .8), tron=None)
    for ten in ('tran', 'tuong-trai'):              # nắng đi qua hai mặt này (cửa sổ nằm ngoài khung hình)
        bpy.data.objects[ten].visible_shadow = False
    # len chân tường
    ho = vat([(0, 0), (-.017, 0), (-.017, .105), (-.012, .118), (0, .118)], [0, .001, .004, .004, 0], 3)
    P = [Vector((-2, y, z)) for y, z in ho] + [Vector((17, y, z)) for y, z in ho]
    n = len(ho)
    dat('len-chan', luoi('len-chan', P, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]), V.son_tuong('#EAE5D9', .4))
    ho2 = [(17 - 0, y) for y, z in ho]


def ke():
    """Kệ óc chó ghép từ các thanh, cạnh trước bo 4 mm; ke sắt đen mỗi mét hai chiếc."""
    rs = random.Random(12)
    x0, x1, y0, y1, z0, z1 = -1.5, 16.5, -.44, 0.0, ZK - .06, ZK
    rong = [.118, .104, .112, .106]
    VV, FF, TT = [], [], []
    y = y0
    for h, b in enumerate(rong):
        yb = y + b
        r1 = .0042 if h == 0 else .0005
        ho = vat([(yb, z1), (y, z1), (y, z0), (yb, z0)], [0, r1, r1 * .8, 0], 4 if h == 0 else 1)
        ho = [(yb, z1), (yb - .0005 if h < 3 else yb, z1)] + ho[1:-1] + [(yb - .0005 if h < 3 else yb, z0), (yb, z0)] if False else ho
        x = x0
        while x < x1 - 1e-6:
            L = rs.uniform(1.75, 2.75)
            xe = x1 if x + L > x1 - .7 else x + L
            goc = len(VV)
            n = len(ho)
            t = (rs.random(), rs.random(), rs.random())
            for xx in (x, xe):
                for a, c in ho:
                    VV.append((xx, a, c))
                    TT.append(t)
            for i in range(n - 1):
                FF.append((goc + i, goc + n + i, goc + n + i + 1, goc + i + 1))
            if x == x0:
                FF.append(tuple(goc + i for i in range(n)))
            if xe == x1:
                FF.append(tuple(goc + n + i for i in reversed(range(n))))
            x = xe
        y = yb
    me = luoi('ke', VV, FF)
    thuoc_tinh(me, 'thanh', TT, 'FLOAT_VECTOR')
    dat('ke', me, V.go_oc_cho(), tron=40)
    # ke sắt: thanh dẹt 38 x 6 mm, có thanh chống chéo và hai bu lông
    ds = [(hop('a', .038, .345, .006, .0012), Tr(0, -.1785, ZK - .066), None),
          (hop('b', .038, .006, .345, .0012), Tr(0, -.0032, ZK - .411), None)]
    a, b = Vector((0, -.285, ZK - .069)), Vector((0, -.008, ZK - .345))
    d = (b - a)
    ds.append((hop('c', .026, .006, d.length, .0010), Matrix.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), None))
    bl = tien('bl', vat([(.0, .0045), (.0055, .0042), (.0088, .0014), (.0088, 0)], [0, .002, .001, 0], 2), 16)
    for z in (ZK - .385, ZK - .11):
        ds.append((bl, Tr(0, -.0062, z) @ Rx(90), None))
    dem_ = tien('dem', [(0, .0012), (.0125, .0012), (.0125, 0)], 18)
    for z in (ZK - .385, ZK - .11):
        ds.append((dem_, Tr(0, -.0062, z) @ Rx(90), None))
    me = gop('ke-sat', ds)
    for i in range(18):
        x = -1.0 + .5 + i * 1.0 - .02
        if x < 16.4:
            ob = dat(f'ke-sat-{i:02d}', me, V.sat_den() if i == 0 else None, Tr(x, 0, 0), tron=40 if i == 0 else None)


# ================================================================= ánh sáng
CUA = {  # mỗi trạm một khuôn nắng: (tâm x so với trạm, đáy z, rộng, cao, độ xiên cạnh trên dưới, số song, thanh ngang, dịch)
    -1: (.55, .42, 1.10, 1.50, -13, 7, (.36, .70)),
    0: (.60, .36, 1.42, 1.62, -15, 9, (.34, .68)),
    1: (.68, .40, 1.30, 1.52, -12, 8, (.38, .72)),
    2: (.57, .34, 1.48, 1.60, -16, 10, (.33, .66)),
    3: (.66, .42, 1.36, 1.55, -13, 8, (.40, .74)),
    4: (.62, .36, 1.50, 1.66, -14, 9, (.35, .69)),
    5: (.70, .38, 1.28, 1.56, -15, 8, (.36, .70)),
    6: (.58, .35, 1.44, 1.62, -12, 9, (.32, .67)),
    7: (.65, .40, 1.38, 1.58, -14, 9, (.37, .71)),
}


def song_cua(Y=-1.1):
    """Tấm chắn nắng có khung cửa sổ và song: thiết kế trên mặt tường rồi trượt ngược theo tia nắng về mặt phẳng Y.
    Chỉ chắn nắng, máy quay và ánh hắt không thấy, không xuất khối."""
    ds = []
    X0, X1, Z0, Z1 = -14., 22., -6., 8.
    VV, FF = [], []
    def tg(P):
        g = len(VV)
        for x, z in P:
            t = -Y / D_NANG.y                      # từ mặt tường lùi về mặt phẳng Y
            VV.append((x - D_NANG.x * t, Y, z - D_NANG.z * t))
        FF.append(tuple(range(g, g + len(P))))
    cu = [(2 * k + c[0], *c[1:]) for k, c in CUA.items()]
    truoc = X0
    for cx, z0, w, h, xi, ns, ng in sorted(cu):
        a, b = cx - w / 2, cx + w / 2
        s = math.tan(RAD(xi))
        zd = lambda x: z0 + (x - cx) * s           # cạnh đáy xiên
        zt = lambda x: z0 + h + (x - cx) * s
        tg([(truoc, Z0), (a, Z0), (a, Z1), (truoc, Z1)])
        tg([(a, Z0), (b, Z0), (b, zd(b)), (a, zd(a))])
        tg([(a, zt(a)), (b, zt(b)), (b, Z1), (a, Z1)])
        # khung giữa và song đứng
        dut = .052
        tg([(cx - dut / 2, zd(cx - dut / 2)), (cx + dut / 2, zd(cx + dut / 2)), (cx + dut / 2, zt(cx + dut / 2)), (cx - dut / 2, zt(cx - dut / 2))])
        for i in range(1, ns + 1):
            x = a + w * i / (ns + 1)
            if abs(x - cx) < .05:
                continue
            r = .0112
            tg([(x - r, zd(x)), (x + r, zd(x)), (x + r, zt(x)), (x - r, zt(x))])
        for t in ng:
            r = .017
            tg([(a, zd(a) + h * t - r), (b, zd(b) + h * t - r), (b, zd(b) + h * t + r), (a, zd(a) + h * t + r)])
        truoc = b
    tg([(truoc, Z0), (X1, Z0), (X1, Z1), (truoc, Z1)])
    ob = dat('song-cua', luoi('song-cua', VV, FF), V.sat_den(), nhom='chan', xuat=False, tron=None)
    # cành cây ngoài cửa: xa hơn nên bóng nhoè hơn, mỗi trạm một dáng
    VL, FL = [], []
    rs = random.Random(21)
    def chieu(x, z, Yl):
        t = -Yl / D_NANG.y
        return (x - D_NANG.x * t, Yl, z - D_NANG.z * t)
    for k, (x0, z0, x1, z1, so, dai) in {1: (1.44, 1.42, .82, 1.60, 13, .165), 3: (-.04, 1.66, .50, 1.86, 11, .150), 4: (1.46, 1.24, .98, 1.66, 12, .160), 6: (1.40, 1.20, .86, 1.60, 12, .170), 7: (-.06, 1.56, .44, 1.84, 11, .150)}.items():
        Yl = -1.7
        a, b = Vector((2 * k + x0, z0)), Vector((2 * k + x1, z1))
        d = b - a
        ng = Vector((-d.y, d.x)).normalized()
        cong = lambda u: a + d * u + ng * (.07 * math.sin(math.pi * u))
        for i in range(10):                            # cành
            p, q = cong(i / 10), cong((i + 1) / 10)
            w = .005 * (1 - .06 * i)
            g = len(VL)
            VL += [chieu(p.x + ng.x * w, p.y + ng.y * w, Yl), chieu(q.x + ng.x * w, q.y + ng.y * w, Yl), chieu(q.x - ng.x * w, q.y - ng.y * w, Yl), chieu(p.x - ng.x * w, p.y - ng.y * w, Yl)]
            FL.append((g, g + 1, g + 2, g + 3))
        for i in range(so):                            # lá mọc so le hai bên, chúc xuống
            u = .12 + .88 * i / (so - 1)
            p = cong(u)
            h = math.atan2(d.y, d.x) + (1 if i % 2 else -1) * rs.uniform(.55, 1.15) * (1 - .5 * (u > .97))
            e = Vector((math.cos(h), math.sin(h) - .35)).normalized()
            f = Vector((-e.y, e.x))
            L = dai * rs.uniform(.75, 1.15)
            W = L * rs.uniform(.27, .38)
            g = len(VL)
            n = 7
            for j in range(n + 1):
                t = j / n
                c = p + e * (L * t) + Vector((0, -.18 * L * t * t))
                VL.append(chieu(c.x + f.x * W / 2 * math.sin(math.pi * t ** .8), c.y + f.y * W / 2 * math.sin(math.pi * t ** .8), Yl))
            for j in range(n, -1, -1):
                t = j / n
                c = p + e * (L * t) + Vector((0, -.18 * L * t * t))
                VL.append(chieu(c.x - f.x * W / 2 * math.sin(math.pi * t ** .8), c.y - f.y * W / 2 * math.sin(math.pi * t ** .8), Yl))
            for j in range(n):
                FL.append((g + j, g + j + 1, g + 2 * n - j, g + 2 * n + 1 - j))
    la_ = dat('canh-ngoai', luoi('canh-ngoai', VL, FL), V.sat_den(), nhom='chan', xuat=False, tron=None)
    for o in (ob, la_):
        for k in ('camera', 'diffuse', 'glossy', 'transmission', 'volume_scatter'):
            setattr(o, 'visible_' + k, False)
    return [ob, la_]


def anh_sang(manh_nang=6.9, manh_troi=1.0, moi=.32):
    TRAM_HIEN[0] = None
    chan = song_cua()
    # nắng
    L = bpy.data.lights.new('nang', 'SUN')
    L.energy = manh_nang
    L.angle = RAD(.62)
    L.color = (1.0, .945, .885)
    o = bpy.data.objects.new('nang', L)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = D_NANG.to_track_quat('-Z', 'Y')
    bo_suu_tap('den').objects.link(o)
    # trời dịu: dải cửa sổ dài phía sau máy
    loai = bpy.data.collections.new('khong-chan')       # tấm chắn nắng không cản ánh trời
    for c in chan:
        loai.objects.link(c)
    for c in loai.collection_objects:
        c.light_linking.link_state = 'EXCLUDE'
    def den(ten, x, y, z, w, h, huong, watt, mau):
        A = bpy.data.lights.new(ten, 'AREA')
        A.shape = 'RECTANGLE'
        A.size, A.size_y = w, h
        A.energy = watt * w * h
        A.color = mau
        q = bpy.data.objects.new(ten, A)
        q.location = (x, y, z)
        q.rotation_mode = 'QUATERNION'
        q.rotation_quaternion = Vector(huong).to_track_quat('-Z', 'Y')
        bo_suu_tap('den').objects.link(q)
        q.light_linking.blocker_collection = loai
        return q
    den('troi', 7.5, -5.2, 2.05, 21, 2.1, (0, 1, -.12), 11.5 * manh_troi, (.82, .885, .94))
    # khung cửa sổ sau máy: chỉ hiện trong phản chiếu bóng
    bm = []
    for i in range(20):
        bm.append((hop('k', .09, .03, 2.3, 0), Tr(-2.6 + i * 1.06, -5.1, .95), None))
    for z in (.98, 1.72, 2.42, 3.1):
        bm.append((hop('k', 21.5, .03, .05, 0), Tr(7.5, -5.1, z), None))
    k = dat('khung-sau', gop('khung-sau', bm), V.son_tuong('#3A342C', .8), nhom='chan', xuat=False, tron=None)
    for a in ('camera', 'diffuse', 'transmission', 'volume_scatter', 'shadow'):
        setattr(k, 'visible_' + a, False)
    w = bpy.data.worlds.new('the-gioi')
    bpy.context.scene.world = w
    w.use_nodes = True
    n = w.node_tree
    n.nodes['Background'].inputs[0].default_value = (.93, .885, .82, 1)
    n.nodes['Background'].inputs[1].default_value = moi
    toi = n.nodes.new('ShaderNodeBackground')              # trong phản chiếu: gian phòng tối hơn để kim loại có tương phản
    toi.inputs[0].default_value = (.80, .74, .66, 1)
    toi.inputs[1].default_value = moi * .30
    lp, mx = n.nodes.new('ShaderNodeLightPath'), n.nodes.new('ShaderNodeMixShader')
    n.links.new(lp.outputs['Is Glossy Ray'], mx.inputs[0])
    n.links.new(n.nodes['Background'].outputs[0], mx.inputs[1])
    n.links.new(toi.outputs[0], mx.inputs[2])
    n.links.new(mx.outputs[0], n.nodes['World Output'].inputs[0])
    w.cycles.sampling_method = 'NONE'


# ================================================================= trạm 0: bản phân cảnh, ống ngắm, bút chì
def but_chi(ten, M, mau='#123A32', dai=.176):
    r = .0036
    lg = [(math.cos(RAD(60 * i + 30)), math.sin(RAD(60 * i + 30))) for i in range(6)]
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
    return dat(ten, me, [V.son_bong(mau, .28, coat=.4), V.go_sang('#D9B384', '#B98B58', .6), V.son_bong('#2B2A2A', .35)], M, tron=20)


def ong_ngam(ten, M):
    """Ống ngắm khung hình của đạo diễn: đồng thau cũ, thân bọc da, hai vòng khía, vòng khắc tiêu cự, loa kính trước."""
    ho = [(0, .1350), (.0118, .1350), (.0126, .1384), (.0168, .1390), (.0190, .1372), (.0196, .1240), (.0186, .1212),       # mắt ngắm cao su
          (.0200, .1206), (.0206, .1196), (.0206, .1160), (.0192, .1150), (.0192, .1138),                                   # khoen mắt ngắm
          (.0236, .1130), (.0243, .1120), (.0243, .1040), (.0236, .1030), (.0214, .1022),                                   # vòng khía chỉnh nét
          (.0214, .1012), (.0232, .1006), (.0236, .0998), (.0236, .0978), (.0230, .0970), (.0221, .0966),                   # gờ trên thân
          (.0221, .0664), (.0230, .0660), (.0236, .0652), (.0236, .0632), (.0230, .0624), (.0222, .0620),                   # da bọc, gờ dưới
          (.0222, .0610), (.0244, .0600), (.0248, .0592), (.0248, .0478), (.0244, .0470), (.0232, .0462), (.0232, .0452),   # vòng khắc
          (.0268, .0444), (.0276, .0434), (.0276, .0286), (.0268, .0276), (.0240, .0268), (.0240, .0246),                   # vòng khía zoom
          (.0262, .0216), (.0318, .0136), (.0326, .0118), (.0326, .0030), (.0318, .0006), (.0300, 0), (.0292, .0012), (.0288, .0120), (0, .0140)]
    R = [0] + [.0008] * (len(ho) - 4) + [0, 0, 0]
    pr = vat(ho, R, 2)
    ch = []                                               # 0 đồng, 1 cao su, 2 kính, 4 da
    for (r1, z1), (r2, z2) in zip(pr, pr[1:]):
        z, r = (z1 + z2) / 2, (r1 + r2) / 2
        ch.append(2 if (z > .1348 and r < .0119 and abs(z1 - z2) < 1e-5) or (z < .0142 and r < .0288 and abs(r1 - r2) > .01) else 1 if z > .1211 else 4 if .0665 < z < .0965 and r < .0223 else 0)
    ds = [(tien('than', pr, 72, chat=ch), Matrix(), None)]
    nho_ = []
    for so, r, z, cao in ((56, .0276, .0290, .0140), (48, .0243, .1044, .0072)):
        g = hop('g', .0013, .0016, cao, .0003, 1)
        for i in range(so):
            nho_.append((g, Rz(i * 360 / so) @ Tr(r, 0, z), 0))
    for z in (.1212, .0471):                             # rãnh sẫm giữa các vòng
        nho_.append((tien('ranh', [(.0193, z), (.0193, z + .0004)], 48), Matrix(), 3))
    quai = ong('quai', [(.0232, 0, .1002), (.0280, 0, .1012), (.0294, 0, .0990), (.0280, 0, .0968), (.0232, 0, .0976)], .0012, 8)
    vong = ong('vong', [(.0294 + .0062 * math.cos(t), .0062 * math.sin(t), .0952 - .0035 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)], .0008, 6, kin=True)
    nho_ += [(quai, Matrix(), 0), (vong, Matrix(), 0)]
    # đường chỉ khâu của lớp da
    for i in range(14):
        nho_.append((hop('chi', .0005, .0006, .0014, 0), Rz(118) @ Tr(.0222, .0012, .0676 + i * .0021), 5))
    vl = [V.dong_thau(), V.cao_su('#1A1817', .55), V.son_bong('#0A1013', .03, coat=.6), V.son_bong('#1E160E', .6), V.da_thuoc(), V.vai('#A98F63', .8, 300)]
    ob = dat(ten, gop(ten, ds), vl, M, tron=30)
    dat(ten + '-khia', gop(ten + '-khia', nho_), vl, M, tron=30, xuat=False)          # nét dưới 4 mm: chỉ nằm trong hình
    # vạch khắc tiêu cự: chỉ nằm trong hình
    kc = []
    for i in range(40):
        dai_ = .0062 if i % 5 == 0 else .0034
        kc.append((hop('v', .00025, .00045, dai_, 0), Rz(i * 9) @ Tr(.02478, 0, .0495), 0))
        if i % 5 == 0:
            for j, b in enumerate((.0011, -.0011)):
                kc.append((hop('v', .00025, .0012, .0022, 0), Rz(i * 9 + (2.6 if j else -2.6)) @ Tr(.02478, 0, .0562), 0))
    dat(ten + '-khac', gop(ten + '-khac', kc), V.son_bong('#20160D', .6), M, tron=None, xuat=False)
    return ob


def day(ten, P, r, vl, M=None, n=8, k=10, xuat=True, kin=False):
    return dat(ten, ong(ten, duong_cong(P, k, kin), r, n, kin), vl, M, xuat=xuat, tron=60)


def dai_day(ten, P, w, t, vl, ngang=None, k=8, M=None):
    """Dây dẹt rộng w dày t đi theo đường P. ngang: hướng bề rộng, bỏ trống thì nằm ngang theo mặt đất."""
    P = duong_cong(P, k)
    td = [(-.5, -.28), (-.5, .28), (-.43, .5), (.43, .5), (.5, .28), (.5, -.28), (.43, -.5), (-.43, -.5)]
    VV, FF, cu = [], [], None
    for i, p in enumerate(P):
        T = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        b = (ngang - T * ngang.dot(T)) if ngang is not None else T.cross(Vector((0, 0, 1)))
        if b.length < .12 and cu is not None:
            b = cu.copy()
        b.normalize()
        if cu is not None and b.dot(cu) < 0:
            b = -b
        cu = b
        m = b.cross(T)
        for a, c in td:
            VV.append(p + b * (a * w) + m * (c * t))
    n = len(td)
    for i in range(len(P) - 1):
        for j in range(n):
            FF.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    FF.append(tuple(reversed(range(n))))
    FF.append(tuple((len(P) - 1) * n + j for j in range(n)))
    return dat(ten, luoi(ten, VV, FF), vl, M, tron=50)


def tram0(X):
    B = [V.giay_in('bang-3.png'), V.giay('#D8D2C4', 0), V.giay_in('bang-1.png'), V.giay_in('bang-2.png')]
    # tờ lớn A2 phía sau, tờ A3 vẽ khung lớn phía trước, một tờ A3 nữa ló ra
    dat('bang-a2', tam_anh('bang-a2', .594, .42, .0022), [B[0], B[1]], tua(X + .335, -.100, 13.2, 1.2, .594), tron=20)
    dat('bang-a3', tam_anh('bang-a3', .42, .297, .0020), [B[3], B[1]], tua(X + .632, -.1060, 14.5, 5.2, .42), tron=20)
    dat('bang-a3b', tam_anh('bang-a3b', .42, .297, .0020), [B[2], B[1]], tua(X + .575, -.1207, 16.5, -3.4, .42), tron=20)
    # tập tờ rời nằm trên kệ
    rs = random.Random(3)
    g = V.giay('#EFE9DB', .05)
    z = ZK
    for i in range(9):
        w, h = .297, .21
        t = .0011 if i < 8 else .0004
        me = hop(f'to-{i}', w, h, t, 0)
        a = rs.uniform(-7, 7) + (i - 4) * 1.1
        M = Tr(X + .205 + rs.uniform(-.013, .013), -.292 + rs.uniform(-.012, .012), z) @ Rz(a)
        if i == 8:
            f = lambda u, v: .0004 + .0075 * max(0, (u - .78) / .22) ** 2 * max(0, (.45 - v) / .45) ** 1.5 + .003 * max(0, (.12 - u) / .12) ** 2
            me = to_giay('to-tren', w, h, 18, 12, f)
            dat('to-tren', me, V.giay_in('bang-5.png', .05), M, tron=60)
        else:
            dat(f'to-{i}', me, g, M, tron=None)
        z += t + .00012
    zp = z + .0006
    ong_ngam('ong-ngam', Tr(X + .150, -.285, zp) @ Rz(-52))
    # dây da dẹt từ khoen rủ xuống mặt giấy rồi vòng lại
    a = Vector((X + .150, -.285, zp)) + Rz(-52) @ Vector((.0322, 0, .0912))
    P = [(.188, -.320, .056), (.206, -.323, .013), (.232, -.314, .0012), (.268, -.292, .0012), (.289, -.260, .0012), (.268, -.234, .0012), (.228, -.238, .0012), (.198, -.224, .0012)]
    dai_day('day-da', [a] + [Vector((X + x, y, zp + h)) for x, y, h in P], .0085, .0018, V.da_thuoc('#4B3020', .5), k=9)
    but_chi('but-1', Tr(X + .205, -.352, z + .0040) @ Rz(17) @ Rx(12), '#123A32')
    but_chi('but-2', Tr(X + .545, -.262, ZK + .0036) @ Rz(-9) @ Rx(4), '#C6572B', .150)


# ================================================================= trạm 1: loa tay đạo diễn
def tram1(X):
    L, Rb, rm = .52, .142, .030
    n = 96
    # hồ sơ (r theo trục t từ miệng nói 0 tới miệng loa L)
    def r(t):
        u = t / L
        return rm + (Rb - rm) * (.80 * u + .20 * u ** 5)
    ts = list(np.linspace(0.03, L - .03, 20)) + [L - .022, L - .015, L - .009, L - .004, L]
    ngoai = [(r(t), t) for t in ts]
    trong = [(r(t) - .0011, t) for t in reversed(ts)]
    vien = [(Rb + .0044 * math.sin(a), L + .0010 - .0044 * math.cos(a) + .0035) for a in np.linspace(.35, 2 * math.pi - .35, 14)]
    ho = ngoai + vien + trong
    ch = []
    no = len(ngoai)
    for i in range(len(ho) - 1):
        z = (ho[i][1] + ho[i + 1][1]) / 2
        if i < no - 1:
            ch.append(1 if z > L - .024 or .118 < z < .128 or .1335 < z < .1365 else 0)
        elif i < no + 14:
            ch.append(1)
        else:
            ch.append(2)
    # chia thêm vòng ở mép các dải màu cam để đường viền sắc
    moc = [.118, .128, .1335, .1365, L - .024]
    ts2 = sorted(set([round(t, 5) for t in ts] + moc))
    ngoai = [(r(t), t) for t in ts2]
    trong = [(r(t) - .0011, t) for t in reversed(ts2)]
    ho = ngoai + vien + trong
    no = len(ngoai)
    ch = []
    for i in range(len(ho) - 1):
        z = (ho[i][1] + ho[i + 1][1]) / 2
        ch.append((1 if z > L - .024 or .118 < z < .128 or .1335 < z < .1365 else 0) if i < no - 1 else 1 if i < no + 14 else 2)
    than = tien('loa', ho, n, chat=ch)
    # chỗ sứt men quanh miệng loa và vài vết ở thân
    co = np.empty(len(than.vertices) * 3, np.float32)
    than.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    g = np.degrees(np.arctan2(co[:, 1], co[:, 0])) % 360
    s = np.zeros(len(co), np.float32)
    for a0, b, tz, m in ((262, 7, L + .004, .80), (283, 4, L - .003, .70), (118, 8, L + .003, .78), (40, 5, L + .004, .74), (196, 4, L + .003, .70), (330, 5, L + .004, .72), (72, 3, L - .006, .62), (300, 5, L - .012, .52), (330, 3, .20, .50), (24, 4, .335, .46)):
        da = np.abs((g - a0 + 180) % 360 - 180) / b
        dz = np.abs(co[:, 2] - tz) / .010
        s = np.maximum(s, m * np.exp(-(da ** 2 + dz ** 2)))
    thuoc_tinh(than, 'sut', s)
    # miệng nói loe, vành cam
    ng = vat([(.0255, .0305), (.0268, .012), (.044, .0015), (.0475, .0022), (.0480, .0052), (.0445, .0062), (.0300, .0165), (.0297, .0325)], [0, .004, .004, .0016, .0016, .002, .005, 0], 3)
    mieng = tien('mieng', ng, 48, chat=[1 if q[0] > .0415 else 0 for q in ng[1:]])
    thuoc_tinh(mieng, 'sut', [.0] * len(mieng.vertices))
    # mối gấp dọc thân
    P = [(r(t) + .0006, 0, t) for t in np.linspace(.034, L - .026, 24)]
    moi = ong('moi', P, 1.0, tiet=[(.0010 * a, .0034 * b) for a, b in ((-1, -1), (1, -.8), (1, .8), (-1, 1))])
    # quai thép cong tán đinh, đặt ở đỉnh khi loa nằm; hai chân nằm sát theo độ dốc của thân
    ta, tb = .205, .365
    ra, rb = r(ta), r(tb)
    chan = lambda t: (r(t) + .0009, 0, t)                 # đường giữa bản thép dày 2,8 mm, mặt dưới ăn vào thân nửa mm
    Q = [chan(ta - .026), chan(ta - .015), chan(ta - .004), (ra + .011, 0, ta + .004), (ra + .043, 0, ta + .016), (ra + .054, 0, ta + .046), (rb + .042, 0, tb - .044), (rb + .036, 0, tb - .014), (rb + .012, 0, tb - .003), chan(tb + .005), chan(tb + .016), chan(tb + .027)]
    quai = ong('quai', duong_cong(Q, 7), 1.0, tiet=[(.0014 * a, .0105 * b) for a, b in ((-1, -.85), (-.4, -1), (.4, -1), (1, -.85), (1, .85), (.4, 1), (-.4, 1), (-1, .85))])
    dinh = tien('dinh', vat([(0, .0030), (.0034, .0026), (.0050, 0)], [0, .002, 0], 3), 14)
    ds = [(than, Matrix(), None), (mieng, Matrix(), None), (moi, Rz(0), 0), (quai, Rz(-90), 0)]
    for t in (ta - .015, tb + .016):
        doc = math.degrees(math.atan((r(t + .002) - r(t - .002)) / .004))
        ds.append((dinh, Rz(-90) @ Tr(r(t) + .0020, 0, t) @ Ry(90 + doc), 3))
    me = gop('loa', ds)
    # gộp làm mất thuộc tính nên ghi lại theo thứ tự đỉnh
    s2 = np.zeros(len(me.vertices), np.float32)
    s2[:len(s)] = s
    if 'sut' in me.attributes:
        me.attributes['sut'].data.foreach_set('value', s2)
    else:
        thuoc_tinh(me, 'sut', s2)
    kem, cam, trg = V.men('#EDE3CC'), V.men('#C6572B', .16), V.men('#E4D8BE', .2)
    # nằm nghiêng trên kệ: miệng loa hướng về phía chữ bên trái, quay một phần ra máy
    ng_ = math.degrees(math.asin((Rb + .0044 - .048) / (L - .002)))
    M = Tr(X + .235, -.290, ZK + .1450) @ Rz(27) @ Ry(90 + ng_) @ Rz(90) @ Tr(0, 0, 0) @ Rx(180) @ Tr(0, 0, -L)
    dat('loa', me, [kem, cam, trg, V.thep('#A9A49A', .35)], M, tron=38)


# ================================================================= trạm 2: kịch bản và bút máy
def tap_kich_ban(ten, M, day=.022, mau=(), rs=None, w=.210, h=.297, bia='kb-bia.png', dinh=True, cong=.0):
    """Tập kịch bản: nhiều lớp giấy xê dịch nhẹ, vài tờ sửa màu lộ mép, đinh đồng ở lề trái. Gốc giữa cạnh đáy, bìa ở z=0."""
    rs = rs or random.Random(1)
    lop = []
    z = -day
    n = max(8, int(day / .00125))
    t = day / n
    to_mau = {}                                          # mỗi đợt sửa là hai, ba tờ màu cùng lòi mép
    for vt, c, so in mau:
        d = (.0030 + .0085 * (1 - vt) + rs.uniform(-.0004, .0004), .0008 + .0040 * (1 - vt))     # đợt nằm sâu hơn lòi ra nhiều hơn nên thấy đủ màu
        for i in range(so):
            to_mau[int(vt * n) + i] = (c, d)
    for i in range(n):
        dx, dy, a = rs.uniform(-.0010, .0010), rs.uniform(-.0009, .0009), rs.uniform(-.20, .20)
        c = 0
        if i in to_mau:
            c, d = to_mau[i]
            dx, dy, a = d[0] + dx * .5, d[1] + dy * .5, a * .5
        lop.append((hop('l', w, h, t * (.86 if c else 1), .0002, 1), Tr(dx, h / 2 + dy, z) @ Rz(a), c))
        z += t
    ds = lop
    me = gop(ten, ds)
    ob = dat(ten, me, [V.mep_giay('#EFE8D8'), V.mep_giay('#D08F88', .3), V.mep_giay('#86A2B4', .3), V.mep_giay('#D8BC70', .3)], M, tron=20)
    f = lambda u, v: .0004 + .010 * max(0, (u - .72) / .28) ** 2 * max(0, (.30 - v) / .30) ** 1.4 + .0012 * math.sin(u * 3.1)
    b = to_giay(ten + '-bia', w, h, 12, 14, f)
    b.transform(Tr(0, h / 2, .0002))
    dat(ten + '-bia', b, V.giay_in(bia, .04), M, tron=60)
    if dinh:
        d = tien('dinh', vat([(0, .0021), (.0045, .0018), (.0072, .0004), (.0073, 0)], [0, .002, .0006, 0], 3), 20)
        g = gop(ten + '-dinh', [(d, Tr(-w / 2 + .0135, h * k, .0012), None) for k in (.13, .5, .87)])
        dat(ten + '-dinh', g, V.dong_thau(.2, .25), M, tron=40)
    return ob


def but_may(ten, M):
    """Bút máy: thân nhựa xanh rêu thẫm, khoen đồng, ngòi vàng. Trục dọc +X, ngòi ở đầu +X."""
    than = vat([(0, 0), (.0042, .0004), (.0058, .006), (.0063, .030), (.0063, .072), (.0059, .0765), (.0052, .0770), (.0046, .0785), (.0043, .097), (.0050, .0990), (.0046, .1005), (0, .1008)],
               [0, .001, .003, .01, .002, .0006, .0004, .001, .001, .0008, .0006, 0], 3)
    ch = [1 if (.0760 < (a[1] + b[1]) / 2 < .0778) or (.0975 < (a[1] + b[1]) / 2) else 0 for a, b in zip(than, than[1:])]
    t = tien('t', than, 28, chat=ch)
    # ngòi: lá cong nhọn
    VV, FF = [], []
    N = 10
    for i in range(N + 1):
        u = i / N
        w = .0040 * (1 - u) ** .72 if u > .25 else .0030 + .0010 * u / .25
        for k in range(7):
            s = (k / 6 - .5) * 2
            VV.append((s * w * .95, .0030 * math.cos(s * 1.15) * (1 - .55 * u) - .0004, .0995 + .0215 * u))
    for i in range(N):
        for k in range(6):
            a = i * 7 + k
            FF.append((a, a + 1, a + 8, a + 7))
    ng = luoi('ng', VV, FF, chat=[1] * len(FF))
    lu = ong('luoi', [(0, -.0004, .0990), (0, -.0002, .1130)], lambda q: .0026 * (1 - .65 * q), 8)
    me = gop(ten, [(t, Matrix(), None), (ng, Matrix(), None), (lu, Matrix(), 0)])
    dat(ten, me, [V.son_bong('#15302A', .12, coat=.8), V.dong_thau(.14, .12)], M @ Ry(90), tron=30)


def nap_but(ten, M):
    ho = vat([(0, 0), (.0035, .0004), (.0056, .004), (.0070, .012), (.0072, .055), (.0074, .0555), (.0074, .0600), (.0068, .0604), (.0062, .0604), (.0062, .045)], [0, .001, .002, .006, .0004, .0004, .0004, .0003, 0, 0], 3)
    ch = [1 if .0552 < (a[1] + b[1]) / 2 < .0602 and a[0] > .0068 else 0 for a, b in zip(ho, ho[1:])]
    t = tien('t', ho, 28, chat=ch)
    c = ong('cai', duong_cong([(.0045, 0, .0030), (.0088, 0, .0050), (.0094, 0, .012), (.0090, 0, .034), (.0084, 0, .0405), (.0094, 0, .0420)], 5), 1.0, tiet=[(.0006 * a, .0017 * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    dat(ten, gop(ten, [(t, Matrix(), None), (c, Matrix(), 1)]), [V.son_bong('#15302A', .12, coat=.8), V.dong_thau(.14, .12)], M @ Ry(90), tron=30)


def tram2(X):
    rs = random.Random(7)
    # tập đứng tựa tường, bìa quay ra máy
    tap_kich_ban('kb-dung', tua(X + .245, -.1121, 15, -1.6, .21, ZK + .0064), .024, ((.20, 1, 2), (.50, 2, 2), (.76, 3, 2)), rs)
    tap_kich_ban('kb-dung-2', tua(X + .425, -.0751, 11.5, 3.0, .21, ZK + .0032), .015, ((.35, 3, 2), (.70, 2, 1)), rs, bia='kb-trang.png')
    # chồng nằm: cạnh dài quay ra máy
    z = ZK
    for i, (d, a, dx, dy, m) in enumerate(((.030, -3.5, .0, .0, ((.16, 1, 2), (.48, 2, 3), (.80, 3, 2))), (.021, 4.0, .008, -.004, ((.28, 3, 2), (.66, 1, 2))), (.026, -1.2, -.006, .005, ((.30, 2, 2), (.62, 1, 3), (.84, 3, 1))))):
        # nằm ngửa, gáy (đinh) quay vào trong bên trái
        M = Tr(X + .600 + dx, -.245 + dy, z + d) @ Rz(90 + a) @ Tr(0, -.1485, 0)
        tap_kich_ban(f'kb-nam-{i}', M, d, m, rs, bia='kb-trang.png' if i < 2 else 'kb-bia.png')
        z += d + .0010
    but_may('but-may', Tr(X + .535, -.262, z + .0070) @ Rz(-24) @ Rx(-20))
    nap_but('nap-but', Tr(X + .650, -.200, z + .0076) @ Rz(38) @ Rx(75))


# ================================================================= trạm 3: màn hình kiểm tra trên chân kẹp, cuộn cáp
def tram3(X):
    den = V.son_bong('#17181A', .48, .05)
    cs = V.cao_su('#141414', .7)
    # ---- màn hình: thân 262 x 170 x 30, vùng hình 224 x 126
    W, H, D = .262, .172, .030
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in chu_nhat_bo(W, H, .011, 6)]
    f = bm.faces.new(vs)
    e = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[g for g in e['geom'] if isinstance(g, bmesh.types.BMVert)], vec=(0, 0, -D))
    bm.normal_update()
    ed = [q for q in bm.edges if abs(q.verts[0].co.z - q.verts[1].co.z) < 1e-9]
    bmesh.ops.bevel(bm, geom=ed, offset=.0022, segments=3, profile=.5, affect='EDGES', clamp_overlap=True)
    than = tu_bm('than', bm)
    vien = tam('vien', chu_nhat_bo(W - .010, H - .010, .007, 5), .0012, .0005)
    kinh = tam('kinh', chu_nhat_bo(.232, .134, .0025, 3, (0, .010)), .0010, .0003)
    nut = [(tien('nut', vat([(0, .0018), (.0036, .0016), (.0040, 0)], [0, .0006, 0], 2), 18), Tr(-.062 + i * .0155, -H / 2 + .0145, .0010), 0) for i in range(6)]
    num = tien('num', vat([(0, .0068), (.0062, .0064), (.0072, .0052), (.0074, 0)], [0, .001, .0008, 0], 2), 28)
    nut.append((num, Tr(.094, -H / 2 + .0145, .0010), 0))
    nut.append((num, Tr(.072, -H / 2 + .0145, .0010), 0))
    # bốn góc cao su
    goc = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            goc.append((hop('g', .021, .021, D + .0046, .0045, 3), Tr(sx * (W / 2 - .0068), sy * (H / 2 - .0068), -D - .0023), 1))
    # tay nắm / lỗ vít mặt lưng, đế pin
    lung = [(hop('p', .092, .118, .020, .003, 2), Tr(0, .004, -D - .020), 0), (hop('p', .066, .030, .013, .002, 2), Tr(0, -H / 2 + .015, -D * .5 - .0065) @ Rx(0), 0)]
    M0 = Tr(X + .360, -.352, ZK + .3385) @ Rz(-13) @ Rx(90 - 4)
    dat('man-than', gop('man-than', [(than, Matrix(), 0), (vien, Matrix(), 0)] + nut + goc + lung), [den, cs], M0, tron=35)
    dat('man-kinh', kinh, V.son_bong('#060607', .10), M0 @ Tr(0, 0, .0010), tron=30)
    A, B = .224, .126
    hs = luoi('man-hinh', [(-A / 2, .010 - B / 2, 0), (A / 2, .010 - B / 2, 0), (A / 2, .010 + B / 2, 0), (-A / 2, .010 + B / 2, 0)], [(0, 1, 2, 3)], uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    dat('man-hinh', hs, V.man_hinh('man-kiem.exr', 1.0), M0 @ Tr(0, 0, .00215), loai='tv', tron=None)
    dat('den-tally', tien('t', [(0, .0006), (.0022, .0005), (.0024, 0)], 12), V.son_bong('#5A1F1A', .3), M0 @ Tr(-.094, -H / 2 + .0145, .0012), xuat=False)
    # ---- khớp cầu, cần, kẹp chữ C bắt vào cạnh kệ
    xk, yk = X + .357, -.372
    th = V.thep('#B4B2AC', .26, (14, 14, 700))
    cau = [(tien('c', [(.0168 * math.sin(a), -.0168 * math.cos(a)) for a in np.linspace(0, math.pi, 15)], 28), Tr(xk, yk, ZK + .2255), 0),
           (tien('co', vat([(.0075, .0), (.0075, .016), (.013, .018), (.013, .026), (0, .026)], [0, .001, .001, .001, 0], 2), 24), Tr(xk, yk, ZK + .2385) @ Rx(-3), 1),
           (tien('v', vat([(0, .0), (.0195, .0), (.0205, .003), (.0205, .024), (.0185, .031), (.0145, .0325)], [0, .001, .001, .003, .002, 0], 3), 32), Tr(xk, yk, ZK + .1870), 1),
           (tien('nk', vat([(0, 0), (.0045, 0), (.0045, .012), (.012, .0135), (.012, .027), (.0095, .029), (0, .029)], [0, 0, .001, .002, .002, .001, 0], 2), 10), Tr(xk + .017, yk, ZK + .201) @ Ry(90), 1)]
    can = tien('can', vat([(0, 0), (.0079, 0), (.0079, .205), (.0068, .2065), (0, .2065)], [0, 0, .001, .0005, 0], 2), 24)
    cau.append((can, Tr(xk, yk, ZK - .0135), 0))
    # kẹp chữ C: khung gang quét theo đường chữ C, vít me và tay vặn
    zt, zb = ZK + .026, ZK - .128
    C = [(xk, yk + .012, zt), (xk, yk - .050, zt), (xk, yk - .088, zt - .004), (xk, yk - .100, zt - .022), (xk, yk - .100, zb + .022), (xk, yk - .088, zb + .004), (xk, yk - .050, zb), (xk, yk + .008, zb)]
    td = [(.0085 * a, .0105 * b) for a, b in ((-1, -.6), (-.6, -1), (.6, -1), (1, -.6), (1, .6), (.6, 1), (-.6, 1), (-1, .6))]
    kep = ong('kep', duong_cong(C, 6), 1.0, tiet=td)
    tru = tien('tru', vat([(0, -.030), (.0150, -.030), (.0165, -.027), (.0165, .012), (.0145, .015), (.0100, .015), (.0100, .022), (.0079, .022)], [0, .001, .002, .003, .002, .001, .001, 0], 3), 28)
    vit = tien('vit', vat([(0, 0), (.0135, 0), (.0135, .0055), (.0060, .0070), (.0052, .0090), (.0052, .105), (.0085, .107), (.0085, .122), (0, .122)], [0, .001, .002, .001, 0, 0, .001, .002, 0], 2), 18)
    ds = [(kep, Matrix(), 0), (tru, Tr(xk, yk + .004, zt + .001), 0), (vit, Tr(xk, yk + .004, ZK - .0605) @ Rx(180), 1), (hop('thanh', .078, .0058, .0058, .0025, 3), Tr(xk + .004, yk + .004, ZK - .0605 - .1175) @ Rx(24), 1)]
    kpt = tien('dai', vat([(0, -.004), (.0165, -.004), (.0175, -.001), (.0175, 0)], [0, .001, .001, 0], 2), 24)
    ds.append((kpt, Tr(xk, yk + .004, ZK + .0002) @ Tr(0, 0, .0042), 0))
    dat('kep-chu-c', gop('kep-chu-c', ds), [V.sat_den(), th], tron=40)
    dat('can-man', gop('can-man', cau), [th, V.son_bong('#1B1B1C', .4)], tron=40)
    # ---- cuộn cáp dựa tường, đai vải cam đất
    rs = random.Random(5)
    P = []
    vong, m = 7, 60
    for i in range(round((vong - .5) * m) + 1):                # sáu vòng rưỡi: vòng cuối dừng ở bên trái, đang đi xuống
        t = 2 * math.pi * i / m
        k = i / m
        R = .113 + .0065 * math.sin(k * 2.3) + .004 * math.sin(t * 2 + k)
        P.append(Vector((R * math.cos(t), R * math.sin(t) * .97, -.012 + .0042 * (k - vong / 2) + .0026 * math.sin(3 * t + 1.9 * k))))
    cu = tua(X + .690, -.108, 20) @ Tr(0, .1195, .010)
    P = [cu @ p for p in P]
    # đầu dây: một đầu thả xuống mặt kệ, có đầu nối; đầu kia chạy tới lưng màn hình
    cap = V.cao_su('#1A1A1B', .52)
    a = P[0]
    dau = [a + Vector((.004, -.030, -.028)), a + Vector((.010, -.070, -.068)), Vector((X + .800, -.215, ZK + .0052)), Vector((X + .752, -.292, ZK + .0044)), Vector((X + .672, -.318, ZK + .0044)), Vector((X + .612, -.300, ZK + .0044))]
    cuoi = P[-1]
    toi = [cuoi + Vector((.002, -.016, -.044)), Vector((X + .572, -.152, ZK + .036)), Vector((X + .550, -.200, ZK + .0070)), Vector((X + .505, -.238, ZK + .0044)), Vector((X + .452, -.252, ZK + .0080)), Vector((X + .417, -.259, ZK + .048)), Vector((X + .396, -.282, ZK + .130)), Vector((X + .388, -.298, ZK + .200)), Vector((X + .384, -.306, ZK + .262))]
    dg = duong_cong(list(reversed(dau)) + P[::5] + toi, 6)                  # một đường cong liền từ đầu nối tới màn hình
    dg = [Vector((p.x, p.y, max(p.z, ZK + .0041))) for p in dg]             # đường cong không được lún xuống mặt kệ
    dat('cap', ong('cap', dg, .0040, 10), cap, tron=60)
    dn = tien('dn', vat([(0, 0), (.0062, 0), (.0070, .001), (.0070, .010), (.0058, .0115), (.0058, .023), (.0048, .026), (.0042, .038)], [0, .0006, .0006, .001, .0006, .001, .002, 0], 2), 20)
    h = (dau[-1] - dau[-2]).normalized()
    dat('dau-noi', dn, V.thep('#C9C6BE', .2), Matrix.Translation(dau[-1] + h * .036 + Vector((0, 0, .0030))) @ (-h).to_track_quat('Z', 'Y').to_matrix().to_4x4(), tron=35)
    # đai vải quấn quanh cuộn ở đỉnh, đầu đai dán chồng lên vòng đầu, mép hơi bung
    D = []
    for t in np.linspace(0, 2 * math.pi + 1.75, 40):
        q = max(0., (t - 2 * math.pi) / 1.75)
        R = .0215 + .0021 * t / (2 * math.pi) + .0052 * q ** 2.5
        D.append(Vector((.0012 * q, .1130 + R * math.cos(t) * .84, -.012 + R * math.sin(t) * .92)))
    dai_day('dai-vai', D, .022, .0015, V.vai('#C6572B'), Vector((1, 0, 0)), 1, cu @ Rz(24))


# ================================================================= trạm 4: mẫu màu xoè quạt và phim lọc
def tram4(X):
    # quạt mẫu màu: 6 màu công ty, mỗi màu hai thẻ
    thu = ['dem', 'reu', 'xam', 'giay', 'cam', 'do']
    w, h = .068, .285
    px, pz = X + .268, ZK + .0360
    canh = V.giay('#E9E3D5', 0)
    ds = []
    N = 12
    M0 = Tr(px, -.0610, pz) @ Rx(90 - 14)
    me = None
    bo = chu_nhat_bo(w, h, .006, 4, (0, h / 2 - .020))
    for i in range(N):
        a = 57 - i * (114 / (N - 1)) + [.8, -.5, .3, -.9, .6, -.2, .9, -.6, .1, -.8, .5, -.3][i]
        t = tam(f'the-{i}', bo, .0009, .0002, 1)
        uv = t.uv_layers.new(name='UV')
        for l in t.loops:
            c = t.vertices[l.vertex_index].co
            uv.data[l.index].uv = (c.x / w + .5, (c.y + .020) / h)
        # thẻ hơi cong tự nhiên
        for v in t.vertices:
            q = max(0, v.co.y) / h
            v.co.z += .0045 * q * q * math.sin(i * 1.7) + i * .0013
        c = thu[i // 2]
        dat(f'the-mau-{i:02d}', t, V.giay_in(f'mau-{c}.png' if i % 2 == 0 else f'dac-{c}.png', .02, .55, .4), M0 @ Rz(a), tron=30)
    ch = tien('chot', vat([(0, .0040), (.0060, .0036), (.0085, .0010), (.0088, 0)], [0, .002, .001, 0], 3), 24)
    dat('chot-quat', ch, V.dong_thau(.2, .25), M0 @ Tr(0, 0, .0152), tron=40)
    # ba tấm phim lọc cứng dày 3 mm cắm trong đế gỗ xẻ rãnh, so le để nắng xuyên từng tấm hắt màu riêng lên tường
    dx, dy = X + .672, -.150
    Md = Tr(dx, dy, ZK) @ Rz(-16)
    dat('de-go', hop('de', .292, .098, .026, .0022, 2), V.go_oc_cho_nho(), Md, tron=30)
    ranh = []
    for i, (m, ww, hh, y, xx, ng) in enumerate((('#F0B070', .142, .286, .031, -.066, -1.4), ('#B4CFA4', .130, .232, .002, .008, .9), ('#E68F7F', .118, .180, -.027, .073, 1.8))):
        t = tam(f'phim-{i}', chu_nhat_bo(ww, hh, .0055, 5), .0030, .0005, 2)
        for p in t.polygons:
            p.material_index = 0 if abs(p.normal.z) > .9 else 1
        dat(f'phim-{i}', t, [V.phim_loc(m), V.mep_phim(m)], Md @ Tr(xx, y + .0015, .0170) @ Rx(90 + ng) @ Tr(0, hh / 2, 0), loai='glass', tron=30)
        ranh.append((hop('ranh', .270, .0042, .0004, 0), Md @ Tr(0, y, .0259), None))
    dat('ranh', gop('ranh', ranh), V.son_bong('#1D120B', .8), xuat=False, tron=None)


# ================================================================= trạm 5: bảng lịch quay, đồng hồ bấm giờ
def tram5(X):
    W, H = .640, .430
    M = tua(X + .400, -.092, 9.5, -.9, W, ZK + .0015)
    nen = V.son_bong('#2A2D2B', .5)
    khung = V.go_sang('#7C5636', '#533521', .42)
    b, d = .020, .020
    ds = [(hop('n', W - .02, H - .02, .008, 0), Tr(0, H / 2, -.012), 1)]
    for s in (0, 1):
        ds.append((hop('k', W, b, d, .0022, 2), Tr(0, b / 2 + s * (H - b), -.012), 0))
        ds.append((hop('k', b, H - 2 * b, d, .0022, 2), Tr((s - .5) * (W - b), H / 2, -.012), 2))
    dat('bang-lich', gop('bang-lich', ds), [khung, nen, V.go_sang('#7C5636', '#533521', .42, 'y')], M, tron=35)          # thanh đứng: thớ chạy dọc thanh
    # cột tiêu đề và các dải nam châm
    y0, hh = b + .010, H - 2 * b - .020
    dat('lich-dau', tam_anh('lich-dau', .082, hh, .0022), [V.giay_in('lich-dau.png', 0, .5, .35), V.son_bong('#D9D2C2', .5)], M @ Tr(-W / 2 + b + .049, y0, -.0018), tron=20)
    rs = random.Random(4)
    bd = .0172
    x = -W / 2 + b + .049 + .041 + .006
    me = {}
    i = 0
    nam = V.giay_in('lich-dai.png', 0, .42, .4)
    canh = V.son_bong('#3A3834', .6)
    dai = []
    while x + bd < W / 2 - b - .004 and i < 40:
        if i in (7, 15, 22):                       # vạch ngăn ngày: dải đen hẹp
            t = tam_anh('ngan', .0078, hh, .0026)
            dat(f'ngan-{i}', t, [V.son_bong('#1B1C1C', .45), canh], M @ Tr(x + .0039, y0, -.0014), tron=20)
            x += .0078 + .0010
        else:
            lh = hh
            t = tam_anh(f'dai-{i}', bd, lh, .0024)
            uv = t.uv_layers['UV']
            for l in uv.data:
                l.uv = ((i + .02 + .96 * l.uv[0]) / 32, l.uv[1])
            dy = rs.uniform(-.0025, .0025) + (.030 if i == 12 else -.0 if i != 18 else -.018)
            dat(f'dai-{i:02d}', t, [nam, canh], M @ Tr(x + bd / 2, y0 + dy, -.0014 + (.0022 if i in (12, 18) else 0)) @ Rz(rs.uniform(-.25, .25) + (2.2 if i == 12 else 0)), tron=20)
            x += bd + .0011
        i += 1
    # hai dải rời nằm trên kệ
    for k, (c, xx, yy, a) in enumerate(((30, .20, -.235, 6), (31, .30, -.285, -11))):
        t = tam_anh(f'dai-roi-{k}', bd, .300, .0024)
        for l in t.uv_layers['UV'].data:
            l.uv = ((c + .02 + .96 * l.uv[0]) / 32, l.uv[1])
        dat(f'dai-roi-{k}', t, [nam, canh], Tr(X + xx, yy, ZK + .0026 + k * .0026) @ Rz(-90 + a) @ Tr(0, -.15, 0), tron=20)
    # đồng hồ bấm giờ treo ở góc phải bảng bằng dây dù
    Q = M @ Tr(W / 2 - .078, H * .375, .0195) @ Rz(4)
    R = .0285
    vo = vat([(0, -.0140), (R * .80, -.0135), (R * .98, -.0085), (R * 1.03, -.0030), (R * 1.03, .0010), (R * .985, .0036), (R * .90, .0046), (R * .885, .0030), (R * .885, .0012)], [0, .004, .003, .001, .001, .0014, .0008, .0003, 0], 3)
    ds = [(tien('vo', vo, 64), Matrix(), 0)]
    ds.append((tien('co', vat([(0, 0), (.0042, 0), (.0042, .0065), (.0062, .0072), (.0062, .0125), (.0050, .0138), (0, .0138)], [0, 0, .0004, .0006, .001, .0006, 0], 2), 24), Tr(0, R + .0005, -.0045) @ Rx(-90), 0))
    for s in (-1, 1):
        ds.append((tien('nb', vat([(0, 0), (.0026, 0), (.0026, .0045), (.0038, .0050), (.0038, .0085), (.0030, .0092), (0, .0092)], [0, 0, .0003, .0004, .0006, .0004, 0], 2), 18), Rz(-36 * s) @ Tr(0, R + .0005, -.0045) @ Rx(-90), 0))
    vg = [(.0098 * math.sin(t), R + .0100 + .0098 - .0098 * math.cos(t), -.0045) for t in np.linspace(0, 2 * math.pi, 26, endpoint=False)]
    dat('dong-ho-khoen', ong('vg', vg, .0011, 8, kin=True), V.thep('#C8C5BD', .16), Q, tron=30, xuat=False)
    dat('dong-ho', gop('dong-ho', ds), V.thep('#C8C5BD', .16), Q, tron=30)
    mat = luoi('mat-dh', [(R * .888 * math.cos(t), R * .888 * math.sin(t), .0014) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)], [tuple(range(48))],
               uv=[(.5 + .5 * math.cos(t), .5 + .5 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)])
    dat('mat-dh', mat, V.mat_so('dong-ho.png'), Q, tron=None)
    # dây: từ khuyên vòng qua góc trên bảng rồi thả xuống
    k = Q @ Vector((0, R + .0282, -.0045))
    g1 = M @ Vector((W / 2 - .060, H + .0025, -.002))
    g2 = M @ Vector((W / 2 - .030, H + .0025, -.002))
    dv = V.vai('#7E2B25', .85, 700)
    sau1 = M @ Vector((W / 2 - .058, H - .004, -.0165))
    sau2 = M @ Vector((W / 2 - .032, H - .004, -.0165))
    xx = Vector((1, 0, 0))
    dai_day('day-1', [k + Vector((-.002, .0004, -.001)), k.lerp(g1, .5) + Vector((-.003, -.0035, 0)), g1 + Vector((0, -.0075, -.006)), g1 + Vector((0, -.001, .0012)), sau1], .0062, .0011, dv, xx)
    dai_day('day-2', [k + Vector((.002, -.0008, -.001)), k.lerp(g2, .5) + Vector((.004, -.0045, 0)), g2 + Vector((0, -.0075, -.006)), g2 + Vector((0, -.001, .0012)), sau2], .0062, .0011, dv, xx)


# ================================================================= trạm 6: trái dừa và điện thoại
def tram6(X):
    rs = random.Random(9)
    # thân dừa: elip hơi ba cạnh, dày đỉnh để cắt cho gọn
    bm = bmesh.new()
    nu, nv = 84, 52
    H = .205
    dong = []
    for j in range(nv + 1):
        v = j / nv
        a = math.pi * v
        z = -math.cos(a) * H / 2
        r0 = math.sin(a) ** .86 * .0885 * (1 - .035 * math.cos(a))
        d = []
        for i in range(nu):
            t = 2 * math.pi * i / nu
            k = 1 + .036 * math.cos(3 * t + .4) * math.sin(a) + .016 * nhieu((math.cos(t) * 1.7, math.sin(t) * 1.7, v * 3.2)) + .005 * nhieu((math.cos(t) * 5, math.sin(t) * 5, v * 9 + 4))
            d.append(bm.verts.new((r0 * k * math.cos(t), r0 * k * math.sin(t), z)))
        dong.append(d)
    for j in range(nv):
        for i in range(nu):
            q = (dong[j][i], dong[j][(i + 1) % nu], dong[j + 1][(i + 1) % nu], dong[j + 1][i])
            bm.faces.new(q)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.normal_update()
    def cat(p, n, m):
        g = list(bm.verts) + list(bm.edges) + list(bm.faces)
        r = bmesh.ops.bisect_plane(bm, geom=g, plane_co=p, plane_no=Vector(n).normalized(), clear_outer=True)
        ed = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
        f = bmesh.ops.holes_fill(bm, edges=ed, sides=0)
        for q in f['faces']:
            q.material_index = m
    cat((0, 0, -.092), (0, 0, -1), 1)               # đáy phẳng để đứng
    # nhát dao gọt vát quanh miệng: to nhỏ, nông sâu, nghiêng mỗi nhát một khác; đo độ sâu từ mặt vỏ chưa gọt
    goc_ = [v.co.copy() for v in bm.verts]
    def got(g, ng, sau):
        n = Vector((math.cos(RAD(g)) * math.sin(RAD(ng)), math.sin(RAD(g)) * math.sin(RAD(ng)), math.cos(RAD(ng))))
        cat(n * (max(v.dot(n) for v in goc_) - sau), n, 1)
    for g, ng, sau in ((10, 56, .0082), (66, 60, .0070), (119, 53, .0092), (170, 58, .0076), (222, 57, .0112), (281, 53, .0066), (333, 58, .0088)):
        got(g, ng, sau)
    for g, sau in ((38, .0052), (92, .0044), (145, .0050), (198, .0056), (255, .0060), (308, .0046), (351, .0050)):     # vạt góc sát miệng
        got(g, 33, sau)
    zc = .0880
    cat((0, 0, zc), (.02, .01, 1), 1)
    # khoét miệng tròn: thay mặt đỉnh bằng vành phẳng, thành sọ, cùi trắng, mặt nước
    f = max((q for q in bm.faces if q.material_index == 1 and q.normal.z > .95), key=lambda q: q.calc_area())
    c, nz = f.calc_center_median(), f.normal.copy()
    ux = nz.cross(Vector((0, 1, 0))).normalized()
    uy = nz.cross(ux)
    vien = list(f.edges)
    bm.faces.remove(f)
    vong = []
    nn = 56
    for r_, z_ in ((.0262, 0), (.0258, -.0014), (.0244, -.0030), (.0236, -.0052), (.0222, -.0165)):
        vong.append([bm.verts.new(c + ux * (r_ * (1 + .02 * math.sin(3 * t) + .012 * math.sin(7 * t + 1)) * math.cos(t)) + uy * (r_ * (1 + .02 * math.sin(3 * t) + .012 * math.sin(7 * t + 1)) * math.sin(t)) + nz * z_)
                     for t in np.linspace(0, 2 * math.pi, nn, endpoint=False)])
    v0 = [bm.edges.new((vong[0][i], vong[0][(i + 1) % nn])) for i in range(nn)]
    for q in bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=vien + v0, normal=nz)['geom']:
        if isinstance(q, bmesh.types.BMFace):
            q.material_index = 1
    for k_, m in ((0, 2), (1, 2), (2, 3), (3, 3)):
        for i in range(nn):
            q = bm.faces.new((vong[k_][i], vong[k_ + 1][i], vong[k_ + 1][(i + 1) % nn], vong[k_][(i + 1) % nn]))
            q.material_index = m
    bm.faces.new(vong[-1]).material_index = 4
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # lớp vỏ non xanh nhạt lộ ra thành dải mảnh sát mép vỏ
    got_ = [q for q in bm.faces if q.material_index == 1 and .1 < q.normal.z < .95]
    bmesh.ops.inset_individual(bm, faces=got_, thickness=.0017, depth=0, use_even_offset=True)
    trong = set(got_)
    for q in list(bm.faces):
        if q.material_index == 1 and q not in trong and .1 < q.normal.z < .95 and any(r.material_index == 0 for e_ in q.edges for r in e_.link_faces):
            q.material_index = 5
    dua = tu_bm('dua', bm, False)
    ob = dat('dua', dua, [V.vo_dua(), V.xo_dua(), V.son_bong('#5B4632', .7), V.son_bong('#F6F3EA', .28, coat=.3), V.long_('#DDE0D2', .04), V.vo_non()], Tr(X + .300, -.232, ZK + .0920) @ Rz(20), tron=28)
    for q in dua.polygons:                          # mặt dao phẳng, gờ giữa hai nhát phải sắc
        if q.material_index in (1, 5):
            q.use_smooth = False
    # đế gỗ tròn
    dat('de-dua', tien('de-dua', vat([(0, 0), (.0560, 0), (.0585, .003), (.0585, .010), (.0560, .0125), (0, .0125)], [0, .001, .002, .003, .001, 0], 2), 48), V.go_sang('#9C6D42', '#6E4727', .45, 'x'), Tr(X + .300, -.232, ZK - .0002), tron=35)
    ob.matrix_world = Tr(X + .300, -.232, ZK + .0920 + .0121) @ Rz(20)
    # ống hút giấy sọc
    mi = Vector((X + .300, -.232, ZK + .0121 + .092 + zc))
    a, b = mi + Vector((-.012, .004, -.022)), mi + Vector((.052, -.020, .128))
    oh = ong('ong-hut', [a.lerp(b, i / 16) for i in range(17)], .0040, 16, nap=False)
    dat('ong-hut', oh, V.ong_giay('#F3EDE0', '#C6572B'), tron=60)
    dat('ong-hut-trong', ong('ong-hut-trong', [a.lerp(b, .9), b], .0034, 12, nap=False), V.son_bong('#D8CDB8', .7), tron=60)
    # nơ thắt ngang ống hút
    tx = (b - a).normalized()
    p = a.lerp(b, .60)
    n0 = Vector((0, -1, 0))
    n0 = (n0 - tx * n0.dot(tx)).normalized()
    s0 = tx.cross(n0).normalized()
    K = Matrix((s0, tx, n0)).transposed().to_4x4()
    K.translation = p + n0 * .0052
    rb = V.lua('#B23F35')
    def dai_lua(ten, P, w):
        P = duong_cong([Vector(q) for q in P], 9)
        VV, FF = [], []
        for i, q in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            u = i / (len(P) - 1)
            ww = w(u) if callable(w) else w
            for k in range(5):
                s = (k / 4 - .5)
                VV.append(q + Vector((0, 1, 0)) * s * ww + Vector((0, 0, 1)) * (.0016 * math.cos(s * math.pi) * math.sin(u * 9)))
        for i in range(len(P) - 1):
            for k in range(4):
                a_ = i * 5 + k
                FF.append((a_, a_ + 1, a_ + 6, a_ + 5))
        return luoi(ten, VV, FF)
    def duoi_no(ten, s):
        # đuôi nơ: dải lụa phẳng rủ xuống, mặt lụa hướng ra ngoài và xoay nhẹ dần, đầu cắt đuôi én
        P = [(s * .0015, -.002, .0030), (s * .0085, -.013, .0072), (s * .0150, -.028, .0062), (s * .0195, -.043, .0088), (s * (.0265 if s > 0 else .0240), -.056 if s > 0 else -.062, .0068)]
        P = duong_cong([Vector(q) for q in P], 9)
        VV, FF, nk = [], [], 7
        for i, q in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            u = i / (len(P) - 1)
            m = (Matrix.Rotation(RAD(s * (12 + 26 * math.sin(2.2 * u))), 3, t) @ Vector((0, 0, 1)))
            m = (m - t * m.dot(t)).normalized()
            g = t.cross(m)
            ww = .0062 + .0030 * min(u / .22, 1)
            for k in range(nk):
                c = k / (nk - 1) - .5
                VV.append(q + g * (c * ww) + m * (.0013 * math.cos(c * math.pi) * math.sin(u * 7 + .6)) + t * ((abs(c) * 2 * .0068 - .0034) * max(0, (u - .72) / .28)))
        for i in range(len(P) - 1):
            for k in range(nk - 1):
                a_ = i * nk + k
                FF.append((a_, a_ + 1, a_ + nk + 1, a_ + nk))
        return luoi(ten, VV, FF)
    ds = []
    for s in (-1, 1):
        wv = lambda u: .0080 + .0080 * math.sin(math.pi * u) ** 1.0
        P = [(s * .001, 0, .001), (s * .016, .0065, .0085), (s * .033, .0105, .0090), (s * .0405, .0085, .0015), (s * .030, .0025, -.0045), (s * .014, .0005, -.0022), (s * .001, 0, .0005)]
        ds.append((dai_lua('v', P, wv), Matrix(), None))
        ds.append((duoi_no('d', s), Matrix(), None))
    nut = hop('n', .0115, .0135, .0075, .0030, 4)
    ds.append((nut, Tr(0, 0, -.0025), None))
    dat('no', gop('no', ds), rb, K, tron=70)
    # điện thoại dựng trên giá gỗ nhỏ
    w, h, t = .0780, .1630, .0082
    Mt = Tr(X + .548, -.218, ZK + .0180) @ Rz(-9) @ Rx(90 - 13)
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in chu_nhat_bo(w, h, .0120, 9, (0, h / 2))]
    f = bm.faces.new(vs)
    e = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[g for g in e['geom'] if isinstance(g, bmesh.types.BMVert)], vec=(0, 0, -t))
    bm.normal_update()
    ed = [q for q in bm.edges if abs(q.verts[0].co.z - q.verts[1].co.z) < 1e-9]
    bmesh.ops.bevel(bm, geom=ed, offset=.0016, segments=3, profile=.5, affect='EDGES', clamp_overlap=True)
    than = tu_bm('dt', bm)
    ds = [(than, Matrix(), 0), (hop('n1', .0014, .0170, .0026, .0006, 2), Tr(w / 2 + .0003, h * .70, -t / 2 - .0013), 0), (hop('n2', .0014, .0100, .0026, .0006, 2), Tr(-w / 2 - .0003, h * .76, -t / 2 - .0013), 0), (hop('n3', .0014, .0100, .0026, .0006, 2), Tr(-w / 2 - .0003, h * .67, -t / 2 - .0013), 0)]
    dat('dt-than', gop('dt-than', ds), V.thep('#3B4745', .3, (20, 20, 20)), Mt, tron=35)
    dat('dt-kinh', tam('dt-kinh', chu_nhat_bo(w - .0024, h - .0024, .0110, 9, (0, h / 2)), .0006, .0002, 1), V.son_bong('#050506', .05), Mt @ Tr(0, 0, -.0001), tron=30)
    wa, ha = w - .0056, h - .0056
    P = chu_nhat_bo(wa, ha, .0092, 8, (0, h / 2))
    ms = luoi('dt-man', [(x, y, .00085) for x, y in P], [tuple(range(len(P)))], uv=[(x / wa + .5, (y - h / 2) / ha + .5) for x, y in P])
    dat('dt-man', ms, V.man_hinh('dt.exr', 1.0, .06), Mt, loai='tv', tron=None)
    # giá: đế gỗ có rãnh và lưng đỡ
    G = Tr(X + .548, -.218, ZK) @ Rz(-9)
    dat('gia-dt', gop('gia-dt', [(hop('g', .086, .078, .0165, .0028, 3), Tr(0, .012, 0), None), (hop('g2', .086, .0120, .0075, .0022, 3), Tr(0, -.0210, .0145), None),
                               (hop('g3', .046, .0080, .092, .0022, 3), Tr(0, .0112, .0120) @ Rx(-13), None)]), V.go_sang('#7E5636', '#54361F', .4), G, tron=35)


# ================================================================= trạm 7: phin cà phê, chậu cây, chìa khoá phòng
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


def chau_cay(X, Y):
    rs = random.Random(23)
    ho = vat([(0, 0), (.0430, 0), (.0465, .003), (.0560, .0980), (.0565, .1040), (.0535, .1045), (.0520, .1030), (.0500, .0880), (0, .0880)], [0, .002, .003, .004, .0015, .0012, .002, 0, 0], 3)
    ch = [1 if a[1] <= .0885 and b[1] <= .0885 and a[1] > .05 and max(a[0], b[0]) <= .0502 else 0 for a, b in zip(ho, ho[1:])]
    dat('chau', tien('chau', ho, 56, chat=ch), [V.gom('#AAB79A', .6), V.dat_trong()], Tr(X, Y, ZK), tron=35)
    # bảy dáng lá dùng chung lưới: từ lá non đứng thẳng tới lá già rủ ra ngoài
    DL = [('la-a', .175, .125, .046, 2, 14, 74, 10, .6, 0.), ('la-b', .190, .140, .054, 4, 24, 98, -14, .9, 1.), ('la-c', .150, .135, .056, 7, 36, 112, 18, 1., 2.),
          ('la-d', .125, .128, .054, 10, 46, 120, -20, 1.1, 3.), ('la-e', .098, .118, .050, 14, 56, 128, 14, 1., 4.), ('la-f', .110, .092, .036, 3, 18, 66, -8, .5, 5.), ('la-g', .070, .100, .044, 18, 64, 126, -12, 1., 6.)]
    lm = [la(*d) for d in DL]
    vl = [V.la_cay(), V.cuong_la()]
    z0 = ZK + .0865
    # (dáng, hướng độ, cách tâm, tỉ lệ, nghiêng thêm)
    BO = [(0, 250, .004, 1.00, 0), (1, 158, .007, 1.00, 0), (1, 20, .007, .96, 0), (0, 80, .006, .92, -2), (2, 205, .011, 1.00, 0), (2, 322, .011, .98, 0), (1, 285, .010, .90, 3),
          (3, 176, .015, 1.00, 0), (3, 352, .015, .96, 0), (2, 248, .013, .86, 6), (3, 232, .016, .92, 0), (3, 300, .016, .95, 0), (5, 120, .008, 1.05, 0), (5, 50, .009, 1.00, 0),
          (4, 196, .020, 1.00, 0), (4, 338, .020, .92, 0), (6, 262, .021, .96, 0), (4, 218, .021, .88, 4), (6, 312, .021, .90, 0), (5, 330, .010, .95, 4), (5, 214, .010, .98, 2), (0, 132, .008, .84, 2), (0, 8, .009, .82, 4)]
    for n, (d, g, r, tl, ng) in enumerate(BO):
        g += rs.uniform(-6, 6)
        M = Tr(X, Y, z0) @ Rz(g) @ Tr(r, 0, 0) @ Ry(ng) @ Rx(rs.uniform(-5, 5)) @ Matrix.Diagonal((tl, tl * rs.uniform(.94, 1.06), tl * rs.uniform(.96, 1.04), 1))
        dat(f'la-{n:02d}', lm[d], vl, M, tron=70)


def tram7(X):
    gx, gy = X + .250, -.275
    # ---- ly thuỷ tinh: thành 2,4 mm, đáy dày
    R, H = .0375, .0880
    ng = vat([(0, 0), (.0300, 0), (.0318, .0015), (R - .001, .070), (R, H), (R - .0012, H + .0008), (R - .0026, H), (R - .0036, .070), (.0292, .0115), (.0270, .0095), (0, .0095)], [0, .001, .003, 0, .0006, .0006, .0006, 0, .002, .002, 0], 3)
    dat('ly', tien('ly', ng, 64), V.kinh(), Tr(gx, gy, ZK + .0002), loai='glass', tron=40)
    ri = lambda z: .0292 + (R - .0036 - .0292) * (z - .0115) / (.070 - .0115) - .00025
    sua = [(0, .0098), (.0268, .0098), (ri(.0125), .0125), (ri(.026), .026), (ri(.0262), .0262), (0, .0266)]
    dat('sua', tien('sua', sua, 48), V.long_('#F0E2BE', .12, trong=.4), Tr(gx, gy, ZK + .0002), tron=30)
    ca = [(ri(.0268), .0268), (ri(.050), .050), (0, .0500)]
    dat('ca-phe', tien('ca-phe', ca, 48), V.ca_phe(), Tr(gx, gy, ZK + .0002), tron=30)
    # ---- phin nhôm: đĩa đáy, thân, quai, nắp có núm
    al = V.thep('#CFCFCC', .27, (16, 16, 900))
    z = ZK + .0002 + H + .0010
    dia = vat([(0, .0010), (.0290, .0010), (.0300, -.0050), (.0312, -.0050), (.0318, .0004), (.0445, .0012), (.0470, .0052), (.0480, .0056), (.0483, .0050), (.0462, .0002), (.0440, -.0004), (.0312, -.0008)], [0, .0006, .0004, .0004, .001, .002, .001, .0003, .0003, .002, .001, 0], 2)
    than = vat([(0, .0020), (.0300, .0020), (.0310, .0030), (.0318, .0470), (.0332, .0490), (.0336, .0500), (.0326, .0505), (.0308, .0480), (.0300, .0060), (0, .0060)], [0, .001, .001, .002, .0008, .0004, .0004, .001, .001, 0], 2)
    nap = vat([(.0338, .0500), (.0352, .0502), (.0356, .0512), (.0350, .0560), (.0330, .0585), (.0100, .0605), (.0062, .0612), (.0050, .0630), (.0050, .0650), (.0085, .0668), (.0092, .0690), (.0080, .0712), (0, .0718)], [0, .0004, .0004, .001, .002, .002, .001, .0006, .001, .001, .001, .002, 0], 3)
    ds = [(tien('a', dia, 64), Matrix(), None), (tien('b', than, 64), Matrix(), None), (tien('c', nap, 64), Matrix(), None)]
    for s in (0, 180):                                             # hai tai thân phin
        q = ong('tai', duong_cong([(.0314, 0, .040), (.0390, 0, .0415), (.0440, 0, .0370), (.0450, 0, .0290), (.0410, 0, .0215), (.0314, 0, .0205)], 6), 1.0, tiet=[(.0008 * a, .0045 * b) for a, b in ((-1, -.9), (0, -1), (1, -.9), (1, .9), (0, 1), (-1, .9))])
        ds.append((q, Rz(s), None))
    dat('phin', gop('phin', ds), al, Tr(gx, gy, z) @ Rz(-28), tron=30)
    # đĩa lót gỗ và thìa
    dat('lot', tien('lot', vat([(0, 0), (.0530, 0), (.0560, .002), (.0560, .0065), (.0540, .0085), (0, .0085)], [0, .001, .0015, .002, .001, 0], 2), 48), V.go_sang('#8A5F3B', '#5C3B22', .4), Tr(gx, gy, ZK), tron=35)
    for n in ('ly', 'sua', 'ca-phe', 'phin'):
        ob = bpy.data.objects[n]
        ob.matrix_world = Tr(0, 0, .0085) @ ob.matrix_world
    # ---- chậu cây
    chau_cay(X + .540, -.196)
    # ---- chìa khoá đồng và thẻ gỗ, tựa vào chậu
    W, Hh = .046, .118
    P = []
    for x, y in chu_nhat_bo(W, Hh, .009, 6, (0, Hh / 2)):
        P.append((x * (1 - .34 * max(0, (y - Hh * .70) / (Hh * .30))), y))
    the = tam('the', P, .0070, .0014, 2)
    Mk = Tr(X + .600, -.2654, ZK - .0004) @ Rz(17) @ Rx(90 - 17)
    dat('the-go', the, V.go_sang('#A87B4F', '#7A5231', .42, 'y'), Mk, tron=35)
    lo = tien('lo', vat([(.0032, -.0004), (.0036, .0008), (.0052, .0007), (.0056, 0)], [0, .0003, .0003, 0], 2), 24)
    dg = V.dong_thau(.20, .35)
    dat('khoen-the', lo, dg, Mk @ Tr(0, Hh - .0120, .0070), tron=30)
    # hình khắc nung: vòng tròn, chiếc lá, hai vạch mờ (chỉ nằm trong hình)
    khac = [(tien('so', [(.0104, .0001), (.0113, .0001)], 40), Tr(-.0065, .040, .0071), None), (hop('v', .020, .0010, .0003, 0), Tr(-.0065, .0205, .0070), None), (hop('v', .013, .0010, .0003, 0), Tr(-.0065, .0165, .0070), None),
            (luoi('lak', [(-.0065 + .0030 * math.sin(math.pi * u) * s_, .0325 + .015 * u, .0071) for s_ in (-1, 1) for u in np.linspace(0, 1, 9)], [(i, i + 1, i + 10, i + 9) for i in range(8)]), Matrix(), None)]
    dat('khac-the', gop('khac-the', khac), V.son_bong('#33200F', .85), Mk, xuat=False, tron=None)
    # khoen luồn qua lỗ, chìa treo nghiêng trước mặt thẻ
    c0 = Vector((0, Hh - .0120, .0035))
    vr = [Mk @ (c0 + Vector((.0050 - .0050 * math.cos(t), .0008 - .0070 * (1 - math.cos(t)), .0082 * math.sin(t)))) for t in np.linspace(0, 2 * math.pi, 32, endpoint=False)]
    dat('khoen', ong('khoen', vr, .0011, 8, kin=True), dg, tron=60, xuat=False)
    n = 32
    ck = [(ong('dk', [(.0100 * math.cos(t) * 1.08, .0100 * math.sin(t), 0) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)], .0021, 10, kin=True), Matrix(), None),
          (ong('tk', [(.0112, 0, 0), (.060, 0, 0)], .0022, 14), Matrix(), None),
          (tien('go1', vat([(.0021, 0), (.0040, .0004), (.0040, .0030), (.0021, .0034)], [0, .0006, .0006, 0], 2), 18), Tr(.0125, 0, 0) @ Ry(90), None),
          (tien('go2', vat([(.0021, 0), (.0033, .0003), (.0033, .0018), (.0021, .0021)], [0, .0005, .0005, 0], 2), 18), Tr(.0175, 0, 0) @ Ry(90), None),
          (hop('r1', .0052, .0125, .0022, .0004, 1), Tr(.0530, -.0066, -.0011), None), (hop('r2', .0036, .0085, .0022, .0004, 1), Tr(.0455, -.0046, -.0011), None), (hop('r3', .0016, .0040, .0024, .0002, 1), Tr(.0536, -.0112, -.0012), None)]
    dat('chia-khoa', gop('chia-khoa', ck), dg, Mk @ Tr(.0120, Hh - .0300, .0112) @ Rz(-79) @ Rx(3) @ Ry(3.2), tron=40)


TRAM = [tram0, tram1, tram2, tram3, tram4, tram5, tram6, tram7]


def dung_canh(cac_tram=range(8), sang=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    GOC.clear()
    V._kho.clear()
    random.seed(1)
    phong()
    ke()
    for k in cac_tram:
        TRAM_HIEN[0] = k
        TRAM[k](2.0 * k)
    TRAM_HIEN[0] = None
    if sang:
        anh_sang()
    bpy.context.view_layer.update()
