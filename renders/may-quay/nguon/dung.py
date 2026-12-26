# -*- coding: utf-8 -*-
"""Lượt hình chính bằng Cycles: xuất EXR nửa độ chính xác (RGBA nhân sẵn alpha, đã khử hạt OIDN).

python dung.py --kieu ngang --khung 0,20,52 --ty 50 --mau 48 --ra THU_MUC [--rong 2560 --cao 1600]"""
import argparse
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np

import canh
from chung import MM, ap_dung, lam_sach
from duong_may import CAM, Duong, buoc


def cai_dat(sc, a, D):
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device = "CPU"
    c.samples = a.mau
    c.use_adaptive_sampling = True
    c.adaptive_threshold = a.nguong
    c.adaptive_min_samples = max(16, a.mau // 6)
    c.use_denoising = not a.tho
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.denoising_prefilter = "ACCURATE"
    c.denoising_quality = "HIGH"
    c.seed = a.hat
    c.use_animated_seed = False
    c.max_bounces = 10; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transmission_bounces = 10; c.transparent_max_bounces = 12
    c.caustics_reflective = False; c.caustics_refractive = False
    c.sample_clamp_indirect = 4.0; c.sample_clamp_direct = 0.0
    c.blur_glossy = 0.6
    c.film_transparent_glass = True; c.film_transparent_roughness = 0.05
    c.pixel_filter_type = "BLACKMAN_HARRIS"; c.filter_width = 1.4
    c.use_light_tree = True
    sc.render.film_transparent = True
    sc.render.use_persistent_data = True
    sc.render.threads_mode = "AUTO"
    sc.render.resolution_x = a.rong or D.W
    sc.render.resolution_y = a.cao or D.H
    sc.render.resolution_percentage = a.ty
    sc.view_settings.view_transform = "Raw"
    im = sc.render.image_settings
    im.file_format = "OPEN_EXR"; im.color_mode = "RGBA"; im.color_depth = "16"; im.exr_codec = "ZIP"


def dat_may(sc, D, t, W):
    k = D.tai(t)
    cam = sc.camera
    cam.matrix_world = k["M"]
    d = cam.data
    d.sensor_fit = "HORIZONTAL"; d.sensor_width = CAM; d.lens = k["f"]
    d.clip_start = 0.001; d.clip_end = 60
    d.dof.use_dof = True; d.dof.focus_distance = k["net"]; d.dof.aperture_fstop = k["N"]; d.dof.aperture_blades = 0
    return k


def dong_bang():
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o.modifiers and not o.hide_render:
            ap_dung(o)
    for o in list(bpy.context.scene.objects):
        if o.hide_render:
            bpy.data.objects.remove(o)


def toan_canh(sc, a, goc):
    """Toàn cảnh 360° nhìn từ đầu ống kính (ẩn máy quay) để làm phản chiếu trong kính."""
    from mathutils import Matrix
    from may_quay import VONG_TRUOC_X
    c = sc.camera; d = c.data
    d.type = "PANO"
    try:
        d.panorama_type = "EQUIRECTANGULAR"
    except AttributeError:
        d.cycles.panorama_type = "EQUIRECTANGULAR"
    p = canh.ma_tran_may() @ __import__("mathutils").Vector((VONG_TRUOC_X * MM, 0, 0))
    c.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(math.pi / 2, 4, "X")      # nhìn +Y, đứng thẳng
    d.dof.use_dof = False; d.clip_start = 0.001
    for o in goc.children_recursive:
        o.hide_render = True
    for t in ("cua_so_truoc", "vach_phai"):
        bpy.data.objects[t].visible_camera = True
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 2048, 1024, 100
    sc.render.film_transparent = False
    sc.render.filepath = a.toan_canh
    bpy.ops.render.render(write_still=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--kieu", default="ngang"); p.add_argument("--khung", default="0")
    p.add_argument("--ty", type=int, default=100); p.add_argument("--mau", type=int, default=96); p.add_argument("--nguong", type=float, default=0.02)
    p.add_argument("--ra", required=True); p.add_argument("--rong", type=int, default=0); p.add_argument("--cao", type=int, default=0)
    p.add_argument("--tho", action="store_true"); p.add_argument("--blend", default=""); p.add_argument("--soi", default="", help="x,y,z;tx,ty,tz;f;N (mm, hệ máy quay): đặt máy soi chi tiết"); p.add_argument("--toan-canh", default=""); p.add_argument("--hat", type=int, default=7); p.add_argument("--an", default="", help="ẩn vật theo tên, để dò lỗi"); p.add_argument("--vung", default="", help="x0,y0,x1,y1 theo phần trăm khung (gốc trên trái): chỉ dựng vùng này để soi")
    a = p.parse_args(sys.argv[1:])
    os.makedirs(a.ra, exist_ok=True)
    t0 = time.time()
    lam_sach()
    sc = bpy.context.scene
    D = Duong(a.kieu).chuan_day()
    goc, la = canh.dung_canh(dem_tran=a.kieu == "doc")
    bpy.context.view_layer.update()
    dong_bang()
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cai_dat(sc, a, D)
    # tấm lót sau lá khẩu: che lỗ ở các khung trước mốc dừng
    from chung import luoi
    import vat_lieu as vl
    vong = [(44.0 * math.cos(i * math.pi / 48), 44.0 * math.sin(i * math.pi / 48)) for i in range(96)]          # đĩa tròn nằm gọn trong vỏ ống
    lot = luoi("lot", [(96, y, z) for y, z in vong], [tuple(range(96))], vl.lot_sang(), goc, goc=None)
    lot2 = luoi("lot2", [(96.5, y, z) for y, z in vong], [tuple(range(96))], vl.thung(), goc, goc=None)
    for t in filter(None, a.an.split(",")):
        for o in sc.objects:
            if o.name.split(".")[0] == t:
                o.hide_render = True
    if a.toan_canh:
        toan_canh(sc, a, goc); return
    print(f"dựng cảnh {time.time() - t0:.1f}s; f_cuoi={D.f_cuoi:.1f} x_ao={D.x_ao:.1f} r_goc={D.r_goc:.2f}", flush=True)
    if a.blend:
        bpy.ops.wm.save_as_mainfile(filepath=a.blend)
    if a.vung:
        x0, y0, x1, y1 = [float(x) / 100 for x in a.vung.split(",")]; r = sc.render
        r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0
    ks = []
    for s in a.khung.split(","):
        if "-" in s:
            x, y = s.split("-"); ks += list(range(int(x), int(y) + 1))
        else:
            ks.append(int(s))
    for k in ks:
        dich = os.path.join(a.ra, f"{k:03d}.exr")
        if os.path.exists(dich):
            continue
        t1 = time.time()
        q = dat_may(sc, D, k, a.rong or D.W)
        if a.soi:
            from mathutils import Vector
            v, m, f, N = a.soi.split(";"); v, m = [Vector([float(x) for x in s.split(",")]) for s in (v, m)]
            sc.camera.matrix_world = canh.ma_tran_may() @ D._ngam(v, m, 0.5, 0.5, float(f))
            sc.camera.data.lens = float(f); sc.camera.data.dof.focus_distance = (m - v).length * MM; sc.camera.data.dof.aperture_fstop = float(N)
        la.dat(la.goc(q["r"]), buoc((12.0 - q["goc"]) / 9.0))
        vl.la_khau().node_tree.nodes["hien"].inputs[0].default_value = buoc((25.0 - q["goc"]) / 14.0) * (0.56 + 0.44 * buoc((k - D.moc[2]) / (D.moc[3] - D.moc[2])))     # lúc dừng lá còn chìm sâu, đẩy vào mới sáng dần
        lot.hide_render = k >= D.moc[1]; lot2.hide_render = not lot.hide_render
        vl.lot_sang().node_tree.nodes["e"].inputs["Strength"].default_value = buoc((k - D.moc[1] + 9) / 9.0) / 1.25     # chia PHOI của ghep.py
        tam = os.path.join(a.ra, f"_tam_{k:03d}.exr")
        sc.render.filepath = tam
        bpy.ops.render.render(write_still=True)
        os.replace(tam, dich)
        print(f"khung {k:03d}: {time.time() - t1:.1f}s", flush=True)


main()
