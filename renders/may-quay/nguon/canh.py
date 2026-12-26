# -*- coding: utf-8 -*-
"""Phòng (ảnh văn phòng thật chiếu lên khối đơn giản), mặt bàn óc chó, món phụ, đèn.

Toạ độ phòng (mét): máy ảnh chụp tấm văn phòng ở (0, 0, 1.33) nhìn theo +Y; X sang phải; Z lên.
Đo từ ảnh 1448×1086: điểm tụ (752, 492), tiêu cự ~850 px, tường sau cách 8,17 m, trần 3 m."""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import vat_lieu as vl
from chung import KHO, MM, TAM, Nut, ap_dung, bo_goc, dun, hop, luoi, rong, tien, vat
from may_quay import BAN, dung_may

F_ANH, CX, CY, WA, HA, ZM = 850.0, 752.0, 492.0, 1448, 1086, 1.33
TUONG_TRAI, TUONG_PHAI, TUONG_SAU, TRAN = -2.47, 2.62, 8.17, 3.0
MAT_BAN = 0.74
TAM_MAY = Vector((-0.22, 2.80, MAT_BAN - BAN * MM))       # gốc máy quay (mặt ngàm, trên trục quang)
HUONG_MAY = 27.0                                          # góc nhìn thẳng ống kính, độ (0 = nhìn về +Y, dương = sang phải)


def ma_tran_may():
    """Ma trận thế giới của máy quay trên bàn: +x riêng = hướng ống kính chĩa ra."""
    a = math.radians(HUONG_MAY)
    return Matrix.Translation(TAM_MAY) @ Matrix.Rotation(math.atan2(-math.cos(a), -math.sin(a)), 4, "Z")


def anh_npy(ten, a):
    """numpy tuyến tính (h,w,3) -> ảnh Blender float."""
    h, w = a.shape[:2]
    im = bpy.data.images.new(ten, w, h, alpha=False, float_buffer=True, is_data=False)
    im.colorspace_settings.name = "Linear Rec.709"
    b = np.ones((h, w, 4), np.float32); b[..., :3] = a[::-1]
    im.pixels.foreach_set(b.ravel()); im.update(); im.pack()
    return im


def mat_phong(im, le, sang, ten):
    """Phát sáng = ảnh thật chiếu phối cảnh từ đúng chỗ máy ảnh đã chụp (tính theo vị trí từng điểm)."""
    n = Nut(ten)
    g = n("ShaderNodeNewGeometry")
    s = n("ShaderNodeSeparateXYZ", {"Vector": g.outputs["Position"]})
    y = n.toan("MAXIMUM", s.outputs[1], 0.35)
    px = n.toan("ADD", n.toan("MULTIPLY", n.toan("DIVIDE", s.outputs[0], y), F_ANH), CX + le)
    py = n.toan("SUBTRACT", CY + le, n.toan("MULTIPLY", n.toan("DIVIDE", n.toan("SUBTRACT", s.outputs[2], ZM), y), F_ANH))
    W, H = im.size
    uv = n("ShaderNodeCombineXYZ", {"X": n.toan("DIVIDE", px, float(W)), "Y": n.toan("SUBTRACT", 1.0, n.toan("DIVIDE", py, float(H)))})
    t = n.t.nodes.new("ShaderNodeTexImage"); t.image = im; t.extension = "EXTEND"; t.interpolation = "Cubic"
    n.dat(t.inputs[0], uv.outputs[0])
    e = n("ShaderNodeEmission", {"Color": t.outputs[0], "Strength": sang})
    m = n.xong(e)
    m.cycles.emission_sampling = "NONE"
    return m


def mat_phang(ten, goc4, mat, chia=1):
    v = [tuple(x / MM for x in p) for p in goc4]
    return luoi(ten, v, [(0, 1, 2, 3)], mat, None, goc=None, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


def phong(do_mo=4.6, sang=0.62, dem_tran=False):
    from scipy import ndimage as ndi
    L = np.load(os.path.join(TAM, "phong.npy")).copy(); le = (L.shape[1] - WA) // 2
    # hạ đèn trần trong vùng ống kính nhìn thấy, ấm lại hành lang trắng bên phải cho hợp nắng chiều
    yy, xx = np.mgrid[0:L.shape[0], 0:L.shape[1]].astype(np.float32); xx -= le; yy -= le
    phai = np.clip((xx - 1010) / 60, 0, 1)[..., None]
    L = L * (1 - phai * (1 - np.array([0.66, 0.55, 0.43], np.float32)))
    trai = np.clip((470 - xx) / 60, 0, 1)[..., None]
    L = L * (1 - trai * 0.64)
    if dem_tran:                                             # khung dọc thấy cả đèn trần: hạ thành ánh vàng dịu, không để đốm trắng gắt trôi ngang chỗ chữ
        v = np.exp(-(((xx - 770) / 120) ** 2 + ((yy - 250) / 140) ** 2) ** 3)[..., None]
        L = L * (1 - v) + np.minimum(L, np.array([0.46, 0.29, 0.14], np.float32)) * v
    L = np.dstack([ndi.gaussian_filter(L[..., c], do_mo) for c in range(3)])
    im = anh_npy("phong", L)
    m = mat_phong(im, le, sang, "phong")
    x0, x1, y0, y1, z1 = TUONG_TRAI, TUONG_PHAI, -2.6, TUONG_SAU, TRAN
    mat_phang("tuong_trai", [(x0, y0, 0), (x0, y1, 0), (x0, y1, z1), (x0, y0, z1)], m)
    mat_phang("tuong_sau", [(x0, y1, 0), (x1, y1, 0), (x1, y1, z1), (x0, y1, z1)], m)
    mat_phang("tuong_phai", [(x1, y1, 0), (x1, y0, 0), (x1, y0, z1), (x1, y1, z1)], m)
    mat_phang("san", [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], m)
    mat_phang("tran", [(x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)], m)
    for t in ("tuong_trai", "tuong_sau", "tuong_phai", "san", "tran"):
        bpy.data.objects[t].visible_shadow = False              # nắng lọt qua cửa, bóng do khung song riêng lo
    # tường phía sau lưng người xem: tối
    mat_phang("tuong_truoc", [(x1, y0, 0), (x0, y0, 0), (x0, y0, z1), (x1, y0, z1)], vl.don("tuong_toi", 0.05, 0.043, 0.038, 0.8, 0.0))
    return m


def ban():
    """Mặt bàn óc chó: khối riêng dày 32 mm, góc bo R130, mép lượn; UV theo mm thật để vân đúng cỡ."""
    x0, x1, y0, y1 = -1190.0, 330.0, 1350.0, 4650.0
    p = bo_goc([(x0, y0, 130), (x1, y0, 130), (x1, y1, 130), (x0, y1, 130)], kin=True, n=18)[0]
    z = MAT_BAN / MM
    o = dun("mat_ban", p, z - 32, z, "z", None, None, bo=5.0, doan=6)
    ap_dung(o)
    M = o.data
    lop = M.uv_layers.new(name="UV") if not M.uv_layers else M.uv_layers[0]
    co = np.empty(len(M.vertices) * 3); M.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    vi = np.empty(len(M.loops), int); M.loops.foreach_get("vertex_index", vi)
    c = co[vi]
    uv = np.stack([(c[:, 0] + 0.86) / 1.240, (c[:, 1] - 1.62) / 2.300], 1).astype(np.float32)
    lop.data.foreach_set("uv", uv.ravel())
    M.materials.clear(); M.materials.append(vl.go_ban())
    return o


def to_giay(tep, x, y, xoay, cong, k):
    """Tờ A4 ngang, cong nhẹ như giấy thật, đặt trên bàn."""
    W, H, nx, ny = 297.0, 210.0, 60, 42
    u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny), indexing="ij")
    z = 0.35 + 0.28 * k + cong * (np.clip(u - 0.62, 0, 1) ** 2 * 26 + np.clip(0.25 - v, 0, 1) ** 2 * 20) + 0.5 * np.sin(u * 5 + v * 3 + k) ** 2
    P = np.stack([(u - .5) * W, (v - .5) * H, z], -1).reshape(-1, 3)
    F = [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)]
    uv = np.stack([u, v], -1).reshape(-1, 2)[np.array(F).ravel()]
    o = luoi("giay", P, F, vl.giay(tep), None, goc=None, uv=uv)
    s = o.modifiers.new("day", "SOLIDIFY"); s.thickness = 0.00012; s.offset = -1
    o.location = (x, y, MAT_BAN); o.rotation_euler = (0, 0, math.radians(xoay))
    return o


def but_chi(x, y, xoay):
    g = rong("BUT_CHI")
    r = 3.6; L = 172
    son = vl.don("son_but", *[c * 0.9 for c in (0.0065, 0.043, 0.033)], 0.28, 0.0)
    luc = [(r * math.cos(math.radians(60 * i + 30)), r * math.sin(math.radians(60 * i + 30))) for i in range(6)]
    dun("than_but", luc, 0, L - 26, "x", son, g, bo=0.45, doan=3)
    go = vl.don("go_but", 0.52, 0.30, 0.15, 0.6, 0.0)
    tien("go_but", [(L - 26.2, 3.45, 0), (L - 7, 1.15, 0)], go, g, doan=6 * 12)
    tien("ruot", [(L - 7.05, 1.15, 0), (L - 0.8, 0.28, 0.2), (L - 0.5, 0.01, 0)], vl.don("chi", 0.025, 0.025, 0.028, 0.35, 0.3), g, doan=48)
    tien("dau_but", [(-0.6, 0.01, 0), (-0.6, 2.9, 0.5), (0.2, 3.3, 0)], vl.don("dau_but", 0.62, 0.55, 0.45, 0.5, 0.0), g, doan=48)
    g.location = (x, y, MAT_BAN + 0.0036 * math.cos(math.radians(30)) + 0.0009); g.rotation_euler = (0, 0, math.radians(xoay))
    return g


def nap_kinh(x, y, xoay):
    """Nắp ống kính 114 mm nằm ngửa trên bàn."""
    g = rong("NAP")
    d = vl.don("nhua_nap", 0.018, 0.018, 0.019, 0.46, 0.0)
    pts = [(0, 0.01, 0), (0, 57.5, 1.0), (13.5, 58.2, 0.8), (13.5, 55.8, 0.5), (3.2, 55.2, 1.0), (3.2, 0.01, 0)]
    o = tien("nap", [(a, b, c) for a, b, c in pts[::-1]], d, g, doan=256)
    from may_quay import khia
    khia("nap_khia", 3.0, 11.0, 58.9, 0.6, 120, d, g)
    g.location = (x, y, MAT_BAN + 0.0002); g.rotation_euler = (0, -math.pi / 2, math.radians(xoay))
    return g


def tach(x, y, xoay):
    """Tách gốm men xanh xám như trong ảnh của đội, cà phê còn nửa."""
    g = rong("TACH")
    m = vl.gom()
    than = [(6.5, 0.01, 0), (6.5, 33, 5), (88, 38.2, 0), (91, 39.2, 1.4), (91, 42.4, 1.5), (84, 42.8, 3), (10, 38.0, 6), (0, 33, 1.5), (0, 27, 0.8), (2.2, 25, 1), (2.2, 0.01, 0)]
    o = tien("tach", than[::-1], m, g, doan=192, n=6)
    tien("ca_phe", [(70, 37.0, 0), (70, 0.01, 0)], vl.don("ca_phe", 0.018, 0.0085, 0.0045, 0.05, 0.0), g, doan=128)
    # quai
    N, K = 60, 20
    q = np.linspace(math.radians(-78), math.radians(80), N)
    tamq = np.stack([46 + 25 * np.sin(q), 40 + 23 * np.cos(q)], 1)
    V = []
    t = np.gradient(tamq, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    for i in range(N):
        no = np.array([-t[i, 1], t[i, 0]])
        for k in range(K):
            a = 2 * math.pi * k / K
            c = tamq[i] + no * 3.9 * math.cos(a)
            V.append((c[0], c[1], 6.2 * math.sin(a)))
    F = [(i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k) for i in range(N - 1) for k in range(K)]
    luoi("quai", V, F, m, g, goc=None)
    g.location = (x, y, MAT_BAN + 0.0001); g.rotation_euler = (0, -math.pi / 2, math.radians(xoay))
    return g


def den(nang=5.0):
    """Nắng chiều qua cửa lưới (đèn mặt trời + khung song chắn), cửa sổ phía người xem, sáng hắt từ vách kính."""
    # hướng nắng: từ cửa lưới tường sau xuống mặt bàn
    cao, lech = math.radians(float(os.environ.get('MQ_CAO', 19))), math.radians(float(os.environ.get('MQ_LECH', 3)))
    d = Vector((math.sin(lech) * math.cos(cao), -math.cos(lech) * math.cos(cao), -math.sin(cao)))
    def mat_troi(ten, cs, goc_, nhan=None, bo=None, khuech=True, loang=True):
        s = bpy.data.lights.new(ten, "SUN"); s.energy = cs; s.angle = math.radians(goc_); s.color = (1.0, 0.70, 0.41)
        o = bpy.data.objects.new(ten, s); bpy.context.scene.collection.objects.link(o)
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("-Z", "Y")
        o.visible_diffuse, o.visible_glossy = khuech, loang
        nhom = bpy.data.collections.new("nhan_" + ten); bpy.context.scene.collection.children.link(nhom)
        for v in (nhan or [q for q in bpy.context.scene.objects if q.type == "MESH" and q not in bo]):
            nhom.objects.link(v)
        o.light_linking.receiver_collection = nhom
    # Mặt bàn nhìn ngược nắng ở góc rà sát sẽ loá trắng: tách phần khuếch tán và phần loáng để hạ riêng phần loáng.
    ban_ = [bpy.data.objects["mat_ban"]]
    mat_troi("nang", nang, 0.42, bo=ban_)
    mat_troi("nang_ban", nang * 1.45, 0.42, nhan=ban_, loang=False)
    mat_troi("nang_loang", nang * float(os.environ.get("MQ_LOANG", 0.20)), 0.7, nhan=ban_, khuech=False)
    # khung song: đặt cách máy 1,7 m ngược hướng nắng, chỉ dùng để đổ bóng
    tam = TAM_MAY + Vector((0.02, 0.02, -0.03)) - d * 1.7
    phai = d.cross(Vector((0, 0, 1))).normalized(); len_ = phai.cross(d).normalized()
    den_m = vl.don("song", 0.01, 0.01, 0.01, 0.8, 0.0)
    rongs, caos = 0.74, 0.44
    cot, hang = 4, 5
    thanh = []
    b = 0.016
    for i in range(cot + 1):
        x = -rongs / 2 + rongs * i / cot
        w = b if 0 < i < cot else 3.0
        cx = x if 0 < i < cot else (x - 1.5 if i == 0 else x + 1.5)
        thanh.append((cx, 0, w, 6.0))
    for j in range(hang + 1):
        y = -caos / 2 + caos * j / hang
        w = b * 0.72 if 0 < j < hang else 3.0
        cy = y if 0 < j < hang else (y - 1.5 if j == 0 else y + 1.5)
        thanh.append((0, cy, 6.0, w))
    for k, (cx, cy, w, h) in enumerate(thanh):
        c = tam + phai * cx + len_ * cy
        q = [c + phai * (sx * w / 2) + len_ * (sy * h / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        p = mat_phang(f"song_{k}", [tuple(v) for v in q], den_m)
        p.visible_camera = p.visible_diffuse = p.visible_glossy = p.visible_transmission = False
    return d


def tam_sang(ten, tam, nhin, rong_, cao_, sang, mau=(1, 1, 1), tep=None, thay=True, xem=False):
    """Tấm phát sáng (cửa sổ, vách kính): có thể mang ảnh cửa sổ thật."""
    tam = Vector(tam); n = (Vector(nhin) - tam).normalized()
    p = Vector((0, 0, 1)).cross(n).normalized(); l = n.cross(p)
    N = Nut(ten)
    if tep:
        tc = N("ShaderNodeTexCoord"); im = N.anh(os.path.join(TAM, tep), tc.outputs["UV"])
        mau = N.pha(1.0, im.outputs[0], list(mau), "MULTIPLY")
    e = N("ShaderNodeEmission", {"Color": mau, "Strength": sang})
    m = N.xong(e); m.cycles.emission_sampling = "FRONT"
    q = [tam + p * (sx * rong_ / 2) + l * (sy * cao_ / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o = mat_phang(ten, [tuple(v) for v in q], m)
    o.visible_camera = xem
    return o


def den_ong(goc):
    """Hai đèn viền nhỏ chỉ rọi ống kính và lá khẩu (light linking): ấm từ phía biển hộp đèn, mát từ phía cửa sổ."""
    nhom = bpy.data.collections.new("nhan_den_ong")
    bpy.context.scene.collection.children.link(nhom)
    ten = ("la_khau", "vong_truoc", "vat_truoc", "mat_so", "ong_truoc", "vong_cam", "rang_net")
    for o in goc.children:
        if o.name.split(".")[0] in ten:
            nhom.objects.link(o)
    M = ma_tran_may()
    for t, vt, kt, cs, mau in (("vien_am", (420, -300, 170), (0.16, 0.34), 2.0, (1.0, 0.66, 0.36)), ("vien_mat", (460, 250, 260), (0.30, 0.16), 2.0, (0.80, 0.91, 1.0))):
        l = bpy.data.lights.new(t, "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = kt; l.energy = cs; l.color = mau
        o = bpy.data.objects.new(t, l); bpy.context.scene.collection.objects.link(o)
        p = M @ (Vector(vt) * MM); d = (M @ Vector((0.12, 0, 0)) - p)
        o.location = p; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("-Z", "Y")
        o.light_linking.receiver_collection = nhom
        o.visible_camera = False


def den_than(goc):
    """Sáng hắt từ vách kính bên phải, chỉ rọi thân máy: hông máy lên một dải sáng dốc, rõ khe tản nhiệt, phím, cổng."""
    nhom = bpy.data.collections.new("nhan_den_than"); bpy.context.scene.collection.children.link(nhom)
    bo = ("la_khau", "vong_truoc", "vat_truoc", "mat_so", "long_truoc", "long_ong", "vanh_la", "vanh_kinh_1", "vanh_kinh_2", "kinh_1", "kinh_2")
    for o in goc.children:
        if o.type == "MESH" and o.name.split(".")[0] not in bo:
            nhom.objects.link(o)
    M = ma_tran_may(); m = float(os.environ.get("MQ_THAN", 1.4))
    for t, vt, kt, cs, mau in (("hat_than", (-1.75, 1.45, 0.62), (0.55, 0.85), 26.0 * m, (1.0, 0.91, 0.80)),):
        l = bpy.data.lights.new(t, "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = kt; l.energy = cs; l.color = mau
        o = bpy.data.objects.new(t, l); bpy.context.scene.collection.objects.link(o)
        p = M @ Vector(vt); d = (M @ Vector((-0.08, 0.05, 0.0)) - p)
        o.location = p; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("-Z", "Y")
        o.light_linking.receiver_collection = nhom
        o.visible_camera = False


def dung_canh(dem_tran=False):
    vl.xoa_kho()
    phong(dem_tran=dem_tran)
    ban()
    goc, la = dung_may()
    goc.matrix_world = ma_tran_may()
    M = ma_tran_may()

    def tren_ban(x, y):                      # toạ độ mm theo trục máy quay -> điểm trên bàn
        p = M @ Vector((x * MM, y * MM, 0)); return p.x, p.y
    g = math.degrees(M.to_euler().z)
    x, y = tren_ban(-40, 235); to_giay("giay_0.png", x, y, g + 96, 0.35, 0)
    x, y = tren_ban(-72, 262); to_giay("giay_1.png", x, y, g + 83, 0.8, 1)
    x, y = tren_ban(-8, 205); but_chi(x, y, g + 62)
    x, y = tren_ban(-215, 175); nap_kinh(x, y, 20)
    x, y = tren_ban(-330, -190); tach(x, y, g + 215)
    den()
    tam_sang("cua_so_truoc", (0.55, -1.9, 1.75), (-0.3, 2.6, 0.9), 3.0, 2.2, 6.0, (0.90, 0.96, 1.0), "cua_so.png")
    tam_sang("vach_phai", (2.05, 3.75, 1.35), (-0.2, 2.8, 0.85), 2.3, 1.7, 3.6, (1.0, 0.90, 0.78), "vach.png")
    bpy.context.view_layer.update()
    den_ong(goc)
    den_than(goc)
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    return goc, la
