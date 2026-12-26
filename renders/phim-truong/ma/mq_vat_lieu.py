# -*- coding: utf-8 -*-
"""Vật liệu máy quay phim, chép từ renders/may-quay/nguon/vat_lieu.py: hợp kim đen than, thép, cao su, thuỷ tinh, thang số khắc, gỗ, giấy, gốm."""
import os

from mq_chung import CAM_DAT, TAM, Nut, tuyen_tinh, XANH_XAM

_kho = {}


def nho(f):
    def g(*a):
        k = (f.__name__, *a)
        if k not in _kho:
            _kho[k] = f(*a)
        return _kho[k]
    return g


def xoa_kho():
    _kho.clear()


def hat_kim_loai(n, co=5200.0, sau=0.00002, them=None):
    """Mặt phun cát rất mịn, chỉ đủ phá phản xạ gương."""
    tc = n("ShaderNodeTexCoord")
    nz = n("ShaderNodeTexNoise", {"Vector": tc.outputs["Object"], "Scale": co, "Detail": 2.0, "Roughness": 0.6})
    b = n("ShaderNodeBump", {"Height": nz.outputs[0], "Strength": 0.35, "Distance": sau})
    if them is not None:
        n.dat(b.inputs["Normal"], them)
    return tc, b


@nho
def nhom_den(sang=1.0, nham=0.40, mon=1.0):
    """Nhôm a-nốt đen than, phun cát; vệt tay, bụi mòn rất nhẹ."""
    n = Nut(f"nhom_den_{sang}_{nham}")
    tc, b = hat_kim_loai(n)
    v1 = n("ShaderNodeTexNoise", {"Vector": tc.outputs["Object"], "Scale": 26.0, "Detail": 6.0, "Roughness": 0.62})
    v2 = n("ShaderNodeTexNoise", {"Vector": tc.outputs["Object"], "Scale": 210.0, "Detail": 3.0})
    r = n.toan("ADD", nham - 0.07, n.toan("MULTIPLY", n.khoang(v1.outputs[0], 0.35, 0.72), 0.14))
    r = n.toan("ADD", r, n.toan("MULTIPLY", v2.outputs[0], 0.05))
    a, c = [x * sang for x in (0.0215, 0.0215, 0.0225)], [x * sang for x in (0.036, 0.0355, 0.0350)]
    mau = n.pha(n.khoang(v1.outputs[0], 0.40, 0.75), a, c)
    p = n("ShaderNodeBsdfPrincipled", {"Base Color": mau, "Metallic": 0.35, "Roughness": r, "Specular IOR Level": 0.55, "Normal": b.outputs[0]})
    return n.xong(p)


@nho
def canh_mon(sang=1.0):
    """Mép vát: lớp a-nốt mòn, lộ nhôm sẫm từng đoạn."""
    n = Nut(f"canh_mon_{sang}")
    tc, b = hat_kim_loai(n)
    v = n("ShaderNodeTexNoise", {"Vector": tc.outputs["Object"], "Scale": 120.0, "Detail": 7.0, "Roughness": 0.7})
    w = n("ShaderNodeTexNoise", {"Vector": tc.outputs["Object"], "Scale": 17.0, "Detail": 3.0})
    t = n.khoang(n.toan("ADD", n.toan("MULTIPLY", v.outputs[0], 0.6), n.toan("MULTIPLY", w.outputs[0], 0.6)), 0.57, 0.78)
    mau = n.pha(t, [0.035 * sang] * 3, [0.30 * sang, 0.29 * sang, 0.28 * sang])
    p = n("ShaderNodeBsdfPrincipled", {"Base Color": mau, "Metallic": n.toan("ADD", 0.45, n.toan("MULTIPLY", t, 0.5)), "Roughness": 0.33, "Normal": b.outputs[0]})
    return n.xong(p)


@nho
def thep(sang=0.50, nham=0.27):
    n = Nut(f"thep_{sang}_{nham}")
    tc, b = hat_kim_loai(n, 3800.0, 0.00001)
    v = n("ShaderNodeTexNoise", {"Vector": tc.outputs["Object"], "Scale": 60.0, "Detail": 5.0})
    r = n.toan("ADD", nham - 0.05, n.toan("MULTIPLY", v.outputs[0], 0.12))
    p = n("ShaderNodeBsdfPrincipled", {"Base Color": [sang, sang * 0.985, sang * 0.96], "Metallic": 1.0, "Roughness": r, "Normal": b.outputs[0]})
    return n.xong(p)


@nho
def cao_su():
    n = Nut("cao_su")
    tc, b = hat_kim_loai(n, 2600.0, 0.00005)
    p = n("ShaderNodeBsdfPrincipled", {"Base Color": [0.017, 0.017, 0.018], "Roughness": 0.62, "Specular IOR Level": 0.38, "Normal": b.outputs[0]})
    return n.xong(p)


@nho
def den_nham():
    """Lòng ống kính: sơn đen hút sáng."""
    n = Nut("den_nham")
    p = n("ShaderNodeBsdfPrincipled", {"Base Color": [0.0060, 0.0060, 0.0068], "Roughness": 0.62, "Specular IOR Level": 0.22})
    return n.xong(p)


@nho
def kinh_den():
    """Ô hiển thị tắt: kính đen."""
    n = Nut("kinh_den")
    p = n("ShaderNodeBsdfPrincipled", {"Base Color": [0.006, 0.007, 0.008], "Roughness": 0.06, "Specular IOR Level": 0.5})
    return n.xong(p)


@nho
def cam_dat():
    """Vòng mảnh màu cam đất: nhôm a-nốt màu, điểm nhấn duy nhất."""
    n = Nut("cam_dat")
    tc, b = hat_kim_loai(n)
    c = tuyen_tinh(CAM_DAT)
    p = n("ShaderNodeBsdfPrincipled", {"Base Color": [x * 1.05 for x in c], "Metallic": 0.55, "Roughness": 0.34, "Normal": b.outputs[0]})
    return n.xong(p)


@nho
def khac(tep, nen=1.0, uv_xoay=0.0, nham=0.36):
    """Nhôm đen có số khắc chìm, lòng khắc đổ sơn trắng / cam."""
    n = Nut("khac_" + tep)
    tc = n("ShaderNodeTexCoord")
    mp = n("ShaderNodeMapping", {"Vector": tc.outputs["UV"], "Location": [uv_xoay, 0, 0]})
    im = n.anh(os.path.join(TAM, tep), mp.outputs[0], mau=False, ngoai="REPEAT", noi="Cubic")
    s = n("ShaderNodeSeparateColor", {"Color": im.outputs[0]})
    tr, ca = s.outputs[0], s.outputs[1]
    nz = n("ShaderNodeTexNoise", {"Vector": tc.outputs["Object"], "Scale": 40.0, "Detail": 5.0})
    r0 = n.toan("ADD", nham - 0.05, n.toan("MULTIPLY", nz.outputs[0], 0.12))
    m1 = n.pha(tr, [0.022 * nen, 0.022 * nen, 0.023 * nen], [0.62, 0.61, 0.58])
    m2 = n.pha(ca, m1, [x * 1.15 for x in tuyen_tinh(CAM_DAT)])
    t = n.toan("MAXIMUM", tr, ca)
    hatz = n("ShaderNodeTexNoise", {"Vector": tc.outputs["Object"], "Scale": 5200.0, "Detail": 2.0})
    b0 = n("ShaderNodeBump", {"Height": hatz.outputs[0], "Strength": 0.30, "Distance": 0.00002})
    b = n("ShaderNodeBump", {"Height": t, "Strength": 1.0, "Distance": 0.00016, "Normal": b0.outputs[0]}, invert=True)
    p = n("ShaderNodeBsdfPrincipled", {"Base Color": m2, "Metallic": n.toan("MULTIPLY", n.toan("SUBTRACT", 1.0, t), 0.35),
                                       "Roughness": n.toan("ADD", r0, n.toan("MULTIPLY", t, 0.12)), "Specular IOR Level": 0.5, "Normal": b.outputs[0]})
    return n.xong(p)


@nho
def kinh_phu():
    """Mặt kính trước nhìn từ xa: lòng tối, lớp phủ ánh lục tím rất nhẹ."""
    n = Nut("kinh_phu")
    p = n("ShaderNodeBsdfPrincipled", {"Base Color": [0.004, 0.006, 0.007], "Roughness": 0.04, "Specular IOR Level": 0.7, "Coat Weight": 1.0, "Coat Roughness": 0.02, "Coat Tint": [0.75, 0.95, 0.85, 1.0]})
    return n.xong(p)


@nho
def don(ten, r, g, b, nham, kl):
    n = Nut(ten)
    return n.xong(n("ShaderNodeBsdfPrincipled", {"Base Color": [r, g, b], "Roughness": nham, "Metallic": kl}))
