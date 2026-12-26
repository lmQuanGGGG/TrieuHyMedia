# -*- coding: utf-8 -*-
"""Bộ 2: bảng cờ-lắp đánh cảnh, nhìn thẳng mặt, nền trong suốt.

python clap.py --ra THU_MUC_EXR [--khung 0-15] [--ty 100] [--mau 128]     dựng
python clap.py --ghep THU_MUC_EXR                                          ghi out/clap/*.webp + o.json

Kích thước đời thật (mm): bảng 320 × 206, dày 7; thanh gõ 320 × 26, dày 9. Máy đặt cách 1,25 m, nhìn thẳng góc nên mặt bảng là chữ nhật đúng."""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

import vat_lieu as vl
from chung import GOC, MM, TAM, Nut, ap_dung, dun, hop, lam_sach, luoi, rong, tien, tuyen_tinh
from hoa_tiet import buoc, on

W, H = 1600, 1360
# khung hình đo trên mặt phẳng mặt bảng (mm): đủ chỗ cho thanh gõ mở 24 độ nằm trọn trong hình
KHUNG = 434.0
XA = 1.25                                                   # máy cách mặt bảng, m
BX0, BX1, BZ0, BZ1 = -160.0, 160.0, -103.0, 103.0          # bảng (gồm cả thanh gõ dưới gắn cố định)
THANH = 26.0                                                # bề cao mỗi thanh gõ
MAT_Z1 = BZ1 - THANH                                        # mép trên của mặt bảng viết chữ (dưới thanh cố định)
LE = 8.0                                                    # lề quanh các ô
CHOT = (BX0 + 13.0, BZ1 + 0.4)                              # tâm bản lề
GOC_MO = 24.0
TAM_NHIN = (0.0, (BZ0 - 5.5) + KHUNG * H / W / 2)           # tâm khung (x, z): bảng giữa bề ngang, đáy cách mép 5,5 mm


def o_bang():
    """Các ô trên mặt bảng (mm): hàng trên 1 ô 38%, giữa 3 ô 34%, dưới 2 ô 28%."""
    x0, x1, z0, z1 = BX0 + LE, BX1 - LE, BZ0 + LE, MAT_Z1 - LE
    h = z1 - z0; a, b = z1 - 0.38 * h, z1 - 0.72 * h
    ds = [("tren", x0, x1, a, z1)]
    for i in range(3):
        ds.append((f"giua_{i + 1}", x0 + (x1 - x0) * i / 3, x0 + (x1 - x0) * (i + 1) / 3, b, a))
    for i in range(2):
        ds.append((f"duoi_{i + 1}", x0 + (x1 - x0) * i / 2, x0 + (x1 - x0) * (i + 1) / 2, z0, b))
    return ds


def pct(x, z):
    k = W / KHUNG
    return (50 + (x - TAM_NHIN[0]) * k / W * 100, 50 - (z - TAM_NHIN[1]) * k / H * 100)


def ve_mat():
    """Mặt bảng: sơn đen than, bụi phấn đã lau nhiều lần, kẻ sơn trắng ngà mảnh, tróc chỗ mép."""
    P = 12; rng = np.random.default_rng(11)
    w, h = int((BX1 - BX0) * P), int((BZ1 - BZ0) * P)
    # phấn đã lau: từng nhát khăn đi vòng cung, mỗi nhát xoá bớt nhát trước, để lại sọc mảnh theo hướng tay và gờ phấn dồn ở mép khăn
    import cv2
    q = 3; hh, ww = h // q, w // q; pm = P / q
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32) / pm                      # mm
    bui = np.full((hh, ww), 0.34, np.float32) + 0.05 * on(rng, hh, ww, 90, 120, 3)
    def nhat(cx, cy, r, q0, dq, rongk, muc):
        nonlocal bui
        dx, dy = xx - cx, yy - cy
        d = np.hypot(dx, dy) - r; g = np.abs((np.arctan2(dy, dx) - q0 + np.pi) % (2 * np.pi) - np.pi)
        m = buoc(rongk - np.abs(d), 0, 5.0) * buoc(dq - g, 0, 0.22 * dq)
        n1 = np.convolve(rng.normal(0, 1, 4096), np.hanning(9) / np.hanning(9).sum(), "same"); n2 = np.convolve(rng.normal(0, 1, 4096), np.hanning(61) / np.hanning(61).sum(), "same")
        i = np.clip((d + rongk + 4) / (2 * rongk + 8) * 1400, 0, 4000).astype(np.int32)
        soc = 0.085 * n1[i] + 0.40 * n2[i]
        gon = np.exp(-((np.abs(d) - rongk + 3.0) / 1.6) ** 2)                  # gờ phấn hai mép khăn
        t = np.clip(muc + soc + 0.10 * gon, 0, 1.2)
        k = m * 0.72
        bui = bui * (1 - k) + t * k
    W_, H_ = BX1 - BX0, BZ1 - BZ0
    for i in range(30):                                                        # người lau đứng trước bảng: cung quanh vai, chủ yếu quét ngang
        r = rng.uniform(260, 620); x = rng.uniform(0.0, 1.0) * W_; y = rng.uniform(0.12, 1.02) * H_
        nghieng = rng.normal(0, 0.35)
        cx, cy = x + r * math.sin(nghieng), y + r * math.cos(nghieng)
        nhat(cx, cy, r, math.atan2(y - cy, x - cx), rng.uniform(60, 190) / r, rng.uniform(13, 27), rng.uniform(0.20, 0.52))
    bui = np.clip(bui, 0, 1.2)
    ria = np.minimum(np.minimum(xx, W_ - xx), np.minimum(yy, H_ - yy))
    bui += 0.24 * np.exp(-ria / 3.5) * (0.6 + 0.4 * on(rng, hh, ww, 26, 26, 3)).clip(0, 1.4) + 0.16 * np.exp(-np.abs(yy - THANH - 1.2) / 2.4)
    bui = cv2.resize(bui, (w, h), interpolation=cv2.INTER_CUBIC)
    may = cv2.resize(on(rng, hh, ww, 110, 140, 4), (w, h), interpolation=cv2.INTER_LINEAR)
    hat = on(rng, h, w, 3, 3, 2)
    bui = np.clip(bui * (0.90 + 0.10 * hat), 0, 1.4)
    # kẻ sơn
    ke = Image.new("L", (w, h), 0); d = ImageDraw.Draw(ke)
    def px(x, z):
        return ((x - BX0) * P, (BZ1 - z) * P)
    day = 0.85 * P
    vien = [min(o[1] for o in o_bang()), max(o[2] for o in o_bang()), min(o[3] for o in o_bang()), max(o[4] for o in o_bang())]
    def doan(a, b, t=1.0):
        (x0, y0), (x1, y1) = px(*a), px(*b)
        d.rectangle([min(x0, x1) - day * t / 2, min(y0, y1) - day * t / 2, max(x0, x1) + day * t / 2, max(y0, y1) + day * t / 2], fill=255)
    for a, b in (((vien[0], vien[2]), (vien[1], vien[2])), ((vien[0], vien[3]), (vien[1], vien[3])), ((vien[0], vien[2]), (vien[0], vien[3])), ((vien[1], vien[2]), (vien[1], vien[3]))):
        doan(a, b, 1.35)
    os_ = o_bang()
    doan((vien[0], os_[0][3]), (vien[1], os_[0][3])); doan((vien[0], os_[1][3]), (vien[1], os_[1][3]))
    for i in (1, 2):
        doan((os_[i][2], os_[i][3]), (os_[i][2], os_[i][4]))
    doan((os_[4][2], os_[4][3]), (os_[4][2], os_[4][4]))
    ke = ndi.gaussian_filter(np.asarray(ke, np.float32) / 255, 0.9)
    mon = buoc(on(rng, h, w, 30, 44, 4) + 0.35 * on(rng, h, w, 4, 4, 1), 1.75, 2.35)
    ke = ke * (1 - 0.70 * mon) * (0.93 + 0.07 * hat)
    # xước, tróc nhẹ
    xu = Image.new("L", (w, h), 0); d = ImageDraw.Draw(xu)
    for _ in range(150):
        x, y = rng.uniform(0, w), rng.uniform(0, h); q = rng.uniform(0, math.pi); L = rng.gamma(2, 9) * P
        d.line([(x, y), (x + L * math.cos(q), y + L * math.sin(q))], fill=int(rng.uniform(30, 130)), width=int(rng.integers(1, 3)))
    xu = ndi.gaussian_filter(np.asarray(xu, np.float32) / 255, 0.7)
    den = np.array(tuyen_tinh((0.130, 0.133, 0.137))); phan = np.array([0.50, 0.50, 0.485]); son = np.array([0.72, 0.70, 0.64])
    c = den * (1 + 0.05 * may[..., None])
    t = np.clip(0.135 * bui + 0.05 * xu, 0, 1)[..., None]
    c = c * (1 - t) + phan * t
    k = ke[..., None]
    c = c * (1 - k) + (son * (0.88 + 0.06 * may[..., None])) * k
    nham = np.clip(0.52 + 0.18 * bui + 0.05 * hat, 0, 1)
    cao = 0.5 + 0.35 * ke - 0.25 * xu + 0.05 * hat
    from mau import srgb
    Image.fromarray((srgb(c) * 255 + .5).astype(np.uint8)).save(os.path.join(TAM, "clap_mat.png"))
    Image.fromarray((np.clip(np.dstack([nham, cao, np.zeros_like(cao)]), 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(TAM, "clap_phu.png"))


def ve_thanh(ten, hat, chieu):
    """Thanh gõ: gỗ sơn sọc chéo kem và đen, sơn quét tay, mòn lộ gỗ ở mép và chỗ gõ."""
    P = 12; rng = np.random.default_rng(hat)
    L = BX1 - BX0; w, h = int(L * P), int(THANH * P)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); x, y = xx / P, yy / P
    rung = 0.10 * on(rng, h, w, 70, 26, 2)
    ky = 50.0
    s = ((x + chieu * y * 0.95 + rung + 6.0) / ky) % 1.0
    mep = 0.008
    kem = buoc(s, 0.0, mep) * (1 - buoc(s, 0.5, 0.5 + mep))
    choi = on(rng, h, w, 2.2, 240, 3)                                       # vệt chổi dọc thanh
    may = on(rng, h, w, 200, 500, 4)
    K = np.array(tuyen_tinh((0.885, 0.850, 0.760))); D = np.array(tuyen_tinh((0.105, 0.104, 0.105)))
    c = D * (1 + 0.16 * choi[..., None]) * (1 - kem[..., None]) + K * (1 + 0.022 * choi[..., None] + 0.03 * may[..., None]) * kem[..., None]
    # mòn: mép trên dưới, đầu thanh, chấm sứt
    ria = np.minimum(np.minimum(x, L - x), np.minimum(y, THANH - y))
    n1 = on(rng, h, w, 26, 60, 5); n2 = on(rng, h, w, 9, 14, 3)
    mon = buoc(n1 * 0.55 + n2 * 0.5 + 2.0 * np.exp(-ria / 0.45) + 0.9 * np.exp(-ria / 1.6), 2.25, 2.60)
    go = np.array([0.300, 0.180, 0.095]) * (1 + 0.16 * choi[..., None] + 0.12 * on(rng, h, w, 3, 400, 2)[..., None])
    lot = np.array([0.42, 0.37, 0.30])
    c = c * (1 - mon[..., None]) + go * mon[..., None]
    ben = buoc(n1 * 0.55 + n2 * 0.5 + 2.0 * np.exp(-ria / 0.45) + 0.9 * np.exp(-ria / 1.6), 2.08, 2.28) * (1 - mon)
    c = c * (1 - 0.5 * ben[..., None]) + lot * 0.5 * ben[..., None]
    # xước ngang
    xu = Image.new("L", (w, h), 0); d = ImageDraw.Draw(xu)
    for _ in range(60):
        a, b = rng.uniform(0, w), rng.uniform(0, h); q = rng.normal(0, 0.35); LL = rng.gamma(2, 8) * P
        d.line([(a, b), (a + LL * math.cos(q), b + LL * math.sin(q))], fill=int(rng.uniform(40, 170)), width=int(rng.integers(1, 3)))
    xu = ndi.gaussian_filter(np.asarray(xu, np.float32) / 255, 0.7)[..., None]
    c = c * (1 - 0.35 * xu) + 0.30 * 0.35 * xu
    c = c * (0.97 + 0.05 * may[..., None])
    cao = 0.62 + 0.05 * choi - 0.42 * mon - 0.12 * ben - 0.3 * xu[..., 0]
    nham = 0.34 + 0.05 * choi + 0.30 * mon + 0.10 * ben + 0.04 * may
    from mau import srgb
    Image.fromarray((srgb(c) * 255 + .5).astype(np.uint8)).save(os.path.join(TAM, ten + "_mau.png"))
    Image.fromarray((np.clip(np.dstack([nham, cao, np.zeros_like(cao)]), 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(TAM, ten + "_phu.png"))


def mat_hai_tam(ten, mau_, phu, sau, spec=0.4):
    n = Nut(ten)
    tc = n("ShaderNodeTexCoord")
    im = n.anh(os.path.join(TAM, mau_), tc.outputs["UV"], noi="Cubic"); ph = n.anh(os.path.join(TAM, phu), tc.outputs["UV"], mau=False, noi="Cubic")
    s = n("ShaderNodeSeparateColor", {"Color": ph.outputs[0]})
    b = n("ShaderNodeBump", {"Height": s.outputs[1], "Strength": 0.8, "Distance": sau})
    return n.xong(n("ShaderNodeBsdfPrincipled", {"Base Color": im.outputs[0], "Roughness": s.outputs[0], "Specular IOR Level": spec, "Normal": b.outputs[0]}))


def uv_mat(o, x0, x1, z0, z1):
    """UV chiếu thẳng theo (x, z) của toạ độ riêng."""
    M = o.data
    lop = M.uv_layers[0] if M.uv_layers else M.uv_layers.new(name="UV")
    co = np.empty(len(M.vertices) * 3); M.vertices.foreach_get("co", co); co = co.reshape(-1, 3) / MM
    vi = np.empty(len(M.loops), int); M.loops.foreach_get("vertex_index", vi); c = co[vi]
    lop.data.foreach_set("uv", np.stack([(c[:, 0] - x0) / (x1 - x0), (c[:, 2] - z0) / (z1 - z0)], 1).astype(np.float32).ravel())


def sut_mep(poly, rng, buoc_, bien, so):
    """Đa giác -> mép không thẳng tắp: gợn tay thợ và vài chỗ sứt nhỏ."""
    P = np.array(poly, float); n = len(P); ra = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; L = np.linalg.norm(b - a); k = max(1, int(L / buoc_)); d = (b - a) / L; no = np.array([-d[1], d[0]])
        t = np.arange(k) / k; lech = np.zeros(k)
        if k > 8:
            g = np.convolve(rng.normal(0, 1, k + 24), np.hanning(25) / np.hanning(25).sum(), "valid")[:k]; lech += g * bien
            for _ in range(so if L > 60 else max(so // 3, 1)):
                c0, w0, s0 = rng.uniform(0.03, 0.97) * k, rng.gamma(2.2, 0.9) / buoc_ + 0.6, rng.uniform(0.12, 0.55)
                lech += s0 * np.exp(-np.abs((np.arange(k) - c0) / w0) ** 2.6) * (1 + 0.35 * rng.normal(0, 1, k))
            lech[0] = 0
        ra += [tuple(a + d * L * u + no * q) for u, q in zip(t, lech)]
    return ra


def dinh_oc(cha, x, z, y, r, mat):
    """Ốc đồng đầu chỏm có rãnh."""
    o = tien("oc_dong", [(0, r, 0), (0.9, r, 0.35), (1.9, r * 0.62, 1.2), (2.1, 0.01, 0)], mat, cha, doan=72, n=4)
    M = o.data; c = np.empty(len(M.vertices) * 3); M.vertices.foreach_get("co", c); c = c.reshape(-1, 3)
    q = math.radians(34); u = c[:, 1] * math.cos(q) + c[:, 2] * math.sin(q)
    c[:, 0] -= 0.0011 * np.clip(1 - (np.abs(u) / (0.55 * MM)) ** 6, 0, 1)
    c = np.stack([c[:, 1], -c[:, 0], c[:, 2]], 1)
    M.vertices.foreach_set("co", c.ravel()); M.normals_split_custom_set([(0, 0, 0)] * len(M.loops)); M.set_sharp_from_angle(angle=math.radians(35)); M.update()
    o.location = (x * MM, -y * MM, z * MM)
    return o


def dung():
    lam_sach(); vl.xoa_kho()
    rng = np.random.default_rng(5)
    if not os.path.exists(os.path.join(TAM, "clap_mat.png")) or os.environ.get("VE_LAI"):
        ve_mat(); ve_thanh("thanh_tren", 21, 1); ve_thanh("thanh_duoi", 22, -1)
    canh = vl.don("canh_bang", 0.028, 0.027, 0.026, 0.55, 0.0)
    bang = dun("bang", sut_mep([(BX0, BZ0), (BX1, BZ0), (BX1, BZ1 + 0.9), (BX0, BZ1 + 0.9)], rng, 1.0, 0.09, 4), 0, 7.0, "y", None, None, bo=0.7, doan=3, goc=50)
    ap_dung(bang); uv_mat(bang, BX0, BX1, BZ0, BZ1)
    bang.data.materials.clear(); bang.data.materials.append(mat_hai_tam("clap_mat", "clap_mat.png", "clap_phu.png", 0.00010, 0.30))
    # hai thanh gõ: thanh dưới gắn cố định trước mặt bảng, thanh trên quay quanh ốc
    def thanh(ten, cha, z0, vat=False):
        t = z0 + THANH - 0.05
        # thanh dưới vát góc trái theo đúng góc mở, chừa chỗ cho đuôi thanh trên xoay xuống (để nguyên góc thì hai khối gỗ đâm vào nhau)
        goc = [(CHOT[0] + 0.5, t), (BX0, t - (CHOT[0] + 0.5 - BX0) * math.tan(math.radians(GOC_MO + 2.5)))] if vat else [(BX0, t)]
        p = sut_mep([(BX0, z0), (BX1, z0), (BX1, t)] + goc, rng, 0.8, 0.05, 3)
        o = dun(ten, p, -9.0, -0.15, "y", None, cha, bo=1.0, doan=4, goc=50)
        ap_dung(o); uv_mat(o, BX0, BX1, z0, z0 + THANH)
        o.data.materials.clear(); o.data.materials.append(mat_hai_tam(ten, ten + "_mau.png", ten + "_phu.png", 0.00016, 0.42))
        return o
    thanh("thanh_duoi", None, BZ1 - THANH, vat=True)
    quay = rong("QUAY"); quay.location = (CHOT[0] * MM, 0, CHOT[1] * MM)
    t = thanh("thanh_tren", quay, BZ1); t.matrix_parent_inverse = Matrix.Translation(-quay.location)
    # bản lề đồng: hai lá mỏng + chốt giữa
    dong = Nut("dong")
    tc = dong("ShaderNodeTexCoord"); v = dong("ShaderNodeTexNoise", {"Vector": tc.outputs["Object"], "Scale": 190.0, "Detail": 6.0})
    mau_ = dong.pha(dong.khoang(v.outputs[0], 0.35, 0.72), [0.66, 0.44, 0.185], [0.36, 0.215, 0.085])
    dong = dong.xong(dong("ShaderNodeBsdfPrincipled", {"Base Color": mau_, "Metallic": 1.0, "Roughness": dong.toan("ADD", 0.24, dong.toan("MULTIPLY", v.outputs[0], 0.22))}))
    def la(cha, z0, z1, y):
        cx = CHOT[0]; r = 8.2
        p = [(cx + r * math.cos(q), CHOT[1] + r * math.sin(q)) for q in np.linspace(math.radians(215), math.radians(340), 24)] if z0 < CHOT[1] and z1 <= CHOT[1] else \
            [(cx + r * math.cos(q), CHOT[1] + r * math.sin(q)) for q in np.linspace(math.radians(20), math.radians(160), 24)]
        xa, xb = cx - 9.5, cx + 21.0
        if z1 <= CHOT[1]:
            q = [(xa, z0), (xb, z0), (xb, z0 + 12.5), (cx + 10, CHOT[1] - 3.2)] + p[::-1] + [(xa, CHOT[1] - 6.6)]
        else:
            q = [(xb, z1 - 12.5), (xb, z1), (xa, z1), (xa, CHOT[1] + 4.5)] + p[::-1] + [(cx + 10, CHOT[1] + 3.2)]
        o = dun("la_dong", q, -y - 1.1, -y, "y", dong, cha, bo=0.28, doan=3, goc=40)
        return o
    a = la(None, BZ1 - THANH + 3.6, CHOT[1], 9.0)
    b = la(quay, CHOT[1], BZ1 + THANH - 3.6, 10.2); b.matrix_parent_inverse = Matrix.Translation(-quay.location)
    dem = tien("vong_dem", [(0, 8.6, 0), (1.5, 8.6, 0.35), (1.5, 0.01, 0)], dong, None, doan=96, n=4)
    c = np.empty(len(dem.data.vertices) * 3); dem.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3)
    dem.data.vertices.foreach_set("co", np.stack([c[:, 1], -c[:, 0], c[:, 2]], 1).ravel()); dem.data.normals_split_custom_set([(0, 0, 0)] * len(dem.data.loops)); dem.data.set_sharp_from_angle(angle=math.radians(35)); dem.data.update()
    dem.location = (CHOT[0] * MM, -9.9 * MM, CHOT[1] * MM)
    dinh_oc(None, CHOT[0], CHOT[1], 11.4, 5.2, dong)
    for x in (CHOT[0] - 4.5, CHOT[0] + 14.5):
        dinh_oc(None, x, BZ1 - THANH + 8.2, 10.1, 2.7, dong)
        o = dinh_oc(quay, x, BZ1 + THANH - 8.2, 11.3, 2.7, dong); o.matrix_parent_inverse = Matrix.Translation(-quay.location)
    for x in (BX0 + 92, BX1 - 12):                                # hai vít giữ thanh dưới
        dinh_oc(None, x, BZ1 - THANH / 2, 9.0, 2.5, dong)
    # đèn: cửa sổ mềm chếch trên trái, viền ấm bên phải, tấm hắt tối
    def dien(ten, vt, muc, kt, cs, mau_):
        l = bpy.data.lights.new(ten, "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = kt; l.energy = cs; l.color = mau_
        o = bpy.data.objects.new(ten, l); bpy.context.scene.collection.objects.link(o)
        o.location = vt; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(muc) - Vector(vt)).to_track_quat("-Z", "Y"); o.visible_camera = False
        return o
    dien("cua_so", (-0.86, -0.52, 0.86), (0.02, 0, 0.02), (0.70, 0.50), 19.0, (1.0, 0.955, 0.89))
    dien("vien_am", (0.88, -0.20, 0.30), (0.05, 0, 0.05), (0.12, 0.70), 5.0, (1.0, 0.74, 0.47))
    dien("lap", (0.45, -1.7, 0.35), (0, 0, 0), (1.5, 1.0), 6.5, (0.86, 0.93, 1.0))
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.012, 0.013, 1)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
    # máy phối cảnh nhìn thẳng góc: mặt bảng song song mặt phim nên ra chữ nhật tuyệt đối, còn thanh gõ và bản lề vẫn thấy bề dày
    cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36.0; cam.data.lens = 36.0 * XA / (KHUNG * MM); cam.data.clip_start = 0.05
    cam.location = (TAM_NHIN[0] * MM, -XA, TAM_NHIN[1] * MM); cam.rotation_euler = (math.pi / 2, 0, 0)
    return quay


def goc_mo(k):
    """Khung 0..15: 24 độ -> 0. Rời tay chậm rồi rơi nhanh dần, chạm hẳn ở khung 15."""
    t = min(max(k / 15.0, 0.0), 1.0)
    return GOC_MO * (1 - (0.25 * t + 0.75 * t ** 2.6))


def main():
    p = argparse.ArgumentParser(); p.add_argument("--ra", default=""); p.add_argument("--khung", default="0-15"); p.add_argument("--ty", type=int, default=100); p.add_argument("--mau", type=int, default=128); p.add_argument("--ghep", default=""); p.add_argument("--dich", default=os.path.join(GOC, "out", "clap"))
    a = p.parse_args()
    ks = []
    for s in a.khung.split(","):
        x, y = s.split("-") if "-" in s else (s, s); ks += range(int(x), int(y) + 1)
    if a.ra:
        os.makedirs(a.ra, exist_ok=True)
        quay = dung(); sc = bpy.context.scene
        sc.render.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = a.mau; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.012; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
        c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "ACCURATE"; c.seed = 3; c.max_bounces = 5; c.sample_clamp_indirect = 4
        sc.render.film_transparent = True; sc.render.use_persistent_data = True; sc.view_settings.view_transform = "Raw"
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, a.ty
        im = sc.render.image_settings; im.file_format = "OPEN_EXR"; im.color_mode = "RGBA"; im.color_depth = "16"; im.exr_codec = "ZIP"
        for k in ks:
            d = os.path.join(a.ra, f"{k:02d}.exr")
            if os.path.exists(d):
                continue
            quay.rotation_euler = (0, -math.radians(goc_mo(k)), 0)
            sc.render.filepath = os.path.join(a.ra, f"_tam_{k:02d}.exr"); bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, d); print("khung", k, flush=True)
    if a.ghep:
        from ghep import ghi
        from mau import cham, doc
        ra = a.dich; os.makedirs(ra, exist_ok=True)
        for k in ks:
            e = doc(os.path.join(a.ghep, f"{k:02d}.exr")); A = np.clip(e[..., 3], 0, 1)
            ghi(os.path.join(ra, f"{k:02d}.webp"), cham(e[..., :3] / np.maximum(A, 1e-3)[..., None], 1.12), A)
        ds = {}
        for ten, x0, x1, z0, z1 in o_bang():
            (l, t), (r, b) = pct(x0, z1), pct(x1, z0); ds[ten] = dict(trai=round(l, 3), tren=round(t, 3), rong=round(r - l, 3), cao=round(b - t, 3))
        (l, t), (r, b) = pct(BX0, MAT_Z1), pct(BX1, BZ0); (cx, cy) = pct(*CHOT)
        o = {"_giai_thich": "Toạ độ theo phần trăm hình 1600×1360: trai/rong theo bề ngang, tren/cao theo bề cao. mat_bang = vùng viết dưới thanh gõ. ban_le = tâm quay của thanh gõ.",
             "rong": W, "cao": H, "so_khung": 16, "goc_mo": [round(goc_mo(k), 3) for k in range(16)],
             "mat_bang": dict(trai=round(l, 3), tren=round(t, 3), rong=round(r - l, 3), cao=round(b - t, 3)), "ban_le": dict(x=round(cx, 3), y=round(cy, 3)), "o": ds}
        f = os.path.join(ra, "o.json"); open(f + ".tam", "w").write(json.dumps(o, ensure_ascii=False, indent=1)); os.replace(f + ".tam", f)
        print("ghi", ra)


if __name__ == "__main__":
    main()
