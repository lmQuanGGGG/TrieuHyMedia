# -*- coding: utf-8 -*-
"""Phản chiếu trên mặt kính: dò tia chính xác qua bốn mặt cầu, lấy màu từ toàn cảnh 360° dựng tại đầu ống kính.

Tách khỏi lượt chính vì: (1) không có hạt nên không chớp khi tua; (2) tan dần được ở đoạn đẩy vào; (3) chỉnh sắc lớp phủ không phải dựng lại."""
import math

import numpy as np
from numba import njit, prange

from may_quay import KINH

# bốn mặt: đỉnh x, bán kính cong, nửa khẩu, chiết suất phía trong
MAT = np.array([[*KINH["S1"], KINH["n1"]], [*KINH["S2"], 1.0], [*KINH["S3"], KINH["n2"]], [*KINH["S4"], 1.0]])
# độ phản xạ còn lại sau lớp phủ (R, G, B): tím nhẹ, lam, lục nhạt, tím hồng
PHU = np.array([[0.0240, 0.0205, 0.0315], [0.0070, 0.0105, 0.0150], [0.0075, 0.0125, 0.0090], [0.0150, 0.0085, 0.0130]])


@njit(cache=True, fastmath=True)
def _cat(px, py, pz, dx, dy, dz, xd, R):
    """Giao tia với mặt cầu đỉnh xd; trả t (âm nếu trượt)."""
    cx = xd - R
    ox = px - cx
    b = ox * dx + py * dy + pz * dz
    k = ox * ox + py * py + pz * pz - R * R
    q = b * b - k
    if q < 0:
        return -1.0
    s = math.sqrt(q)
    t1, t2 = -b - s, -b + s
    a1 = abs(px + dx * t1 - xd) if t1 > 1e-6 else 1e9
    a2 = abs(px + dx * t2 - xd) if t2 > 1e-6 else 1e9
    if a1 > 1e8 and a2 > 1e8:
        return -1.0
    return t1 if a1 < a2 else t2


@njit(cache=True, fastmath=True)
def _khuc(dx, dy, dz, nx, ny, nz, e):
    c = -(nx * dx + ny * dy + nz * dz)
    if c < 0:
        nx, ny, nz, c = -nx, -ny, -nz, -c
    s2 = e * e * (1 - c * c)
    if s2 > 1:
        return 0.0, 0.0, 0.0, False
    k = e * c - math.sqrt(1 - s2)
    return e * dx + k * nx, e * dy + k * ny, e * dz + k * nz, True


@njit(parallel=True, cache=True, fastmath=True)
def _chay(W, H, x0, x1, y0, y1, M, f, cam, net, kh, MAT, PHU, E, Mw, ns, mep):
    ra = np.zeros((H, W, 3), np.float32)
    eh, ew = E.shape[0], E.shape[1]
    ti = H / W
    vang = 2.399963229728653
    for j in prange(y0, y1):
        for i in range(x0, x1):
            tong0 = tong1 = tong2 = 0.0
            for s in range(ns):
                jx = ((s * 0.754877666 + 0.5) % 1.0); jy = ((s * 0.569840296 + 0.5) % 1.0)
                sx = ((i + jx) / W - 0.5) * cam / f; sy = (0.5 - (j + jy) / H) * ti * cam / f
                rr = kh * math.sqrt((s + 0.5) / ns); q = s * vang + (i * 0.7548 + j * 0.5698) * 6.2831853
                lx, ly = rr * math.cos(q), rr * math.sin(q)
                # hệ máy: nhìn -z; điểm nét trên mặt phẳng cách `net`
                fx, fy, fz = sx * net - lx, sy * net - ly, -net
                L = math.sqrt(fx * fx + fy * fy + fz * fz); fx /= L; fy /= L; fz /= L
                px = M[0, 0] * lx + M[0, 1] * ly + M[0, 3]; py = M[1, 0] * lx + M[1, 1] * ly + M[1, 3]; pz = M[2, 0] * lx + M[2, 1] * ly + M[2, 3]
                dx = M[0, 0] * fx + M[0, 1] * fy + M[0, 2] * fz; dy = M[1, 0] * fx + M[1, 1] * fy + M[1, 2] * fz; dz = M[2, 0] * fx + M[2, 1] * fy + M[2, 2] * fz
                if dx > -1e-3:
                    continue
                if px > 165.0:                                  # phải lọt qua miệng vòng trước
                    t = (165.0 - px) / dx; a = py + dy * t; b = pz + dz * t
                    if a * a + b * b > mep * mep:
                        continue
                    t = (152.2 - px) / dx; a = py + dy * t; b = pz + dz * t
                    if a * a + b * b > 48.9 * 48.9 and (px + dx * t) > 0:
                        if a * a + b * b > 52.0 * 52.0:
                            continue
                n1 = 1.0
                for k in range(4):
                    t = _cat(px, py, pz, dx, dy, dz, MAT[k, 0], MAT[k, 1])
                    if t < 0:
                        break
                    px += dx * t; py += dy * t; pz += dz * t
                    if py * py + pz * pz > MAT[k, 2] ** 2:
                        break
                    R = MAT[k, 1]
                    nx, ny, nz = (px - (MAT[k, 0] - R)) / R, py / R, pz / R
                    c = nx * dx + ny * dy + nz * dz
                    ux, uy, uz = dx - 2 * c * nx, dy - 2 * c * ny, dz - 2 * c * nz
                    fr = (1 - min(1.0, abs(c))) ** 5
                    # tia dội quay ra qua các mặt phía trước
                    vx, vy, vz = px, py, pz
                    ok = True; na = n1
                    for m in range(k - 1, -1, -1):
                        t2 = _cat(vx + ux * 1e-5, vy + uy * 1e-5, vz + uz * 1e-5, ux, uy, uz, MAT[m, 0], MAT[m, 1])
                        if t2 < 0:
                            ok = False; break
                        vx += ux * t2; vy += uy * t2; vz += uz * t2
                        if vy * vy + vz * vz > (MAT[m, 2] + 0.5) ** 2:
                            ok = False; break
                        R2 = MAT[m, 1]
                        nb = 1.0 if m == 0 else MAT[m - 1, 3]
                        ux, uy, uz, ok = _khuc(ux, uy, uz, (vx - (MAT[m, 0] - R2)) / R2, vy / R2, vz / R2, na / nb)
                        if not ok:
                            break
                        na = nb
                    if ok:
                        l0 = l1 = l2 = 0.004
                        if ux > 0:
                            t2 = (163.0 - vx) / ux
                            a = vy + uy * t2; b = vz + uz * t2
                            thoang = t2 < 0 or a * a + b * b < 51.0 * 51.0
                        else:
                            thoang = False
                        if thoang:
                            wx = Mw[0, 0] * ux + Mw[0, 1] * uy + Mw[0, 2] * uz; wy = Mw[1, 0] * ux + Mw[1, 1] * uy + Mw[1, 2] * uz; wz = Mw[2, 0] * ux + Mw[2, 1] * uy + Mw[2, 2] * uz
                            u = (math.atan2(wx, wy) / (2 * math.pi) + 0.5) * ew - 0.5
                            v = (0.5 - math.asin(max(-1.0, min(1.0, wz))) / math.pi) * eh - 0.5
                            iu = int(math.floor(u)); iv = int(math.floor(v)); fu = u - iu; fv = v - iv
                            i0 = iu % ew; i1 = (iu + 1) % ew; j0 = max(0, min(eh - 1, iv)); j1 = max(0, min(eh - 1, iv + 1))
                            w00 = (1 - fu) * (1 - fv); w10 = fu * (1 - fv); w01 = (1 - fu) * fv; w11 = fu * fv
                            l0 = E[j0, i0, 0] * w00 + E[j0, i1, 0] * w10 + E[j1, i0, 0] * w01 + E[j1, i1, 0] * w11
                            l1 = E[j0, i0, 1] * w00 + E[j0, i1, 1] * w10 + E[j1, i0, 1] * w01 + E[j1, i1, 1] * w11
                            l2 = E[j0, i0, 2] * w00 + E[j0, i1, 2] * w10 + E[j1, i0, 2] * w01 + E[j1, i1, 2] * w11
                        tong0 += l0 * (PHU[k, 0] + (0.55 - PHU[k, 0]) * fr); tong1 += l1 * (PHU[k, 1] + (0.55 - PHU[k, 1]) * fr); tong2 += l2 * (PHU[k, 2] + (0.55 - PHU[k, 2]) * fr)
                    # đi tiếp vào trong
                    dx, dy, dz, ok2 = _khuc(dx, dy, dz, nx, ny, nz, n1 / MAT[k, 3])
                    if not ok2:
                        break
                    n1 = MAT[k, 3]
            ra[j, i, 0] = tong0 / ns; ra[j, i, 1] = tong1 / ns; ra[j, i, 2] = tong2 / ns
    return ra


def phan_chieu(q, W, H, E, M_may, ns=24):
    """q = kết quả Duong.tai(t); M_may = ma trận máy quay (thế giới); E = toàn cảnh tuyến tính."""
    from duong_may import CAM
    Ml = np.array(M_may.inverted() @ q["M"], np.float64); Ml[:3, 3] *= 1000
    Mw = np.array(M_may, np.float64)[:3, :3]
    return _chay(W, H, 0, W, 0, H, Ml, q["f"], CAM, q["net"] * 1000, q["f"] / (2 * q["N"]), MAT, PHU, E.astype(np.float32), Mw, ns, 51.4)
