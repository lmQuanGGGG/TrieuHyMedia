# -*- coding: utf-8 -*-
"""Bộ 3: kính lúp soi phim nhìn thẳng từ trên xuống, nền trong suốt; bóng đổ tách riêng.

python lup.py --ra THU_MUC_EXR [--ty 100] [--mau 256]     dựng bốn lượt: vat (vành + tay cầm), kinh (vệt phản sáng), nen_co / nen_khong (mặt bàn có và không có kính lúp, chia nhau ra bóng)
python lup.py --ghep THU_MUC_EXR                          ghi out/lup.webp, out/lup-bong.webp, out/lup.json

Kích thước đời thật (mm): kính phi 90, vành ngoài phi 105, dày 9; tay cầm óc chó dài 84. Toạ độ riêng: gốc = tâm kính, +x phải, +y lên (trong hình), z về phía người xem."""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector

import vat_lieu as vl
from chung import GOC, MM, TAM, Nut, ap_dung, lam_sach, luoi, rong, tien

N_ANH = 1200
KHUNG = 186.0                               # bề ngang khung, mm (chừa chỗ cho bóng ở đuôi tay cầm)
TAM_KINH = (62.5, 62.5)                     # tâm kính tính từ góc trên trái khung, mm
R_KINH, R_VANH = 45.0, 52.5
CAO = 9.0                                   # cao mặt vành trên mặt bàn
XOAY = -45.0                                # hướng tay cầm (độ, 0 = sang phải, âm = xuống dưới)


def truc_z(o):
    """Vật tiện quanh trục X -> quanh trục Z (đứng)."""
    M = o.data; c = np.empty(len(M.vertices) * 3); M.vertices.foreach_get("co", c); c = c.reshape(-1, 3)
    nn = np.empty(len(M.loops) * 3, np.float32); M.corner_normals.foreach_get("vector", nn); nn = nn.reshape(-1, 3)
    f = lambda a: np.stack([-a[:, 2], a[:, 1], a[:, 0]], 1)
    M.vertices.foreach_set("co", f(c).ravel()); M.update(); M.normals_split_custom_set(f(nn).tolist()); M.update()
    return o


def vanh_khia(mat, so=216):
    """Vành ngoài có khía thẳng: rãnh chữ V chạy suốt sườn và vát trên nên nhìn từ trên xuống vẫn thấy từng khía."""
    #      z     r ngoài  sâu khía
    ds = [(0.6, R_VANH - 1.0, 0.0), (1.2, R_VANH - 0.3, 0.30), (1.9, R_VANH, 0.62), (6.4, R_VANH, 0.62), (7.35, R_VANH - 0.75, 0.62), (8.15, R_VANH - 1.75, 0.50), (8.5, R_VANH - 2.35, 0.0)]
    m = 12; q = np.arange(so * m) * 2 * math.pi / (so * m); t = (np.arange(so * m) % m) / m
    hinh = np.interp(t, [0, 0.12, 0.30, 0.42, 0.58, 0.70, 0.88, 1.0], [0, 0, 0.72, 1, 1, 0.72, 0, 0])          # đỉnh răng phẳng, rãnh V tù đáy
    V, F = [], []
    for z, r, s in ds:
        rr = r - s * hinh; V += np.stack([rr * np.cos(q), rr * np.sin(q), np.full_like(q, z)], 1).tolist()
    n = len(q)
    for k in range(len(ds) - 1):
        F += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    return luoi("vanh_khia", V, F, mat, None, goc=28)


def go_tay():
    """Gỗ óc chó cho tay cầm: vân chạy dọc, toạ độ theo vật nên vân ôm đúng khối tiện."""
    n = Nut("go_tay")
    tc = n("ShaderNodeTexCoord")
    # khối gỗ xẻ lệch tâm: vòng năm là hàm khoảng cách tới trục cây nằm xa bên dưới tay cầm
    s = n("ShaderNodeSeparateXYZ", {"Vector": tc.outputs["Object"]})
    x, y, z = s.outputs[0], s.outputs[1], s.outputs[2]
    d1 = n("ShaderNodeCombineXYZ", {"X": n.toan("MULTIPLY", x, 9.0), "Y": n.toan("MULTIPLY", y, 46.0), "Z": n.toan("MULTIPLY", z, 46.0)})
    lech = n("ShaderNodeTexNoise", {"Vector": d1.outputs[0], "Scale": 1.0, "Detail": 3.0, "Roughness": 0.5})
    yy = n.toan("ADD", y, n.toan("ADD", 0.011, n.toan("MULTIPLY", x, 0.055)))
    zz = n.toan("ADD", z, 0.046)
    r = n.toan("SQRT", n.toan("ADD", n.toan("MULTIPLY", yy, yy), n.toan("MULTIPLY", zz, zz)))
    r = n.toan("ADD", r, n.toan("MULTIPLY", n.toan("SUBTRACT", lech.outputs[0], 0.5), 0.0085))
    vong = n.toan("FRACT", n.toan("MULTIPLY", r, 420.0))                                     # vòng năm ~2,4 mm
    vong = n.khoang(vong, 0.0, 1.0, 0.0, 1.0, muot=False)
    muon = n.toan("POWER", vong, 2.6)                                                        # gỗ muộn sậm dần rồi ngắt gấp
    sang = n.toan("MULTIPLY", n.khoang(vong, 0.0, 0.07), 1.0)
    muon = n.toan("MAXIMUM", muon, n.toan("SUBTRACT", 1.0, sang))
    d2 = n("ShaderNodeCombineXYZ", {"X": n.toan("MULTIPLY", x, 60.0), "Y": n.toan("MULTIPLY", y, 1900.0), "Z": n.toan("MULTIPLY", z, 1900.0)})
    tho = n("ShaderNodeTexNoise", {"Vector": d2.outputs[0], "Scale": 1.0, "Detail": 3.0, "Roughness": 0.6})
    d3 = n("ShaderNodeCombineXYZ", {"X": n.toan("MULTIPLY", x, 150.0), "Y": n.toan("MULTIPLY", y, 3400.0), "Z": n.toan("MULTIPLY", z, 3400.0)})
    mach = n("ShaderNodeTexNoise", {"Vector": d3.outputs[0], "Scale": 1.0, "Detail": 1.0})
    mach = n.khoang(mach.outputs[0], 0.655, 0.73)                                            # lỗ mạch ngắn, sẫm
    d4 = n("ShaderNodeCombineXYZ", {"X": n.toan("MULTIPLY", x, 14.0), "Y": n.toan("MULTIPLY", y, 70.0), "Z": n.toan("MULTIPLY", z, 70.0)})
    dai = n("ShaderNodeTexNoise", {"Vector": d4.outputs[0], "Scale": 1.0, "Detail": 2.0})
    m = n.pha(n.toan("MULTIPLY", muon, 0.72), [0.142, 0.072, 0.034], [0.046, 0.022, 0.011])
    m = n.pha(n.toan("MULTIPLY", n.khoang(dai.outputs[0], 0.42, 0.70), 0.45), m, [0.066, 0.036, 0.022])
    m = n.pha(n.toan("MULTIPLY", n.khoang(tho.outputs[0], 0.35, 0.70), 0.30), m, [0.178, 0.098, 0.050])
    m = n.pha(n.toan("MULTIPLY", mach, 0.70), m, [0.016, 0.009, 0.006])
    b = n("ShaderNodeBump", {"Height": n.toan("SUBTRACT", n.toan("MULTIPLY", tho.outputs[0], 0.25), mach), "Strength": 0.55, "Distance": 0.00006})
    rg = n.toan("ADD", 0.34, n.toan("ADD", n.toan("MULTIPLY", tho.outputs[0], 0.10), n.toan("MULTIPLY", mach, 0.25)))
    return n.xong(n("ShaderNodeBsdfPrincipled", {"Base Color": m, "Roughness": rg, "Specular IOR Level": 0.42, "Coat Weight": 0.18, "Coat Roughness": 0.22, "Normal": b.outputs[0]}))


def nhom_tien():
    """Mặt vành tiện tròn: vết dao đồng tâm rất mảnh nên ánh sáng loé thành dải hướng tâm như vòng kim loại thật."""
    n = Nut("nhom_tien"); tc = n("ShaderNodeTexCoord")
    s = n("ShaderNodeSeparateXYZ", {"Vector": tc.outputs["Object"]})
    r = n.toan("SQRT", n.toan("ADD", n.toan("MULTIPLY", s.outputs[0], s.outputs[0]), n.toan("MULTIPLY", s.outputs[1], s.outputs[1])))
    v = n("ShaderNodeTexNoise", {"Vector": n("ShaderNodeCombineXYZ", {"X": n.toan("MULTIPLY", r, 9000.0)}).outputs[0], "Scale": 1.0, "Detail": 2.0})
    lo = n("ShaderNodeTexNoise", {"Vector": tc.outputs["Object"], "Scale": 55.0, "Detail": 5.0})
    b = n("ShaderNodeBump", {"Height": v.outputs[0], "Strength": 0.25, "Distance": 0.00001})
    tg = n("ShaderNodeTangent", direction_type="RADIAL", axis="Z")
    mau_ = n.pha(n.khoang(lo.outputs[0], 0.40, 0.75), [0.040, 0.040, 0.042], [0.064, 0.062, 0.060])
    return n.xong(n("ShaderNodeBsdfPrincipled", {"Base Color": mau_, "Metallic": 0.65, "Roughness": n.toan("ADD", 0.27, n.toan("MULTIPLY", lo.outputs[0], 0.12)), "Anisotropic": 0.75, "Tangent": tg.outputs[0], "Specular IOR Level": 0.6, "Normal": b.outputs[0]}))


def vat():
    den, canh = vl.nhom_den(1.0, 0.38), vl.canh_mon()
    vanh_khia(vl.nhom_den(1.25, 0.32))
    # mặt vành: bậc phẳng, rãnh mảnh, lòng vát xuống kính (đi từ ngoài vào trong thì pháp tuyến phải hướng lên)
    mat_ = [(8.5, R_VANH - 2.35, 0), (8.9, R_VANH - 2.75, 0.25), (8.9, 48.35, 0.18), (8.55, 48.15, 0.10), (8.55, 47.75, 0.10), (8.9, 47.55, 0.18), (8.9, 46.7, 0.35), (7.4, 45.35, 0.35), (6.2, 45.25, 0.10), (6.2, 44.6, 0)]
    truc_z(tien("mat_vanh", mat_[::-1], nhom_tien(), None, doan=720, n=4))
    for r, z in ((R_VANH - 2.72, 8.70), (48.28, 8.72), (47.62, 8.72), (46.72, 8.66)):               # mép mòn lộ nhôm: vòng chỉ mảnh bắt sáng
        truc_z(tien("canh_vanh", [(z - 0.10, r - 0.24, 0), (z + 0.24, r - 0.17, 0.16), (z + 0.24, r + 0.17, 0.16), (z - 0.10, r + 0.24, 0)], canh, None, doan=720, n=5))
    truc_z(tien("day_vanh", [(0.6, 44.6, 0), (0.6, R_VANH - 1.0, 0)], den, None, doan=360))
    truc_z(tien("long_vanh", [(6.2, 44.6, 0), (0.6, 44.6, 0)], vl.den_nham(), None, doan=360))
    # tay cầm: trục X riêng, xoay về góc dưới phải; tâm trục cao 6,5 mm
    g = rong("TAY"); z0 = 6.0
    co = [(50.2, 0.01, 0), (50.2, 5.6, 0.5), (53.6, 5.6, 0.6), (54.6, 4.7, 0.5), (57.4, 4.7, 0.6), (58.6, 6.4, 0.5), (59.4, 7.0, 0.4), (66.6, 7.3, 0.4), (67.2, 6.9, 0.25), (67.2, 5.0, 0)]
    tien("co_noi", co, den, g, doan=128, n=5)
    # vòng khía nhỏ trên khâu nối
    from may_quay import khia
    khia("khia_noi", 60.6, 65.2, 7.75, 0.42, 56, vl.nhom_den(1.0, 0.34), g)
    from scipy.interpolate import CubicSpline
    cs = CubicSpline([67.6, 74, 86, 100, 114, 128, 138, 145.0], [6.95, 7.25, 8.35, 9.35, 9.75, 9.35, 8.45, 7.45])
    than = [(67.15, 5.0, 0), (67.2, 6.7, 0.3)] + [(x, float(cs(x)), 60) for x in np.linspace(68.0, 144.4, 34)] + [(145.4, 7.2, 0.5), (145.6, 5.0, 0)]
    tien("than_go", than, go_tay(), g, doan=192, n=3)
    tien("chot_dau", [(145.5, 5.0, 0), (145.5, 7.05, 0.2), (147.6, 7.05, 0.6), (149.4, 5.6, 1.6), (149.9, 0.01, 0)], den, g, doan=128, n=6)
    g.location = (0, 0, z0 * MM); g.rotation_euler = (0, 0, math.radians(XOAY))
    return g


def kinh():
    """Hai mặt thấu kính, chỉ dùng cho lượt phản sáng: mặt trên lồi cho ô cửa sổ cong ở góc trên trái, mặt dưới cho vệt nhạt lộn ngược ở góc đối diện."""
    ds = []
    for ten, R, dau, he in (("mat_tren", 104.0, 1, [0.95, 0.98, 1.0]), ("mat_duoi", 128.0, -1, [0.52, 0.56, 0.60])):
        n = Nut(ten)
        fr = n("ShaderNodeFresnel", IOR=1.52)
        g = n("ShaderNodeBsdfAnisotropic", {"Color": he, "Roughness": 0.03})
        t = n("ShaderNodeBsdfTransparent")
        x = n("ShaderNodeMixShader"); n.dat(x.inputs[0], fr.outputs[0]); n.dat(x.inputs[1], t.outputs[0]); n.dat(x.inputs[2], g.outputs[0])
        pts = [(4.0 + dau * (2.0 + math.sqrt(R * R - r * r) - math.sqrt(R * R - R_KINH ** 2)), r, 0) for r in np.linspace(0.001, R_KINH + 0.2, 90)]
        o = truc_z(tien(ten, pts, n.xong(x), None, doan=360))
        o.data.shade_smooth(); ds.append(o)
    return ds


def tam_den(ten, vt, muc, kt, sang, mau_, nep=(0, 0)):
    """Cửa sổ có nẹp (để vệt phản sáng trong kính ra ô cửa sổ) + phát sáng thật."""
    vt = Vector(vt); n_ = (Vector(muc) - vt).normalized(); p = Vector((0, 1, 0)).cross(n_).normalized(); l = n_.cross(p)
    N = Nut(ten); tc = N("ShaderNodeTexCoord"); s = N("ShaderNodeSeparateXYZ", {"Vector": tc.outputs["UV"]})
    t = None
    for i, k in enumerate(nep):
        if not k:
            continue
        v = N.toan("PINGPONG", N.toan("MULTIPLY", s.outputs[i], float(k)), 0.5)
        v = N.khoang(v, 0.022, 0.040); t = v if t is None else N.toan("MULTIPLY", t, v)
    e = N("ShaderNodeEmission", {"Color": mau_, "Strength": sang if t is None else N.toan("MULTIPLY", t, sang)})
    m = N.xong(e)
    q = [vt + p * (sx * kt[0] / 2) + l * (sy * kt[1] / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o = luoi(ten, [tuple(x / MM for x in v) for v in q], [(0, 1, 2, 3)], m, None, goc=None, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    o.visible_camera = False
    return o


def main():
    p = argparse.ArgumentParser(); p.add_argument("--ra", default=""); p.add_argument("--ty", type=int, default=100); p.add_argument("--mau", type=int, default=256); p.add_argument("--ghep", default=""); p.add_argument("--luot", default="vat,kinh,nen_co,nen_khong"); p.add_argument("--dich", default=os.path.join(GOC, "out"))
    a = p.parse_args()
    if a.ra:
        os.makedirs(a.ra, exist_ok=True); lam_sach(); vl.xoa_kho()
        sc = bpy.context.scene; g = vat(); mk = kinh()
        for o in list(sc.objects):
            if o.type == "MESH" and o.modifiers:
                ap_dung(o)
        vat_ = [o for o in sc.objects if o.type == "MESH" and o not in mk]
        den_ = [tam_den("cua_so", (-0.34, 0.40, 0.60), (0, 0, 0), (0.40, 0.30), 24.0, (0.97, 0.985, 1.0), (2, 1)),
                tam_den("am", (0.62, 0.06, 0.24), (0.03, -0.03, 0), (0.10, 0.62), 9.0, (1.0, 0.72, 0.45)),
                tam_den("tran", (0.10, -0.36, 1.10), (0, 0, 0), (0.9, 0.5), 1.5, (1.0, 0.95, 0.88))]
        w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.010, 0.010, 0.011, 1)
        # mặt giấy ấm dưới kính hắt sáng lên lòng vành, không hiện trong hình
        ban = luoi("ban", [(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [(0, 1, 2, 3)], vl.don("ban", 0.42, 0.40, 0.36, 0.8, 0.0), None, goc=None)
        ban.visible_camera = False
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
        cam.data.type = "ORTHO"; cam.data.ortho_scale = KHUNG * MM
        cam.location = ((KHUNG / 2 - TAM_KINH[0]) * MM, (TAM_KINH[1] - KHUNG / 2) * MM, 1.0)
        sc.render.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = a.mau; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.008
        c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "ACCURATE"; c.max_bounces = 6; c.seed = 3
        sc.render.film_transparent = True; sc.view_settings.view_transform = "Raw"
        sc.render.resolution_x = sc.render.resolution_y = N_ANH; sc.render.resolution_percentage = a.ty
        im = sc.render.image_settings; im.file_format = "OPEN_EXR"; im.color_mode = "RGBA"; im.color_depth = "16"; im.exr_codec = "ZIP"
        for t in a.luot.split(","):
            for o in mk:
                o.hide_render = t != "kinh"
            nen = t.startswith("nen")
            ban.location.z = -0.010 if nen else 0.0                  # lúc soi, kính nhấc khỏi phim chừng 10 mm nên bóng mềm và lệch ra ngoài vành
            ban.visible_camera = nen
            for o in vat_:
                o.visible_camera = t == "vat"; o.hide_render = t in ("kinh", "nen_khong")
            sc.render.filepath = os.path.join(a.ra, f"_tam_{t}.exr"); bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, os.path.join(a.ra, t + ".exr")); print("xong", t, flush=True)
    if a.ghep:
        from PIL import Image
        from ghep import ghi
        from mau import cham, doc, srgb
        V, K, B1, B0 = [doc(os.path.join(a.ghep, t + ".exr")) for t in ("vat", "kinh", "nen_co", "nen_khong")]
        n = V.shape[0]; k = n / KHUNG
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) + 0.5
        r = np.hypot(xx - TAM_KINH[0] * k, yy - TAM_KINH[1] * k) / k
        A = np.clip(V[..., 3], 0, 1)
        # vệt phản sáng: đổi độ chói thành độ phủ, để đặt lên nền nào cũng ra ánh sáng chứ không ra sương
        L = np.maximum(K[..., :3], 0) * 1.25; m = L.max(2)
        phu = 0.42 * (1 - np.exp(-m * 1.35)) * (r < R_KINH + 0.6)
        mau_k = srgb(L / np.maximum(m, 1e-4)[..., None])                                                # trắng lạnh hẳn, để trên giấy sáng vẫn là vệt sáng
        # mép kính dày: quầng tối mảnh sát vành
        ria = np.clip((r - (R_KINH - 5.5)) / 5.5, 0, 1); toi = 0.34 * ria ** 2.6 * (r < R_KINH + 0.6)
        a_kinh = phu + toi * (1 - phu); C_kinh = mau_k * phu[..., None]                                   # nhân sẵn
        C_vat = cham(V[..., :3] / np.maximum(A, 1e-3)[..., None], 1.06) * A[..., None]
        At = A + a_kinh * (1 - A); C = C_vat + C_kinh * (1 - A)[..., None]
        ra = a.dich; os.makedirs(ra, exist_ok=True)
        ghi(os.path.join(ra, "lup.webp"), np.clip(C / np.maximum(At, 1e-3)[..., None], 0, 1), At, 88)
        Y = np.array([0.2126, 0.7152, 0.0722], np.float32)
        b = np.clip(1 - (B1[..., :3] @ Y) / np.maximum(B0[..., :3] @ Y, 1e-5), 0, 1)                    # phần sáng bị kính lúp che mất
        b = np.clip(b - 0.012, 0, 1) / 0.988                                                          # bỏ lớp mờ gần bằng 0 trải khắp khung
        mep = np.minimum.reduce([xx, yy, n - xx, n - yy]) / n                                          # tắt êm trước mép hình, không để lộ đường cắt
        b = 0.80 * b * np.clip(mep / 0.035, 0, 1) ** 2 * (3 - 2 * np.clip(mep / 0.035, 0, 1))
        nen = np.array([0.055, 0.050, 0.046], np.float32)                                               # bóng ngả ấm, không đen tuyền
        ghi(os.path.join(ra, "lup-bong.webp"), np.broadcast_to(nen, (n, n, 3)).copy(), b, 80)
        o = {"_giai_thich": "Hai hình cùng khung 1200×1200, đặt chồng khít lên nhau. tam và ban_kinh tính theo phần trăm bề ngang hình (hình vuông nên bề cao như nhau).",
             "rong": N_ANH, "cao": N_ANH, "tam": {"x": round(TAM_KINH[0] / KHUNG * 100, 3), "y": round(TAM_KINH[1] / KHUNG * 100, 3)}, "ban_kinh": round(44.6 / KHUNG * 100, 3),
             "ban_kinh_vanh_ngoai": round(R_VANH / KHUNG * 100, 3), "huong_tay_cam_do": -XOAY, "px": {"x": round(TAM_KINH[0] / KHUNG * N_ANH, 1), "y": round(TAM_KINH[1] / KHUNG * N_ANH, 1), "r": round(44.6 / KHUNG * N_ANH, 1)}}
        f = os.path.join(ra, "lup.json"); open(f + ".tam", "w").write(json.dumps(o, ensure_ascii=False, indent=1)); os.replace(f + ".tam", f); print("ghi", ra)


if __name__ == "__main__":
    main()
