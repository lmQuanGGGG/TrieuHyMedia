# -*- coding: utf-8 -*-
"""Ghép: lượt chính (EXR) + phản chiếu mặt kính -> chỉnh màu -> WebP có alpha.

python ghep.py --kieu ngang --vao THU_MUC_EXR --ra THU_MUC_WEBP --khung 0-95 [--thu 0.5] [--cl 80]"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from canh import ma_tran_may
from duong_may import Duong
from mau import cham, doc
from phan_chieu import phan_chieu

PHOI = 1.25


def sach_alpha(A):
    """Alpha của Cycles không được khử hạt: lác đác vài mẫu không lọt qua kính để lại chấm trong lòng lỗ và chấm hở trên lá khẩu.
    Trong lỗ ép về đúng 0, ngoài lỗ đúng 1, chỉ dải mép (kể cả phần nhoè do lấy nét) giữ giá trị chuyển tiếp, lọc nhẹ cho mượt."""
    m5, m3 = ndi.median_filter(A, 5), ndi.median_filter(A, 3)
    mep = ndi.maximum_filter(m5, 7) - ndi.minimum_filter(m5, 7) > 0.02
    b = ndi.gaussian_filter(m3, 0.45)
    b = np.where(b < 0.006, 0.0, np.where(b > 0.994, 1.0, b))
    return np.where(mep, b, np.where(m5 > 0.5, 1.0, 0.0)).astype(np.float32)


def khung(D, k, vao, E, M, ns=24):
    a = doc(os.path.join(vao, f"{k:03d}.exr"))
    H, W = a.shape[:2]
    q = D.tai(k)
    C, A = a[..., :3], np.clip(a[..., 3], 0, 1)
    A = sach_alpha(A) if k >= D.moc[1] else np.ones_like(A)          # trước khung dừng: tấm lót che lỗ nên đặc hoàn toàn
    if q["pc"] > 0:
        C = C + phan_chieu(q, W, H, E, M, ns) * q["pc"] * A[..., None]
    mau_ = C / np.maximum(A, 1e-3)[..., None]
    v = cham(mau_, PHOI)
    return v, A


def ghi(duong, v, A, cl=80):
    v8 = (v * 255 + 0.5).astype(np.uint8)
    if A.min() < 0.999:
        v8 = np.dstack([v8, (A * 255 + 0.5).astype(np.uint8)])
    tam = duong + ".tam"
    Image.fromarray(v8).save(tam, "WEBP", quality=cl, method=6, alpha_quality=95)
    os.replace(tam, duong)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--kieu", default="ngang"); p.add_argument("--vao", required=True); p.add_argument("--ra", required=True)
    p.add_argument("--khung", default="0-95"); p.add_argument("--toan-canh", required=True); p.add_argument("--cl", type=int, default=80); p.add_argument("--ten", default="{:03d}.webp")
    a = p.parse_args()
    os.makedirs(a.ra, exist_ok=True)
    D = Duong(a.kieu).chuan_day(); M = ma_tran_may(); E = doc(a.toan_canh)[..., :3]
    ks = []
    for s in a.khung.split(","):
        x, y = (s.split("-") + [s])[:2] if "-" in s else (s, s)
        ks += list(range(int(x), int(y) + 1))
    for k in ks:
        if not os.path.exists(os.path.join(a.vao, f"{k:03d}.exr")):
            print(f"{k:03d} chua co EXR, bo qua", flush=True); continue
        t = time.time()
        v, A = khung(D, k, a.vao, E, M)
        ghi(os.path.join(a.ra, a.ten.format(k)), v, A, a.cl)
        print(f"{k:03d} {time.time() - t:.1f}s alpha0={float((A == 0).mean()):.4f}", flush=True)
