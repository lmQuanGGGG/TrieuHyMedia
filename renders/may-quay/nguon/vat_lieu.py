# -*- coding: utf-8 -*-
"""Vật liệu: hợp kim đen than, thép, cao su, thuỷ tinh, thang số khắc, gỗ, giấy, gốm."""
import os

from chung import CAM_DAT, TAM, Nut, tuyen_tinh, XANH_XAM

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
def la_khau():
    """Lá khẩu: thép sẫm xước dọc theo lá (toạ độ UV: u dọc cung lá, v ngang lá)."""
    n = Nut("la_khau")
    tc = n("ShaderNodeTexCoord")
    def xuoc(u, v, bac):
        mp = n("ShaderNodeMapping", {"Vector": tc.outputs["UV"], "Scale": [u, v, 1.0]})
        return n("ShaderNodeTexNoise", {"Vector": mp.outputs[0], "Scale": 1.0, "Detail": bac, "Roughness": 0.65}).outputs[0]
    a, c, r2 = xuoc(6.0, 640.0, 3.0), xuoc(1.6, 60.0, 4.0), xuoc(3.0, 1500.0, 1.0)
    dai = n.khoang(r2, 0.66, 0.80)                               # vài vết xước dài, sáng
    b = n("ShaderNodeBump", {"Height": n.toan("ADD", a, n.toan("MULTIPLY", dai, -0.8)), "Strength": 0.16, "Distance": 0.00002})
    tg = n("ShaderNodeTangent", direction_type="UV_MAP")
    mau = n.pha(n.khoang(a, 0.28, 0.72), [0.200, 0.202, 0.210], [0.360, 0.358, 0.355])
    mau = n.pha(n.toan("MULTIPLY", dai, 0.55), mau, [0.62, 0.61, 0.59])
    mau = n.pha(n.khoang(c, 0.35, 0.7), mau, n.pha(0.30, mau, [0.10, 0.10, 0.105]))
    r = n.toan("ADD", 0.23, n.toan("MULTIPLY", c, 0.17))
    p = n("ShaderNodeBsdfPrincipled", {"Base Color": mau, "Metallic": 1.0, "Roughness": r, "Anisotropic": 0.5, "Tangent": tg.outputs[0], "Normal": b.outputs[0]})
    # `hien`: 0 = lá chìm trong lòng ống tối (khi nhìn chéo), 1 = hiện rõ. dung.py đặt theo góc nhìn.
    t = n("ShaderNodeBsdfDiffuse", {"Color": [0.0045, 0.0045, 0.0050]})
    m = n("ShaderNodeMixShader"); m.name = "hien"; m.inputs[0].default_value = 1.0
    n.dat(m.inputs[1], t.outputs[0]); n.dat(m.inputs[2], p.outputs[0])
    return n.xong(m)


@nho
def thuy_tinh(ior, r, g, bl):
    """Thấu kính: khúc xạ thật, không nhuộm (để lỗ khẩu ra alpha đúng 0). Đối tượng kính ẩn với tia bóng và tia dội.
    Phản chiếu mặt kính KHÔNG nằm ở đây mà được dò riêng ở phan_chieu.py nên không có hạt."""
    n = Nut(f"thuy_tinh_{ior}")
    return n.xong(n("ShaderNodeBsdfRefraction", {"Color": [1.0, 1.0, 1.0], "Roughness": 0.0, "IOR": ior}))


@nho
def go_ban():
    n = Nut("go_ban")
    tc = n("ShaderNodeTexCoord")
    im = n.anh(os.path.join(TAM, "go_mau.png"), tc.outputs["UV"], ngoai="MIRROR", noi="Cubic")
    ph = n.anh(os.path.join(TAM, "go_phu.png"), tc.outputs["UV"], mau=False, ngoai="MIRROR", noi="Cubic")
    s = n("ShaderNodeSeparateColor", {"Color": ph.outputs[0]})
    b = n("ShaderNodeBump", {"Height": s.outputs[1], "Strength": 0.55, "Distance": 0.00010})
    p = n("ShaderNodeBsdfPrincipled", {"Base Color": im.outputs[0], "Roughness": n.toan("ADD", s.outputs[0], 0.07), "Specular IOR Level": 0.24, "Normal": b.outputs[0]})
    return n.xong(p)


@nho
def giay(tep):
    n = Nut("giay_" + tep)
    tc = n("ShaderNodeTexCoord")
    im = n.anh(os.path.join(TAM, tep), tc.outputs["UV"], noi="Cubic")
    d = n("ShaderNodeBsdfPrincipled", {"Base Color": n.pha(1.0, im.outputs[0], [0.66, 0.66, 0.66], "MULTIPLY"), "Roughness": 0.80, "Specular IOR Level": 0.25})
    return n.xong(d)


@nho
def don(ten, r, g, b, nham, kl):
    n = Nut(ten)
    return n.xong(n("ShaderNodeBsdfPrincipled", {"Base Color": [r, g, b], "Roughness": nham, "Metallic": kl}))


@nho
def gom():
    n = Nut("gom")
    c = tuyen_tinh(XANH_XAM)
    tc = n("ShaderNodeTexCoord")
    v = n("ShaderNodeTexNoise", {"Vector": tc.outputs["Object"], "Scale": 90.0, "Detail": 5.0})
    mau = n.pha(n.khoang(v.outputs[0], 0.55, 0.75), [x * 0.62 for x in c], [x * 0.46 for x in c])
    return n.xong(n("ShaderNodeBsdfPrincipled", {"Base Color": mau, "Roughness": 0.30, "Coat Weight": 0.25, "Coat Roughness": 0.12}))


@nho
def lot_sang():
    """Tấm lót sau lá khẩu trước mốc dừng: từ đen sáng dần thành màu giữa ảnh đội, để lúc lỗ hoá trong suốt không bị nhảy sáng."""
    n = Nut("lot_sang")
    e = n("ShaderNodeEmission", {"Color": [0.462, 0.392, 0.341], "Strength": 0.0}); e.name = "e"
    m = n.xong(e); m.cycles.emission_sampling = "NONE"
    return m


@nho
def thung():
    """Tấm khoét: đục thủng hình (alpha 0) đúng chỗ lỗ khẩu độ."""
    n = Nut("thung")
    return n.xong(n("ShaderNodeHoldout"))
