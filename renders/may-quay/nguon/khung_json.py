# -*- coding: utf-8 -*-
"""Ghi out/khung.json: tâm và bán kính lỗ khẩu độ, vòng trước của từng khung, theo phần trăm khung hình.

x, r_ngang tính theo % bề ngang; y, r_doc tính theo % bề cao (vòng tròn thật thì r_ngang*W = r_doc*H)."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy  # noqa: F401  (phải nạp trước mathutils)
from mathutils import Vector

from canh import ma_tran_may
from chung import GOC
from duong_may import CAM, Duong
from may_quay import KINH, VONG_TRUOC_R, VONG_TRUOC_X


def tia_la(o, d, lot=False):
    """Tia 3D trong hệ máy quay (mm) khúc xạ qua 4 mặt -> (y, z) tại mặt lá khẩu, hoặc None. lot=True: chỉ trả lời tia có lọt hết các mép kính không."""
    p, d = np.array(o, float), np.array(d, float); d /= np.linalg.norm(d); n1 = 1.0
    for t_, n2 in (("S1", KINH["n1"]), ("S2", 1.0), ("S3", KINH["n2"]), ("S4", 1.0)):
        xd, R, khau = KINH[t_]; c = np.array([xd - R, 0, 0]); oc = p - c
        b = oc @ d; q = b * b - (oc @ oc - R * R)
        if q < 0:
            return None
        ts = [t for t in (-b - math.sqrt(q), -b + math.sqrt(q)) if t > 1e-6]
        if not ts:
            return None
        t = min(ts, key=lambda t: abs((p + d * t)[0] - xd)); p = p + d * t
        if lot and math.hypot(p[1], p[2]) > khau:
            return None
        n = (p - c) / R; n = n if n @ d < 0 else -n
        e = n1 / n2; ci = -(n @ d); s2 = e * e * (1 - ci * ci)
        if s2 > 1:
            return None
        d = e * d + (e * ci - math.sqrt(1 - s2)) * n; n1 = n2
    t = (KINH["la"] - p[0]) / d[0]
    return (p + d * t)[1:]


def tim(Ml, f, ti, dich, dau):
    """Newton: điểm khung (sx, sy) mà tia qua đó chạm đúng `dich` trên mặt lá."""
    o = np.array(Ml.translation) * 1000; R = np.array(Ml.to_3x3())
    s = np.array(dau, float)

    def g(s):
        v = tia_la(o, R @ np.array([(s[0] - 0.5) * CAM / f, (0.5 - s[1]) * ti * CAM / f, -1.0]))
        return None if v is None else v - dich
    for _ in range(25):
        e = g(s)
        if e is None:
            return None
        h = 1e-5; a, b = g(s + [h, 0]), g(s + [0, h])
        if a is None or b is None:
            return None
        J = np.stack([(a - e) / h, (b - e) / h], 1)
        ds = np.linalg.solve(J, -e); s = s + np.clip(ds, -0.05, 0.05)
        if np.abs(ds).max() < 1e-7:
            break
    return s


def tinh(kieu):
    D = Duong(kieu).chuan_day(); M = ma_tran_may(); ds = []
    for k in range(D.N):
        q = D.tai(k); Ml = M.inverted() @ q["M"]; I = Ml.inverted(); f = q["f"]

        def ch(p):
            v = I @ (Vector(p) * 0.001); return np.array([0.5 + v.x / -v.z * f / CAM, 0.5 - v.y / -v.z * f / CAM / D.ti])
        xc = Ml.translation.x * 1000
        r = {"khung": k}
        # lỗ khẩu độ
        c = tim(Ml, f, D.ti, np.zeros(2), ch((D.x_ao, 0, 0)))
        if c is not None:                                    # nghiệm chỉ có nghĩa khi tia thật sự lọt qua cả bốn mặt kính và chạm đúng tâm lỗ
            tia = np.array(Ml.to_3x3()) @ np.array([(c[0] - 0.5) * CAM / f, (0.5 - c[1]) * D.ti * CAM / f, -1.0])
            v = tia_la(np.array(Ml.translation) * 1000, tia, lot=True)
            c = c if v is not None and np.hypot(*v) < 0.05 else None
        if c is not None:
            v = [tim(Ml, f, D.ti, q["r"] * np.array([math.cos(a), math.sin(a)]), c) for a in np.arange(8) * math.pi / 4]
            v = [x for x in v if x is not None]
            if v:
                v = np.array(v) - c; rn = float(np.sqrt((v[:, 0] ** 2 + (v[:, 1] * D.ti) ** 2).max()))
                r["lo"] = dict(x=round(float(c[0]) * 100, 3), y=round(float(c[1]) * 100, 3), r_ngang=round(rn * 100, 3), r_doc=round(rn / D.ti * 100, 3))
        if "lo" not in r:                                    # nhìn quá nghiêng, mép ống che mất lỗ: ghi chỗ ước lượng theo ảnh ảo
            c = ch((D.x_ao, 0, 0)); rn = D.anh_lo(q["r"], VONG_TRUOC_X + q["kc"], f)
            r["lo"] = dict(x=round(float(c[0]) * 100, 3), y=round(float(c[1]) * 100, 3), r_ngang=round(rn * 100, 3), r_doc=round(rn / D.ti * 100, 3), bi_che=True)
        # vòng trước 114 mm
        if xc > VONG_TRUOC_X + 3:
            m = ch((VONG_TRUOC_X, 0, 0)); a = np.arange(180) * math.pi / 90
            v = np.array([ch((VONG_TRUOC_X - 1.6, VONG_TRUOC_R * math.cos(x), VONG_TRUOC_R * math.sin(x))) for x in a])
            tam = (v.max(0) + v.min(0)) / 2; nua = (v.max(0) - v.min(0)) / 2
            rn = float(np.sqrt(((v - tam) ** 2 * [1, D.ti ** 2]).sum(1)).max())
            r["vong"] = dict(x=round(float(tam[0]) * 100, 3), y=round(float(tam[1]) * 100, 3), r_ngang=round(rn * 100, 3), r_doc=round(rn / D.ti * 100, 3),
                             nua_rong=round(float(nua[0]) * 100, 3), nua_cao=round(float(nua[1]) * 100, 3))
        r["trong_suot"] = k >= D.moc[1]
        ds.append(r)
    a, b, c, d, e = D.moc
    return dict(rong=D.W, cao=D.H, so_khung=D.N, moc=dict(doc_chu=[0, a], vong_ra=[a, b], dung=[b, c], day_vao=[c, d], mo_khau=[d, e]), khung=ds)


if __name__ == "__main__":
    ra = {"_giai_thich": "x, r_ngang, nua_rong: % bề ngang khung; y, r_doc, nua_cao: % bề cao khung. lo = lỗ khẩu độ (r = vòng nội tiếp lỗ 11 cạnh), vong = vòng trước 114 mm "
                         "(khi nhìn nghiêng là hình bầu dục: r = bán trục dài, nua_rong/nua_cao = nửa hộp bao). trong_suot = lỗ khẩu độ có alpha 0.",
          "ngang": tinh("ngang"), "doc": tinh("doc")}
    p = os.path.join(GOC, "out", "khung.json"); os.makedirs(os.path.dirname(p), exist_ok=True)
    s = json.dumps(ra, ensure_ascii=False, indent=1)
    s = __import__("re").sub(r"\{\s+\"(x|khung)\"", lambda m: '{"%s"' % m.group(1), s)
    s = __import__("re").sub(r",\n\s+\"(y|r_ngang|r_doc|nua_rong|nua_cao|lo|vong|trong_suot)\"", lambda m: ', "%s"' % m.group(1), s)
    s = __import__("re").sub(r"\n\s+\}", "}", s)
    open(p + ".tam", "w").write(s); os.replace(p + ".tam", p)
    json.loads(s)
    for t in ("ngang", "doc"):
        for k in (0, 20, 40, ra[t]["moc"]["dung"][0], ra[t]["moc"]["day_vao"][0], ra[t]["moc"]["mo_khau"][0], ra[t]["so_khung"] - 1):
            print(t, ra[t]["khung"][k])
