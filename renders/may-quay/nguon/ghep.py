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

from canh import ma_tran_may
from duong_may import Duong
from mau import cham, doc
from phan_chieu import phan_chieu

PHOI = 1.25


def khung(D, k, vao, E, M, ns=24):
    a = doc(os.path.join(vao, f"{k:03d}.exr"))
    H, W = a.shape[:2]
    q = D.tai(k)
    C, A = a[..., :3], np.clip(a[..., 3], 0, 1)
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
        print(f"{k:03d} {time.time() - t:.1f}s alpha0={float((A < 0.004).mean()):.3f}", flush=True)
