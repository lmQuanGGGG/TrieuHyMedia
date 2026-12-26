# -*- coding: utf-8 -*-
"""Đường máy theo khung: vòng ra trước, dừng, đẩy vào, đứng yên mở khẩu. Mọi vận tốc nối trơn."""
import math

import numpy as np
from mathutils import Matrix, Vector

from canh import HUONG_MAY, ma_tran_may
from may_quay import KINH, VONG_TRUOC_R, VONG_TRUOC_X

CAM = 36.0          # bề ngang phim ảo, mm


def buoc(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def em(x, a, b):
    """Quãng đường 0..1 với vận tốc hình thang mềm: vào ga trong đoạn a, ra ga trong đoạn b, giữa đi đều. Bước lớn nhất giữa hai khung nhỏ hơn hẳn so với đường cong chữ S."""
    k = (a, b)
    if k not in em.kho:
        t = np.linspace(0, 1, 2001); v = np.array([buoc(u / a) * buoc((1 - u) / b) for u in t])
        q = np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2)]; em.kho[k] = (t, q / q[-1])
    return float(np.interp(x, *em.kho[k]))


em.kho = {}


class Duong:
    def __init__(self, kieu="ngang"):
        self.kieu = kieu
        if kieu == "ngang":
            self.W, self.H, self.N = 1600, 1000, 96
            self.moc = (14, 52, 64, 81, 95)
            self.f0, self.cao_vong = 50.0, 0.62                    # vòng trước cao 62% khung
        else:
            self.W, self.H, self.N = 900, 1600, 84
            self.moc = (12, 46, 56, 71, 83)
            self.f0, self.cao_vong = 85.0, 0.46
        self.ti = self.H / self.W
        # tích phân vận tốc cho đoạn vòng ra trước
        a, b, c, d, e = self.moc
        t = np.linspace(0, b, 4001)
        troi = 0.0021 * (1 - np.vectorize(buoc)((t - a) / (b - a)))
        x = np.clip((t - (a - 2)) / (b - a + 2), 0, 1)
        chinh = np.array([buoc(u / 0.30) * buoc((1 - u) / 0.38) for u in x])
        k = (1 - np.trapezoid(troi, t)) / np.trapezoid(chinh, t)
        v = troi + k * chinh
        self._t, self._s = t, np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(t))]
        # khoảng cách ngắm thẳng: vòng trước cao cao_vong × H
        self.d52 = self._kc(self.cao_vong)
        self.d64 = self._kc(self.cao_vong * 1.055)

    def _kc(self, ty):                                              # khoảng cách từ mặt vòng trước (mm)
        cao = 2 * VONG_TRUOC_R / ty
        return cao / self.ti * self.f0 / CAM - 1.6                 # viền ngoài cùng nằm sau mặt trước 1,6 mm

    def s(self, t):
        return float(np.interp(t, self._t, self._s))

    # --- tham số khung đầu, chỉnh bằng canh_khung.py cho máy quay nằm đúng 44%..97% bề ngang
    DAU = {"ngang": dict(goc=47.0, nang=8.6, kc=929.0, px=0.6715, py=0.585, tam=(20.0, 0.0, 6.0)),
           "doc": dict(goc=47.0, nang=8.5, kc=937.0, px=0.477, py=0.70, tam=(20.0, 0.0, 6.0))}

    def tai(self, t):
        """-> dict: ma trận máy (thế giới), tiêu cự, khẩu độ, khoảng nét (m), lỗ khẩu r (mm), hệ số phản chiếu."""
        a, b, c, d, e = self.moc
        D = self.DAU[self.kieu]
        M = ma_tran_may()
        la = KINH["la"]
        r_lo, pc, goc = self.r_kin, 1.0, 0.0
        if t <= b:
            s = self.s(t)
            q = math.radians(D["goc"] * (1 - s)); n = math.radians(D["nang"] * (1 - s) ** 1.0)
            kc = math.exp(math.log(D["kc"]) * (1 - s) + math.log(self.d52) * s)
            # chốt xoay trượt từ thân máy ra tâm vòng trước
            tam = Vector(D["tam"]) * (1 - s) + Vector((VONG_TRUOC_X, 0, 0)) * s
            huong = Vector((math.cos(q) * math.cos(n), math.sin(q) * math.cos(n), math.sin(n)))
            vt = tam + huong * kc
            f = self.f0
            px, py = D["px"] * (1 - s) + 0.5 * s, D["py"] * (1 - s) + 0.5 * s
            net = kc * (1 - s) + (kc + 8) * s
            N = 4.6 * (1 - s) + 7.0 * s
            goc = math.degrees(q)
        else:
            huong = Vector((1, 0, 0)); tam = Vector((VONG_TRUOC_X, 0, 0)); px = py = 0.5
            if t <= c:
                g = (t - b) / (c - b)
                kc = math.exp(math.log(self.d52) * (1 - g) + math.log(self.d64) * g); f = self.f0
                net = kc + 8 + (VONG_TRUOC_X - self.x_ao - 8) * 0.55 * buoc(g); N = 7.0
            else:
                g = min((t - c) / (d - c), 1.0)
                k0 = math.log(self.d64 / self.d52) / (c - b)            # vận tốc đang có, nối trơn
                h = self._day(g, k0 * (d - c))
                x64, x81 = VONG_TRUOC_X + self.d64, self.x_cuoi
                goc_ao = self.x_ao
                kc = math.exp(math.log(x64 - goc_ao) * (1 - h) + math.log(x81 - goc_ao) * h) + goc_ao - VONG_TRUOC_X
                f = self.f0 + (self.f_cuoi - self.f0) * buoc(g)
                sau = VONG_TRUOC_X - self.x_ao                          # ảnh ảo của lá khẩu qua kính nằm ở x_ao
                net = kc + 8 + (sau - 8) * (0.55 + 0.45 * buoc(min(g / 0.7, 1))); N = 7.0 + 5.0 * buoc(g)
                pc = 1 - buoc((g - 0.10) / 0.72)
                if t > d:
                    r_lo = self.lo((t - d) / (e - d))
            vt = tam + huong * kc
        cam = self._ngam(vt, tam, px, py, f)
        return dict(M=M @ cam, f=f, N=N, net=net * 0.001, r=r_lo, pc=pc, kc=kc, goc=goc)

    r_kin = 1.5
    x_ao, x_cuoi, f_cuoi = 112.0, 178.0, 60.0                          # tính lại ở chuan_day()

    def lo(self, g):
        """Bán kính lỗ khi mở: vào chậm, trôi đều, hãm nhẹ."""
        h = buoc(g) * 0.55 + (g * g * (3 - 2 * g)) * 0.45
        return self.r_kin + (self.r_mo - self.r_kin) * h
    r_mo = 24.0                                                        # tính lại ở chuan_day()

    @staticmethod
    def _day(g, v0):
        """Quãng đẩy 0..1 trên thang log, vận tốc đầu v0 rất nhỏ, vận tốc cuối 0."""
        return em(g, 0.30, 0.38)

    def _ngam(self, vt, muc, px, py, f):
        """Ma trận máy (không nghiêng) sao cho điểm `muc` rơi vào (px, py) khung hình."""
        d = (muc - vt).normalized()
        yaw, pit = math.atan2(d.y, d.x), math.asin(d.z)
        for _ in range(30):
            R = self._xoay(yaw, pit)
            v = R.transposed() @ (muc - vt)
            x = 0.5 + v.x / -v.z * f / CAM; y = 0.5 - v.y / -v.z * f / CAM / self.ti
            yaw += (px - x) * CAM / f * 0.9; pit += -(y - py) * -1 * 0 + (py - y) * CAM * self.ti / f * 0.9
        return Matrix.Translation(vt * 0.001) @ self._xoay(yaw, pit).to_4x4()

    @staticmethod
    def _xoay(yaw, pit):
        z = -Vector((math.cos(yaw) * math.cos(pit), math.sin(yaw) * math.cos(pit), math.sin(pit)))
        x = Vector((0, 0, 1)).cross(z).normalized(); y = z.cross(x)
        return Matrix((x, y, z)).transposed()

    # ------------------------------------------------------------- khúc xạ
    def anh_lo(self, r, xc, f):
        """Bán kính trên khung (tỉ lệ bề ngang) của điểm cách trục r mm ở mặt lá khẩu, nhìn qua hai thấu kính, máy ở xc trên trục."""
        lo, hi = 0.0, 0.62
        for _ in range(50):
            m = (lo + hi) / 2
            if tia_toi_la(m, xc) < r:
                lo = m
            else:
                hi = m
        return lo * f / CAM

    def chuan_day(self, day=0.07):
        """Chọn chỗ đứng và tiêu cự cuối để lỗ khép = 7% bề ngang và bốn góc khung nằm trong tầm mở của lá."""
        self.x_cuoi = KINH["S1"][0] + 20.0
        can = day / 2 if self.kieu == "ngang" else day / 2 * self.ti
        lo, hi = 10.0, 400.0
        for _ in range(60):
            m = (lo + hi) / 2
            if self.anh_lo(self.r_kin, self.x_cuoi, m) < can:
                lo = m
            else:
                hi = m
        self.f_cuoi = lo
        nua = 0.5 * math.hypot(1, self.ti)                             # nửa đường chéo, tính theo bề ngang
        t = nua * CAM / self.f_cuoi
        self.r_goc = tia_toi_la(t, self.x_cuoi)
        # lỗ mười một cạnh có bán kính trong = 0,984 bán kính danh nghĩa; mở vừa quá bốn góc 1,6% để lá khẩu còn chuyển động tới tận khung cuối
        self.r_mo = tia_toi_la(t / 0.984 * 1.016, self.x_cuoi)
        # gốc ảo: điểm mà kích thước lỗ ~ 1/(x - x_ao)
        a1, a2 = self.anh_lo(self.r_kin, VONG_TRUOC_X + self.d64, 50), self.anh_lo(self.r_kin, self.x_cuoi, 50)
        x1, x2 = VONG_TRUOC_X + self.d64, self.x_cuoi
        self.x_ao = (a2 * x2 - a1 * x1) / (a2 - a1)
        return self


def tia_toi_la(tan, xc):
    """Tia từ (xc, 0) trên trục, tan góc so với trục -> bán kính tại mặt lá khẩu (mm), khúc xạ qua 4 mặt cầu."""
    p = np.array([xc, 0.0]); d = np.array([-1.0, tan]); d /= np.linalg.norm(d)
    n_hien = 1.0
    for ten, n2 in (("S1", KINH["n1"]), ("S2", 1.0), ("S3", KINH["n2"]), ("S4", 1.0)):
        xd, R, _ = KINH[ten]
        c = np.array([xd - R, 0.0]); oc = p - c
        b = oc @ d; k = oc @ oc - R * R; q = b * b - k
        if q < 0:
            return 1e3
        ts = [t for t in (-b - math.sqrt(q), -b + math.sqrt(q)) if t > 1e-6]
        if not ts:
            return 1e3
        t = min(ts, key=lambda t: abs((p + d * t)[0] - xd))
        p = p + d * t
        n = (p - c) / R; n = n if n @ d < 0 else -n
        e = n_hien / n2; ci = -(n @ d); s2 = e * e * (1 - ci * ci)
        if s2 > 1:
            return 1e3
        d = e * d + (e * ci - math.sqrt(1 - s2)) * n
        n_hien = n2
    return abs(p[1] + d[1] / d[0] * (KINH["la"] - p[0]))


def chieu(cam_M, f, p_the_gioi, W, H):
    """Điểm thế giới -> (x%, y%) khung."""
    v = cam_M.inverted() @ Vector(p_the_gioi)
    ti = H / W
    return 0.5 + v.x / -v.z * f / CAM, 0.5 - v.y / -v.z * f / CAM / ti
